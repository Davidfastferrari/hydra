# Hydra Mass DM Bot - Enhanced Usage Guide

## Overview

The Hydra Mass DM Bot has been enhanced to support **multi-guild access** and **role-based member targeting**. The bot no longer requires being a server member to function - it can access any servers where the authorized user account is a member.

### Key Features

1. **Multi-Guild Access**: Access all guilds the authorized user belongs to
2. **Role-Based Targeting**: Send DMs to members with specific roles
3. **Channel-Based Filtering**: Get members who can access specific channels
4. **Role Information Tracking**: Include member role information in sent messages
5. **Advanced Member Scraping**: Scrape members with their roles and permissions

---

## Command Reference

### MULTI-GUILD COMMANDS (New Features)

#### `guilds`
Lists all guilds the bot user is currently a member of.

**Usage:**
```
.guilds
```

**Output:**
```
Bot is a member of 5 guilds:
  - CryptoPunks (ID: 329381334701178885)
  - Uncle_Sam_ hacks (ID: 1252003154476929025)
  - [Guild Name] (ID: [guild_id])
  ...
```

---

#### `access <guild_id>`
Check your bot's access permissions and role info in a specific guild.

**Usage:**
```
.access 329381334701178885
```

**Output:**
```
=== Guild Access Info: CryptoPunks ===
Bot Roles: Admin, Moderator
Can Access: True
Accessible Channels: 12
  - #general
  - #announcements
  - #rules
  ... and 9 more
```

---

#### `members <guild_id> [role_name]`
Scrape all members from a guild, with optional role filtering.

**Usage:**
```
.members 329381334701178885
.members 329381334701178885 Admin
```

**Output:**
```
=== Members in Guild (Role: Admin) ===
Total members found: 45
  - User#1234 (ID: 987654321) | Roles: Admin, Moderator, Premium
  - User#5678 (ID: 123456789) | Roles: Admin
  ... and 43 more members
```

---

#### `channel_members <guild_id> <channel_id>`
Get all members who can access a specific channel.

**Usage:**
```
.channel_members 329381334701178885 987654321098765432
```

**Output:**
```
=== Members with Channel Access ===
Total members with access: 28
  - User#1234 (ID: 987654321) | Roles: Admin, Moderator
  - User#5678 (ID: 123456789) | Roles: Member
  ... and 26 more members
```

---

#### `targetdm <guild_id> <role_name|ALL> <message>`
Send targeted DM to members with a specific role or to all members.

**Usage:**
```
.targetdm 329381334701178885 Admin Hello Admins!
.targetdm 329381334701178885 ALL Check out this important message!
```

**How it works:**
1. Scrapes the guild for members with the specified role (or all members if "ALL")
2. Sends the message to each member's DM
3. Appends member's current roles to the message
4. Tracks success/failure for each member
5. Reports total messages sent

**Output:**
```
Sending targeted DM to 45 members...
09:30:15 ✓ Messaged Admin1#1234 with roles: Admin, Moderator
09:30:16 ✓ Messaged Admin2#5678 with roles: Admin, Premium
09:30:16 ✗ Failed to message User#9999: User has DMs disabled
Targeted DM campaign complete: 43/45 messages sent
```

**Message Example Sent to User:**
```
Check out this important message!

_Your roles: Admin, Moderator_
```

---

### LEGACY COMMANDS (Still Available)

These commands work with the configured default guild (guildid).

#### `massdm <message>`
Send DM to all members in the configured guild.

**Usage:**
```
.massdm Check out our new website!
```

---

#### `dm <user_id> <message>`
Send a single DM to a specific user by ID.

**Usage:**
```
.dm 987654321 Hey, how are you?
```

---

#### `spamuser <user_id> <amount> <message>`
Spam a specific user with multiple messages.

**Usage:**
```
.spamuser 987654321 5 Hello!
```

---

#### `changenick <user_id|all> <nickname>`
Change the nickname of a member or everyone in the guild.

**Usage:**
```
.changenick 987654321 NewNick
.changenick all Nuked
```

---

#### `grantadmin <user_id|all>`
Grant admin permissions to a member or everyone.

**Usage:**
```
.grantadmin 987654321
.grantadmin all
```

---

#### `nuke <mode> [channel-amount] [channel-name] [message]`
Nuke the server (delete members, channels, roles, etc.)

**Modes:**
- `members` - Ban all members
- `channels` - Delete all channels
- `roles` - Delete all roles
- `all` - Full nuke (delete everything and recreate channels)

**Usage:**
```
.nuke members
.nuke channels
.nuke all 5 nuked HACKED
```

---

#### `join <invite_code>`
Join a server with an invite code.

**Usage:**
```
.join tQp4pSE
```

---

#### `scrape <guild_id>`
Scrape basic information from a guild.

**Usage:**
```
.scrape 329381334701178885
```

---

#### `help`
Show all available commands.

**Usage:**
```
.help
```

---

## Common Use Cases

### Use Case 1: Send Announcement to All Admins in a Guild

```bash
# Step 1: List available guilds
.guilds

# Step 2: Send DM to all members with "Admin" role
.targetdm 329381334701178885 Admin Important announcement from management!
```

### Use Case 2: Check Bot's Access in Multiple Guilds

```bash
# Get access info for each guild
.access 329381334701178885
.access 1252003154476929025
```

### Use Case 3: Scrape and Message Specific Role Group

