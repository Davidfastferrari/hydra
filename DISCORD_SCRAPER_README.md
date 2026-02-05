# Discord Member Scraper and Notifier

A powerful command-line tool for scraping Discord guild members and sending targeted notifications via DMs or threads.

## Features

- **Guild Access**: Use OAuth2 tokens to access Discord guilds and channels
- **Member Scraping**: Extract member lists from guilds with optional role filtering
- **Multi-Channel Notifications**: Send messages via DMs or create threads and mention users
- **Role-Based Filtering**: Target specific roles within a guild
- **Rate Limiting**: Built-in rate limiting to avoid API restrictions
- **Command-Line Interface**: Easy-to-use CLI with comprehensive options

## Prerequisites

- Python 3.8+
- Discord OAuth2 token with the following scopes:
  - `guilds` - Access to user's guilds
  - `guilds.channels.read` - Read channel information
  - `guilds.members.read` - Read guild member information
  - `guilds.join` - Join guilds (if needed)

## Installation

1. Install required dependencies:
```bash
pip install discord.py aiohttp
```

2. Ensure you have a valid Discord OAuth2 token with the required scopes.

## Usage

### Basic Commands

#### List Accessible Guilds
```bash
python run_discord_scraper.py --list-guilds --user-token "your_oauth2_token_here"
```

#### Scrape All Members and Send DMs
```bash
python run_discord_scraper.py --guild-id 123456789 --message "Hello {username}!" --user-token "your_oauth2_token_here"
```

#### Scrape Role Members and Create Thread
```bash
python run_discord_scraper.py --guild-id 123456789 --role-ids 987654321 123456789 --target-channel 456789123 --use-threads --message "Check this out {username}!" --user-token "your_oauth2_token_here"
```

### Command Options

#### Authentication
- `--user-token TOKEN` (required): Your Discord OAuth2 token
- `--list-guilds`: List guilds accessible by the token

#### Guild Options
- `--guild-id ID` (required for scraping): Discord guild ID to scrape members from
- `--target-channel ID`: Target channel ID for thread creation (required with `--use-threads`)
- `--role-ids ID1 ID2 ...`: Role IDs to filter members (optional)

#### Message Options
- `--message "TEXT"` (required): Message template (use `{username}` for personalization)
- `--use-threads`: Create a thread and add members instead of sending DMs

#### Advanced Options
- `--limit N`: Maximum number of members to scrape (default: 1000)
- `--rate-limit SECONDS`: Delay between requests in seconds (default: 1.0)

## Examples

### Example 1: Basic Member Notification
```bash
python run_discord_scraper.py \
  --guild-id 1252003154476929025 \
  --message "Hello {username}! Check out our new announcement!" \
  --user-token "your_oauth2_token_here"
```

### Example 2: Role-Specific Thread Creation
```bash
python run_discord_scraper.py \
  --guild-id 1252003154476929025 \
  --role-ids 987654321098765432 \
  --target-channel 456789123456789123 \
  --use-threads \
  --message "Hey {username}, you've been mentioned in this thread!" \
  --user-token "your_oauth2_token_here"
```

### Example 3: Multiple Role Filtering
```bash
python run_discord_scraper.py \
  --guild-id 1252003154476929025 \
  --role-ids 111111111111111111 222222222222222222 333333333333333333 \
  --target-channel 456789123456789123 \
  --use-threads \
  --message "Special announcement for {username} and team!" \
  --user-token "your_oauth2_token_here"
```

## OAuth2 Setup

To get a Discord OAuth2 token with the required scopes:

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application or select an existing one
3. Note your Client ID
4. Use this OAuth2 URL (replace CLIENT_ID with your actual client ID):

```
https://discord.com/oauth2/authorize?client_id=CLIENT_ID&response_type=code&redirect_uri=https%3A%2F%2Fdiscord.com%2Foauth2%2Fauthorize%3Fclient_id%3DCLIENT_ID&scope=guilds.join+guilds.channels.read+guilds+guilds.members.read
```

5. Complete the OAuth2 flow to get your token

## Message Templates

Use `{username}` in your message to personalize it for each member:

- `"Hello {username}! Welcome to the server!"`
- `"Hey {username}, check out this announcement!"`
- `"{username}, you've been selected for a special role!"`

## Rate Limiting

The tool includes built-in rate limiting to prevent hitting Discord's API limits:

- Default delay: 1 second between requests
- Configurable with `--rate-limit` option
- Automatic handling of API rate limits

## Error Handling

The tool includes comprehensive error handling for:

- Invalid OAuth2 tokens
- Missing permissions
- Rate limiting
- Network errors
- Invalid guild/channel IDs

## Security Notes

- Never share your OAuth2 token
- Store tokens securely
- Use tokens with minimal required permissions
- Be aware of Discord's Terms of Service regarding automation

## Troubleshooting

### Common Issues

1. **"No guilds found"**: Check your OAuth2 token and scopes
2. **"Failed to get guild members"**: Verify guild ID and permissions
3. **"Rate limit exceeded"**: Increase the rate limit delay
4. **"Thread creation failed"**: Check channel permissions and type

### Debug Mode

For debugging, you can add print statements in the code or use Python's logging module to get more detailed output.

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is for educational and legitimate use only. Users are responsible for complying with Discord's Terms of Service and applicable laws. The developers are not responsible for misuse of this tool.