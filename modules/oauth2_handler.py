"""
OAuth2 Handler - Manages Discord OAuth2 authentication and authorization
"""
import requests
import json
from typing import Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime, timedelta
from urllib.parse import urlencode, parse_qs
from termcolor import colored

@dataclass
class OAuth2Token:
    """Data class for OAuth2 token information"""
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str
    scope: str
    expires_at: datetime

@dataclass
class OAuth2User:
    """Data class for OAuth2 user information"""
    id: str
    username: str
    discriminator: str
    avatar: Optional[str]
    public_flags: int
    flags: int
    email: Optional[str]
    verified: Optional[bool]
    locale: Optional[str]
    mfa_enabled: Optional[bool]

class OAuth2Handler:
    """Manages Discord OAuth2 authentication and authorization"""
    
    def __init__(self, config):
        self.config = config
        self.token: Optional[OAuth2Token] = None
        self.user: Optional[OAuth2User] = None
    
    def get_authorize_url(self, state: Optional[str] = None) -> str:
        """
        Generate the OAuth2 authorization URL
        
        Args:
            state: Optional state parameter for CSRF protection
        
        Returns:
            Complete authorization URL
        """
        params = {
            'client_id': self.config.OAUTH2_CLIENT_ID,
            'redirect_uri': self.config.OAUTH2_REDIRECT_URI,
            'response_type': 'code',
            'scope': ' '.join(self.config.OAUTH2_SCOPES)
        }
        
        if state:
            params['state'] = state
        
        return f"{self.config.OAUTH2_AUTHORIZE_URL}?{urlencode(params)}"
    
    async def exchange_code_for_token(self, code: str) -> OAuth2Token:
        """
        Exchange authorization code for access token
        
        Args:
            code: Authorization code from Discord
        
        Returns:
            OAuth2Token object with token information
        """
        data = {
            'client_id': self.config.OAUTH2_CLIENT_ID,
            'client_secret': self.config.DISCORD_BOT_TOKEN,
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.config.OAUTH2_REDIRECT_URI,
            'scope': ' '.join(self.config.OAUTH2_SCOPES)
        }
        
        response = requests.post(self.config.OAUTH2_TOKEN_URL, data=data)
        
        if response.status_code != 200:
            raise Exception(f"Failed to exchange code for token: {response.text}")
        
        token_data = response.json()
        expires_at = datetime.now() + timedelta(seconds=token_data['expires_in'])
        
        self.token = OAuth2Token(
            access_token=token_data['access_token'],
            token_type=token_data['token_type'],
            expires_in=token_data['expires_in'],
            refresh_token=token_data.get('refresh_token', ''),
            scope=token_data['scope'],
            expires_at=expires_at
        )
        
        return self.token
    
    async def refresh_access_token(self) -> OAuth2Token:
        """
        Refresh the access token using the refresh token
        
        Returns:
            Updated OAuth2Token object
        """
        if not self.token or not self.token.refresh_token:
            raise Exception("No refresh token available")
        
        data = {
            'client_id': self.config.OAUTH2_CLIENT_ID,
            'client_secret': self.config.DISCORD_BOT_TOKEN,
            'grant_type': 'refresh_token',
            'refresh_token': self.token.refresh_token,
            'redirect_uri': self.config.OAUTH2_REDIRECT_URI,
            'scope': ' '.join(self.config.OAUTH2_SCOPES)
        }
        
        response = requests.post(self.config.OAUTH2_TOKEN_URL, data=data)
        
        if response.status_code != 200:
            raise Exception(f"Failed to refresh token: {response.text}")
        
        token_data = response.json()
        expires_at = datetime.now() + timedelta(seconds=token_data['expires_in'])
        
        self.token = OAuth2Token(
            access_token=token_data['access_token'],
            token_type=token_data['token_type'],
            expires_in=token_data['expires_in'],
            refresh_token=token_data.get('refresh_token', ''),
            scope=token_data['scope'],
            expires_at=expires_at
        )
        
        return self.token
    
    async def get_user_info(self) -> OAuth2User:
        """
        Get user information using the access token
        
        Returns:
            OAuth2User object with user information
        """
        if not self.token:
            raise Exception("No access token available")
        
        headers = {
            'Authorization': f"Bearer {self.token.access_token}"
        }
        
        response = requests.get(f"{self.config.API_BASE_URL}/users/@me", headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"Failed to get user info: {response.text}")
        
        user_data = response.json()
        
        self.user = OAuth2User(
            id=user_data['id'],
            username=user_data['username'],
            discriminator=user_data['discriminator'],
            avatar=user_data.get('avatar'),
            public_flags=user_data.get('public_flags', 0),
            flags=user_data.get('flags', 0),
            email=user_data.get('email'),
            verified=user_data.get('verified'),
            locale=user_data.get('locale'),
            mfa_enabled=user_data.get('mfa_enabled')
        )
        
        return self.user
    
    async def join_guild(self, guild_id: str) -> bool:
        """
        Join a guild using the OAuth2 access token
        
        Args:
            guild_id: The guild ID to join
        
        Returns:
            True if successful, False otherwise
        """
        if not self.token:
            raise Exception("No access token available")
        
        headers = {
            'Authorization': f"Bearer {self.token.access_token}",
            'Content-Type': 'application/json'
        }
        
        response = requests.put(
            f"{self.config.API_BASE_URL}/guilds/{guild_id}/members/@me",
            headers=headers,
            json={
                'access_token': self.token.access_token,
                'nick': None,
                'roles': []
            }
        )
        
        if response.status_code == 204:
            return True
        else:
            print(colored(f"Failed to join guild {guild_id}: {response.text}", 'red'))
            return False
    
    async def get_guild_channels(self, guild_id: str) -> List[Dict]:
        """
        Get channels in a guild that the user has access to
        
        Args:
            guild_id: The guild ID
        
        Returns:
            List of channel information dictionaries
        """
        if not self.token:
            raise Exception("No access token available")
        
        headers = {
            'Authorization': f"Bearer {self.token.access_token}"
        }
        
        response = requests.get(
            f"{self.config.API_BASE_URL}/guilds/{guild_id}/channels",
            headers=headers
        )
        
        if response.status_code != 200:
            print(colored(f"Failed to get guild channels: {response.text}", 'red'))
            return []
        
        channels = response.json()
        accessible_channels = []
        
        for channel in channels:
            # Filter for text channels that the user can read
            if channel['type'] == 0 and channel.get('permission_overwrites'):
                # Check if user has read permission
                for overwrite in channel['permission_overwrites']:
                    if overwrite['id'] == self.user.id and (overwrite['allow'] & 0x00000400):
                        accessible_channels.append({
                            'id': channel['id'],
                            'name': channel['name'],
                            'type': channel['type'],
                            'guild_id': channel['guild_id']
                        })
                        break
        
        return accessible_channels
    
    def is_token_valid(self) -> bool:
        """
        Check if the current token is still valid
        
        Returns:
            True if token is valid, False otherwise
        """
        if not self.token:
            return False
        
        return datetime.now() < self.token.expires_at
    
    def get_token_info(self) -> Optional[OAuth2Token]:
        """
        Get current token information
        
        Returns:
            OAuth2Token object or None if no token
        """
        return self.token
    
    def get_user_info_cached(self) -> Optional[OAuth2User]:
        """
        Get cached user information
        
        Returns:
            OAuth2User object or None if no user info
        """
        return self.user