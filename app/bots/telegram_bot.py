import json
import httpx
from typing import Optional
from app.config import settings

async def send_approval_card(
    thread_id: str,
    team: str,
    title: str,
    doc_url: Optional[str] = None,
    action_type: str = "approve_action"
) -> bool:
    """
    Sends an interactive Telegram card with inline [Approve] [Reject] buttons to Akash.
    """
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_ADMIN_CHAT_ID:
        print(f"[Telegram Mock] Approval Request for {team.upper()}: {title} (Doc: {doc_url})")
        return True

    telegram_api = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    
    text = (
        f"🚨 *WixFox HITL Approval Request*\n"
        f"━━━━━━━━━━━━━━━━━━━\n"
        f"🏢 *Team:* `{team.upper()}`\n"
        f"📋 *Summary:* {title}\n"
        f"🆔 *Thread ID:* `{thread_id}`\n"
    )
    if doc_url:
        text += f"🔗 *Document / PR Link:* [View Artifact]({doc_url})\n"

    keyboard = {
        "inline_keyboard": [
            [
                {"text": "✅ Approve", "callback_data": f"approve:{thread_id}:{team}"},
                {"text": "❌ Reject", "callback_data": f"reject:{thread_id}:{team}"}
            ]
        ]
    }

    payload = {
        "chat_id": settings.TELEGRAM_ADMIN_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "reply_markup": keyboard
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(telegram_api, json=payload)
            return res.status_code == 200
    except Exception as e:
        print(f"Error sending Telegram approval card: {e}")
        return False
