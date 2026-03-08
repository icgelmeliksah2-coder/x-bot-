"""
Kanaks X Bot - Bildirim Modülü
Telegram ve Discord webhook bildirimleri.
"""
import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def send_telegram(bot_token: str, chat_id: str, message: str) -> bool:
    """Telegram bot üzerinden bildirim gönder."""
    if not bot_token or not chat_id:
        return False
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": f"🤖 Kanaks Bot\n{message}",
            "parse_mode": "HTML"
        }
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            logger.info("Telegram bildirimi gönderildi.")
            return True
        else:
            logger.warning(f"Telegram hatası: {resp.status_code}")
            return False
    except Exception as e:
        logger.error(f"Telegram gönderim hatası: {e}")
        return False


def send_discord(webhook_url: str, message: str) -> bool:
    """Discord webhook üzerinden bildirim gönder."""
    if not webhook_url:
        return False
    try:
        payload = {
            "content": f"🤖 **Kanaks Bot**\n{message}",
            "username": "Kanaks X Bot"
        }
        resp = requests.post(webhook_url, json=payload, timeout=10)
        if resp.status_code in (200, 204):
            logger.info("Discord bildirimi gönderildi.")
            return True
        else:
            logger.warning(f"Discord hatası: {resp.status_code}")
            return False
    except Exception as e:
        logger.error(f"Discord gönderim hatası: {e}")
        return False


def send_notification(settings: dict, message: str) -> bool:
    """
    Ayarlara göre bildirim gönder.
    settings'ten webhook_type, webhook_url, telegram_token, telegram_chat_id okur.
    """
    wtype = settings.get("webhook_type", "disabled")
    if wtype == "disabled":
        return False

    timestamp = datetime.now().strftime("%H:%M:%S")
    full_msg = f"[{timestamp}] {message}"

    if wtype == "telegram":
        token = settings.get("telegram_token", "")
        chat_id = settings.get("telegram_chat_id", "")
        return send_telegram(token, chat_id, full_msg)
    elif wtype == "discord":
        url = settings.get("webhook_url", "")
        return send_discord(url, full_msg)
    return False
