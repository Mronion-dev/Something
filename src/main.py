import argparse
import asyncio
import os
import secrets

import discord
from discord import app_commands
from discord.ext import commands, tasks

import VexaAPI
import mention
import response

# konfigurasion
KILL_KEY = secrets.token_urlsafe(32)
print(f"Shutdown key: {KILL_KEY}")

NOTIFY_ROLE_ID = 1527816106738192546
VEXA_CHANNEL_ID = 1582830994908643390
ALLOWED_USERS = {1480519442059235468, 1236980774167773274, 1107944114831503400, 1453183581206745170}
IGNORED_USERS = {1560314029300256798}

parser = argparse.ArgumentParser()
parser.add_argument("--token", required=True, help="Your Discord bot token")
parser.add_argument("--debug", required=False, help="Switch channel usage to testing facilities", )
token = parser.parse_args().token

if parser.parse_args().debug:
    VEXA_CHANNEL_ID = 1562531438472077373

response.main()

# my first class :face_holding_back_tears:
class VexaBot(commands.Bot):
    async def setup_hook(self):
        # Runs once, unlike on_ready, which can fire again on every reconnect
        await self.tree.sync()
        vexa_check.start()

intents = discord.Intents.default()
intents.message_content = True
bot = VexaBot(command_prefix="/", intents=intents)

def log(interaction: discord.Interaction, text: str):
    print(f"\n[DEBUG] {interaction.user} ({interaction.user.id}): {text}", flush=True)

def allowed_only():
    async def predicate(interaction: discord.Interaction) -> bool:
        return interaction.user.id in ALLOWED_USERS
    return app_commands.check(predicate)

# no way, actual error handling!11!!!1!!!!
@bot.tree.error
async def on_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CheckFailure):
        await interaction.response.send_message("You aren't allowed to use this command", ephemeral=True)
    else:
        raise error

async def vexaalive(retries: int = 3):
    for _ in range(retries):
        try:
            return await asyncio.to_thread(VexaAPI.check)
        except Exception as e:
            print(f"[VexaAPI] check failed: {e}")
            await asyncio.sleep(1)
    return None


# pooblic comnads
@bot.tree.command(name="debug", description="Print text to the bot's terminal")
@app_commands.describe(text="Text to print")
async def debug(interaction: discord.Interaction, text: str):
    log(interaction, text)
    await interaction.response.send_message("Printed to terminal.", ephemeral=True)

@bot.tree.command(name="status", description="Check status of vexagon smp server")
async def status(interaction: discord.Interaction):
    log(interaction, "status")
    await interaction.response.defer()
    result = await vexaalive()
    await interaction.followup.send(result or "Couldn't reach the status API, try again later")

@bot.tree.command(name="notify_you", description="Add or remove the role that notifies you about the server")
async def notify_you(interaction: discord.Interaction):
    role = interaction.guild.get_role(NOTIFY_ROLE_ID)
    member = interaction.user
    if role in member.roles:
        await member.remove_roles(role)
        text = f"Removed Role from {member}"
    else:
        await member.add_roles(role)
        text = f"Added Role to {member}"
    print(f"\n[ROLE] {text}")
    await interaction.response.send_message(text, ephemeral=True)

@bot.tree.command(name="kill", description="KILL :D")
@app_commands.describe(key="secret key to kill", reason="The reason why it is being shutdown")
async def kill(interaction: discord.Interaction, key: str, reason: str):
    log(interaction, "attempted shutdown")  # no longer logs the key that was typed!!1!!!!!111!!
    if secrets.compare_digest(key.encode(), KILL_KEY.encode()):
        await interaction.response.send_message(f"Shutting Down, requested by {interaction.user}: {reason}")
        await bot.close()
    else:
        await interaction.response.send_message("nuh uh")

@bot.tree.command(name="message", description="Send a message to someone in a specific channel (NOT A DM)")
@app_commands.describe(user="user", channel="channel", message="message")
async def message_cmd(interaction: discord.Interaction, user: str, channel: str, message: str):
    log(interaction, f"user: {user}, channel: {channel}, message: {message}")
    if not user.startswith("<@"):
        return await interaction.response.send_message("Invalid user handle", ephemeral=True)
    if not channel.startswith("<#"):
        return await interaction.response.send_message("Invalid channel handle", ephemeral=True)
    if not await mention.bareping(bot, user, channel, message):
        return await interaction.response.send_message("Something went wrong, please try again", ephemeral=True)
    await interaction.response.send_message("Sent", ephemeral=True)

@bot.tree.command(name="reload", description="Reload the json file that contains a list of responses")
async def reload(interaction: discord.Interaction):
    log(interaction, "requested reload!")
    await interaction.response.send_message(response.reload_files())


# privyet comman
@bot.tree.command(name="sendasbot", description="Allows you to send messages to specific channels as the bot")
@app_commands.describe(channel="channel", message="message")
@allowed_only()
async def sendasbot(interaction: discord.Interaction, channel: discord.TextChannel, message: str):
    log(interaction, f"channel: {channel}, message: {message}")
    if not await mention.baremessage(bot, channel, message):
        return await interaction.response.send_message("Something went wrong, please try again", ephemeral=True)
    await interaction.response.send_message("sent", ephemeral=True)

@bot.tree.command(name="sendasbot2", description="Send a message as the bot in the current channel")
@app_commands.describe(message="message")
@allowed_only()
async def sendasbot2(interaction: discord.Interaction, message: str):
    log(interaction, f"message: {message}")
    await interaction.response.send_message(message)

@bot.tree.command(name="react", description="React to specific messages as a bot")
@app_commands.describe(channel="channel", message="message id", emoji="emoji")
@allowed_only()
async def react(interaction: discord.Interaction, channel: discord.TextChannel, message: str, emoji: str):
    try:
        target = await channel.fetch_message(int(message))
        await target.add_reaction(emoji)
        await interaction.response.send_message("Success", ephemeral=True)
    except (ValueError, discord.HTTPException):
        await interaction.response.send_message("Fail", ephemeral=True)


# shhhh no one has to know about you
previous_status = None

@tasks.loop(seconds=60)
async def vexa_check():
    global previous_status
    result = await vexaalive()
    if result is None or result == previous_status:
        return
    channel = bot.get_channel(VEXA_CHANNEL_ID)
    if channel and result[0].lower != "s":
        return
        await channel.send(result[0])
        if result[1] != 0:
            await channel.send("<@&1527816106738192546> Players online! ")
    previous_status = result

@vexa_check.before_loop
async def before_vexa_check():
    await bot.wait_until_ready()


# main loop or something idk how this works
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_message(message: discord.Message):
    if message.author == bot.user or message.author.id in IGNORED_USERS or not message.content:
        return
    reply = response.check_response(message.content.lower())
    if reply is not None:
        try:
            await message.channel.send(reply)
        except discord.HTTPException:
            pass

bot.run(token)