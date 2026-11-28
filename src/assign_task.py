"""
WixFox Task Assignment CLI
Assign a task to any AI employee or team.
The agent will continue executing the task offline and log deliverables.

Usage Examples:
python src/assign_task.py --team dev --title "Build JWT auth middleware" --desc "FastAPI JWT bearer token verification" --run
python src/assign_task.py --team sales --title "Target Surat textile mills" --desc "Enrich 5 textile exporter leads in Surat"
python src/assign_task.py --list
"""
import sys
import argparse
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.task_manager import task_manager
from src.core.autonomous_worker import autonomous_worker

def main():
    parser = argparse.ArgumentParser(description="Assign tasks to WixFox AI Workforce")
    parser.add_argument("--team", type=str, help="Target team: sales, docs, pm, dev, finance")
    parser.add_argument("--employee", type=str, default=None, help="Target employee: e.g. emp_1_1, emp_4_3")
    parser.add_argument("--title", type=str, help="Brief task title")
    parser.add_argument("--desc", type=str, help="Detailed task instructions")
    parser.add_argument("--issue", type=int, default=None, help="Linked GitHub issue number")
    parser.add_argument("--priority", type=str, default="medium", help="Priority: low, medium, high")
    parser.add_argument("--run", action="store_true", help="Execute immediately in background")
    parser.add_argument("--list", action="store_true", help="List all pending offline tasks")

    args = parser.parse_args()

    if args.list:
        tasks = task_manager.get_pending_tasks()
        print(f"\n📋 Active / Pending Offline Tasks ({len(tasks)}):")
        print("----------------------------------------------------------------------")
        for t in tasks:
            print(f"[{t['status'].upper()}] {t['id']} | Team: {t['assigned_team'].upper()} ({t['assigned_employee']})")
            print(f"       Title: {t['title']}")
            print(f"       Created: {t['created_at']}")
            print("----------------------------------------------------------------------")
        return

    if not args.title or not args.desc or not args.team:
        print("❌ Error: --team, --title, and --desc are required to assign a task.")
        print("Example: python src/assign_task.py --team dev --title 'Build auth' --desc 'Add JWT auth' --run")
        return

    task = task_manager.assign_task(
        title=args.title,
        description=args.desc,
        assigned_team=args.team,
        assigned_employee=args.employee,
        github_issue_number=args.issue,
        priority=args.priority
    )

    print(f"\n🎯 Task {task['id']} is persisted and queued for execution.")
    print("Even if you disconnect or close your laptop, the agent will continue working on it.")

    if args.run:
        print("\n▶ Running task immediately...")
        asyncio.run(autonomous_worker.execute_task(task))

if __name__ == "__main__":
    main()
