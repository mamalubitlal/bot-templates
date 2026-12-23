"""menu_bot.py - a bot with buttons, commands and a small sqlite store.

Most "my bot needs a menu" questions end in a framework. This one is the
standard library only: urllib for the Telegram calls, sqlite3 for the store.
It runs on the system python3 that a plain server has.

What it shows:

  /start    a greeting with an inline keyboard (two buttons)
  buttons   one callback answers in a popup, the other edits the message
  /note X   saves X for that chat
  /notes    lists what is saved, one line each
  /clear    deletes the notes of that chat

The two mistakes this file avoids:

  - one process, one token. Two copies of the same bot answer getUpdates and
    Telegram returns 409 Conflict on both. The log says so in words.
  - getUpdates is long polling with a timeout, so the bot does not spin.

Run it:

    export BOT_TOKEN="123456789:AAH..."   # from @BotFather
    python3 menu_bot.py

Press Ctrl+C to stop.
"""
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.request

API = "https://api.telegram.org/bot%s/%s"
DB = os.environ.get("NOTE_DB") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "menu_bot.sqlite3")

MENU = {
    "inline_keyboard": [
        [{"text": "What is this?", "callback_data": "about"},
         {"text": "How many notes?", "callback_data": "count"}],
    ]
}


def log(msg):
    print("[menu] %s" % msg)
    sys.stdout.flush()


def token():
    for key in ("BOT_TOKEN", "TELEGRAM_BOT_TOKEN", "BS_SECRET_BOT_TOKEN"):
        v = (os.environ.get(key) or "").strip()
        if v:
            return v
    log("No token. Set BOT_TOKEN before you start the bot.")
    sys.exit(2)


def call(tok, method, **params):
    """One Telegram API call. Returns the result or None, never raises."""
    url = API % (tok, method)
    data = json.dumps(params).encode() if params else None
    req = urllib.request.Request(url, data=data)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            body = json.loads(r.read().decode())
        if not body.get("ok"):
            log("%s said: %s" % (method, body.get("description")))
            return None
        return body.get("result")
    except urllib.error.HTTPError as e:
        text = ""
        try:
            text = e.read().decode()[:200]
        except Exception:
            pass
        if e.code in (401, 404):
            # Telegram answers 404 as well as 401 for a token it cannot parse
            log("%s: Telegram does not know this token. Copy it again from "
                "@BotFather, there is no space before or after it." % e.code)
        elif e.code == 409:
            log("409: another copy of this bot is running with the same token. "
                "Stop it, or use a second token.")
        else:
            log("%s failed with %s: %s" % (method, e.code, text))
        return None
    except Exception as e:
        log("%s failed: %r (network? retrying in 3 s)" % (method, e))
        time.sleep(3)
        return None


def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS notes("
              "chat_id INTEGER NOT NULL, body TEXT NOT NULL,"
              "created INTEGER NOT NULL)")
    return c


def save_note(chat_id, body):
    with db() as c:
        c.execute("INSERT INTO notes(chat_id, body, created) VALUES(?,?,?)",
                  (chat_id, body, int(time.time())))


def list_notes(chat_id):
    with db() as c:
        return [r[0] for r in c.execute(
            "SELECT body FROM notes WHERE chat_id=? ORDER BY created",
            (chat_id,))]


def count_notes(chat_id):
    with db() as c:
        return c.execute("SELECT COUNT(*) FROM notes WHERE chat_id=?",
                         (chat_id,)).fetchone()[0]


def clear_notes(chat_id):
    with db() as c:
        c.execute("DELETE FROM notes WHERE chat_id=?", (chat_id,))


def on_message(tok, m):
    chat_id = (m.get("chat") or {}).get("id")
    text = (m.get("text") or "").strip()
    if not chat_id or not text:
        return
    low = text.lower()

    if low.startswith("/start"):
        call(tok, "sendMessage", chat_id=chat_id, reply_markup=MENU,
             text=("Hi! I am a small bot with buttons and a store.\n\n"
                   "Press a button. Or send /note buy milk and /notes "
                   "to get it back."))
    elif low.startswith("/note"):
        body = text[5:].strip()
        if not body:
            call(tok, "sendMessage", chat_id=chat_id,
                 text="Send /note and the text after it, like /note buy milk")
            return
        save_note(chat_id, body)
        call(tok, "sendMessage", chat_id=chat_id,
             text="Saved. You have %d." % count_notes(chat_id))
    elif low.startswith("/notes"):
        rows = list_notes(chat_id)
        if not rows:
            call(tok, "sendMessage", chat_id=chat_id,
                 text="Nothing saved yet. Try /note buy milk")
            return
        call(tok, "sendMessage", chat_id=chat_id,
             text="\n".join("%d. %s" % (i + 1, r) for i, r in enumerate(rows)))
    elif low.startswith("/clear"):
        clear_notes(chat_id)
        call(tok, "sendMessage", chat_id=chat_id, text="Cleared.")
    elif low.startswith("/help"):
        call(tok, "sendMessage", chat_id=chat_id,
             text="/start menu\n/note TEXT save a line\n/notes list\n"
                  "/clear delete all")
    else:
        call(tok, "sendMessage", chat_id=chat_id,
             text="I read: %s\n\n/start shows the menu." % text)


def on_callback(tok, q):
    qid = q.get("id")
    data = q.get("data")
    msg = q.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    if data == "about":
        # answer() shows a popup and stops the button spinning, always call it
        call(tok, "answerCallbackQuery", callback_query_id=qid,
             text="A stdlib bot with buttons and sqlite. Edit menu_bot.py.")
    elif data == "count":
        n = count_notes(chat_id) if chat_id else 0
        call(tok, "answerCallbackQuery", callback_query_id=qid,
             text="%d note(s) in this chat." % n)
    else:
        call(tok, "answerCallbackQuery", callback_query_id=qid,
             text="Unknown button.")


def main():
    tok = token()
    me = call(tok, "getMe")
    if not me:
        log("Telegram did not answer getMe. Check the network and the token.")
        sys.exit(3)
    log("Running as @%s. Open Telegram and send /start." % me.get("username"))
    offset = None
    while True:
        params = {"timeout": 30, "allowed_updates":
                  ["message", "callback_query"]}
        if offset:
            params["offset"] = offset
        updates = call(tok, "getUpdates", **params)
        if not updates:
            continue
        for u in updates:
            offset = u["update_id"] + 1
            try:
                if "message" in u:
                    on_message(tok, u["message"])
                elif "callback_query" in u:
                    on_callback(tok, u["callback_query"])
            except Exception as e:
                # one bad update must not stop the loop
                log("update %s failed: %r" % (u.get("update_id"), e))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Stopped.")
