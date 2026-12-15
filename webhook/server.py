"""A tiny webhook server: answers 200 at once and prints the update.

Telegram only looks at the status code. Answer 200 fast, then do the real work
in the background. Anything slower than a few seconds counts as a failed try.
"""
import asyncio
import json
import logging
import os

from aiohttp import web

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("webhook")

SECRET = os.environ.get("WEBHOOK_SECRET", "")
PORT = int(os.environ.get("PORT", "8080"))


async def handle(request: web.Request) -> web.Response:
    # Optional: Telegram sends the secret in this header when you set secret_token.
    if SECRET and request.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
        return web.Response(status=403)

    try:
        update = await request.json()
    except json.JSONDecodeError:
        log.warning("body is not JSON")
        return web.Response(status=400)

    asyncio.create_task(work(update))     # answer first, work after
    return web.Response(status=200)       # Telegram wants exactly this


async def work(update: dict) -> None:
    message = update.get("message") or {}
    log.info("update_id=%s chat=%s text=%r",
             update.get("update_id"),
             (message.get("chat") or {}).get("id"),
             message.get("text"))


def main() -> None:
    app = web.Application()
    app.router.add_post("/webhook", handle)
    app.router.add_get("/health", lambda _: web.Response(text="ok"))
    log.info("listening on 0.0.0.0:%s", PORT)
    web.run_app(app, host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
