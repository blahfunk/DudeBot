import discord
from discord.ext import commands
import database

class Owner(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='setprefix')
    @commands.is_owner()
    async def set_prefix(self, ctx, prefix: str):
        """Sets the bot's command prefix."""
        await database.set_config('prefix', prefix)
        await ctx.send(f"Prefix updated to: `{prefix}`")

    @commands.command(name='reload')
    @commands.is_owner()
    async def reload_cog(self, ctx, cog_name: str):
        """Reloads a specific cog (e.g. dudeism)"""
        try:
            await self.bot.reload_extension(f"cogs.{cog_name}")
            await ctx.send(f"Successfully reloaded `cogs.{cog_name}`.")
        except commands.ExtensionNotLoaded:
            try:
                await self.bot.load_extension(f"cogs.{cog_name}")
                await ctx.send(f"Successfully loaded `cogs.{cog_name}`.")
            except Exception as e:
                await ctx.send(f"Failed to load `cogs.{cog_name}`: {e}")
        except Exception as e:
            await ctx.send(f"Failed to reload `cogs.{cog_name}`: {e}")

async def setup(bot):
    await bot.add_cog(Owner(bot))
