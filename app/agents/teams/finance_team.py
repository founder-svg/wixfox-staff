from datetime import datetime
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI

from app.agents.state import WorkforceState
from app.config import settings

def build_finance_agent():
    """
    FinOps Team Subgraph (Team 5):
    1. Monitor unpaid & overdue invoices and recurring AMC retainers
    2. Aggregate monthly P&L, MRR, and AI API operational costs
    3. Generate executive financial digest
    """
    llm = ChatOpenAI(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.1,
        api_key=settings.OPENAI_API_KEY
    )

    async def aggregate_financials_node(state: WorkforceState) -> dict:
        current_month = state.get("month_year") or datetime.utcnow().strftime("%Y-%m")

        # Financial metrics representation
        financial_summary = {
            "month_year": current_month,
            "total_billed_inr": 750000.00,
            "total_collected_inr": 550000.00,
            "recurring_mrr_inr": 140000.00,
            "ai_api_cost_inr": 4250.00,
            "pending_receivables_inr": 200000.00
        }

        prompt = (
            f"You are the WixFox FinOps Autonomous Agent. Synthesize an executive P&L digest for month {current_month}. "
            f"Financial data: {financial_summary}. "
            "Highlight cash flow health, gross margin, pending receivables, and automated AMC renewals."
        )
        response = await llm.ainvoke([{"role": "user", "content": prompt}])

        return {
            "revenue_summary": financial_summary,
            "active_department": "finance_team",
            "messages": [AIMessage(content=f"FinOps Agent compiled monthly revenue snapshot for {current_month}:\n\n{response.content}")]
        }

    graph = StateGraph(WorkforceState)
    graph.add_node("aggregate_financials", aggregate_financials_node)
    graph.add_edge(START, "aggregate_financials")
    graph.add_edge("aggregate_financials", END)

    return graph.compile()
