import discord
from discord.ext import commands

intents = discord.Intents.all()
client = commands.Bot(command_prefix='.', intents=intents)
client.remove_command('help')

@client.event
async def on_ready():
    print("Guilds the bot is a member of:")
    for guild in client.guilds:
        print(f"{guild.name} ({guild.id}) - {guild.member_count} members")
    await client.close()

client.run("")