"""
Telegram Daily Brief & Interactive Notification Engine
Sends Markdown digests and inline approval buttons via Telegram Bot API (100% Free).
"""
import os
import httpx
from typing import Optional, List, Dict
from dotenv import load_dotenv

load_dotenv()

class TelegramNotifier:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")

    async def send_daily_brief(self, brief_markdown: str) -> bool:
        """Sends the consolidated 9:00 PM CEO executive brief."""
        if not self.bot_token or not self.chat_id:
            print("[Telegram Simulation] Daily 9 PM Executive Brief sent to Akash (Token not configured).")
            return True

        endpoint = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        # Truncate if exceeds Telegram 4096 character limit
        content = brief_markdown[:4000]

        payload = {
            "chat_id": self.chat_id,
            "text": content,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(endpoint, json=payload)
                return res.status_code == 200
        except Exception as e:
            print(f"Telegram dispatch error: {e}")
            return False

    async def send_approval_request(self, title: str, team: str, item_id: str, view_url: Optional[str] = None) -> bool:
        """Sends an urgent approval request with 1-tap inline buttons."""
        if not self.bot_token or not self.chat_id:
            print(f"[Telegram Simulation] HITL Card: [{team.upper()}] {title} (ID: {item_id})")
            return True

        endpoint = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        text = (
            f"🔔 *WixFox HITL Action Required*\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            f"🏢 *Team:* `{team.upper()}`\n"
            f"📌 *Subject:* {title}\n"
        )
        if view_url:
            text += f"🔗 *Review Link:* [Open Artifact]({view_url})\n"

        keyboard = {
            "inline_keyboard": [
                [
                    {"text": "✅ Approve & Dispatch", "callback_data": f"approve:{team}:{item_id}"},
                    {"text": "❌ Reject / Revise", "callback_data": f"reject:{team}:{item_id}"}
                ]
            ]
        }

        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "Markdown",
            "reply_markup": keyboard
        }

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                res = await client.post(endpoint, json=payload)
                return res.status_code == 200
        except Exception as e:
            print(f"Telegram approval card error: {e}")
            return False

telegram_notifier = TelegramNotifier()
