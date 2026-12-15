"""Telegram echo bot on aiogram 3. Polling by default, webhook if WEBHOOK_URL is set."""
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

TOKEN = os.environ["BOT_TOKEN"]          # never hardcode the token
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
SECRET = os.environ.get("WEBHOOK_SECRET", "")

dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message) -> None:
    await message.answer("Hello. Send me any text and I send it back.")


@dp.message(Command("id"))
async def whoami(message: Message) -> None:
    await message.answer(f"chat id: {message.chat.id}")


@dp.message(F.text)
async def echo(message: Message) -> None:
    await message.answer(message.text)


async def main() -> None:
    bot = Bot(TOKEN)
    if not WEBHOOK_URL:
        await dp.start_polling(bot)
        return

    # Webhook mode. The handler answers 200 as soon as the update is queued.
    app = web.Application()
    SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=SECRET or None).register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    await bot.set_webhook(WEBHOOK_URL, secret_token=SECRET or None, drop_pending_updates=True)
    await web._run_app(app, host=HOST, port=PORT)


if __name__ == "__main__":
    asyncio.run(main())
