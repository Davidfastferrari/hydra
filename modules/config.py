# Configuration file for Hydra Mass DM Bot

class Config:
    """Configuration class for Discord bot settings."""
    
    # Target guild configurations
    TARGET_GUILD_IDS = [
        "329381334701178885",  # CryptoPunks Discord server
        "1252003154476929025"  # Uncle_Sam_ hacks (current guild)
    ]

    # Auto-join configurations
    INVITE_CODES = [
        "tQp4pSE"  # CryptoPunks Discord invite
    ]
    MAX_SERVERS_TO_JOIN = 50
    JOIN_DELAY_SECONDS = 5

    # Scraping configurations
    SCRAPE_EXTERNAL_ENABLED = True
    SCRAPE_INTERVAL_SECONDS = 300
    RATE_LIMIT_DELAY_SECONDS = 1

    # OAuth2 configurations
    OAUTH2_CLIENT_ID = "1466937941933822124"
    OAUTH2_REDIRECT_URI = "https://discord.com/oauth2/authorize?client_id=1466937941933822124"
    OAUTH2_SCOPES = ["guilds.join", "guilds.channels.read", "guilds", "guilds.members.read"]
    OAUTH2_AUTHORIZE_URL = "https://discord.com/oauth2/authorize"
    OAUTH2_TOKEN_URL = "https://discord.com/api/v10/oauth2/token"

    # API configurations
    API_BASE_URL = "https://discord.com/api/v10"
    API_HEADERS = {
        "Authorization": "Bot {bottoken}",
        "Content-Type": "application/json"
    }
    
    # Auto-DM configurations
    AUTO_DM_ENABLED = True
    AUTO_DM_MESSAGE = "On prompt"
    AUTO_DM_DELAY_SECONDS = 10

    # Guild Access & Role-Based Targeting
    GUILD_ACCESS_ENABLED = True
    ROLE_BASED_FILTERING_ENABLED = True
    INCLUDE_ROLE_INFO_IN_DM = True
    DEFAULT_TARGET_ROLE = None  # Set to role name to filter, None = all members

    # Member Scraping configurations
    SCRAPE_MEMBERS_ON_GUILD_ACCESS = True
    CACHE_MEMBER_DATA = True
    CACHE_LIFETIME_SECONDS = 300

    # Whitelist file path
    WHITELIST_FILE_PATH = r'modules\whitelists.txt'
