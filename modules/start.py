import os, colorama, sys
from termcolor import colored
from datetime import datetime
import threading
import asyncio
import json
import requests

colorama.init()

try:
    import discord
    from discord.ext import commands
except:
    os.system("python -m pip install discord")
    import discord
    from discord.ext import commands

# Fix module path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import OAuth2 handler
try:
    from oauth2_handler import OAuth2Handler
except ImportError:
    try:
        from modules.oauth2_handler import OAuth2Handler
    except ImportError:
        print(colored("Warning: Could not import OAuth2Handler", 'yellow'))

# Import guild access manager
GuildAccessManager = None
try:
    from guild_access import GuildAccessManager
except ImportError:
    try:
        from modules.guild_access import GuildAccessManager
    except ImportError:
        print(colored("Warning: Could not import GuildAccessManager", 'yellow'))

# Import Discord integration
try:
    from discord_integration import DiscordIntegration
except ImportError:
    try:
        from modules.discord_integration import DiscordIntegration
    except ImportError:
        print(colored("Warning: Could not import DiscordIntegration", 'yellow'))

# Import config
try:
    from config import Config
    config = Config()
except ImportError:
    try:
        from modules.config import Config
        config = Config()
    except ImportError:
        print(colored("Warning: Could not import Config", 'yellow'))
        # Create a basic config object
        class Config:
            API_BASE_URL = "https://discord.com/api/v10"
        config = Config()


# OAuth2 configuration
oauth2_handler = None
oauth2_user = None
discord_integration = None
user_oauth2_handler = None
user_oauth2_token = None
# Auto-join configurations
INVITE_CODES = [
    "tQp4pSE"  # CryptoPunks Discord invite
]
MAX_SERVERS_TO_JOIN = 50
JOIN_DELAY_SECONDS = 5

# Load whitelist
userid = []
with open(r'modules\whitelists.txt', 'r') as file:
    for line in file:
        userid.append(line.strip())

# Discord client
intents = discord.Intents.all()
client = commands.Bot(command_prefix=prefix, intents=intents)
client.remove_command("help")

# Initialize Guild Access Manager
guild_access_manager = None

# Auto-join functionality
async def _join_guild(invite_code: str):
    try:
        invite = await client.fetch_invite(invite_code)
        if not invite:
            print(colored("Invalid invite code", 'red'))
            return False

        guild = invite.guild
        print(colored(f"Invite points to guild: {guild.name} (ID: {guild.id})", 'cyan'))

        # If the bot is already in this guild, report that
        if client.get_guild(guild.id):
            print(colored(f"Already in target guild {guild.name}", 'green'))
            return True

        # Bots cannot join guilds by accepting invites programmatically.
        # Provide an OAuth invite URL for the user to add the bot to the guild.
        try:
            app_info = await client.application_info()
            client_id = app_info.id
            oauth_url = f"https://discord.com/oauth2/authorize?client_id=1466937941933822124&response_type=code&redirect_uri=https%3A%2F%2Fdiscord.com%2Foauth2%2Fauthorize%3Fclient_id%3D1466937941933822124&scope=guilds.join+guilds.channels.read+guilds+guilds.members.read"
            print(colored("Bot is not a member of that guild.", 'yellow'))
            print(colored("Bots cannot accept invites programmatically. Use the OAuth2 invite URL below to add the bot:", 'yellow'))
            print(oauth_url)
        except Exception:
            print(colored("Bot is not a member of that guild and failed to generate an invite URL.", 'yellow'))
            print(colored("Open the Discord Developer Portal, select your application, then OAuth2 -> URL Generator to create a bot invite URL.", 'yellow'))

        return False
    except Exception as e:
        print(colored(f"Error processing invite: {e}", 'red'))
        return False

# Scraping functionality
async def _scrape_guild(guild_id: str):
    try:
        guild = client.get_guild(int(guild_id))
        if not guild:
            print("Guild not found.")
            return

        print(f"Scraping guild: {guild.name}")
        print(f"Members: {len(guild.members)}")
        print(f"Channels: {len(guild.channels)}")
        print(f"Roles: {len(guild.roles)}")

        # Scrape members
        members_data = []
        for member in guild.members:
            if member.bot:
                continue
            member_info = {
                'id': member.id,
                'name': str(member),
                'nick': member.nick,
                'joined_at': member.joined_at,
                'roles': [role.name for role in member.roles if role.name != '@everyone']
            }
            members_data.append(member_info)

        # Scrape channels
        channels_data = []
        for channel in guild.channels:
            channel_info = {
                'id': channel.id,
                'name': channel.name,
                'type': channel.type.name,
                'position': channel.position
            }
            channels_data.append(channel_info)

        # Scrape roles
        roles_data = []
        for role in guild.roles:
            if role.name == '@everyone':
                continue
            role_info = {
                'id': role.id,
                'name': role.name,
                'color': role.color.value,
                'permissions': role.permissions.value
            }
            roles_data.append(role_info)

        print("Scraping complete!")
        return {
            'members': members_data,
            'channels': channels_data,
            'roles': roles_data
        }
    except Exception as e:
        print(f"Error scraping guild: {e}")
        return None

