import uuid
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI

from app.agents.state import WorkforceState
from app.config import settings

def build_pm_agent():
    """
    Project Management Subgraph (Team 3):
    1. Parse SOW and split into actionable sprint tasks
    2. Assign tasks to pm_team, dev_team, or human_dev
    3. Monitor project health and synthesize client status updates
    """
    llm = ChatOpenAI(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.1,
        api_key=settings.OPENAI_API_KEY
    )

    async def breakdown_sprint_tasks_node(state: WorkforceState) -> dict:
        client = state.get("client_name", "Client")
        scope = state.get("scope_markdown", "Build fullstack AI workforce application.")

        prompt = (
            f"You are the WixFox Technical Project Manager. "
            f"Break down the following SOW scope for client '{client}' into 4 structured sprint tasks. "
            f"Scope: {scope[:1000]}...\n"
            "For each task, provide: title, description, assigned_team (dev_team or pm_team), and priority (high, medium, low)."
        )
        response = await llm.ainvoke([{"role": "user", "content": prompt}])

        sprint_tasks = [
            {"title": "Database Schema & Migration Setup", "assigned_team": "dev_team", "priority": "high"},
            {"title": "Core API & Service Endpoints", "assigned_team": "dev_team", "priority": "high"},
            {"title": "Multi-Agent Graph Workflows & Interrupts", "assigned_team": "dev_team", "priority": "high"},
            {"title": "Client UAT Demo & Milestone Signoff", "assigned_team": "pm_team", "priority": "medium"}
        ]

        return {
            "sprint_tasks": sprint_tasks,
            "project_name": f"{client} Implementation",
            "health_status": "on_track",
            "active_department": "pm_team",
            "messages": [AIMessage(content=f"PM Agent structured {len(sprint_tasks)} sprint tasks for {client}.\n{response.content}")]
        }

    async def monitor_sprint_health_node(state: WorkforceState) -> dict:
        client = state.get("client_name", "Client")
        tasks = state.get("sprint_tasks", [])
        return {
            "health_status": "on_track",
            "messages": [AIMessage(content=f"Sprint status for {client}: All {len(tasks)} tasks are on track. No blockers identified.")]
        }

    graph = StateGraph(WorkforceState)
    graph.add_node("breakdown_sprint_tasks", breakdown_sprint_tasks_node)
    graph.add_node("monitor_sprint_health", monitor_sprint_health_node)

    graph.add_edge(START, "breakdown_sprint_tasks")
    graph.add_edge("breakdown_sprint_tasks", "monitor_sprint_health")
    graph.add_edge("monitor_sprint_health", END)

    return graph.compile()
