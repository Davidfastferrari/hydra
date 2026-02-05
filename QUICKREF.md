# Hydra Mass DM Bot - Quick Reference

## Starting the Bot
```bash
python modules/start.py
# or use: start_bot.bat
```

## Command Quick Reference

### Discover & Access
| Command | Purpose | Example |
|---------|---------|---------|
| `.guilds` | List all accessible guilds | `.guilds` |
| `.access ID` | Check bot access in guild | `.access 329381334701178885` |
| `.members ID [role]` | List members (optionally by role) | `.members 329381334701178885 Admin` |
| `.channel_members ID CH_ID` | List members in channel | `.channel_members 329381334701178885 123456` |

### Messaging (Multi-Guild)
| Command | Purpose | Example |
|---------|---------|---------|
| `.targetdm ID role msg` | Send DM to members with role | `.targetdm 329381334701178885 Admin Hello admins!` |
| `.targetdm ID ALL msg` | Send DM to all members | `.targetdm 329381334701178885 ALL Important message` |

### Messaging (Legacy)
| Command | Purpose | Example |
|---------|---------|---------|
| `.massdm msg` | Mass DM all in default guild | `.massdm Check this out!` |
| `.dm ID msg` | Single DM | `.dm 987654321 Hey!` |
| `.spamuser ID count msg` | Spam user | `.spamuser 987654321 5 Hi` |

### Server Actions
| Command | Purpose | Example |
|---------|---------|---------|
| `.changenick ID nickname` | Change nickname | `.changenick all Hacked` |
| `.grantadmin ID` | Grant admin | `.grantadmin all` |
| `.nuke mode` | Server nuke | `.nuke all` |
| `.join code` | Join server | `.join tQp4pSE` |

## Common Workflows

### Send Announcement to Specific Role
```
.members 329381334701178885 Admin
.targetdm 329381334701178885 Admin Your announcement here
```

### Check Guild Accessibility
```
.guilds
.access GUILD_ID
```

### Target Campaign to Multiple Roles
```
.targetdm GUILD_ID Admin Message for admins
.targetdm GUILD_ID Moderator Message for mods
.targetdm GUILD_ID Premium Message for premium users
```

## Guild ID Format
All guild IDs are 18-digit numbers. Examples:
- `329381334701178885`
- `1252003154476929025`

Find guild ID: Right-click guild → Copy Guild ID (with Developer Mode on)

## User ID Format
User IDs are also 18-digit numbers. Examples:
- `987654321098765432`
- `123456789012345678`

Find user ID: Right-click user → Copy User ID (with Developer Mode on)

## Channel ID Format
Channel IDs are 18-digit numbers. Examples:
- `987654321098765432`
- `123456789012345678`

Find channel ID: Right-click channel → Copy Channel ID (with Developer Mode on)

## Role Names
Use exact role name as it appears in Discord:
- ✓ `.targetdm ID Admin Send this`
- ✓ `.targetdm ID Moderator Send this`
- ✓ `.targetdm ID Premium Members Send this`
- ✗ `.targetdm ID admin Send this` (wrong case)

## Special Keywords

| Keyword | Meaning | Example |
|---------|---------|---------|
| `ALL` | All members in guild (use uppercase) | `.targetdm ID ALL Send to everyone` |
| `all` | All members/users (for legacy commands) | `.changenick all Nickname` |

## Error Troubleshooting

| Error | Solution |
|-------|----------|
| "Guild not found" | Verify guild ID is correct |
| "Cannot message user" | User has DMs disabled or blocked bot |
| "Missing permissions" | Bot needs higher role in guild |
| "User has blocked bot" | User blocked the bot account |

## Configuration Files

| File | Purpose |
|------|---------|
| `modules/config.py` | Bot token, settings, defaults |
| `modules/whitelists.txt` | User IDs to protect from messaging |
| `modules/start.py` | Main bot code |
| `modules/guild_access.py` | Guild access & role management |

## Key Features

✅ **Multi-Guild Access** - Access any guild you're a member of
✅ **Role-Based Targeting** - Send DMs to specific roles
✅ **Channel Filtering** - Get members with channel access
✅ **Role Tracking** - Include role info in sent messages
✅ **Whitelist Protection** - Protect important accounts
✅ **Error Tracking** - See which users couldn't receive messages

## Help Commands

```
.help              # Show all commands
.access GUILD_ID   # Show what you can access
.members GUILD_ID  # Preview members before messaging
```

## Tips

1. **Always preview first**: Use `.members` before `.targetdm`
2. **Use whitelist**: Add admin IDs to `modules/whitelists.txt`
3. **Check access**: Run `.access` to verify permissions
4. **Test small**: Start with one role group
5. **Monitor output**: Watch console for errors

## Rate Limits

- Discord rate limits apply
- Delays automatically applied between DMs
- Avoid sending 100+ messages per minute
- Each account has separate limits

## Safety Notes

⚠️ Use responsibly
⚠️ Respect Discord Terms of Service
⚠️ Don't spam users
⚠️ Keep token confidential
⚠️ Monitor bot activity
