"""Register WEBHOOK_URL with Telegram and print what Telegram stores."""
import os

import requests

TOKEN = os.environ["BOT_TOKEN"]
URL = os.environ["WEBHOOK_URL"]
SECRET = os.environ.get("WEBHOOK_SECRET", "")
API = f"https://api.telegram.org/bot{TOKEN}"


def main() -> None:
    body = {"url": URL, "drop_pending_updates": True}
    if SECRET:
        body["secret_token"] = SECRET
    answer = requests.post(f"{API}/setWebhook", json=body, timeout=20).json()
    print("setWebhook:", answer)

    info = requests.get(f"{API}/getWebhookInfo", timeout=20).json()
    print("getWebhookInfo:", info)
    print()
    print("url:", info["result"]["url"])
    print("pending_update_count:", info["result"]["pending_update_count"])
    print("last_error_message:", info["result"].get("last_error_message", "-"))
    print()
    print("To go back to polling: curl", f"{API}/deleteWebhook")


if __name__ == "__main__":
    main()