# --- OAuth2 Functions ---

async def _oauth_authorize():
    """Generate OAuth2 authorization URL"""
    global oauth2_handler
    if not oauth2_handler:
        oauth2_handler = OAuth2Handler(config)
    
    auth_url = oauth2_handler.get_authorize_url()
    print(colored(f"Open this URL in your browser to authorize:\n{auth_url}", 'cyan'))
    return auth_url

async def _user_oauth_authorize():
    """Generate OAuth2 authorization URL for user account access"""
    global user_oauth2_handler
    if not user_oauth2_handler:
        user_oauth2_handler = OAuth2Handler(config)
    
    # Use the specific OAuth URL from the task
    auth_url = "https://discord.com/oauth2/authorize?client_id=1466937941933822124&response_type=code&redirect_uri=https%3A%2F%2Fdiscord.com%2Foauth2%2Fauthorize%3Fclient_id%3D1466937941933822124&scope=guilds.join+guilds.channels.read+guilds+guilds.members.read"
    print(colored(f"Open this URL in your browser to authorize user account access:\n{auth_url}", 'cyan'))
    print(colored("This will give the bot access to your Discord account's servers and channels", 'yellow'))
    return auth_url

async def _user_oauth_exchange_code(code: str):
    """Exchange authorization code for user access token"""
    global user_oauth2_handler, user_oauth2_token
    if not user_oauth2_handler:
        user_oauth2_handler = OAuth2Handler(config)
    
    try:
        token = await user_oauth2_handler.exchange_code_for_token(code)
        user_oauth2_token = token
        print(colored("Successfully exchanged user code for token!", 'green'))
        print(f"User Access Token: {token.access_token[:20]}...")
        print(f"Expires At: {token.expires_at}")
        
        # Get user info
        user = await user_oauth2_handler.get_user_info()
        print(colored(f"\nAuthenticated as user: {user.username}#{user.discriminator}", 'cyan'))
        print(f"User ID: {user.id}")
        print(f"Email: {user.email or 'Not available'}")
        
        return token
    except Exception as e:
        print(colored(f"Failed to exchange user code: {e}", 'red'))
        return None

async def _user_get_guilds():
    """Get all guilds the user is a member of using user OAuth token"""
    global user_oauth2_handler, user_oauth2_token
    if not user_oauth2_handler or not user_oauth2_token:
        print(colored("User OAuth2 not authenticated. Use 'user_oauth_authorize' first.", 'red'))
        return []
    
    try:
        headers = {
            'Authorization': f"Bearer {user_oauth2_token.access_token}"
        }
        
        response = requests.get(f"{config.API_BASE_URL}/users/@me/guilds", headers=headers)
        
        if response.status_code != 200:
            print(colored(f"Failed to get user guilds: {response.text}", 'red'))
            return []
        
        guilds = response.json()
        print(colored(f"\n=== User's Guilds ({len(guilds)} total) ===", 'cyan'))
        for guild in guilds:
            print(f"  - {guild['name']} (ID: {guild['id']})")
        
        return guilds
    except Exception as e:
        print(colored(f"Error getting user guilds: {e}", 'red'))
        return []

async def _user_get_guild_channels(guild_id: str):
    """Get channels in a guild that the user has access to"""
    global user_oauth2_handler, user_oauth2_token
    if not user_oauth2_handler or not user_oauth2_token:
        print(colored("User OAuth2 not authenticated. Use 'user_oauth_authorize' first.", 'red'))
        return []
    
    try:
        headers = {
            'Authorization': f"Bearer {user_oauth2_token.access_token}"
        }
        
        response = requests.get(
            f"{config.API_BASE_URL}/guilds/{guild_id}/channels",
            headers=headers
        )
        
        if response.status_code != 200:
            print(colored(f"Failed to get user guild channels: {response.text}", 'red'))
            return []
        
        channels = response.json()
        accessible_channels = []
        
        for channel in channels:
            # Filter for text channels
            if channel['type'] == 0:
                accessible_channels.append({
                    'id': channel['id'],
                    'name': channel['name'],
                    'type': channel['type'],
                    'guild_id': channel['guild_id']
                })
        
        print(colored(f"\n=== User Accessible Channels in Guild {guild_id} ===", 'cyan'))
        for ch in accessible_channels:
            print(f"  - #{ch['name']} (ID: {ch['id']})")
        
        return accessible_channels
    except Exception as e:
        print(colored(f"Error getting user guild channels: {e}", 'red'))
        return []

