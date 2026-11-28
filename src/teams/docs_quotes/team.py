"""
Team 2: Quotations, SOW & Legal Docs Team (5 AI Employees)
Emp 2.1 — Requirement Analyst
Emp 2.2 — Scope & Architecture Writer
Emp 2.3 — Effort & Pricing Calculator
Emp 2.4 — Legal & Compliance Reviewer
Emp 2.5 — Document Formatter & Dispatcher
"""
import uuid
from typing import Dict, Any
from src.core.llm_router import llm_router
from src.core.db import db_client
from src.core.telegram_notifier import telegram_notifier

class DocsQuotesTeam:
    def __init__(self):
        self.llm_long = llm_router.get_llm(role="long_context")
        self.llm_fast = llm_router.get_llm(role="fast")

    async def emp1_requirement_analyst(self, client_input: str) -> Dict[str, Any]:
        """Emp 2.1: Parses raw client requirements into structured modules."""
        prompt = (
            f"You are Emp 2.1 (Requirement Analyst at WixFox). "
            f"Parse this requirement into 3 technical modules: '{client_input}'."
        )
        res = await self.llm_fast.ainvoke(prompt)
        return {"employee": "Emp 2.1 - Requirement Analyst", "modules": res.content}

    async def emp2_architecture_writer(self, modules_text: str) -> Dict[str, Any]:
        """Emp 2.2: Writes technical architecture, data flows, and exclusions."""
        prompt = (
            f"You are Emp 2.2 (Scope & Architecture Writer at WixFox). "
            f"Modules: {modules_text}. Draft clear deliverables and explicit out-of-scope exclusions."
        )
        res = await self.llm_long.ainvoke(prompt)
        return {"employee": "Emp 2.2 - Scope & Architecture Writer", "technical_scope": res.content}

    async def emp3_pricing_calculator(self, service_code: str = "AI_AGENT_SYSTEM") -> Dict[str, Any]:
        """Emp 2.3: Calculates fixed rate card pricing, GST (18%), and 40/30/30 milestones."""
        cards = db_client.fetch_rate_cards()
        base_rate = 150000.00
        for c in cards:
            if c.get("service_code") == service_code:
                base_rate = float(c.get("base_rate_inr", 150000.00))
                break

        gst = round(base_rate * 0.18, 2)
        total = round(base_rate + gst, 2)
        m1 = round(total * 0.40, 2)
        m2 = round(total * 0.30, 2)
        m3 = round(total * 0.30, 2)

        return {
            "employee": "Emp 2.3 - Effort & Pricing Calculator",
            "base_rate_inr": base_rate,
            "gst_inr": gst,
            "total_inr": total,
            "milestones": {
                "advance_40": m1,
                "beta_delivery_30": m2,
                "final_signoff_30": m3
            }
        }

    async def emp4_legal_reviewer(self) -> Dict[str, Any]:
        """Emp 2.4: Adds Indian-law MSA clauses, IP assignment, and MSME protection terms."""
        return {
            "employee": "Emp 2.4 - Legal & Compliance Reviewer",
            "jurisdiction": "Governed under Indian Contract Act, 1872; Jurisdiction: Courts of Ahmedabad / Gujarat",
            "ip_ownership": "100% intellectual property transferred to Client upon receipt of final milestone payment",
            "msme_protection": "WixFox operates under Micro, Small and Medium Enterprises Development (MSMED) Act, 2006 (Section 15/16 interest clause on delayed payments)"
        }

    async def emp5_doc_formatter_and_dispatcher(self, client_name: str, pricing: Dict[str, Any], scope: str) -> Dict[str, Any]:
        """Emp 2.5: Renders proposal, saves reference, and notifies Akash via Telegram."""
        ref_no = f"WF-PROP-2026-{uuid.uuid4().hex[:4].upper()}"
        summary = f"Generated Proposal {ref_no} for {client_name} totaling ₹{pricing['total_inr']:,.2f} INR."
        
        await telegram_notifier.send_approval_request(
            title=f"New Quote Ready: {client_name} (₹{pricing['total_inr']:,.2f})",
            team="docs",
            item_id=ref_no
        )

        return {
            "employee": "Emp 2.5 - Document Formatter & Dispatcher",
            "reference_no": ref_no,
            "client_name": client_name,
            "status": "pending_human_approval",
            "summary": summary
        }

    async def execute_team_cycle(self) -> Dict[str, Any]:
        r1 = await self.emp1_requirement_analyst("Custom multi-agent portal with WhatsApp leads and automated GST invoicing")
        r2 = await self.emp2_architecture_writer(r1["modules"])
        r3 = await self.emp3_pricing_calculator("AI_AGENT_SYSTEM")
        r4 = await self.emp4_legal_reviewer()
        r5 = await self.emp5_doc_formatter_and_dispatcher("Apex Healthcare Logistics", r3, r2["technical_scope"])

        return {
            "team_name": "Team 2: Quotations & SOW",
            "employees_active": 5,
            "deliverables": {
                "requirements": r1,
                "architecture": r2,
                "commercials": r3,
                "legal_clauses": r4,
                "dispatch": r5
            }
        }
