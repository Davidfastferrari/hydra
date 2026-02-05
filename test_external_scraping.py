import asyncio
from modules.start import _scrape_external_guild, _join_guild

async def main():
    # Test external guild scraping
    print("Testing external guild scraping...")
    await _scrape_external_guild("329381334701178885")  # Test guild ID

    # Test joining a guild with invite code
    print("\nTesting guild joining...")
    invite_code = "tQp4pSE"  # Test invite code (from CryptoPunks Discord)
    success = await _join_guild(invite_code)
    if success:
        print(f"Successfully joined guild with invite {invite_code}")
    else:
        print(f"Failed to join guild with invite {invite_code}")

if __name__ == "__main__":
    asyncio.run(main())