async def _user_scrape_guild_members(guild_id: str, role_filter: str = ""):
    """Scrape guild members using user OAuth token"""
    global user_oauth2_handler, user_oauth2_token
    if not user_oauth2_handler or not user_oauth2_token:
        print(colored("User OAuth2 not authenticated. Use 'user_oauth_authorize' first.", 'red'))
        return []
    
    try:
        headers = {
            'Authorization': f"Bearer {user_oauth2_token.access_token}"
        }
        
        # Get all members
        members = []
        after = None
        
        while True:
            url = f"{config.API_BASE_URL}/guilds/{guild_id}/members?limit=1000"
            if after:
                url += f"&after={after}"
            
            response = requests.get(url, headers=headers)
            
            if response.status_code != 200:
                print(colored(f"Failed to get guild members: {response.text}", 'red'))
                break
            
            batch = response.json()
            if not batch:
                break
            
            # Filter by role if specified
            role_filter = role_filter.strip() if role_filter else None
            for member in batch:
                if role_filter:
                    # Check if member has the specified role
                    member_roles = member.get('roles', [])
                    if role_filter not in member_roles:
                        continue
                
                members.append({
                    'id': member['user']['id'],
                    'name': f"{member['user']['username']}#{member['user']['discriminator']}",
                    'nick': member.get('nick'),
                    'roles': member.get('roles', []),
                    'joined_at': member.get('joined_at')
                })
            
            after = batch[-1]['user']['id']
        
        print(colored(f"\n=== User Scraped Members (Role: {role_filter or 'All'}) ===", 'cyan'))
        print(f"Total members found: {len(members)}")
        for member in members[:10]:
            roles_str = ", ".join(member['roles']) if member['roles'] else "No roles"
            print(f"  - {member['name']} (ID: {member['id']}) | Roles: {roles_str}")
        if len(members) > 10:
            print(f"  ... and {len(members) - 10} more members")
        
        return members
    except Exception as e:
        print(colored(f"Error scraping user guild members: {e}", 'red'))
        return []

async def _create_thread_and_notify(guild_id: str, channel_id: str, role_filter: str, message: str):
    """Create a thread in Uncle_Sam_ hacks server and add members with specific roles"""
    global user_oauth2_handler, user_oauth2_token
    if not user_oauth2_handler or not user_oauth2_token:
        print(colored("User OAuth2 not authenticated. Use 'user_oauth_authorize' first.", 'red'))
        return 0
    
    try:
        headers = {
            'Authorization': f"Bearer {user_oauth2_token.access_token}",
            'Content-Type': 'application/json'
        }
        
        # 1. Create thread in the specified channel
        thread_payload = {
            'name': f"Member Notification - {role_filter or 'All Members'}",
            'type': 11,  # PUBLIC_THREAD
            'auto_archive_duration': 1440,  # 24 hours
            'invitable': True
        }
        
        response = requests.post(
            f"{config.API_BASE_URL}/channels/{channel_id}/threads",
            headers=headers,
            json=thread_payload
        )
        
        if response.status_code != 201:
            print(colored(f"Failed to create thread: {response.text}", 'red'))
            return 0
        
        thread_data = response.json()
        thread_id = thread_data['id']
        print(colored(f"Created thread: {thread_data['name']} (ID: {thread_id})", 'green'))
        
        # 2. Scrape members with the specified role
        members = await _user_scrape_guild_members(guild_id, role_filter)
        if not members:
            print(colored("No members found with the specified role.", 'yellow'))
            return 0
        
        # 3. Add members to thread and mention them
        notified_count = 0
        for member in members:
            user_id = member['id']
            
            # Add member to thread
            add_response = requests.put(
                f"{config.API_BASE_URL}/channels/{thread_id}/thread-members/{user_id}",
                headers=headers
            )
            
            if add_response.status_code == 201:
                # Send mention message
                mention_message = f"<@{user_id}>, {message}"
                msg_response = requests.post(
                    f"{config.API_BASE_URL}/channels/{thread_id}/messages",
                    headers=headers,
                    json={'content': mention_message, 'tts': False}
                )
                
                if msg_response.status_code == 200:
                    notified_count += 1
                    print(colored(f"✓ Notified {member['name']} in thread", 'green'))
                else:
                    print(colored(f"✗ Failed to send message to {member['name']}", 'red'))
            else:
                print(colored(f"✗ Failed to add {member['name']} to thread", 'red'))
            
            # Rate limiting
            await asyncio.sleep(1)
        
        print(colored(f"Thread notification complete: {notified_count}/{len(members)} members notified", 'magenta'))
        return notified_count
    except Exception as e:
        print(colored(f"Error creating thread and notifying: {e}", 'red'))
        return 0

