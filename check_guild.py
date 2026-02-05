import aiohttp
import asyncio



async def check_guild(guild_id):
    headers = {
        'Authorization': f'Bot {token}',
        'Content-Type': 'application/json'
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://discord.com/api/v10/guilds/{guild_id}', headers=headers) as resp:
            print(f"Status: {resp.status}")
            if resp.status == 200:
                data = await resp.json()
                print(f"Guild Name: {data.get('name')}")
                print(f"Member Count: {data.get('approximate_member_count', 'N/A')}")
            else:
                print(f"Error: {await resp.json()}")

asyncio.run(check_guild("329381334701178885"))