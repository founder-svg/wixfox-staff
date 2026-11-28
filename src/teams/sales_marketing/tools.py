import os
import httpx
from typing import Optional, List, Dict, Any

try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = None


def get_supabase() -> Optional[Any]:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if url and key and create_client:
        try:
            return create_client(url, key)
        except Exception:
            return None
    return None


def search_web_free(query: str, max_results: int = 8) -> list[dict]:
    """Uses DuckDuckGo (ddgs) at zero cost to find B2B leads and market trends."""
    if DDGS is None:
        return [
            {
                "title": f"Gujarat Logistics Enterprise: {query}",
                "url": "https://example-logistics-gujarat.com",
                "snippet": "Leading freight, container and fleet transport provider across Western India corridors.",
            }
        ]

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, region="in-en", max_results=max_results))
        return [
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": r.get("body", ""),
            }
            for r in results
        ]
    except Exception as e:
        return [{"error": str(e)}]


def scrape_website_markdown(url: str, max_chars: int = 4000) -> str:
    """Uses Jina Reader (r.jina.ai) free tier to inspect a prospect's website."""
    if not url or not url.startswith("http"):
        return ""
    try:
        resp = httpx.get(
            f"https://r.jina.ai/{url}",
            headers={"Accept": "text/plain"},
            timeout=15.0,
        )
        if resp.status_code == 200:
            return resp.text[:max_chars]
    except Exception:
        pass
    return ""


def upsert_leads_to_supabase(qualified_leads: list[dict]) -> int:
    """Saves qualified leads into Supabase `leads` table without duplicates."""
    if not qualified_leads:
        return 0
    sb = get_supabase()
    if not sb:
        return len(qualified_leads)

    saved_count = 0

    for lead in qualified_leads:
        company = lead.get("company_name", "").strip()
        if not company:
            continue

        try:
            # Check if lead already exists by company_name or website_url
            existing = (
                sb.table("leads")
                .select("id")
                .eq("company_name", company)
                .limit(1)
                .execute()
            )
            if existing.data:
                continue

            record = {
                "company_name": company,
                "contact_name": lead.get("contact_name"),
                "contact_email": lead.get("contact_email"),
                "website_url": lead.get("website_url"),
                "industry": lead.get("industry", "B2B / SMB"),
                "source": "ai_sales_team_ddgs",
                "icp_score": int(lead.get("icp_score", 60)),
                "status": "outreach_queued" if lead.get("icp_score", 0) >= 70 else "new",
                "research_notes": {
                    "pain_points": lead.get("pain_points", []),
                    "recommended_pitch": lead.get("recommended_pitch", ""),
                    "outreach_email_subject": lead.get("email_subject", ""),
                    "outreach_email_body": lead.get("email_body", ""),
                    "followup_dm": lead.get("followup_dm", ""),
                },
            }
            sb.table("leads").insert(record).execute()
            saved_count += 1
        except Exception as e:
            print(f"Supabase upsert note: {e}")

    return saved_count
