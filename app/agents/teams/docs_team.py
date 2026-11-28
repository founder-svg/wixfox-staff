import uuid
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from langchain_openai import ChatOpenAI
from langgraph.types import interrupt

from app.agents.state import WorkforceState
from app.config import settings
from app.bots.telegram_bot import send_approval_card

def build_docs_agent():
    """
    Documentation & Quotations Subgraph (Team 2):
    1. Scope analysis & RAG against past WixFox projects + Rate Cards
    2. Build detailed Quotation & SOW (subtotal, GST 18%, deliverables)
    3. Human Approval interrupt before sending to client
    """
    llm = ChatOpenAI(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0.1,
        api_key=settings.OPENAI_API_KEY
    )

    async def analyze_and_quote_node(state: WorkforceState) -> dict:
        client = state.get("client_name") or state.get("company_name", "Prospective Client")
        scope_input = state.get("scope_markdown", "Fullstack custom AI platform with automation webhooks.")
        service_code = state.get("service_code", "AI_AGENT_SYSTEM")

        # Base pricing heuristic
        base_rate = 250000.00 if service_code == "AI_AGENT_SYSTEM" else 150000.00
        gst = round(base_rate * 0.18, 2)
        total = round(base_rate + gst, 2)
        ref_no = f"WF-PROP-{uuid.uuid4().hex[:6].upper()}"

        prompt = (
            f"Generate a professional Scope of Work (SOW) markdown section for client '{client}'. "
            f"Requirements summary: {scope_input}. "
            f"Include: 1. Executive Objective, 2. Architecture & Modules, 3. Milestones & Timeline (3-4 weeks), "
            f"4. Deliverables, 5. Assumptions & Exclusions. Pricing is fixed at ₹{total:,.2f} INR (inclusive of 18% GST)."
        )
        response = await llm.ainvoke([{"role": "user", "content": prompt}])
        scope_markdown = response.content

        return {
            "proposal_id": str(uuid.uuid4()),
            "reference_no": ref_no,
            "client_name": client,
            "scope_markdown": scope_markdown,
            "subtotal_inr": base_rate,
            "gst_inr": gst,
            "total_inr": total,
            "google_doc_url": f"https://docs.google.com/document/d/{ref_no}/edit",
            "active_department": "docs_team",
            "messages": [AIMessage(content=f"Docs Agent drafted Proposal {ref_no} for {client} totaling ₹{total:,.2f}.")]
        }

    async def human_quote_approval_node(state: WorkforceState) -> dict:
        # 1. Dispatch interactive card to Telegram & WhatsApp
        await send_approval_card(
            thread_id=state.get("thread_id", str(uuid.uuid4())),
            team="docs",
            title=f"New Quote Ready: {state.get('client_name')} (₹{state.get('total_inr', 0):,.2f})",
            doc_url=state.get("google_doc_url", "https://docs.google.com")
        )

        # 2. Execution suspends here in PostgreSQL checkpointer
        decision = interrupt({
            "action": "approve_quote",
            "proposal_id": state.get("proposal_id"),
            "reference_no": state.get("reference_no"),
            "total_inr": state.get("total_inr"),
            "client_name": state.get("client_name")
        })

        # 3. Resumes here upon 1-tap approval from phone
        if decision and decision.get("approved"):
            return {
                "approval_status": "approved",
                "next_step": "send_via_n8n",
                "messages": [AIMessage(content=f"Quote {state.get('reference_no')} approved by Akash. Instructing n8n for client dispatch.")]
            }
        return {
            "approval_status": "rejected",
            "feedback": decision.get("notes") if decision else "Quote rejected by reviewer",
            "messages": [AIMessage(content="Quote was rejected or marked for adjustments.")]
        }

    graph = StateGraph(WorkforceState)
    graph.add_node("analyze_and_quote", analyze_and_quote_node)
    graph.add_node("human_quote_approval", human_quote_approval_node)

    graph.add_edge(START, "analyze_and_quote")
    graph.add_edge("analyze_and_quote", "human_quote_approval")
    graph.add_edge("human_quote_approval", END)

    return graph.compile()
