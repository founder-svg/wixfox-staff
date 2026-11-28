import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.teams.sales_marketing.graph import build_sales_marketing_team

if __name__ == "__main__":
    print("🚀 Running WixFox Team 1 (5 Sales & Marketing Employees)...")
    team = build_sales_marketing_team()
    final_state = team.invoke({
        "target_niches": [
            "logistics and freight companies Gandhidham Mundra Gujarat",
            "manufacturing companies Ahmedabad Gujarat",
        ]
    })
    print(f"✅ Saved {final_state.get('leads_saved_count', 0)} new leads to Supabase.")
    print("📄 Report generated at reports/<today>/01_sales_marketing_report.md")
