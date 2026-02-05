import discord
import asyncio
from typing import List, Dict, Optional
from modules.config import Config
from modules.guild_access import GuildAccessManager

class DiscordIntegration:
    """Handles Discord bot integration for guild access and member management."""
    
    def __init__(self, config: Config):
        self.config = config
        self.guild_access = GuildAccessManager(config)
        self.bot = None
        self.client = None
        
    async def initialize_bot(self):
        """Initialize the Discord bot with required intents."""
        intents = discord.Intents.default()
        intents.guilds = True
        intents.guild_messages = True
        intents.guild_members = True
        intents.message_content = True
        
        self.bot = discord.Bot(intents=intents)
        self.client = discord.Client(intents=intents)
        
        @self.bot.event
        async def on_ready():
            print(f"Bot {self.bot.user} is ready!")
            
        @self.client.event
        async def on_ready():
            print(f"Client {self.client.user} is ready!")
            
        return self.bot, self.client
    
    async def get_user_guilds(self, user_token: str) -> List[Dict]:
        """Get guilds accessible by a user token."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        async with self.client.session as session:
            async with session.get('https://discord.com/api/v10/users/@me/guilds', headers=headers) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"Failed to get user guilds: {response.status}")
                    return []
    
    async def get_guild_channels(self, guild_id: str, user_token: str) -> List[Dict]:
        """Get channels in a guild accessible by a user token."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        async with self.client.session as session:
            async with session.get(f'https://discord.com/api/v10/guilds/{guild_id}/channels', headers=headers) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"Failed to get guild channels: {response.status}")
                    return []
    
    async def get_guild_members(self, guild_id: str, user_token: str, limit: int = 1000) -> List[Dict]:
        """Get members in a guild accessible by a user token."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        members = []
        after = None
        
        while len(members) < limit:
            url = f'https://discord.com/api/v10/guilds/{guild_id}/members?limit=1000'
            if after:
                url += f'&after={after}'
                
            async with self.client.session as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        batch = await response.json()
                        if not batch:
                            break
                            
                        members.extend(batch)
                        after = batch[-1]['user']['id']
                    else:
                        print(f"Failed to get guild members: {response.status}")
                        break
                        
        return members[:limit]
    
    async def get_role_members(self, guild_id: str, role_id: str, user_token: str) -> List[Dict]:
        """Get members with a specific role."""
        all_members = await self.get_guild_members(guild_id, user_token)
        return [member for member in all_members if role_id in member.get('roles', [])]
    
    async def create_thread(self, channel_id: str, thread_name: str, user_token: str) -> Optional[Dict]:
        """Create a thread in a channel."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'name': thread_name,
            'type': 11,  # PUBLIC_THREAD
            'auto_archive_duration': 1440,  # 24 hours
            'invitable': True
        }
        
        async with self.client.session as session:
            async with session.post(f'https://discord.com/api/v10/channels/{channel_id}/threads', 
                                  headers=headers, json=payload) as response:
                if response.status == 201:
                    return await response.json()
                else:
                    print(f"Failed to create thread: {response.status}")
                    return None
    
    async def add_member_to_thread(self, thread_id: str, user_id: str, user_token: str) -> bool:
        """Add a member to a thread."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        async with self.client.session as session:
            async with session.put(f'https://discord.com/api/v10/channels/{thread_id}/thread-members/{user_id}', 
                                 headers=headers) as response:
                return response.status == 201
    
    async def send_thread_message(self, thread_id: str, message: str, user_token: str) -> bool:
        """Send a message to a thread."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'content': message,
            'tts': False
        }
        
        async with self.client.session as session:
            async with session.post(f'https://discord.com/api/v10/channels/{thread_id}/messages', 
                                  headers=headers, json=payload) as response:
                return response.status == 200
    
    async def dm_user(self, user_id: str, message: str, user_token: str) -> bool:
        """Send a DM to a user."""
        headers = {
            'Authorization': f'Bearer {user_token}',
            'Content-Type': 'application/json'
        }
        
        # Create DM channel
        payload = {
            'recipient_id': user_id
        }
        
        async with self.client.session as session:
            async with session.post('https://discord.com/api/v10/users/@me/channels', 
                                  headers=headers, json=payload) as response:
                if response.status == 200:
                    channel_data = await response.json()
                    channel_id = channel_data['id']
                    
                    # Send message to DM channel
                    message_payload = {
                        'content': message,
                        'tts': False
                    }
                    
                    async with session.post(f'https://discord.com/api/v10/channels/{channel_id}/messages', 
                                          headers=headers, json=message_payload) as msg_response:
                        return msg_response.status == 200
                else:
                    print(f"Failed to create DM channel: {response.status}")
                    return False
    
    async def scrape_and_notify(self, guild_id: str, role_ids: List[str], 
                              target_channel_id: str, message_template: str, 
                              user_token: str, use_threads: bool = True) -> Dict:
        """Main function to scrape members and notify them."""
        results = {
            'total_members': 0,
            'notified_members': 0,
            'failed_members': 0,
            'thread_created': False,
            'thread_id': None
        }
        
        print(f"Starting scrape for guild: {guild_id}")
        
        # Get all members or role-specific members
        if role_ids:
            all_members = []
            for role_id in role_ids:
                role_members = await self.get_role_members(guild_id, role_id, user_token)
                all_members.extend(role_members)
            # Remove duplicates
            all_members = list({member['user']['id']: member for member in all_members}.values())
        else:
            all_members = await self.get_guild_members(guild_id, user_token)
        
        results['total_members'] = len(all_members)
        print(f"Found {len(all_members)} members to notify")
        
        thread_id = None
        if use_threads:
            # Create thread
            thread = await self.create_thread(target_channel_id, "Member Notification Thread", user_token)
            if thread:
                thread_id = thread['id']
                results['thread_created'] = True
                results['thread_id'] = thread_id
                print(f"Created thread: {thread_id}")
            else:
                print("Failed to create thread, will use DMs instead")
        
        # Notify members
        for member in all_members:
            user_id = member['user']['id']
            username = member['user']['username']
            
            # Format message with username
            personalized_message = message_template.format(username=username)
            
            success = False
            if thread_id:
                # Try to add to thread and mention
                if await self.add_member_to_thread(thread_id, user_id, user_token):
                    mention_message = f"<@{user_id}>, {personalized_message}"
                    success = await self.send_thread_message(thread_id, mention_message, user_token)
            
            if not success and not thread_id:
                # Fall back to DM
                success = await self.dm_user(user_id, personalized_message, user_token)
            
            if success:
                results['notified_members'] += 1
                print(f"Successfully notified: {username}")
            else:
                results['failed_members'] += 1
                print(f"Failed to notify: {username}")
            
            # Rate limiting
            await asyncio.sleep(1)
        
        return results