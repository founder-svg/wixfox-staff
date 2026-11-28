"""
WixFox Offline Autonomous Task Manager
Persists and tracks tasks assigned to any of the 25 AI employees.
Works 100% offline via local JSON ledger (.tasks/tasks.json)
and syncs to Supabase / GitHub Issues when available.
"""
import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()

TASKS_DIR = Path(".tasks")
TASKS_FILE = TASKS_DIR / "tasks.json"

class TaskManager:
    def __init__(self):
        TASKS_DIR.mkdir(parents=True, exist_ok=True)
        if not TASKS_FILE.exists():
            TASKS_FILE.write_text(json.dumps({"tasks": []}, indent=2), encoding="utf-8")
        
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")

    def _load_local_tasks(self) -> List[Dict[str, Any]]:
        try:
            data = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
            return data.get("tasks", [])
        except Exception:
            return []

    def _save_local_tasks(self, tasks: List[Dict[str, Any]]):
        TASKS_FILE.write_text(json.dumps({"tasks": tasks}, indent=2), encoding="utf-8")

    def assign_task(
        self,
        title: str,
        description: str,
        assigned_team: str,
        assigned_employee: Optional[str] = None,
        github_issue_number: Optional[int] = None,
        priority: str = "medium"
    ) -> Dict[str, Any]:
        """
        Creates a new task assigned to a team or specific employee.
        Stored persistently so the agent works on it continuously while you are offline.
        """
        task_id = f"WF-TASK-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
        now = datetime.utcnow().isoformat()

        # Normalize team
        assigned_team = assigned_team.lower().strip()
        if assigned_team not in ["sales", "docs", "pm", "dev", "finance"]:
            # Auto-detect from text
            if any(k in description.lower() for k in ["code", "bug", "feature", "endpoint", "ui", "api", "pr"]):
                assigned_team = "dev"
            elif any(k in description.lower() for k in ["quote", "sow", "pricing", "contract", "proposal"]):
                assigned_team = "docs"
            elif any(k in description.lower() for k in ["lead", "outreach", "linkedin", "scrape", "market"]):
                assigned_team = "sales"
            elif any(k in description.lower() for k in ["invoice", "payment", "revenue", "amc", "p&l"]):
                assigned_team = "finance"
            else:
                assigned_team = "pm"

        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "assigned_team": assigned_team,
            "assigned_employee": assigned_employee or f"{assigned_team}_lead",
            "priority": priority,
            "status": "pending",  # 'pending', 'in_progress', 'awaiting_approval', 'completed', 'failed'
            "github_issue_number": github_issue_number,
            "progress_logs": [
                {
                    "timestamp": now,
                    "event": "Task assigned & queued for offline background execution.",
                    "employee": assigned_employee or f"{assigned_team}_lead"
                }
            ],
            "deliverables": {},
            "created_at": now,
            "updated_at": now,
            "completed_at": None
        }

        # 1. Save to local persistent file
        tasks = self._load_local_tasks()
        tasks.append(task)
        self._save_local_tasks(tasks)

        # 2. Sync to Supabase if configured
        if self.supabase_url and self.supabase_key:
            try:
                from supabase import create_client
                sb = create_client(self.supabase_url, self.supabase_key)
                sb.table("agent_tasks").insert({
                    "task_id": task_id,
                    "title": title,
                    "description": description,
                    "assigned_team": assigned_team,
                    "status": "pending",
                    "payload": task
                }).execute()
            except Exception as e:
                print(f"[Supabase Sync Note] Saved locally: {e}")

        print(f"✅ [Task Assigned] {task_id}: '{title}' -> Team: {assigned_team.upper()} ({task['assigned_employee']})")
        return task

    def get_pending_tasks(self, team: Optional[str] = None) -> List[Dict[str, Any]]:
        """Returns all tasks queued or in progress."""
        tasks = self._load_local_tasks()
        pending = [t for t in tasks if t.get("status") in ["pending", "in_progress"]]
        if team and team != "all":
            pending = [t for t in pending if t.get("assigned_team") == team.lower()]
        return pending

    def update_task_progress(self, task_id: str, event_text: str, status: Optional[str] = None, deliverable_key: Optional[str] = None, deliverable_val: Optional[Any] = None):
        """Appends progress log and updates status."""
        tasks = self._load_local_tasks()
        for t in tasks:
            if t["id"] == task_id:
                now = datetime.utcnow().isoformat()
                t["updated_at"] = now
                if status:
                    t["status"] = status
                t["progress_logs"].append({
                    "timestamp": now,
                    "event": event_text,
                    "employee": t.get("assigned_employee")
                })
                if deliverable_key and deliverable_val:
                    t["deliverables"][deliverable_key] = deliverable_val
                if status == "completed":
                    t["completed_at"] = now
                break
        self._save_local_tasks(tasks)

    def mark_completed(self, task_id: str, summary: str, deliverables: Optional[Dict[str, Any]] = None):
        """Marks task as fully completed with output summary."""
        tasks = self._load_local_tasks()
        for t in tasks:
            if t["id"] == task_id:
                now = datetime.utcnow().isoformat()
                t["status"] = "completed"
                t["updated_at"] = now
                t["completed_at"] = now
                t["summary_result"] = summary
                if deliverables:
                    t["deliverables"].update(deliverables)
                t["progress_logs"].append({
                    "timestamp": now,
                    "event": f"Task completed successfully: {summary}",
                    "employee": t.get("assigned_employee")
                })
                break
        self._save_local_tasks(tasks)

task_manager = TaskManager()
