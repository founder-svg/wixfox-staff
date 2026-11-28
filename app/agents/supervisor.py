from typing import Optional
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph_supervisor import create_supervisor

from app.config import settings
from app.agents.state import WorkforceState
from app.agents.teams.sales_team import build_sales_agent
from app.agents.teams.docs_team import build_docs_agent
from app.agents.teams.pm_team import build_pm_agent
from app.agents.teams.dev_team import build_dev_agent
from app.agents.teams.finance_team import build_finance_agent

async def build_wixfox_workforce(db_pool=None):
    """
    Builds and compiles the full WixFox hierarchical multi-agent workforce
    with persistent PostgreSQL checkpointing.
    """
    checkpointer = None
    if db_pool is not None:
        checkpointer = AsyncPostgresSaver(db_pool)
        await checkpointer.setup()

    supervisor_llm = ChatOpenAI(
        model=settings.DEFAULT_LLM_MODEL,
        temperature=0,
        api_key=settings.OPENAI_API_KEY
    )

    # Compile each specialized team subgraph
    sales_team = build_sales_agent()
    docs_team = build_docs_agent()
    pm_team = build_pm_agent()
    dev_team = build_dev_agent()
    finance_team = build_finance_agent()

    workflow = create_supervisor(
        agents=[sales_team, docs_team, pm_team, dev_team, finance_team],
        model=supervisor_llm,
        supervisor_name="wixfox_ceo_supervisor",
        prompt=(
            "You are the central Operations Supervisor for WixFox (www.wixfox.com). "
            "Route tasks strictly to the right department: "
            "1) sales_team for lead scraping, qualification, and outreach drafts; "
            "2) docs_team for quotations, SOWs, MSAs, and proposals; "
            "3) pm_team for breaking SOWs into tasks and client status updates; "
            "4) dev_team for GitHub issues, code generation, and PR creation; "
            "5) finance_team for invoice tracking, AMC renewals, and monthly revenue reports. "
            "Never execute external client sends or production merges without an approval gate."
        ),
        state_schema=WorkforceState
    )

    if checkpointer:
        return workflow.compile(checkpointer=checkpointer)
    return workflow.compile()
