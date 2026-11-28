import httpx
from typing import Dict, Any, Optional
from langchain_core.tools import tool
from app.config import settings

@tool
async def trigger_n8n_action(workflow_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Triggers an outbound action workflow in n8n (e.g. send_gmail, generate_gdoc, send_whatsapp).
    """
    webhook_url = f"{settings.N8N_BASE_URL}/webhook/{workflow_name}"
    headers = {"Content-Type": "application/json"}
    if settings.N8N_API_KEY:
        headers["X-N8N-API-KEY"] = settings.N8N_API_KEY

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(webhook_url, json=payload, headers=headers)
            if response.status_code in [200, 201, 204]:
                return {"status": "success", "data": response.json() if response.content else {}}
            return {"status": "error", "code": response.status_code, "body": response.text}
    except Exception as e:
        return {"status": "error", "message": str(e)}

async def dispatch_client_email(recipient_email: str, subject: str, html_body: str) -> Dict[str, Any]:
    """Sends outbound email via n8n Gmail workflow."""
    return await trigger_n8n_action.ainvoke({
        "workflow_name": "send_gmail",
        "payload": {
            "to": recipient_email,
            "subject": subject,
            "body": html_body
        }
    })

async def dispatch_google_doc_export(title: str, markdown_content: str) -> Dict[str, Any]:
    """Creates Google Doc via n8n Google Docs workflow."""
    return await trigger_n8n_action.ainvoke({
        "workflow_name": "create_gdoc",
        "payload": {
            "title": title,
            "content": markdown_content
        }
    })
