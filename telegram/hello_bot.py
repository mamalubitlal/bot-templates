"""hello.py - a bot that answers, in one click.

The first minute of a new slot should show a working bot, not a checklist.
Paste your @BotFather token on the slot page, press Install and start, write
/start to your bot in Telegram, and it answers.

Standard library only. Runs on the system python3 (3.6) that slots use.
"""
import json
import os
import sys
import time
import socket
import urllib.error
import urllib.request

API = "https://api.telegram.org/bot%s/%s"

GREETING = (
    "Hi! This bot is alive on BotSlots.\n\n"
    "Send me any text and I send it back, so you can see the round trip works. "
    "Message #%d."
)
PONG = "I read that: %s\n\nThis is the hello template. Edit main.py to change the answer."


def log(msg):
    print("[hello] %s" % msg)
    sys.stdout.flush()


def token():
    for key in ("BOT_TOKEN", "BS_SECRET_BOT_TOKEN", "TELEGRAM_BOT_TOKEN"):
        v = (os.environ.get(key) or "").strip()
        if v:
            return v
    # config.env next to main.py, the file some templates come with
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "config.env")
    if os.path.exists(path):
        try:
            for line in open(path):
                line = line.strip()
                if line.startswith("BOT_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
        except OSError:
            pass
    return ""


def call(tok, method, params=None, timeout=30):
    """One HTTPS call to Telegram. Returns (status, body-as-data or None)."""
    url = API % (tok, method)
    data = json.dumps(params or {}).encode("utf-8")
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        # 401 (bad token) and 409 (two copies) both arrive here.
        try:
            return e.code, json.loads(e.read().decode("utf-8", "replace"))
        except Exception:
            return e.code, None
    except socket.timeout:
        return 0, None
    except OSError as e:
        return -1, None


def reply_text(text):
    t = (text or "").strip()
    if t.startswith("/start"):
        return GREETING % int(time.time())
    if t.startswith("/help"):
        return ("Commands: /start, /help, or any text. The bot is a template: "
                "edit main.py in your slot to change what it says.")
    if not t:
        return "I got an empty message. Send me text."
    return PONG % t[:400]


def main():
    warned = None
    count = 0
    while True:
        tok = token()
        if not tok:
            if warned != "notok":
                log("No bot token in this slot yet. Paste the @BotFather token "
                    "on the slot page (the Token box) and the bot starts "
                    "answering on its own.")
                warned = "notok"
            time.sleep(20)
            continue
        status, data = call(tok, "getMe", timeout=20)
        if status == 401:
            if warned != "401":
                log("Telegram says this token is not valid (HTTP 401). Open "
                    "@BotFather, copy the token again, and paste it on the "
                    "slot page.")
                warned = "401"
            time.sleep(60)
            continue
        if status in (0, -1):
            if warned != "net":
                log("No answer from api.telegram.org. The bot retries every "
                    "20 seconds. The slot log shows when it gets through.")
                warned = "net"
            time.sleep(20)
            continue
        if status == 200 and data and data.get("ok"):
            me = data.get("result") or {}
            if warned != "ok":
                log("Connected as @%s. Write /start to it in Telegram."
                    % (me.get("username") or "your bot"))
                warned = "ok"
            offset = 0
            log("Listening for messages.")
            while True:
                st, d = call(tok, "getUpdates",
                             {"offset": offset, "timeout": 25,
                              "allowed_updates": ["message"]}, timeout=40)
                if st == 409:
                    log("Telegram says two copies of this bot are running "
                        "(HTTP 409). Stop the other one and this slot takes "
                        "over in a minute.")
                    time.sleep(60)
                    break
                if st in (0, -1):
                    time.sleep(5)
                    continue
                if st != 200 or not d or not d.get("ok"):
                    time.sleep(5)
                    continue
                for up in d.get("result") or []:
                    offset = max(offset, int(up.get("update_id", 0)) + 1)
                    msg = up.get("message") or {}
                    chat = (msg.get("chat") or {}).get("id")
                    text = msg.get("text") or ""
                    if not chat:
                        continue
                    count += 1
                    st2, _ = call(tok, "sendMessage",
                                  {"chat_id": chat, "text": reply_text(text)},
                                  timeout=20)
                    if st2 == 200:
                        log("Answered message %d from chat %s." % (count, chat))
                    else:
                        log("Could not answer chat %s (HTTP %s)." % (chat, st2))
        else:
            if warned != "other":
                log("Telegram answered HTTP %s. Retrying." % status)
                warned = "other"
            time.sleep(20)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
