import discord
from discord.ext import commands
import os
import asyncio
from database import init_db, get_config

def read_secret(secret_name):
    # Docker secrets are typically mounted at /run/secrets/
    secret_path = f"/run/secrets/{secret_name}"
    if os.path.exists(secret_path):
        with open(secret_path, 'r') as f:
            return f.read().strip()
    
    # Fallback to local secrets folder for non-docker local testing
    local_path = os.path.join(os.path.dirname(__file__), 'secrets', f"{secret_name}.txt")
    if os.path.exists(local_path):
        with open(local_path, 'r') as f:
            return f.read().strip()
            
    print(f"Warning: Secret {secret_name} not found.")
    return None

async def get_prefix(bot, message):
    prefix = await get_config('prefix', '^')
    return prefix

class DudeBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix=get_prefix, intents=intents)
        
        # Set Owner ID from secrets
        owner_id_str = read_secret('owner_id')
        if owner_id_str and owner_id_str.isdigit():
            self.owner_id = int(owner_id_str)

    async def setup_hook(self):
        await init_db()
        print("Database initialized.")
        
        # Load cogs
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py') and not filename.startswith('__'):
                await self.load_extension(f'cogs.{filename[:-3]}')
                print(f"Loaded extension: cogs.{filename[:-3]}")

bot = DudeBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')

if __name__ == '__main__':
    token = read_secret('bot_token')
    if not token or token == "YOUR_DISCORD_BOT_TOKEN_HERE":
        print("Error: Please provide a valid bot token in secrets/bot_token.txt")
    else:
        bot.run(token)
