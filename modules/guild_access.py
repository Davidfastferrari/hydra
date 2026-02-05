"""
Guild Access Manager - Handles multi-guild access, role permissions, and member scraping
"""
import discord
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from datetime import datetime
from termcolor import colored

@dataclass
class MemberInfo:
    """Data class for member information"""
    id: int
    name: str
    nick: Optional[str]
    roles: List[str]
    permissions: Set[str]
    joined_at: datetime
    
@dataclass
class GuildAccessInfo:
    """Data class for guild access information"""
    guild_id: int
    guild_name: str
    user_roles: List[str]
    user_permissions: Set[str]
    can_access: bool
    accessible_channels: List['discord.TextChannel']
    members: List[MemberInfo]

class GuildAccessManager:
    """Manages access to guilds based on user roles and permissions"""
    
    def __init__(self, bot_client: discord.ext.commands.Bot):
        self.client = bot_client
        self.cache = {}
    
    async def get_user_guilds(self) -> List[discord.Guild]:
        """Get all guilds the bot user is a member of"""
        return self.client.guilds
    
    async def get_guild_access_info(self, guild_id: int) -> Optional[GuildAccessInfo]:
        """
        Get access information for a specific guild
        Returns user's roles and permissions in the guild
        """
        try:
            guild = self.client.get_guild(guild_id)
            if not guild:
                print(colored(f"Guild {guild_id} not found", 'red'))
                return None
            
            # Get bot member in this guild
            bot_member = guild.get_member(self.client.user.id)
            if not bot_member:
                print(colored(f"Bot is not a member of guild {guild.name}", 'red'))
                return None
            
            # Get user roles in this guild
            user_roles = [role.name for role in bot_member.roles if role.name != '@everyone']
            user_permissions = set(bot_member.guild_permissions)
            
            # Get accessible text channels
            accessible_channels = []
            for channel in guild.text_channels:
                try:
                    # Check if bot can read/send messages in this channel
                    if bot_member.permissions_in(channel).send_messages:
                        accessible_channels.append(channel)
                except Exception:
                    continue
            
            access_info = GuildAccessInfo(
                guild_id=guild.id,
                guild_name=guild.name,
                user_roles=user_roles,
                user_permissions=user_permissions,
                can_access=True,
                accessible_channels=accessible_channels,
                members=[]
            )
            
            return access_info
        except Exception as e:
            print(colored(f"Error getting guild access info: {e}", 'red'))
            return None
    
    async def scrape_guild_members_with_roles(self, guild_id: int, filter_by_role: Optional[str] = None) -> List[MemberInfo]:
        """
        Scrape all members from a guild with their roles and permissions
        
        Args:
            guild_id: The guild ID to scrape
            filter_by_role: Optional role name to filter members by
        
        Returns:
            List of MemberInfo objects
        """
        try:
            guild = self.client.get_guild(guild_id)
            if not guild:
                print(colored(f"Guild {guild_id} not found", 'red'))
                return []
            
            members_data = []
            
            for member in guild.members:
                # Skip bots and the bot itself
                if member.bot:
                    continue
                
                member_roles = [role.name for role in member.roles if role.name != '@everyone']
                
                # Filter by role if specified
                if filter_by_role and filter_by_role not in member_roles:
                    continue
                
                # Get member's permissions in the guild
                member_permissions = set(member.guild_permissions)
                
                member_info = MemberInfo(
                    id=member.id,
                    name=str(member),
                    nick=member.nick,
                    roles=member_roles,
                    permissions=member_permissions,
                    joined_at=member.joined_at
                )
                members_data.append(member_info)
            
            return members_data
        except Exception as e:
            print(colored(f"Error scraping guild members: {e}", 'red'))
            return []
    
    async def get_members_by_channel(self, guild_id: int, channel_id: int) -> List[MemberInfo]:
        """
        Get members who can access a specific channel
        
        Args:
            guild_id: The guild ID
            channel_id: The channel ID
        
        Returns:
            List of members who can access the channel
        """
        try:
            guild = self.client.get_guild(guild_id)
            if not guild:
                return []
            
            channel = guild.get_channel(channel_id)
            if not channel or not isinstance(channel, discord.TextChannel):
                return []
            
            members_data = []
            
            for member in guild.members:
                if member.bot:
                    continue
                
                # Check if member can view the channel
                if not member.permissions_in(channel).view_channel:
                    continue
                
                member_roles = [role.name for role in member.roles if role.name != '@everyone']
                member_permissions = set(member.guild_permissions)
                
                member_info = MemberInfo(
                    id=member.id,
                    name=str(member),
                    nick=member.nick,
                    roles=member_roles,
                    permissions=member_permissions,
                    joined_at=member.joined_at
                )
                members_data.append(member_info)
            
            return members_data
        except Exception as e:
            print(colored(f"Error getting channel members: {e}", 'red'))
            return []
    
    async def send_dm_to_members(self, members: List[MemberInfo], message: str, include_role_info: bool = True) -> Dict[int, bool]:
        """
        Send DM to a list of members with optional role information
        
        Args:
            members: List of MemberInfo objects to message
            message: Base message to send
            include_role_info: Whether to append role information to message
        
        Returns:
            Dictionary mapping member IDs to success status
        """
        results = {}
        
        for member_info in members:
            try:
                user = await self.client.fetch_user(member_info.id)
                
                # Build final message with role info if requested
                final_message = message
                if include_role_info and member_info.roles:
                    role_str = ", ".join(member_info.roles)
                    final_message += f"\n\n_Your roles: {role_str}_"
                
                await user.send(final_message)
                results[member_info.id] = True
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"✓ Messaged {member_info.name} with roles: {', '.join(member_info.roles)}", 'green'))
            except Exception as e:
                results[member_info.id] = False
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"✗ Failed to message {member_info.name}: {str(e)}", 'red'))
        
        return results
    
    async def get_role_members(self, guild_id: int, role_name: str) -> List[MemberInfo]:
        """
        Get all members with a specific role
        
        Args:
            guild_id: The guild ID
            role_name: The role name to filter by
        
        Returns:
            List of members with the specified role
        """
        return await self.scrape_guild_members_with_roles(guild_id, filter_by_role=role_name)
    
    async def send_targeted_dm(self, guild_id: int, target_role: Optional[str], message: str, include_role_info: bool = True) -> int:
        """
        Send targeted DM to members in a guild, optionally filtered by role
        
        Args:
            guild_id: The guild ID
            target_role: Optional role to filter by (None = all members)
            message: Message to send
            include_role_info: Whether to include role info in message
        
        Returns:
            Number of successful messages sent
        """
        try:
            # Scrape members (filtered by role if specified)
            members = await self.scrape_guild_members_with_roles(guild_id, filter_by_role=target_role)
            
            if not members:
                print(colored(f"No members found for filtering criteria", 'red'))
                return 0
            
            print(colored(f"Sending targeted DM to {len(members)} members...", 'cyan'))
            
            results = await self.send_dm_to_members(members, message, include_role_info)
            
            success_count = sum(1 for v in results.values() if v)
            print(colored(f"Sent {success_count}/{len(members)} messages successfully", 'magenta'))
            
            return success_count
        except Exception as e:
            print(colored(f"Error sending targeted DM: {e}", 'red'))
            return 0
    
    def get_cached_access_info(self, guild_id: int) -> Optional[GuildAccessInfo]:
        """Get cached access info for a guild"""
        return self.cache.get(guild_id)
    
    def cache_access_info(self, access_info: GuildAccessInfo):
        """Cache access info for a guild"""
        self.cache[guild_id] = access_info
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
