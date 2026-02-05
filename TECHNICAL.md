# Hydra Mass DM Bot - Technical Implementation

## Architecture Overview

The enhanced Hydra Mass DM Bot now has a modular architecture supporting multi-guild access and role-based targeting.

### Components

```
hydra-mass-dm/
├── modules/
│   ├── __init__.py
│   ├── start.py                 # Main bot entry point
│   ├── config.py                # Configuration settings
│   ├── guild_access.py          # NEW: Guild access and role management
│   ├── sample.py
│   └── whitelists.txt
├── USAGE_GUIDE.md               # NEW: Comprehensive usage documentation
├── TECHNICAL.md                 # This file
└── ...
```

---

## Module: guild_access.py

### Purpose
Manages multi-guild access, member scraping, and role-based targeting functionality.

### Data Structures

#### `MemberInfo` (Dataclass)
Represents a Discord member with their roles and permissions.

**Fields:**
- `id: int` - Discord user ID
- `name: str` - Discord username (e.g., "User#1234")
- `nick: Optional[str]` - Server nickname
- `roles: List[str]` - List of role names (excluding @everyone)
- `permissions: Set[str]` - Set of member's permissions in the guild
- `joined_at: datetime` - When member joined the guild

**Example:**
```python
MemberInfo(
    id=987654321,
    name="Admin#1234",
    nick="Admin User",
    roles=["Admin", "Moderator", "Premium"],
    permissions={'administrator', 'manage_messages', 'kick_members'},
    joined_at=datetime(2023, 1, 15, 10, 30)
)
```

---

#### `GuildAccessInfo` (Dataclass)
Represents bot's access status and capabilities in a guild.

**Fields:**
- `guild_id: int` - Guild ID
- `guild_name: str` - Guild name
- `user_roles: List[str]` - Bot's roles in the guild
- `user_permissions: Set[str]` - Bot's permissions in the guild
- `can_access: bool` - Whether bot has access
- `accessible_channels: List[discord.TextChannel]` - Channels bot can message in
- `members: List[MemberInfo]` - Member data (populated by scraping)

---

### Class: GuildAccessManager

Core class managing all guild access operations.

#### Initialization
```python
manager = GuildAccessManager(bot_client)
```

**Parameters:**
- `bot_client: discord.ext.commands.Bot` - The Discord bot instance

---

#### Method: `get_user_guilds() -> List[discord.Guild]`
Retrieves all guilds the bot user is a member of.

**Returns:** List of discord.Guild objects

**Implementation Details:**
- Uses `client.guilds` to get all connected guilds
- Filters to only guilds where bot is a member

**Example:**
```python
guilds = await manager.get_user_guilds()
for guild in guilds:
    print(f"{guild.name} (ID: {guild.id})")
```

---

#### Method: `get_guild_access_info(guild_id: int) -> Optional[GuildAccessInfo]`
Gets detailed access information for a specific guild.

**Parameters:**
- `guild_id: int` - The target guild ID

**Returns:** GuildAccessInfo or None if access denied

**Implementation Details:**
1. Fetches guild from bot's cache
2. Gets bot member in that guild
3. Extracts bot's roles (excluding @everyone)
4. Checks bot's permissions
5. Iterates through all text channels:
   - Checks if bot has `send_messages` permission
   - Adds accessible channels to list
6. Returns complete access info

**Example:**
```python
access_info = await manager.get_guild_access_info(329381334701178885)
if access_info and access_info.can_access:
    print(f"Accessible channels: {len(access_info.accessible_channels)}")
    print(f"Bot roles: {', '.join(access_info.user_roles)}")
```

---

#### Method: `scrape_guild_members_with_roles(guild_id: int, filter_by_role: Optional[str] = None) -> List[MemberInfo]`
Scrapes all members from a guild with optional role filtering.

**Parameters:**
- `guild_id: int` - The target guild ID
- `filter_by_role: Optional[str]` - Optional role name to filter by

**Returns:** List of MemberInfo objects

**Implementation Details:**
1. Fetches guild from bot's cache
2. Iterates through all members:
   - Skips bots and the bot itself
   - Extracts member roles (excluding @everyone)
   - If filter_by_role specified, skips members without that role
   - Gets member's permissions in the guild
   - Creates MemberInfo object
3. Returns filtered list

**Role Filtering Logic:**
```python
if filter_by_role and filter_by_role not in member_roles:
    continue  # Skip this member
```

**Example:**
```python
# Get all members
all_members = await manager.scrape_guild_members_with_roles(guild_id)

# Get only admins
admins = await manager.scrape_guild_members_with_roles(guild_id, filter_by_role="Admin")
```

---

#### Method: `get_members_by_channel(guild_id: int, channel_id: int) -> List[MemberInfo]`
Gets members who can access a specific channel.

**Parameters:**
- `guild_id: int` - The target guild ID
- `channel_id: int` - The target channel ID

