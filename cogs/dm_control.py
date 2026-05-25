import discord
from discord.ext import commands
import database

class DMControl(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message):
        # Only process DMs
        if message.guild is not None:
            return
            
        # Ignore bots
        if message.author.bot:
            return
            
        # Only process if from the owner
        if getattr(self.bot, 'owner_id', None) != message.author.id:
            return
            
        content = message.content.strip().lower()
        
        if content == "off":
            await database.set_config('global_reply_enabled', 'false')
            await message.channel.send("Bot replies disabled globally.")
            return
            
        if content == "on":
            await database.set_config('global_reply_enabled', 'true')
            await message.channel.send("Bot replies enabled globally.")
            return
            
        if content.startswith("ignore "):
            nick = message.content.strip()[7:].strip()
            if nick:
                ignored = await database.get_config('ignored_nicks', '')
                ignored_list = ignored.split(',') if ignored else []
                if nick not in ignored_list:
                    ignored_list.append(nick)
                    await database.set_config('ignored_nicks', ','.join(ignored_list))
                await message.channel.send(f"Ignoring display name: {nick}")
            return
            
        if content.startswith("unignore "):
            nick = message.content.strip()[9:].strip()
            if nick:
                ignored = await database.get_config('ignored_nicks', '')
                ignored_list = ignored.split(',') if ignored else []
                if nick in ignored_list:
                    ignored_list.remove(nick)
                    await database.set_config('ignored_nicks', ','.join(ignored_list))
                    await message.channel.send(f"Unignored display name: {nick}")
                else:
                    await message.channel.send(f"`{nick}` was not being ignored.")
            return
            
        if content.startswith("chance "):
            val = content[7:].strip()
            if val.endswith('%'):
                val = val[:-1]
            try:
                chance = float(val)
                if 0 <= chance <= 100:
                    await database.set_config('movie_quote_chance', str(chance))
                    await message.channel.send(f"Movie quote chance set to {chance}%.")
                else:
                    await message.channel.send("Chance must be between 0 and 100.")
            except ValueError:
                await message.channel.send("Invalid chance format. Use e.g. `chance 50` or `chance 50%`.")
            return

async def setup(bot):
    await bot.add_cog(DMControl(bot))
