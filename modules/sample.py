import os, colorama
from termcolor import colored
from datetime import datetime
import threading
import asyncio

colorama.init()

try:
    import discord
    from discord.ext import commands
except:
    os.system("python -m pip install discord")
    import discord
    from discord.ext import commands

# Configuration
token = "{bottoken}"
prefix = "{cmdprefix}"
guildid = "{gid}"

# Load whitelist
userid = []
with open(r'modules\whitelists.txt', 'r') as file:
    for line in file:
        userid.append(line.strip())

# Discord client
intents = discord.Intents.all()
client = commands.Bot(command_prefix=prefix, intents=intents)
client.remove_command("help")

nuke_modes = ['members', 'channels', 'roles', 'all']

help_menu = f"""
Available commands for the Hydra Mass DM bot :

help - Show this message.

massdm (message) - Send a single message DM to everyone in the configured guild.
dm (user_id) (message) - Send a single message to a specific user by ID.
spamuser (user_id) (amount) (message) - Spam a specific user.
changenick (user_id/all) (nickname) - Change the nickname of a member or everyone.
grantadmin (user_id/all) - Give admin permissions to a member or everyone.
nuke (members/channels/roles/all) (channel-amount) (channel-name) (message) - Nuke the server.
"""

# --- Helper async operations (used by both CLI and Discord wrappers) ---
async def _massdm(message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        for member in guild.members:
            if str(member.id) not in userid and member.id != client.user.id and not member.bot:
                try:
                    await member.send(message)
                    time = datetime.now().strftime("%H:%M:%S")
                    print(colored(time, 'white'), colored(f"Messaged {member} : {message}", 'green'))
                except Exception:
                    time = datetime.now().strftime("%H:%M:%S")
                    print(colored(time, 'white'), colored(f"Couldn't message {member}", 'red'))
        print(colored("HYDRA - MASS DM COMPLETE", 'magenta'))
    except Exception as e:
        print(colored(f"Error sending messages: {e}", 'red'))

async def _dm(user_id: str, message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        uid = int(user_id.strip('<@!>'))
        user = discord.utils.get(guild.members, id=uid)
        if user:
            try:
                await user.send(message)
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"Messaged {user} : {message}", 'green'))
            except Exception:
                print(colored("Couldn't send a message to this user.", 'red'))
        else:
            print(colored("Member not found in guild.", 'red'))
    except Exception as e:
        print(colored(f"Error: {e}", 'red'))

