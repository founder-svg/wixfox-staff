import json
import httpx
from typing import Optional, Dict, Any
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

async def handle_telegram_incoming(message_data: Dict[str, Any]) -> str:
    """
    Handles incoming Telegram commands from Akash.
    Supports offline task assignment:
    /assign dev Build Stripe payment webhook
    /assign sales Enrich 5 healthcare leads in Pune
    /tasks (lists pending offline tasks)
    """
    text = message_data.get("text", "").strip()
    chat_id = message_data.get("chat", {}).get("id")

    if text.startswith("/assign"):
        parts = text.split(maxsplit=2)
        if len(parts) >= 3:
            team = parts[1].lower()
            task_desc = parts[2]
            title = task_desc[:40] + "..." if len(task_desc) > 40 else task_desc

            from src.core.task_manager import task_manager
            task = task_manager.assign_task(
                title=title,
                description=task_desc,
                assigned_team=team
            )
            return f"✅ Task `{task['id']}` assigned to *{team.upper()} Team*!\n\nThe agent is executing this task in the background even when you are offline."
        else:
            return "Usage: `/assign <sales|docs|pm|dev|finance> <task description>`"

    elif text == "/tasks":
        from src.core.task_manager import task_manager
        pending = task_manager.get_pending_tasks()
        if not pending:
            return "ℹ️ No pending tasks in queue."
        lines = [f"• `{t['id']}` [{t['assigned_team'].upper()}]: {t['title']} ({t['status']})" for t in pending[:10]]
        return "*Active / Offline Tasks:*\n" + "\n".join(lines)

    return "WixFox Autonomous Employee Bot active. Use `/assign <team> <description>` to give agents tasks."
