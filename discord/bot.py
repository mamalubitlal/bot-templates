"""Minimal Discord bot on discord.py: answers !ping and one word."""
import os

import discord
from discord.ext import commands

# Only the intents this bot uses. An intent that is off in the Developer Portal
# makes the bot go offline at once with close code 4014.
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready() -> None:
    print(f"logged in as {bot.user} (id {bot.user.id})")
    print(f"servers: {len(bot.guilds)}")


@bot.command()
async def ping(ctx: commands.Context) -> None:
    await ctx.reply(f"pong, {round(bot.latency * 1000)} ms")


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author.bot:
        return
    if message.content.strip().lower() == "hello":
        await message.reply(f"hello, {message.author.display_name}")
    await bot.process_commands(message)


if __name__ == "__main__":
    bot.run(os.environ["DISCORD_TOKEN"])   # token from the Developer Portal
