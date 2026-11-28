"""
Supabase Free-Tier Client & In-Memory Fallback
Maintains CRM records, Rate Cards, and Knowledge Vectors at ₹0/month.
"""
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

class DatabaseClient:
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")
        self.client = None

        if self.supabase_url and self.supabase_key:
            try:
                from supabase import create_client
                self.client = create_client(self.supabase_url, self.supabase_key)
            except Exception as e:
                print(f"[Supabase Init Warning] Falling back to local state: {e}")

    def ping_and_keep_active(self) -> bool:
        """Runs a tiny query during daily cron to prevent Supabase 7-day auto-pause."""
        if self.client:
            try:
                self.client.table("rate_cards").select("service_code").limit(1).execute()
                return True
            except Exception:
                return False
        return True

    def insert_lead(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Saves enriched lead to Supabase leads table."""
        if self.client:
            try:
                res = self.client.table("leads").insert(lead_data).execute()
                return res.data[0] if res.data else lead_data
            except Exception:
                pass
        return lead_data

    def fetch_rate_cards(self) -> List[Dict[str, Any]]:
        """Retrieves active rate cards."""
        if self.client:
            try:
                res = self.client.table("rate_cards").select("*").eq("is_active", True).execute()
                if res.data:
                    return res.data
            except Exception:
                pass

        # Fallback static rate card data
        return [
            {"service_code": "WEB_NEXTJS", "service_name": "Fullstack Web App (Next.js + FastAPI)", "base_rate_inr": 150000.00, "estimated_days": 21},
            {"service_code": "AI_AGENT_SYSTEM", "service_name": "Autonomous AI Multi-Agent System", "base_rate_inr": 250000.00, "estimated_days": 30},
            {"service_code": "CUSTOM_ERP", "service_name": "Custom Enterprise ERP / CRM", "base_rate_inr": 350000.00, "estimated_days": 45},
            {"service_code": "AMC_RETAINER", "service_name": "Monthly AI Maintenance & Ops", "base_rate_inr": 35000.00, "estimated_days": 30}
        ]

db_client = DatabaseClient()
