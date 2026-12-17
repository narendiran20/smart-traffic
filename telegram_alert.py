import os
import requests

# Replace with your bot token and chat ID (or set TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "7871812634:AAEueFv9sf9qRLfCDIhABXXsdzc-U2ww0fs")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "5344646197")


def send_telegram_alert(message, timeout=10):
    """Send a text message to the configured Telegram chat."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
    }
    try:
        response = requests.post(url, data=payload, timeout=timeout)
        if response.status_code == 200:
            print("✅ Telegram alert sent!")
            return True
        print("❌ Failed to send alert:", response.text)
    except Exception as exc:
        print("❌ Error:", exc)
    return False


if __name__ == "__main__":
    send_telegram_alert("🚨 Test Alert: Vehicle overspeeding detected!")