**Returns:** List of MemberInfo objects

**Implementation Details:**
1. Fetches guild and channel
2. Validates channel is a text channel
3. Iterates through guild members:
   - Skips bots
   - Checks `member.permissions_in(channel).view_channel`
   - Only includes members who can view the channel
4. Returns filtered list

**Permission Check:**
```python
if not member.permissions_in(channel).view_channel:
    continue  # Member can't access this channel
```

---

#### Method: `send_dm_to_members(members: List[MemberInfo], message: str, include_role_info: bool = True) -> Dict[int, bool]`
Sends DM to a list of members with optional role information.

**Parameters:**
- `members: List[MemberInfo]` - Members to message
- `message: str` - Base message content
- `include_role_info: bool` - Whether to append role info (default: True)

**Returns:** Dictionary mapping member IDs to success status

**Implementation Details:**
1. For each member:
   - Fetches user object by ID using `client.fetch_user()`
   - Builds final message:
     - If include_role_info is True: appends `\n\n_Your roles: [roles]_`
   - Attempts to send DM
   - Records success/failure status
   - Logs to console with colored output
2. Returns results dictionary

**Message Formatting:**
```python
final_message = message
if include_role_info and member_info.roles:
    role_str = ", ".join(member_info.roles)
    final_message += f"\n\n_Your roles: {role_str}_"
```

**Example Output:**
```
09:30:15 ✓ Messaged Admin#1234 with roles: Admin, Moderator
09:30:16 ✗ Failed to message User#5678: Cannot send messages to this user
```

---

#### Method: `send_targeted_dm(guild_id: int, target_role: Optional[str], message: str, include_role_info: bool = True) -> int`
Send targeted DM to members in a guild, optionally filtered by role.

**Parameters:**
- `guild_id: int` - Target guild
- `target_role: Optional[str]` - Role to filter by (None = all members)
- `message: str` - Message to send
- `include_role_info: bool` - Whether to include role info

**Returns:** Number of successful messages sent

**Implementation Details:**
1. Calls `scrape_guild_members_with_roles(guild_id, filter_by_role=target_role)`
2. Logs operation start with member count
3. Calls `send_dm_to_members()` with results
4. Counts successful messages from results dict
5. Logs completion with success count

**Example:**
```python
# Send to all admins
success = await manager.send_targeted_dm(
    guild_id=329381334701178885,
    target_role="Admin",
    message="Important admin notice!",
    include_role_info=True
)
print(f"Sent to {success} admins")
```

---

#### Method: `get_role_members(guild_id: int, role_name: str) -> List[MemberInfo]`
Get all members with a specific role.

**Parameters:**
- `guild_id: int` - Target guild
- `role_name: str` - Role name to filter by

**Returns:** List of MemberInfo objects

**Implementation:**
Wrapper around `scrape_guild_members_with_roles()` with role filter pre-set.

---

#### Method: `get_cached_access_info(guild_id: int) -> Optional[GuildAccessInfo]`
Retrieve cached access info for a guild.

**Parameters:**
- `guild_id: int` - Target guild

**Returns:** Cached GuildAccessInfo or None

---

#### Method: `cache_access_info(access_info: GuildAccessInfo)`
Cache access info for a guild.

**Parameters:**
- `access_info: GuildAccessInfo` - Access info to cache

---

#### Method: `clear_cache()`
Clear all cached data.

---

## Integration with start.py

### Initialization

```python
# Global variable
guild_access_manager = None

# In on_ready() event
async def on_ready():
    global guild_access_manager
    
    try:
        from modules.guild_access import GuildAccessManager
        guild_access_manager = GuildAccessManager(client)
        print(colored("Guild Access Manager initialized", 'green'))
    except Exception as e:
        print(colored(f"Failed to initialize: {e}", 'red'))
```

### CLI Integration

New commands added to `_process_and_schedule()`:

```python
elif cmd == 'guilds':
    asyncio.run_coroutine_threadsafe(_get_user_guilds(), loop)
    
elif cmd == 'access':
    asyncio.run_coroutine_threadsafe(_get_guild_access_info(args), loop)
    
elif cmd == 'members':
    # ... parse args ...
    asyncio.run_coroutine_threadsafe(_scrape_members_with_roles(guild_id, role_filter), loop)
    
elif cmd == 'targetdm':
    # ... parse args ...
    asyncio.run_coroutine_threadsafe(_send_targeted_dm(guild_id, role_name, message), loop)
```

---

## Async Pattern

All methods use Python's `async/await` pattern:

```python
async def example():
    # Called with await
    members = await manager.scrape_guild_members_with_roles(guild_id)
    
    # Called with asyncio.run_coroutine_threadsafe() from CLI
    asyncio.run_coroutine_threadsafe(
        manager.send_targeted_dm(guild_id, role, message),
        loop
    )
```

---

## Error Handling

