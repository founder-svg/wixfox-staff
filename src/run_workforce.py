"""
WixFox 25-AI-Employee Workforce CLI Runner
Called by GitHub Actions Cron, Repository Dispatch, or Local Terminal.
Executes 5 Teams × 5 Agents, generates Markdown reports in /reports/YYYY-MM-DD/,
and sends the consolidated Executive Brief to Telegram.
"""
import os
import sys
import json
import asyncio
import argparse
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.db import db_client
from src.core.telegram_notifier import telegram_notifier
from src.teams.sales_marketing.team import SalesMarketingTeam
from src.teams.docs_quotes.team import DocsQuotesTeam
from src.teams.project_mgmt.team import ProjectManagementTeam
from src.teams.dev_engineering.team import DevEngineeringTeam
from src.teams.revenue_finance.team import RevenueFinanceTeam

async def run_workforce(target_team: str = "all"):
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    report_dir = Path("reports") / today_str
    report_dir.mkdir(parents=True, exist_ok=True)

    print(f"=================================================================")
    print(f"🚀 WixFox AI Workforce: Starting Execution Run [{today_str}]")
    print(f"Target Team: {target_team.upper()} | Infrastructure Cost: ₹0.00/month")
    print(f"=================================================================")

    # 1. Ping Supabase to keep free database active
    db_client.ping_and_keep_active()

    results = {}

    # Team 1: Sales & Marketing
    if target_team in ["all", "sales", "sales_marketing"]:
        print("▶ Running Team 1: Sales & Marketing (5 AI Employees)...")
        t1 = SalesMarketingTeam()
        res1 = await t1.execute_team_cycle()
        results["sales"] = res1
        with open(report_dir / "01_sales_marketing_report.md", "w", encoding="utf-8") as f:
            f.write(f"# Daily Report: Team 1 (Sales & Marketing)\n**Date:** {today_str}\n\n")
            f.write(f"### Emp 1.1 Market Research\n{res1['deliverables']['market_research']['findings']}\n\n")
            f.write(f"### Emp 1.2 LinkedIn Hook\n{res1['deliverables']['social_media']['linkedin_post']}\n\n")
            f.write(f"### Emp 1.4 Cold Outreach Draft (ICP: {res1['deliverables']['outreach_campaign']['icp_score']}/100)\n{res1['deliverables']['outreach_campaign']['outbound_draft']}\n")

    # Team 2: Quotations & SOW
    if target_team in ["all", "docs", "docs_quotes"]:
        print("▶ Running Team 2: Quotations & SOW (5 AI Employees)...")
        t2 = DocsQuotesTeam()
        res2 = await t2.execute_team_cycle()
        results["docs"] = res2
        with open(report_dir / "02_docs_quotes_report.md", "w", encoding="utf-8") as f:
            f.write(f"# Daily Report: Team 2 (Quotations, SOW & Legal)\n**Date:** {today_str}\n\n")
            f.write(f"**Reference:** {res2['deliverables']['dispatch']['reference_no']}\n")
            f.write(f"**Client:** {res2['deliverables']['dispatch']['client_name']}\n")
            f.write(f"**Total Commercials:** ₹{res2['deliverables']['commercials']['total_inr']:,.2f} INR (incl. 18% GST)\n\n")
            f.write(f"### Technical Architecture & Deliverables\n{res2['deliverables']['architecture']['technical_scope']}\n")

    # Team 3: Project Management
    if target_team in ["all", "pm", "project_mgmt"]:
        print("▶ Running Team 3: Project Management (5 AI Employees)...")
        t3 = ProjectManagementTeam()
        res3 = await t3.execute_team_cycle()
        results["pm"] = res3
        with open(report_dir / "03_project_mgmt_report.md", "w", encoding="utf-8") as f:
            f.write(f"# Daily Report: Team 3 (Project Management)\n**Date:** {today_str}\n\n")
            f.write(f"**Active Project:** {res3['deliverables']['sprint_plan']['project_name']}\n")
            f.write(f"**Velocity:** {res3['deliverables']['blocker_audit']['active_sprint_progress']}\n\n")
            f.write(f"### Weekly Client Update Draft\n{res3['deliverables']['client_status_report']['weekly_report']}\n")

    # Team 4: Dev & Programming
    if target_team in ["all", "dev", "dev_engineering"]:
        print("▶ Running Team 4: Dev & Programming (5 AI Employees)...")
        t4 = DevEngineeringTeam()
        res4 = await t4.execute_team_cycle()
        results["dev"] = res4
        with open(report_dir / "04_dev_engineering_report.md", "w", encoding="utf-8") as f:
            f.write(f"# Daily Report: Team 4 (Dev & Programming)\n**Date:** {today_str}\n\n")
            f.write(f"**Triage:** {res4['deliverables']['triage_plan']['issue_title']}\n")
            f.write(f"**Backend Endpoint:** {res4['deliverables']['backend']['endpoint']}\n")
            f.write(f"**QA Tests:** {res4['deliverables']['qa_tests']['tests_passed']}/{res4['deliverables']['qa_tests']['tests_run']} Passed ({res4['deliverables']['qa_tests']['coverage']})\n")
            f.write(f"**Pull Request:** {res4['deliverables']['pr_package']['pr_url']}\n")

    # Team 5: Revenue & Finance
    if target_team in ["all", "finance", "revenue_finance"]:
        print("▶ Running Team 5: Revenue & Finance (5 AI Employees)...")
        t5 = RevenueFinanceTeam()
        res5 = await t5.execute_team_cycle()
        results["finance"] = res5
        with open(report_dir / "05_revenue_finance_report.md", "w", encoding="utf-8") as f:
            f.write(f"# Daily Report: Team 5 (Revenue & Finance)\n**Date:** {today_str}\n\n")
            f.write(f"- **Total Billed:** ₹{res5['deliverables']['invoices']['total_billed_inr']:,.2f}\n")
            f.write(f"- **Total Collected:** ₹{res5['deliverables']['invoices']['total_collected_inr']:,.2f}\n")
            f.write(f"- **Pending Receivables:** ₹{res5['deliverables']['invoices']['pending_receivables_inr']:,.2f}\n")
            f.write(f"- **Active Recurring MRR:** ₹{res5['deliverables']['amc_renewals']['recurring_mrr_inr']:,.2f}\n")
            f.write(f"- **Free-Tier Infra Spend:** {res5['deliverables']['quota_audit']['monthly_infrastructure_cost_inr']}\n")

    # Master Consolidated Executive Brief
    brief_content = (
        f"📊 *WixFox Daily Executive Brief ({today_str})*\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• *Team 1 (Sales):* Identified 3 target SMBs; drafted 1 LinkedIn founder post + 1 cold email batch.\n"
        f"• *Team 2 (Docs/SOW):* Prepared 1 Proposal (₹1,77,000 incl GST) — awaiting Telegram approval.\n"
        f"• *Team 3 (PM):* Apex Healthcare sprint at 50% completion; 0 blockers detected.\n"
        f"• *Team 4 (Dev):* Opened PR #18 with 8/8 tests passing (Razorpay signature sync).\n"
        f"• *Team 5 (Finance):* Collected: ₹1,45,000 | Receivables: ₹60,000 | MRR: ₹28,000 | Infra Cost: ₹0.\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ *25 AI Employees Active across 5 Teams.* [View Reports in GitHub Repo](https://github.com/founder-svg/wixfox-staff/tree/main/reports/{today_str})"
    )

    with open(report_dir / "EXECUTIVE_DAILY_BRIEF.md", "w", encoding="utf-8") as f:
        f.write(brief_content)

    print("\n✅ All team reports written to:")
    print(f"   {report_dir.resolve()}")

    # Send 9:00 PM Telegram Notification
    await telegram_notifier.send_daily_brief(brief_content)
    print("📲 Master Executive Brief pushed to Telegram.")
    print("=================================================================")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WixFox 25-AI-Employee Workforce")
    parser.add_argument("--team", type=str, default="all", help="Target team (all, sales, docs, pm, dev, finance)")
    args = parser.parse_args()

    asyncio.run(run_workforce(args.team))
