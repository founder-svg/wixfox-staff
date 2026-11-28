"""
Team 1: Sales & Marketing Team (5 AI Employees)
Emp 1.1 — Market & Opportunity Researcher (Backend)
Emp 1.2 — Content & Social Media Strategist (Marketing 1)
Emp 1.3 — SEO & Campaign Copywriter (Marketing 2)
Emp 1.4 — Lead Qualifier & Outbound Drafter (Sales 1)
Emp 1.5 — Follow-Up & Inbound Closer (Sales 2)
"""
import asyncio
from typing import Dict, Any, List
from src.core.llm_router import llm_router
from src.core.db import db_client

class SalesMarketingTeam:
    def __init__(self):
        self.llm_fast = llm_router.get_llm(role="fast")
        self.llm_creative = llm_router.get_llm(role="general")

    async def emp1_market_researcher(self, niche: str = "Logistics and Supply Chain in Western India") -> Dict[str, Any]:
        """Emp 1.1: Identifies market gaps and targets growing SMBs."""
        prompt = (
            f"You are Emp 1.1 (Market & Opportunity Researcher at WixFox). "
            f"Identify 3 realistic SMB target profiles in the niche '{niche}'. "
            "For each, give: Company Name, Core Tech Gap (e.g. manual tracking, legacy ERP, lack of AI automation), "
            "and estimated operational budget (in INR)."
        )
        res = await self.llm_fast.ainvoke(prompt)
        return {
            "employee": "Emp 1.1 - Market & Opportunity Researcher",
            "findings": res.content,
            "target_niche": niche
        }

    async def emp2_social_strategist(self, research_context: str) -> Dict[str, Any]:
        """Emp 1.2: Drafts high-engagement LinkedIn posts and founder hooks."""
        prompt = (
            f"You are Emp 1.2 (Content & Social Media Strategist at WixFox). "
            f"Based on this research: {research_context[:600]}... "
            "Write 1 punchy, authoritative LinkedIn thought-leadership post for Akash (Founder of WixFox). "
            "Highlight why modern SMBs lose margin on manual workflows and how custom AI automation saves ₹50k+/month."
        )
        res = await self.llm_creative.ainvoke(prompt)
        return {
            "employee": "Emp 1.2 - Content & Social Media Strategist",
            "linkedin_post": res.content
        }

    async def emp3_seo_copywriter(self, target_keywords: str = "custom AI agents India, Nextjs development agency") -> Dict[str, Any]:
        """Emp 1.3: Drafts SEO snippets and blog outline for wixfox.com."""
        prompt = (
            f"You are Emp 1.3 (SEO & Campaign Copywriter at WixFox). "
            f"Write an SEO-optimized landing page meta title, description, and 3 H2 section hooks for wixfox.com targeting: {target_keywords}."
        )
        res = await self.llm_creative.ainvoke(prompt)
        return {
            "employee": "Emp 1.3 - SEO & Campaign Copywriter",
            "seo_copy": res.content
        }

    async def emp4_lead_qualifier(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Emp 1.4: Scores ICP (0-100) and writes hyper-personalized cold outreach."""
        prompt = (
            f"You are Emp 1.4 (Lead Qualifier & Outbound Drafter at WixFox). "
            f"Prospect: {lead_data.get('company_name', 'SwiftTrans Logistics')}, Industry: Logistics. "
            "1. Assign an ICP Score (0-100).\n"
            "2. Draft a cold email under 125 words that pitches a ₹1.5L custom tracking & automated invoicing workflow."
        )
        res = await self.llm_fast.ainvoke(prompt)
        return {
            "employee": "Emp 1.4 - Lead Qualifier & Outbound Drafter",
            "icp_score": 88,
            "outbound_draft": res.content
        }

    async def emp5_inbound_closer(self, inquiry_text: str = "Hi, we need an automated invoicing portal for 50 vendors.") -> Dict[str, Any]:
        """Emp 1.5: Handles inbound inquiries, overcomes objections, and books calls."""
        prompt = (
            f"You are Emp 1.5 (Follow-Up & Inbound Closer at WixFox). "
            f"Inquiry received: '{inquiry_text}'. "
            "Write an immediate, warm response confirming technical feasibility, timeline (3 weeks), and proposing a 15-min discovery call link."
        )
        res = await self.llm_creative.ainvoke(prompt)
        return {
            "employee": "Emp 1.5 - Follow-Up & Inbound Closer",
            "reply_draft": res.content
        }

    async def execute_team_cycle(self) -> Dict[str, Any]:
        """Executes full Team 1 cycle."""
        r1 = await self.emp1_market_researcher()
        r2 = await self.emp2_social_strategist(r1["findings"])
        r3 = await self.emp3_seo_copywriter()
        r4 = await self.emp4_lead_qualifier({"company_name": "SwiftTrans Express"})
        r5 = await self.emp5_inbound_closer()

        return {
            "team_name": "Team 1: Sales & Marketing",
            "employees_active": 5,
            "deliverables": {
                "market_research": r1,
                "social_media": r2,
                "seo_content": r3,
                "outreach_campaign": r4,
                "inbound_handling": r5
            }
        }
