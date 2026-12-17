"""Welcome bot: greets new group members. Stdlib only."""

import json
import os
import time
import urllib.parse
import urllib.request

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
API = "https://api.telegram.org/bot" + TOKEN + "/"
DATA = "welcome.json"
POLL = 25
DEFAULT = "Welcome, {name}! Say hi to everyone."


def load():
    try:
        with open(DATA, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"chats": {}}


def save(d):
    tmp = DATA + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, DATA)


def call(method, **params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(API + method, data=data)
    with urllib.request.urlopen(req, timeout=POLL + 15) as r:
        return json.loads(r.read().decode())


def send(chat, text):
    for chunk in [text[i:i + 3800] for i in range(0, len(text), 3800)]:
        try:
            call("sendMessage", chat_id=chat, text=chunk,
                 disable_web_page_preview=True)
        except Exception as e:
            print("send failed:", e, flush=True)
        time.sleep(0.2)


def env_admins():
    raw = os.environ.get("ADMIN_ID", "")
    out = []
    for part in raw.replace(";", ",").split(","):
        part = part.strip()
        if part.lstrip("-").isdigit():
            out.append(int(part))
    return out


def chat_rec(d, chat_id):
    chats = d.setdefault("chats", {})
    rec = chats.setdefault(str(chat_id), {})
    rec.setdefault("admins", [])
    return rec


HELP = (
    "Welcome bot.\n"
    "Add me to a group and I greet every new member.\n"
    "/setwelcome text - set the greeting for this chat. Use {name} for the person.\n"
    "/showwelcome - show the current greeting\n"
    "/ping - check that I am alive\n"
    "The first /start in a chat makes you its admin."
)


def handle(msg, d):
    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    if not chat_id:
        return
    sender = msg.get("from") or {}
    # New members: greet each person, skip bots
    for m in msg.get("new_chat_members") or []:
        if m.get("is_bot"):
            continue
        name = (m.get("first_name") or m.get("username") or "friend").strip()
        rec = chat_rec(d, chat_id)
        tmpl = rec.get("text") or DEFAULT
        send(chat_id, tmpl.replace("{name}", name))
    text = (msg.get("text") or "").strip()
    uid = sender.get("id")
    if not text or sender.get("is_bot"):
        return
    low = text.lower()
    rec = chat_rec(d, chat_id)
    admins = rec.get("admins", [])
    by_env = env_admins()
    open_mode = not admins and not by_env
    is_admin = uid in admins or uid in by_env or open_mode

    if low.startswith("/start") or low.startswith("/help"):
        if open_mode and uid not in admins:
            admins.append(uid)
            save(d)
        send(chat_id, HELP)
        return

    if low.startswith("/ping"):
        send(chat_id, "pong")
        return

    if low.startswith("/setwelcome"):
        if not is_admin:
            send(chat_id, "Only the chat admin can change the greeting.")
            return
        new = text[len("/setwelcome"):].strip()
        if not new:
            send(chat_id, "Format: /setwelcome Welcome, {name}! Please read the rules.")
            return
        rec["text"] = new
        save(d)
        send(chat_id, "Saved. Check it with /showwelcome")
        return

    if low.startswith("/showwelcome"):
        send(chat_id, "Greeting for this chat:\n" + (rec.get("text") or DEFAULT))
        return


def main():
    if not TOKEN:
        print("BOT_TOKEN is not set. Paste your bot token in the Bot token card on the slot page, then press Start.", flush=True)
        return
    d = load()
    print("started, %d chat(s)" % len(d.get("chats", {})), flush=True)
    offset = 0
    while True:
        try:
            res = call("getUpdates", offset=offset, timeout=POLL)
        except Exception as e:
            print("poll error:", e, flush=True)
            if "401" in str(e):
                print("Telegram rejected this token (401). Paste the token from @BotFather in the Bot token card, then press Restart.", flush=True)
            time.sleep(60 if "401" in str(e) else 3)
            continue
        for upd in res.get("result", []):
            offset = upd["update_id"] + 1
            msg = upd.get("message") or upd.get("edited_message")
            if msg:
                try:
                    handle(msg, d)
                except Exception as e:
                    print("handle error:", e, flush=True)


if __name__ == "__main__":
    main()
