import httpx
from typing import Dict, Any, Optional
from app.config import settings

async def send_whatsapp_approval_card(
    thread_id: str,
    team: str,
    summary: str,
    doc_url: Optional[str] = None
) -> bool:
    """
    Sends interactive WhatsApp message with quick-reply buttons via Meta Cloud API.
    """
    if not settings.WHATSAPP_TOKEN or not settings.WHATSAPP_PHONE_NUMBER_ID or not settings.WHATSAPP_ADMIN_PHONE:
        print(f"[WhatsApp Mock] Approval Request: {summary} (Thread: {thread_id})")
        return True

    endpoint = f"https://graph.facebook.com/v19.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    body_text = f"WixFox Alert: {team.upper()} requires human approval.\n\n{summary}"
    if doc_url:
        body_text += f"\nReview: {doc_url}"

    payload = {
        "messaging_product": "whatsapp",
        "to": settings.WHATSAPP_ADMIN_PHONE,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": body_text},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": f"approve_{thread_id}", "title": "Approve"}},
                    {"type": "reply", "reply": {"id": f"reject_{thread_id}", "title": "Reject"}}
                ]
            }
        }
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(endpoint, json=payload, headers=headers)
            return res.status_code == 200
    except Exception as e:
        print(f"WhatsApp send error: {e}")
        return False