async def _spamuser(user_id: str, amount: int, message: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    try:
        uid = int(user_id.strip('<@!>'))
        user = discord.utils.get(guild.members, id=uid)
        if not user:
            print(colored("Member not found.", 'red'))
            return
        if str(user.id) in userid or user.id == client.user.id or user.bot:
            print(colored("Cannot message this user.", 'red'))
            return
        if amount > 50:
            print(colored("Cannot send more than 50 messages.", 'red'))
            return
        for i in range(amount):
            try:
                await user.send(message)
                time = datetime.now().strftime("%H:%M:%S")
                print(colored(time, 'white'), colored(f"{i+1}/{amount} Messaged {user} : {message}", 'green'))
            except Exception:
                print(colored("Failed to send one of the messages.", 'red'))
        print(colored("HYDRA - USER SPAM COMPLETE", 'magenta'))
    except Exception as e:
        print(colored(f"Error: {e}", 'red'))

async def _changenick(mode: str, nickname: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode == 'all':
        for member in guild.members:
            try:
                await member.edit(nick=nickname)
                print(colored(f"Changed {member}'s nickname to {nickname}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't change {member}: {e}", 'red'))
        print(colored("HYDRA - NICKNAME CHANGE COMPLETE", 'magenta'))
    else:
        try:
            uid = int(mode.strip('<@!>'))
            member = discord.utils.get(guild.members, id=uid)
            if not member:
                print(colored("Member not found.", 'red'))
                return
            await member.edit(nick=nickname)
            print(colored(f"Changed {member}'s nickname to {nickname}", 'green'))
            print(colored("HYDRA - NICKNAME CHANGE COMPLETE", 'magenta'))
        except Exception as e:
            print(colored(f"Error: {e}", 'red'))

async def _grantadmin(mode: str):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode == 'all':
        for member in guild.members:
            try:
                role = await guild.create_role(name='admin', permissions=discord.Permissions(administrator=True))
                await member.add_roles(role)
                print(colored(f"Granted {member} admin", 'green'))
            except Exception as e:
                print(colored(f"Couldn't grant {member} admin: {e}", 'red'))
        print(colored("HYDRA - ADMIN GRANT COMPLETE", 'magenta'))
    else:
        try:
            uid = int(mode.strip('<@!>'))
            member = discord.utils.get(guild.members, id=uid)
            if not member:
                print(colored("Member not found.", 'red'))
                return
            role = await guild.create_role(name='admin', permissions=discord.Permissions(administrator=True))
            await member.add_roles(role)
            print(colored(f"Granted {member} admin", 'green'))
            print(colored("HYDRA - ADMIN GRANT COMPLETE", 'magenta'))
        except Exception as e:
            print(colored(f"Error: {e}", 'red'))

async def _nuke(mode: str, channelamount: int = 0, channelname: str = "", message: str = ""):
    guild = client.get_guild(int(guildid))
    if not guild:
        print(colored("Guild not found.", 'red'))
        return
    if mode not in nuke_modes:
        print(colored("Input a valid nuke option. Available : members/channels/roles/all", 'red'))
        return
    bot_member = guild.get_member(client.user.id)
    if not bot_member or not bot_member.guild_permissions.administrator:
        print(colored("Bot requires admin permissions in the guild to nuke.", 'red'))
        return
    # implement simplified nuke operations
    if mode == 'members':
        for member in guild.members:
            if str(member.id) not in userid and member.id != client.user.id:
                try:
                    await member.ban(reason='HYDRA MASS DM - NUKE')
                    print(colored(f"Banned {member}", 'green'))
                except Exception as e:
                    print(colored(f"Couldn't ban {member}: {e}", 'red'))
        print(colored("HYDRA - MEMBER BAN COMPLETE", 'magenta'))
    elif mode == 'channels':
        for channel in guild.channels:
            try:
                await channel.delete()
                print(colored(f"Deleted {channel}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't delete {channel}: {e}", 'red'))
        print(colored("HYDRA - CHANNEL DELETION COMPLETE", 'magenta'))
    elif mode == 'roles':
        for role in guild.roles:
            if role.name != '@everyone':
                try:
                    await role.delete()
                    print(colored(f"Deleted {role}", 'green'))
                except Exception as e:
                    print(colored(f"Couldn't delete {role}: {e}", 'red'))
        print(colored("HYDRA - ROLE DELETION COMPLETE", 'magenta'))
    elif mode == 'all':
        # combine all above
        await _nuke('channels')
        await _nuke('roles')
        await _nuke('members')
        for i in range(channelamount):
            try:
                ch = await guild.create_text_channel(channelname.lower())
                await ch.send(message)
                print(colored(f"Created {ch}", 'green'))
            except Exception as e:
                print(colored(f"Couldn't create/send in channel: {e}", 'red'))
        try:
            await guild.edit(name='NUKED - HYDRA - RIOT ADMINISTRATION')
            print(colored("Changed server name", 'green'))
        except Exception as e:
            print(colored(f"Couldn't change guild name: {e}", 'red'))
        print(colored("HYDRA - NUKE COMPLETED", 'magenta'))

# --- Discord command wrappers (optional) ---
@client.command()
async def help(ctx):
    try:
        await ctx.author.send(help_menu)
    except Exception:
        await ctx.send(help_menu)

# Keep Discord command wrappers minimal; main interface is CLI

# --- CLI thread + command processing ---

def _process_and_schedule(loop, raw):
    raw = raw.strip()
    if not raw:
        return
    parts = raw.split(maxsplit=1)
    cmd = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    if cmd == 'help':
        asyncio.run_coroutine_threadsafe(_print_help(), loop)
    elif cmd == 'massdm':
        asyncio.run_coroutine_threadsafe(_massdm(args), loop)
    elif cmd == 'dm':
        sub = args.split(maxsplit=1)
        if len(sub) < 2:
            print(colored('Usage: dm <user_id> <message>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_dm(sub[0], sub[1]), loop)
    elif cmd == 'spamuser':
        parts = args.split(maxsplit=2)
        if len(parts) < 3:
            print(colored('Usage: spamuser <user_id> <amount> <message>', 'red'))
        else:
            try:
                amount = int(parts[1])
                asyncio.run_coroutine_threadsafe(_spamuser(parts[0], amount, parts[2]), loop)
            except ValueError:
                print(colored('Amount must be a number.', 'red'))
    elif cmd == 'changenick':
        parts = args.split(maxsplit=1)
        if len(parts) < 2:
            print(colored('Usage: changenick <user_id/all> <nickname>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_changenick(parts[0], parts[1]), loop)
    elif cmd == 'grantadmin':
        if not args:
            print(colored('Usage: grantadmin <user_id/all>', 'red'))
        else:
            asyncio.run_coroutine_threadsafe(_grantadmin(args), loop)
    elif cmd == 'nuke':
        parts = args.split(maxsplit=3)
        if len(parts) < 1:
            print(colored('Usage: nuke <mode> [channel-amount] [channel-name] [message]', 'red'))
        else:
            mode = parts[0]
            channelamount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
            channelname = parts[2] if len(parts) > 2 else ""
            message = parts[3] if len(parts) > 3 else ""
            asyncio.run_coroutine_threadsafe(_nuke(mode, channelamount, channelname, message), loop)
    else:
        print(colored("Unknown command. Type 'help' for available commands.", 'red'))

async def _print_help():
    print(colored(help_menu, 'green'))


def cli_thread(loop):
    print(colored("Type commands below. Type 'help' for available commands.", 'cyan'))
    try:
        while True:
            try:
                raw = input(colored(f"{prefix} ", 'cyan'))
            except EOFError:
                continue
            if raw is None:
                continue
            _process_and_schedule(loop, raw)
    except KeyboardInterrupt:
        print(colored('\nShutting down Hydra...', 'red'))
        asyncio.run_coroutine_threadsafe(client.close(), loop)

@client.event
async def on_ready():
    os.system('cls')
    print(colored(f"Hydra initialized as: {client.user}", 'blue'))
    # start CLI reader thread
    loop = asyncio.get_event_loop()
    t = threading.Thread(target=cli_thread, args=(loop,), daemon=True)
    t.start()

# Start bot
os.system("title Hydra Mass DM")
client.run(token)