async def _oauth_exchange_code(code: str):
    """Exchange authorization code for access token"""
    global oauth2_handler, oauth2_user
    if not oauth2_handler:
        oauth2_handler = OAuth2Handler(config)
    
    try:
        token = await oauth2_handler.exchange_code_for_token(code)
        print(colored("Successfully exchanged code for token!", 'green'))
        print(f"Access Token: {token.access_token[:20]}...")
        print(f"Expires At: {token.expires_at}")
        
        # Get user info
        user = await oauth2_handler.get_user_info()
        oauth2_user = user
        print(colored(f"\nAuthenticated as: {user.username}#{user.discriminator}", 'cyan'))
        print(f"User ID: {user.id}")
        print(f"Email: {user.email or 'Not available'}")
        
        return token
    except Exception as e:
        print(colored(f"Failed to exchange code: {e}", 'red'))
        return None

async def _oauth_refresh_token():
    """Refresh the OAuth2 access token"""
    global oauth2_handler
    if not oauth2_handler:
        print(colored("OAuth2 handler not initialized", 'red'))
        return None
    
    try:
        token = await oauth2_handler.refresh_access_token()
        print(colored("Successfully refreshed token!", 'green'))
        print(f"New Access Token: {token.access_token[:20]}...")
        print(f"Expires At: {token.expires_at}")
        return token
    except Exception as e:
        print(colored(f"Failed to refresh token: {e}", 'red'))
        return None

async def _oauth_join_guild(guild_id: str):
    """Join a guild using OAuth2 authentication"""
    global oauth2_handler
    if not oauth2_handler:
        print(colored("OAuth2 handler not initialized", 'red'))
        return False
    
    try:
        success = await oauth2_handler.join_guild(guild_id)
        if success:
            print(colored(f"Successfully joined guild {guild_id}!", 'green'))
            return True
        else:
            print(colored(f"Failed to join guild {guild_id}", 'red'))
            return False
    except Exception as e:
        print(colored(f"Error joining guild: {e}", 'red'))
        return False

async def _oauth_get_channels(guild_id: str):
    """Get accessible channels in a guild using OAuth2"""
    global oauth2_handler
    if not oauth2_handler:
        print(colored("OAuth2 handler not initialized", 'red'))
        return []
    
    try:
        channels = await oauth2_handler.get_guild_channels(guild_id)
        if channels:
            print(colored(f"\n=== Accessible Channels in Guild {guild_id} ===", 'cyan'))
            for ch in channels:
                print(f"  - #{ch['name']} (ID: {ch['id']})")
            return channels
        else:
            print(colored(f"No accessible channels found in guild {guild_id}", 'yellow'))
            return []
    except Exception as e:
        print(colored(f"Error getting channels: {e}", 'red'))
        return []

# --- Advanced Guild Access Functions ---
async def _get_user_guilds():
    """Get all guilds the bot user is a member of"""
    if not guild_access_manager:
        print(colored("Guild access manager not initialized", 'red'))
        return []
    guilds = await guild_access_manager.get_user_guilds()
    print(colored(f"Bot is a member of {len(guilds)} guilds:", 'cyan'))
    for g in guilds:
        print(f"  - {g.name} (ID: {g.id})")
    return guilds

