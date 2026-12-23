# Minimal bot templates: Telegram (aiogram 3) and Discord (discord.py)

Русская версия: [README.ru.md](README.ru.md)

Four small, working bots and one webhook server. Each one is a single file. No database, no framework, no test suite.

They are here because most "my bot does not answer" problems come from the same five setup mistakes. These templates have the right setup from the start:

- the token is read from an environment variable, never pasted into the code
- the Discord bot asks only for the intents it uses
- the webhook server answers `200` and does nothing slow in the handler
- only one process runs one token, so you never get `409 Conflict`

## What is inside

| Path | What it is |
| --- | --- |
| `telegram/bot.py` | Telegram echo bot on aiogram 3, polling or webhook |
| `telegram/set_webhook.py` | One command to point Telegram at your HTTPS address |
| `telegram/welcome_bot.py` | Welcome bot for groups: greets new members, `/setwelcome` text, stdlib only |
| `telegram/hello_bot.py` | Echo bot with nothing to install: standard library only, `/start` and any text, clear log lines for a bad token (401) and two copies (409) |
| `telegram/menu_bot.py` | Bot with an inline button menu and a small sqlite note store: `/note`, `/notes`, `/clear`, callback popups, stdlib only |
| `discord/bot.py` | Discord bot on discord.py that answers one command and one word |
| `webhook/server.py` | A tiny aiohttp server that answers `200` to a Telegram webhook |
| `deploy/botslots.service` | A systemd unit so the bot restarts after a crash or a reboot |

## Telegram

```bash
cd telegram
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN="123456789:AAH..."   # from @BotFather
python bot.py                          # polling, no domain needed
```

Nothing to install, no venv, no `pip`: `telegram/hello_bot.py` runs on the system `python3` and uses only the standard library. It answers `/start` and repeats any text, and its log says in words what a 401 (bad token) and a 409 (two copies of the bot) mean.

```bash
export BOT_TOKEN="123456789:AAH..."
python3 telegram/hello_bot.py
```

With a webhook instead of polling:

```bash
export WEBHOOK_URL="https://example.com/webhook"
python bot.py
python set_webhook.py                  # registers the address with Telegram
```

Never run polling and a webhook at the same time. If you do, Telegram answers `409 Conflict: terminated by other getUpdates request`, and two copies of your bot fight over the same messages.

## Buttons and a little storage: `menu_bot.py`

```bash
export BOT_TOKEN="123456789:AAH..."
python3 telegram/menu_bot.py
```

Send `/start` and you get two buttons. One answers in a popup, the other answers silently. `/note buy milk` saves a line in `menu_bot.sqlite3` next to the file, `/notes` lists it, `/clear` deletes it. Also standard library only.

One rule about buttons: every callback needs an `answerCallbackQuery` call, or Telegram keeps the button spinning on the phone. The template calls it for each button, including the unknown one.

## Discord

```bash
cd discord
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export DISCORD_TOKEN="..."             # Developer Portal, Bot, Reset Token
python bot.py
```

In the Developer Portal turn on **Message Content Intent** only if the bot reads messages. A bot that asks for an intent that is off goes offline at once with close code `4014`.

## Running it somewhere that stays up

A bot on a laptop stops when the laptop closes. On a server, the same file runs under systemd:

```
cp deploy/botslots.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now botslots
journalctl -u botslots -f
```

If you would rather not keep a server yourself, the templates run unchanged on a bot panel with a slot, a log in the browser and a restart button: [chator.space](https://chator.space/?utm_source=github&utm_medium=readme&utm_campaign=bot-templates). The free slot is 128 MB, one slot, nine hours a day in three windows (02:00-05:00, 09:00-12:00, 17:00-20:00 UTC), no card. Ready-made bots that need no code are in the store: [chator.space/store](https://chator.space/store?utm_source=github&utm_medium=readme&utm_campaign=bot-templates).

## When it breaks

Free, no sign-up, nothing uploaded:

- [Fix my bot, symptom by symptom](https://chator.space/fix): 115 symptoms, one first step each
- [Mini App theme tester](https://chator.space/tools/minitheme): pick themeParams colours, see a live preview, copy CSS variables
- [Which error code did you get](https://chator.space/tools/errors): Telegram, Discord and aiogram errors, 20 entries
- [Telegram token check](https://chator.space/tools/token): is the token alive, and where do its updates go
- [Discord token check](https://chator.space/tools/discord-token): the bot name, the id and an invite link
- [Webhook address check](https://chator.space/tools/http): one POST, the status code and the time
- [JSON check](https://chator.space/tools/json): names the first broken line and column
- [Pay by SBP from a Russian bank](https://chator.space/help/runbook-sbp): a bank transfer step by step, what to write as the reference and what to do when the money left and the invoice still says pending

Newest notes: [what a Telegram bot host must do, and eight questions before you pay](https://chator.space/blog/telegram-bot-hosting?utm_source=github&utm_medium=readme&utm_campaign=bot-templates), [an invoice expired and nobody told the customer](https://dev.to/mamalubitlal/your-invoice-expired-and-nobody-told-the-customer-5aee), the checkout leak, two letters and one guard function, the script restarted a unit that could not start, memory, Redis or SQLite; [a command menu with setMyCommands](https://chator.space/blog/bot-command-menu), the limit of 100 and scopes; [middleware order and data](https://chator.space/blog/aiogram-middleware). Deploys: [one push from GitHub](https://chator.space/blog/deploy-from-github). Packages: [uv instead of pip](https://chator.space/blog/uv-vs-pip). Tasks: [asyncio tasks that die silently](https://chator.space/blog/asyncio-tasks-bot). Errors: [400 chat not found](https://chator.space/blog/chat-not-found). Slow answers: [a queue and one worker](https://chator.space/blog/bot-queue-worker). Counting: [bot analytics, three numbers](https://chator.space/blog/telegram-bot-analytics). TLS: [HTTPS for a bot webhook](https://chator.space/blog/bot-certbot). Answers: [502 on a webhook](https://chator.space/blog/bot-502). Logs: [a traceback, read line by line](https://chator.space/blog/bot-traceback). Uptime: [watch the bot from outside](https://chator.space/blog/bot-uptime-monitor). State: [why a restart wipes it](https://chator.space/blog/bot-state-restart). CPU: [read the stack with py-spy](https://chator.space/blog/bot-pyspy). Two answers: [seven causes](https://chator.space/blog/bot-double-answer). Config: [environment variables under systemd](https://chator.space/blog/bot-env-file). Downtime: [updates the bot lost](https://chator.space/blog/bot-lost-updates). Speed: [a slow first answer](https://chator.space/blog/bot-cold-start). Schedule: [cron and systemd timers](https://chator.space/blog/bot-cron).

The long versions are in the notes: [chator.space/blog](https://chator.space/blog) (English) and [chator.space/ru/blog](https://chator.space/ru/blog) (Russian).

## License

MIT. Copy the files and change them.
