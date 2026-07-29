import os
import discord
from dotenv import load_dotenv
from discord.ext import commands

load_dotenv() # Load .env variables

intents = discord.Intents.default()
intents.message_content = True  # <-- Required for text commands like !register

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    # Replace with your actual server/guild ID if global sync is delayed
    guild = discord.Object(id=1353511035356581928) 
    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)
    print(f'Logged in as {bot.user} and synced slash commands!')

@bot.event
async def on_message(message):
    # This prints every single message your bot can "see" in the server
    print(f"DEBUG MESSAGE RECEIVED: {message.author} said: {message.content}")
    
    # This line is crucial: it allows text commands (like !register) to still process
    await bot.process_commands(message)

async def main():
    async with bot:
        # Load directly from the current cogs folder
        await bot.load_extension('cogs.shopkeeper')
        await bot.start(discord_token)

import asyncio

if __name__ == '__main__':
    discord_token = os.getenv('DISCORD_TOKEN')
    if not discord_token:
        raise RuntimeError('DISCORD_TOKEN environment variable is required.')
    
    asyncio.run(main())