async def _get_guild_access_info(guild_id: str):
    """Get access information for a specific guild"""
    if not guild_access_manager:
        print(colored("Guild access manager not initialized", 'red'))
        return None
    
    try:
        access_info = await guild_access_manager.get_guild_access_info(int(guild_id))
        if access_info:
            print(colored(f"\n=== Guild Access Info: {access_info.guild_name} ===", 'cyan'))
            print(f"Bot Roles: {', '.join(access_info.user_roles) if access_info.user_roles else 'None'}")
            print(f"Can Access: {access_info.can_access}")
            print(f"Accessible Channels: {len(access_info.accessible_channels)}")
            for ch in access_info.accessible_channels[:5]:
                print(f"  - #{ch.name}")
            if len(access_info.accessible_channels) > 5:
                print(f"  ... and {len(access_info.accessible_channels) - 5} more")
            return access_info
        else:
            print(colored(f"Cannot access guild {guild_id}", 'red'))
            return None
    except Exception as e:
        print(colored(f"Error getting access info: {e}", 'red'))
        return None

async def _scrape_members_with_roles(guild_id: str, role_filter: str = ""):
    """Scrape guild members with their roles"""
    if not guild_access_manager:
        print(colored("Guild access manager not initialized", 'red'))
        return []
    
    try:
        role_filter = role_filter.strip() if role_filter else None
        members = await guild_access_manager.scrape_guild_members_with_roles(int(guild_id), filter_by_role=role_filter)
        
        print(colored(f"\n=== Members in Guild (Role: {role_filter or 'All'}) ===", 'cyan'))
        print(f"Total members found: {len(members)}")
        for member in members[:10]:
            roles_str = ", ".join(member.roles) if member.roles else "No roles"
            print(f"  - {member.name} (ID: {member.id}) | Roles: {roles_str}")
        if len(members) > 10:
            print(f"  ... and {len(members) - 10} more members")
        
        return members
    except Exception as e:
        print(colored(f"Error scraping members: {e}", 'red'))
        return []

async def _send_targeted_dm(guild_id: str, role_name: str, message: str):
    """Send targeted DM to members with a specific role"""
    if not guild_access_manager:
        print(colored("Guild access manager not initialized", 'red'))
        return 0
    
    try:
        role_name = role_name.strip() if role_name else None
        success_count = await guild_access_manager.send_targeted_dm(
            int(guild_id), 
            target_role=role_name, 
            message=message,
            include_role_info=True
        )
        print(colored(f"Targeted DM campaign complete: {success_count} messages sent", 'magenta'))
        return success_count
    except Exception as e:
        print(colored(f"Error sending targeted DM: {e}", 'red'))
        return 0

async def _get_channel_members(guild_id: str, channel_id: str):
    """Get members who can access a specific channel"""
    if not guild_access_manager:
        print(colored("Guild access manager not initialized", 'red'))
        return []
    
    try:
        members = await guild_access_manager.get_members_by_channel(int(guild_id), int(channel_id))
        print(colored(f"\n=== Members with Channel Access ===", 'cyan'))
        print(f"Total members with access: {len(members)}")
        for member in members[:10]:
            roles_str = ", ".join(member.roles) if member.roles else "No roles"
            print(f"  - {member.name} (ID: {member.id}) | Roles: {roles_str}")
        if len(members) > 10:
            print(f"  ... and {len(members) - 10} more members")
        
        return members
    except Exception as e:
        print(colored(f"Error getting channel members: {e}", 'red'))
        return []

nuke_modes = ['members', 'channels', 'roles', 'all']

help_menu = f"""
Available commands for the Hydra Mass DM bot :

=== BASIC COMMANDS ===
help - Show this message.

=== MULTI-GUILD COMMANDS (Bot must be member) ===
guilds - List all guilds the bot is a member of.
access (guild_id) - Check bot's access & permissions in a guild.
members (guild_id) [role_name] - Scrape members from guild (optionally filter by role).
channel_members (guild_id) (channel_id) - Get members who can access a specific channel.
targetdm (guild_id) (role_name) (message) - Send DM to members with a specific role.
           Use "ALL" as role_name to message all members.

=== USER ACCOUNT ACCESS COMMANDS (OAuth2) ===
user_oauth_authorize - Generate OAuth2 URL for user account access.
user_oauth_exchange (code) - Exchange authorization code for user access token.
user_guilds - List all guilds the user is a member of.
user_channels (guild_id) - Get accessible channels in a guild using user OAuth.
user_scrape (guild_id) [role_name] - Scrape members using user OAuth token.
create_thread (guild_id) (channel_id) (role_name) (message) - Create thread and notify members.

=== LEGACY COMMANDS (Single Guild) ===
massdm (message) - Send a single message DM to everyone in the configured guild.
dm (user_id) (message) - Send a single message to a specific user by ID.
spamuser (user_id) (amount) (message) - Spam a specific user.
changenick (user_id/all) (nickname) - Change the nickname of a member or everyone.
grantadmin (user_id/all) - Give admin permissions to a member or everyone.
nuke (members/channels/roles/all) (channel-amount) (channel-name) (message) - Nuke the server.

=== SERVER INTERACTION ===
join (invite_code) - Join a server with an invite code.
scrape (guild_id) - Scrape basic guild info.
"""

