"""
WixFox Autonomous Task Worker Engine
Picks up assigned tasks and works through them step-by-step
even when you are offline or sleeping.
"""
import os
import sys
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from src.core.task_manager import task_manager
from src.core.llm_router import get_free_llm
from src.core.telegram_notifier import telegram_notifier

class AutonomousTaskWorker:
    def __init__(self):
        self.llm = get_free_llm(role="writer", temperature=0.2)
        self.github_token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
        self.github_repo = os.getenv("GITHUB_REPOSITORY") or "founder-svg/wixfox-staff"

    async def _post_github_issue_comment(self, issue_number: int, comment_text: str):
        """Posts real-time progress update to GitHub Issue if connected."""
        if not self.github_token or not issue_number:
            return

        try:
            from github import Github
            gh = Github(self.github_token)
            repo = gh.get_repo(self.github_repo)
            issue = repo.get_issue(number=issue_number)
            issue.create_comment(comment_text)
            print(f"💬 [GitHub Comment] Posted update to Issue #{issue_number}")
        except Exception as e:
            print(f"[GitHub Issue Comment Note] {e}")

    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes a single assigned task across its lifecycle.
        Logs each phase into the persistent task ledger.
        """
        task_id = task["id"]
        team = task["assigned_team"]
        title = task["title"]
        desc = task["description"]
        issue_no = task.get("github_issue_number")

        print(f"\n=======================================================")
        print(f"⚙️ [Autonomous Worker] Starting: {task_id}")
        print(f"Title: {title} | Team: {team.upper()} | Employee: {task.get('assigned_employee')}")
        print(f"=======================================================")

        # Phase 1: Set In Progress
        task_manager.update_task_progress(task_id, "Worker picked up task; beginning analysis and planning.", status="in_progress")
        await self._post_github_issue_comment(issue_no, f"🤖 **WixFox AI Workforce ({team.upper()})** has started working on this task autonomously.\n\n*Task ID:* `{task_id}`")

        # Phase 2: Formulate Multi-Step Plan
        plan_prompt = f"""
        You are a Senior Technical AI Employee at WixFox in the {team.upper()} department.
        Task Title: {title}
        Task Details: {desc}

        Formulate a 3-step concrete execution plan with deliverables.
        """
        plan_res = await self.llm.ainvoke(plan_prompt)
        plan_text = plan_res.content
        task_manager.update_task_progress(task_id, f"Execution Plan formulated:\n{plan_text[:300]}...", deliverable_key="execution_plan", deliverable_val=plan_text)

        # Phase 3: Execute Domain Specific Deliverable
        deliverable_dir = Path("deliverables") / team
        deliverable_dir.mkdir(parents=True, exist_ok=True)
        file_safe_title = "".join(c if c.isalnum() else "_" for c in title[:30]).lower()
        deliverable_file = deliverable_dir / f"{task_id}_{file_safe_title}.md"

        work_prompt = f"""
        You are executing an autonomous assigned task for WixFox (www.wixfox.com).
        Department: {team.upper()}
        Task: {title}
        Requirements: {desc}
        Execution Plan: {plan_text}

        Generate the complete, production-ready deliverable (code, documentation, proposal, or outreach copy).
        Be thorough, professional, and detailed.
        """
        work_res = await self.llm.ainvoke(work_prompt)
        deliverable_content = work_res.content

        # Save deliverable file locally & persistently
        deliverable_file.write_text(deliverable_content, encoding="utf-8")
        task_manager.update_task_progress(
            task_id,
            f"Deliverable created and saved to {deliverable_file}",
            deliverable_key="deliverable_file",
            deliverable_val=str(deliverable_file)
        )

        # Phase 4: Complete & Notify
        summary = f"Autonomous deliverable generated for '{title}'. Stored in {deliverable_file}."
        task_manager.mark_completed(task_id, summary, deliverables={"file_path": str(deliverable_file)})

        # Post conclusion to GitHub Issue
        await self._post_github_issue_comment(
            issue_no,
            f"✅ **Task Completed Autonomously by {team.upper()} Team**\n\n"
            f"**Deliverable Summary:** {summary}\n\n"
            f"**Artifact Location:** `{deliverable_file}`\n\n"
            f"```markdown\n{deliverable_content[:1500]}...\n```"
        )

        # Telegram Alert to Founder
        await telegram_notifier.send_approval_request(
            title=f"Task Completed: {title}",
            team=team,
            item_id=task_id,
            view_url=f"https://github.com/{self.github_repo}/blob/main/{deliverable_file}"
        )

        print(f"🎉 [Autonomous Worker] Task {task_id} completed successfully!")
        return {"status": "completed", "task_id": task_id, "deliverable": str(deliverable_file)}

    async def run_pending_cycle(self, team: str = "all") -> int:
        """Processes all pending and in-progress tasks."""
        pending = task_manager.get_pending_tasks(team=team)
        if not pending:
            print(f"ℹ️ [Autonomous Worker] No pending tasks found for team '{team}'.")
            return 0

        print(f"📋 [Autonomous Worker] Found {len(pending)} pending task(s). Starting execution...")
        for t in pending:
            await self.execute_task(t)

        return len(pending)

autonomous_worker = AutonomousTaskWorker()

if __name__ == "__main__":
    team_arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    asyncio.run(autonomous_worker.run_pending_cycle(team=team_arg))