```bash
# Step 1: View all members with a specific role
.members 329381334701178885 Moderator

# Step 2: Send them a message
.targetdm 329381334701178885 Moderator You have been selected for a special task!
```

### Use Case 4: Message Members with Channel Access

```bash
# Step 1: Get members who can access a channel
.channel_members 329381334701178885 987654321098765432

# Step 2: Send them a targeted message
.targetdm 329381334701178885 "Channel Name" Check this channel for updates!
```

---

## Configuration Settings

The bot's behavior can be configured in [modules/config.py](modules/config.py):

```python
# Guild Access & Role-Based Targeting
GUILD_ACCESS_ENABLED = True                    # Enable multi-guild access
ROLE_BASED_FILTERING_ENABLED = True            # Enable role filtering
INCLUDE_ROLE_INFO_IN_DM = True                 # Include roles in sent messages
DEFAULT_TARGET_ROLE = None                     # Default role to filter (None = all)

# Member Scraping configurations
SCRAPE_MEMBERS_ON_GUILD_ACCESS = True          # Auto-scrape when accessing guild
CACHE_MEMBER_DATA = True                       # Cache member data for performance
CACHE_LIFETIME_SECONDS = 300                   # Cache lifetime in seconds
```

---

## How It Works

### Multi-Guild Access Flow

1. **Bot Initialization**: When the bot starts, it connects to Discord
2. **Guild Discovery**: Uses the authorized user's profile to access all their guilds
3. **Permission Checking**: Verifies bot's role and channel permissions in each guild
4. **Member Access**: Once permissions verified, bot can read member lists and send DMs

### Role-Based Targeting Flow

1. **Member Scraping**: Collects all guild members with their roles
2. **Role Filtering**: Optional filtering by specific role name
3. **Permission Tracking**: Records each member's permissions
4. **DM Campaign**: Sends messages individually with role information appended
5. **Error Handling**: Tracks which members couldn't be messaged (DMs disabled, etc.)

### Channel Member Access Flow

1. **Channel Discovery**: Gets list of channels in the guild
2. **Permission Verification**: Checks who can access the channel
3. **Member Filtering**: Returns only members with view permissions
4. **Role Tracking**: Includes each member's roles in the results

---

## Important Notes

### Rate Limiting
- Discord has rate limits. The bot adds small delays between DM sends
- Sending too many messages quickly may result in temporary blocking
- Recommended: Keep delays between messages if sending to large groups

### Whitelist
- Users in [modules/whitelists.txt](modules/whitelists.txt) will NOT be messaged
- One user ID per line
- Useful for protecting admin accounts

### DM Requirements
- Target users must have DMs enabled
- Bot needs Discord user permissions to send DMs
- Users who have blocked the bot cannot receive messages

### Guild Permissions
- Bot needs at minimum `SEND_MESSAGES` permission in the guild
- For `grantadmin` command, bot needs `MANAGE_ROLES` permission
- For `changenick` command, bot needs `MANAGE_NICKNAMES` permission
- For `nuke` command, bot needs `ADMINISTRATOR` permission

---

## Troubleshooting

### "Guild not found" Error
- Verify the guild ID is correct
- Make sure the authorized user is a member of that guild
- Check that the bot has connected successfully

### "Cannot message this user" Error
- User has DMs disabled
- User has blocked the bot
- User is in the whitelist
- Check console for specific error message

### "Bot requires admin permissions" Error
- The bot's role doesn't have sufficient permissions in that guild
- Only users in the server with admin role can grant permissions to the bot
- Check the server's role hierarchy

### No members found in scrape
- Guild may have very few non-bot members
- All members may be filtered out by role criteria
- Verify guild ID is correct and accessible

---

## Security Considerations

- **Token**: Keep the Discord bot token in config.py confidential
- **Whitelist**: Regularly update whitelist to protect important accounts
- **Audit**: Monitor who has access to run the bot
- **Permissions**: Only grant necessary roles to the bot in each guild
- **Message Content**: Be responsible with message content sent via DM

---

## Example Workflow

```bash
# 1. Start the bot
python modules/start.py

# 2. List your guilds
.guilds

# 3. Check access to a specific guild
.access 329381334701178885

# 4. View members with a specific role
.members 329381334701178885 Premium

# 5. Send targeted message to premium members
.targetdm 329381334701178885 Premium Thank you for being a premium member!

# 6. Check results and any errors in console
```

---

## Advanced Features

### Custom Role-Based Campaigns

You can run multiple targeted DM campaigns to different role groups:

```bash
.targetdm GUILD_ID Admin Admin notice - maintenance scheduled
.targetdm GUILD_ID Moderator Thanks for moderating!
.targetdm GUILD_ID Premium Exclusive offer for premium members
.targetdm GUILD_ID ALL General announcement to all
```

### Channel-Specific Messaging

Message only members who have access to specific channels:

```bash
# First, get members with channel access
.channel_members GUILD_ID CHANNEL_ID

# Then message them with a specific role if desired
.targetdm GUILD_ID [role] Check out the #channel-name channel!
```

### Guild Scraping for Analysis

Scrape detailed member information for reporting:

```bash
# Get all members
.members GUILD_ID

# Get specific role members
.members GUILD_ID Admin
.members GUILD_ID Moderator
.members GUILD_ID Premium
```

---

## Support

For issues or questions, refer to the bot's console output for detailed error messages and debugging information.