# --- Helper async operations (used by both CLI and Discord wrappers) ---
async def _massdm(message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        for member in guild.members:
            if str(member.id) not in userid and member.id != client.user.id and not member.bot:
                try:
                    await member.send(message)
                    time = datetime.now().strftime("%H:%M:%S")
                    print(colored(time, 'white'), colored(f"Messaged {member} : {message}", 'green'))
                except Exception:
                    time = datetime.now().strftime("%H:%M:%S")
                    print(colored(time, 'white'), colored(f"Couldn't message {member}", 'red'))
        print(colored("HYDRA - MASS DM COMPLETE", 'magenta'))
    except Exception as e:
        print(colored(f"Error sending messages: {e}", 'red'))

async def _dm(user_id: str, message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        uid = int(user_id.strip('<@!>'))
        user = discord.utils.get(guild.members, id=uid)
        if user:
            try:
                await user.send(message)
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"Messaged {user} : {message}", 'green'))
            except Exception:
                print(colored("Couldn't send a message to this user.", 'red'))
        else:
            print(colored("Member not found in guild.", 'red'))
    except Exception as e:
        print(colored(f"Error: {e}", 'red'))

async def _spamuser(user_id: str, amount: int, message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        uid = int(user_id.strip('<@!>'))
        user = discord.utils.get(guild.members, id=uid)
        if not user:
            print(colored("Member not found.", 'red'))
            return
        if str(user.id) in userid or user.id == client.user.id or user.bot:
            print(colored("Cannot message this user.", 'red'))
            return
        if amount > 50:
            print(colored("Cannot send more than 50 messages.", 'red'))
            return
        for i in range(amount):
            try:
                await user.send(message)
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"{i+1}/{amount} Messaged {user} : {message}", 'green'))
            except Exception:
                print(colored("Failed to send one of the messages.", 'red'))
        print(colored("HYDRA - USER SPAM COMPLETE", 'magenta'))
    except Exception as e:
        print(colored(f"Error: {e}", 'red'))

