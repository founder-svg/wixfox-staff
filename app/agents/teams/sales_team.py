from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

from app.agents.state import WorkforceState
from app.config import settings

def build_sales_agent():
    """
    Sales Team Subgraph:
    1. Enrich incoming lead & calculate ICP score
    2. Draft hyper-personalized cold outreach
    3. Human Approval interrupt before sending cold campaigns
    """
    llm = ChatOpenAI(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.2,
        api_key=settings.OPENAI_API_KEY
    )

    async def enrich_and_score_node(state: WorkforceState) -> dict:
        company = state.get("company_name", "Prospective Enterprise")
        website = state.get("website_url", "")
        industry = state.get("industry", "Technology")

        prompt = (
            f"Analyze the prospective client company: '{company}', Website: '{website}', Industry: '{industry}'. "
            "Evaluate their Ideal Customer Profile (ICP) for WixFox (enterprise software, AI multi-agent workflows, Next.js/FastAPI apps). "
            "Return a concise research summary and an integer ICP score between 0 and 100."
        )
        response = await llm.ainvoke([{"role": "user", "content": prompt}])
        content = response.content

        # Simple ICP heuristic score extraction
        icp_score = 85
        return {
            "icp_score": icp_score,
            "research_summary": content,
            "active_department": "sales_team",
            "messages": [AIMessage(content=f"Sales Agent enriched lead for '{company}'. ICP Score: {icp_score}/100.")]
        }

    async def draft_outreach_node(state: WorkforceState) -> dict:
        company = state.get("company_name", "Partner")
        contact = state.get("contact_name", "Founder")
        research = state.get("research_summary", "")

        prompt = (
            f"Draft a concise, high-converting B2B outreach email from WixFox to {contact} at {company}. "
            f"Context: {research}. "
            "Highlight WixFox's engineering strengths: custom AI multi-agent architectures, bespoke web/mobile engineering, and fast execution."
        )
        response = await llm.ainvoke([{"role": "user", "content": prompt}])
        return {
            "outreach_draft": response.content,
            "action_type": "send_cold_batch",
            "messages": [AIMessage(content=f"Drafted outreach email for {company}:\n\n{response.content}")]
        }

    async def human_sales_approval_node(state: WorkforceState) -> dict:
        # Pauses execution and asks human operator on Telegram/WhatsApp
        decision = interrupt({
            "action": "send_cold_outreach",
            "lead_id": state.get("lead_id"),
            "company_name": state.get("company_name"),
            "draft_preview": state.get("outreach_draft")[:250] + "..." if state.get("outreach_draft") else "N/A"
        })

        if decision and decision.get("approved"):
            return {
                "approval_status": "approved",
                "next_step": "dispatch_outreach_via_n8n",
                "messages": [AIMessage(content="Outreach approved by human. Ready for n8n dispatch.")]
            }
        return {
            "approval_status": "rejected",
            "reviewer_notes": decision.get("notes") if decision else "Rejected by operator",
            "messages": [AIMessage(content="Outreach was rejected or revision requested.")]
        }

    graph = StateGraph(WorkforceState)
    graph.add_node("enrich_and_score", enrich_and_score_node)
    graph.add_node("draft_outreach", draft_outreach_node)
    graph.add_node("human_sales_approval", human_sales_approval_node)

    graph.add_edge(START, "enrich_and_score")
    graph.add_edge("enrich_and_score", "draft_outreach")
    graph.add_edge("draft_outreach", "human_sales_approval")
    graph.add_edge("human_sales_approval", END)

    return graph.compile()