### Exception Handling Patterns

```python
try:
    guild = self.client.get_guild(guild_id)
    if not guild:
        print(colored(f"Guild {guild_id} not found", 'red'))
        return None
    
    # ... operations ...
    
except Exception as e:
    print(colored(f"Error: {e}", 'red'))
    return None
```

### Common Errors

| Error | Cause | Recovery |
|-------|-------|----------|
| "Guild not found" | Guild ID invalid or not member | Verify guild ID, check membership |
| "Cannot send messages to user" | User has DMs disabled | Skip user, continue with others |
| "User has blocked the bot" | User blocked bot account | Skip user, continue |
| "Missing permissions" | Bot lacks required role | Grant permissions to bot |

---

## Performance Considerations

### Caching
- Access info is cached to reduce API calls
- Cache lifetime configurable in `config.py`
- Call `clear_cache()` to force fresh data

### Rate Limiting
- Discord enforces rate limits on DM sending
- Automatic delays between messages prevent blocking
- Configurable in `config.py`: `RATE_LIMIT_DELAY_SECONDS`

### Memory
- Large guild scraping loads all members into memory
- For very large guilds (10k+ members), consider memory usage
- Results are not automatically cached to avoid memory overflow

---

## Security

### Token Management
- Bot token stored in `config.py` (should be in environment variables)
- Token never logged or displayed
- Discord.py handles token securely

### Whitelist
- Users in `modules/whitelists.txt` cannot be messaged
- Protects important accounts
- One user ID per line

### Permissions
- Bot enforces Discord's permission system
- Cannot perform actions without required roles
- All operations validated before execution

---

## Data Flow

### Typical Workflow

```
User Command
    ↓
CLI Parser (_process_and_schedule)
    ↓
Helper Function (_send_targeted_dm, etc.)
    ↓
GuildAccessManager Method (send_targeted_dm, etc.)
    ↓
Discord API Call (client.fetch_user, member.send, etc.)
    ↓
Result Processing & Logging
    ↓
Return to User
```

### Multi-Guild Access Flow

```
Bot Login
    ↓
on_ready() Event
    ↓
Initialize GuildAccessManager
    ↓
GuildAccessManager.get_user_guilds()
    ↓
Iterate Through Bot's Guilds (client.guilds)
    ↓
Each Guild Available for Operations
```

### Targeted DM Campaign Flow

```
User: .targetdm guild_id role_name message
    ↓
_send_targeted_dm(guild_id, role_name, message)
    ↓
scrape_guild_members_with_roles(guild_id, role_name)
    ↓
For Each Member in Guild:
  - Get member's roles
  - If matches role_name: Add to list
    ↓
send_dm_to_members(filtered_list, message, True)
    ↓
For Each Member:
  - Fetch user by ID
  - Append role info to message
  - Send DM
  - Log result
    ↓
Return success count
```

---

## Future Enhancements

Potential improvements for future versions:

1. **Database Integration**
   - Store campaign history
   - Track delivery rates
   - Member analytics

2. **Advanced Filtering**
   - Filter by join date
   - Filter by activity level
   - Filter by multiple roles (AND/OR logic)

3. **Scheduling**
   - Schedule DM campaigns for later
   - Recurring campaigns
   - Time zone support

4. **Analytics**
   - Delivery statistics
   - Engagement metrics
   - Error tracking

5. **UI/Dashboard**
   - Web interface for managing campaigns
   - Real-time campaign monitoring
   - Member directory

---

## Testing

### Manual Testing Checklist

- [ ] Bot connects successfully
- [ ] Guild access manager initializes
- [ ] `guilds` command returns correct guild list
- [ ] `access` command shows correct permissions
- [ ] `members` command scrapes all members
- [ ] Role filtering works correctly
- [ ] `channel_members` shows correct members
- [ ] `targetdm` sends DMs with role info
- [ ] Whitelist prevents messaging protected users
- [ ] Error handling for inaccessible guilds

### Unit Testing (Future)

```python
# Example test structure
def test_scrape_members_with_roles():
    # Setup
    manager = GuildAccessManager(mock_client)
    
    # Execute
    members = await manager.scrape_guild_members_with_roles(guild_id, "Admin")
    
    # Assert
    assert len(members) > 0
    assert all(m.roles and "Admin" in m.roles for m in members)
```

---

## Deployment

### Requirements
- Python 3.8+
- discord.py 2.0+
- termcolor
- colorama

### Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Configure bot token in [modules/config.py](modules/config.py)
3. Update whitelist in [modules/whitelists.txt](modules/whitelists.txt)
4. Run: `python modules/start.py` or use [start_bot.bat](start_bot.bat)

---

## Conclusion

The GuildAccessManager module provides a robust, extensible foundation for multi-guild access and role-based member targeting. The modular design allows for easy enhancement and maintains separation of concerns between guild access logic and command handling.