async def _changenick(mode: str, nickname: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode == 'all':
        for member in guild.members:
            try:
                await member.edit(nick=nickname)
                print(colored(f"Changed {member}'s nickname to {nickname}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't change {member}: {e}", 'red'))
        print(colored("HYDRA - NICKNAME CHANGE COMPLETE", 'magenta'))
    else:
        try:
            uid = int(mode.strip('<@!>'))
            member = discord.utils.get(guild.members, id=uid)
            if not member:
                print(colored("Member not found.", 'red'))
                return
            await member.edit(nick=nickname)
            print(colored(f"Changed {member}'s nickname to {nickname}", 'green'))
            print(colored("HYDRA - NICKNAME CHANGE COMPLETE", 'magenta'))
        except Exception as e:
            print(colored(f"Error: {e}", 'red'))

async def _grantadmin(mode: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode == 'all':
        for member in guild.members:
            try:
                role = await guild.create_role(name='admin', permissions=discord.Permissions(administrator=True))
                await member.add_roles(role)
                print(colored(f"Granted {member} admin", 'green'))
            except Exception as e:
                print(colored(f"Couldn't grant {member} admin: {e}", 'red'))
        print(colored("HYDRA - ADMIN GRANT COMPLETE", 'magenta'))
    else:
        try:
            uid = int(mode.strip('<@!>'))
            member = discord.utils.get(guild.members, id=uid)
            if not member:
                print(colored("Member not found.", 'red'))
                return
            role = await guild.create_role(name='admin', permissions=discord.Permissions(administrator=True))
            await member.add_roles(role)
            print(colored(f"Granted {member} admin", 'green'))
            print(colored("HYDRA - ADMIN GRANT COMPLETE", 'magenta'))
        except Exception as e:
            print(colored(f"Error: {e}", 'red'))

async def _nuke(mode: str, channelamount: int = 0, channelname: str = "", message: str = ""):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode not in nuke_modes:
        print(colored("Input a valid nuke option. Available : members/channels/roles/all", 'red'))
        return
    bot_member = guild.get_member(client.user.id)
    if not bot_member or not bot_member.guild_permissions.administrator:
        print(colored("Bot requires admin permissions in the guild to nuke.", 'red'))
        return
    # implement simplified nuke operations
    if mode == 'members':
        for member in guild.members:
            if str(member.id) not in userid and member.id != client.user.id:
                try:
                    await member.ban(reason='HYDRA MASS DM - NUKE')
                    print(colored(f"Banned {member}", 'green'))
                except Exception as e:
                    print(colored(f"Couldn't ban {member}: {e}", 'red'))
        print(colored("HYDRA - MEMBER BAN COMPLETE", 'magenta'))
    elif mode == 'channels':
        for channel in guild.channels:
            try:
                await channel.delete()
                print(colored(f"Deleted {channel}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't delete {channel}: {e}", 'red'))
        print(colored("HYDRA - CHANNEL DELETION COMPLETE", 'magenta'))
    elif mode == 'roles':
        for role in guild.roles:
            if role.name != '@everyone':
                try:
                    await role.delete()
                    print(colored(f"Deleted {role}", 'green'))
                except Exception as e:
                    print(colored(f"Couldn't delete {role}: {e}", 'red'))
        print(colored("HYDRA - ROLE DELETION COMPLETE", 'magenta'))
    elif mode == 'all':
        # combine all above
        await _nuke('channels')
        await _nuke('roles')
        await _nuke('members')
        for i in range(channelamount):
            try:
                ch = await guild.create_text_channel(channelname.lower())
                await ch.send(message)
                print(colored(f"Created {ch}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't create/send in channel: {e}", 'red'))
        try:
            await guild.edit(name='NUKED - HYDRA - RIOT ADMINISTRATION')
            print(colored("Changed server name", 'green'))
        except Exception as e:
            print(colored(f"Couldn't change guild name: {e}", 'red'))
        print(colored("HYDRA - NUKE COMPLETED", 'magenta'))

# --- Discord command wrappers (optional) ---
@client.command()
async def help(ctx):
    try:
        await ctx.author.send(help_menu)
    except Exception:
        await ctx.send(help_menu)

# Auto-join command
@client.command()
async def join(ctx, invite_code: str):
    success = await _join_guild(invite_code)
    if success:
        await ctx.send(f"Successfully joined guild with invite {invite_code}")
    else:
        await ctx.send(f"Failed to join guild with invite {invite_code}")

# Scrape command
@client.command()
async def scrape(ctx, guild_id: str):
    data = await _scrape_guild(guild_id)
    if data:
        await ctx.send(f"Scraped {len(data['members'])} members, {len(data['channels'])} channels, and {len(data['roles'])} roles from guild {guild_id}")
    else:
        await ctx.send(f"Failed to scrape guild {guild_id}")

# Keep Discord command wrappers minimal; main interface is CLI

# --- CLI thread + command processing ---

def _process_and_schedule(loop, raw):
    raw = raw.strip()
    if not raw:
        return
    parts = raw.split(maxsplit=1)
    cmd = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    if cmd == 'help':
        asyncio.run_coroutine_threadsafe(_print_help(), loop)
    elif cmd == 'guilds':
        asyncio.run_coroutine_threadsafe(_get_user_guilds(), loop)
    elif cmd == 'access':
        if not args:
            print(colored('Usage: access <guild_id>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_get_guild_access_info(args), loop)
    elif cmd == 'members':
        sub = args.split(maxsplit=1)
        if not sub or not sub[0]:
            print(colored('Usage: members <guild_id> [role_name]', 'red'))
        else:
            role_filter = sub[1] if len(sub) > 1 else ""
            asyncio.run_coroutine_threadsafe(_scrape_members_with_roles(sub[0], role_filter), loop)
    elif cmd == 'channel_members':
        sub = args.split(maxsplit=1)
        if len(sub) < 2:
            print(colored('Usage: channel_members <guild_id> <channel_id>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_get_channel_members(sub[0], sub[1]), loop)
    elif cmd == 'targetdm':
        sub = args.split(maxsplit=2)
        if len(sub) < 3:
            print(colored('Usage: targetdm <guild_id> <role_name|ALL> <message>', 'red'))
        else:
            role_name = sub[1]
            asyncio.run_coroutine_threadsafe(_send_targeted_dm(sub[0], role_name, sub[2]), loop)
    elif cmd == 'massdm':
        asyncio.run_coroutine_threadsafe(_massdm(args), loop)
    elif cmd == 'dm':
        sub = args.split(maxsplit=1)
        if len(sub) < 2:
            print(colored('Usage: dm <user_id> <message>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_dm(sub[0], sub[1]), loop)
    elif cmd == 'spamuser':
        parts = args.split(maxsplit=2)
        if len(parts) < 3:
            print(colored('Usage: spamuser <user_id> <amount> <message>', 'red'))
        else:
            try:
                amount = int(parts[1])
                asyncio.run_coroutine_threadsafe(_spamuser(parts[0], amount, parts[2]), loop)
            except ValueError:
                print(colored('Amount must be a number.', 'red'))
    elif cmd == 'changenick':
        parts = args.split(maxsplit=1)
        if len(parts) < 2:
            print(colored('Usage: changenick <user_id/all> <nickname>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_changenick(parts[0], parts[1]), loop)
    elif cmd == 'grantadmin':
        if not args:
            print(colored('Usage: grantadmin <user_id/all>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_grantadmin(args), loop)
    elif cmd == 'nuke':
        parts = args.split(maxsplit=3)
        if len(parts) < 1:
            print(colored('Usage: nuke <mode> [channel-amount] [channel-name] [message]', 'red'))
        else:
            mode = parts[0]
            channelamount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            channelname = parts[2] if len(parts) > 2 else ""
            message = parts[3] if len(parts) > 3 else ""
            asyncio.run_coroutine_threadsafe(_nuke(mode, channelamount, channelname, message), loop)
    elif cmd == 'join':
        if not args:
            print(colored('Usage: join <invite_code>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_join_guild(args), loop)
    elif cmd == 'scrape':
        if not args:
            print(colored('Usage: scrape <guild_id>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_scrape_guild(args), loop)
    elif cmd == 'user_oauth_authorize':
        asyncio.run_coroutine_threadsafe(_user_oauth_authorize(), loop)
    elif cmd == 'user_oauth_exchange':
        if not args:
            print(colored('Usage: user_oauth_exchange <code>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_user_oauth_exchange_code(args), loop)
    elif cmd == 'user_guilds':
        asyncio.run_coroutine_threadsafe(_user_get_guilds(), loop)
    elif cmd == 'user_channels':
        if not args:
            print(colored('Usage: user_channels <guild_id>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_user_get_guild_channels(args), loop)
    elif cmd == 'user_scrape':
        sub = args.split(maxsplit=1)
        if not sub or not sub[0]:
            print(colored('Usage: user_scrape <guild_id> [role_name]', 'red'))
        else:
            role_filter = sub[1] if len(sub) > 1 else ""
            asyncio.run_coroutine_threadsafe(_user_scrape_guild_members(sub[0], role_filter), loop)
    elif cmd == 'create_thread':
        sub = args.split(maxsplit=3)
        if len(sub) < 4:
            print(colored('Usage: create_thread <guild_id> <channel_id> <role_name> <message>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_create_thread_and_notify(sub[0], sub[1], sub[2], sub[3]), loop)
    else:
        print(colored("Unknown command. Type 'help' for available commands.", 'red'))

async def _print_help():
    print(colored(help_menu, 'green'))


def cli_thread(loop):
    print(colored("Type commands below. Type 'help' for available commands.", 'cyan'))
    try:
        while True:
            try:
                raw = input(colored(f"{prefix} ", 'cyan'))
            except EOFError:
                continue
            if raw is None:
                continue
            _process_and_schedule(loop, raw)
    except KeyboardInterrupt:
        print(colored('\nShutting down Hydra...', 'red'))
        asyncio.run_coroutine_threadsafe(client.close(), loop)

@client.event
async def on_ready():
    global guild_access_manager
    os.system('cls')
    print(colored(f"Hydra initialized as: {client.user}", 'blue'))
    
    # Initialize guild access manager
    try:
        if GuildAccessManager is not None:
            guild_access_manager = GuildAccessManager(client)
            print(colored("Guild Access Manager initialized", 'green'))
        else:
            print(colored("Guild Access Manager not available - importing from guild_access module", 'yellow'))
            try:
                from guild_access import GuildAccessManager as GAM
                guild_access_manager = GAM(client)
                print(colored("Guild Access Manager initialized", 'green'))
            except ImportError as ie:
                print(colored(f"Failed to import Guild Access Manager: {ie}", 'red'))
    except Exception as e:
        print(colored(f"Failed to initialize Guild Access Manager: {e}", 'red'))
    
    # start CLI reader thread
    loop = asyncio.get_event_loop()
    t = threading.Thread(target=cli_thread, args=(loop,), daemon=True)
    t.start()

# Start bot
os.system("title Hydra Mass DM")
client.run(token)
