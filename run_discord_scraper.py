#!/usr/bin/env python3
"""
Discord Member Scraper and Notifier
Command-line tool for scraping Discord guild members and sending notifications.
"""

import sys
import os
import argparse
import asyncio
from typing import List, Optional

# Add the modules directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'modules'))

from modules.config import Config
from modules.discord_integration import DiscordIntegration
from modules.oauth2_handler import OAuth2Handler

class DiscordScraperCLI:
    """Main CLI interface for Discord member scraping."""
    
    def __init__(self):
        self.config = Config()
        self.oauth_handler = OAuth2Handler(self.config)
        self.discord_integration = DiscordIntegration(self.config)
        
    def create_parser(self) -> argparse.ArgumentParser:
        """Create and configure the argument parser."""
        parser = argparse.ArgumentParser(
            description='Discord Member Scraper and Notifier',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # List guilds accessible by a user token
  python run_discord_scraper.py --list-guilds --user-token "your_user_token_here"
  
  # Scrape all members from a guild and DM them
  python run_discord_scraper.py --guild-id 123456789 --message "Hello {username}!" --user-token "your_user_token_here"
  
  # Scrape specific role members and create a thread
  python run_discord_scraper.py --guild-id 123456789 --role-ids 987654321 123456789 --target-channel 456789123 --use-threads --user-token "your_user_token_here" --message "Check this out {username}!"
            """
        )
        
        # Authentication options
        auth_group = parser.add_argument_group('Authentication')
        auth_group.add_argument('--user-token', 
                              required=True,
                              help='User OAuth2 token for Discord API access')
        auth_group.add_argument('--list-guilds', action='store_true',
                              help='List guilds accessible by the user token')
        
        # Guild and channel options
        guild_group = parser.add_argument_group('Guild Options')
        guild_group.add_argument('--guild-id', 
                               help='Discord guild ID to scrape members from')
        guild_group.add_argument('--target-channel', 
                               help='Target channel ID for thread creation (required with --use-threads)')
        guild_group.add_argument('--role-ids', nargs='+', 
                               help='Role IDs to filter members (optional)')
        
        # Message and notification options
        msg_group = parser.add_argument_group('Message Options')
        msg_group.add_argument('--message', 
                             help='Message template (use {username} for mention)')
        msg_group.add_argument('--use-threads', action='store_true',
                             help='Create a thread and add members instead of DMs')
        
        # Advanced options
        adv_group = parser.add_argument_group('Advanced Options')
        adv_group.add_argument('--limit', type=int, default=1000,
                             help='Maximum number of members to scrape (default: 1000)')
        adv_group.add_argument('--rate-limit', type=float, default=1.0,
                             help='Delay between requests in seconds (default: 1.0)')
        
        return parser
    
    async def list_user_guilds(self, user_token: str):
        """List guilds accessible by the user token."""
        print("Initializing Discord integration...")
        await self.discord_integration.initialize_bot()
        
        print("Fetching guilds...")
        guilds = await self.discord_integration.get_user_guilds(user_token)
        
        if not guilds:
            print("No guilds found or failed to fetch guilds.")
            return
        
        print(f"\nFound {len(guilds)} accessible guilds:")
        print("-" * 80)
        print(f"{'Name':<40} {'ID':<20} {'Owner':<10}")
        print("-" * 80)
        
        for guild in guilds:
            name = guild.get('name', 'Unknown')
            guild_id = guild.get('id', 'Unknown')
            owner = 'Yes' if guild.get('owner', False) else 'No'
            print(f"{name:<40} {guild_id:<20} {owner:<10}")
    
    async def validate_inputs(self, args) -> bool:
        """Validate command-line arguments."""
        if args.list_guilds:
            return True
        
        if not args.guild_id:
            print("Error: --guild-id is required")
            return False
        
        if args.use_threads and not args.target_channel:
            print("Error: --target-channel is required when using --use-threads")
            return False
        
        if not args.message:
            print("Error: --message is required")
            return False
        
        return True
    
    async def run_scraping(self, args):
        """Run the main scraping and notification process."""
        print(f"Starting Discord member scraping...")
        print(f"Guild ID: {args.guild_id}")
        if args.role_ids:
            print(f"Role IDs: {', '.join(args.role_ids)}")
        print(f"Message: {args.message}")
        print(f"Use threads: {args.use_threads}")
        print("-" * 60)
        
        # Initialize Discord integration
        await self.discord_integration.initialize_bot()
        
        # Run scraping
        results = await self.discord_integration.scrape_and_notify(
            guild_id=args.guild_id,
            role_ids=args.role_ids or [],
            target_channel_id=args.target_channel,
            message_template=args.message,
            user_token=args.user_token,
            use_threads=args.use_threads
        )
        
        # Print results
        print("\n" + "=" * 60)
        print("SCRAPING RESULTS")
        print("=" * 60)
        print(f"Total members found: {results['total_members']}")
        print(f"Successfully notified: {results['notified_members']}")
        print(f"Failed notifications: {results['failed_members']}")
        
        if results['thread_created']:
            print(f"Thread created: {results['thread_id']}")
        
        success_rate = (results['notified_members'] / results['total_members'] * 100) if results['total_members'] > 0 else 0
        print(f"Success rate: {success_rate:.1f}%")
    
    def run(self):
        """Main entry point for CLI interface."""
        parser = self.create_parser()
        args = parser.parse_args()
        
        # Validate inputs
        if not asyncio.run(self.validate_inputs(args)):
            parser.print_help()
            sys.exit(1)
        
        # Run appropriate command
        if args.list_guilds:
            asyncio.run(self.list_user_guilds(args.user_token))
        else:
            asyncio.run(self.run_scraping(args))

if __name__ == "__main__":
    scraper = DiscordScraperCLI()
    scraper.run()