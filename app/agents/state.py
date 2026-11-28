from typing import TypedDict, Annotated, List, Optional, Any, Dict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class WorkforceState(TypedDict, total=False):
    """
    Shared state across the CEO Supervisor and all 5 autonomous department subgraphs.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    thread_id: str
    active_department: Optional[str]
    
    # Sales & CRM context
    lead_id: Optional[str]
    company_name: Optional[str]
    contact_name: Optional[str]
    contact_email: Optional[str]
    website_url: Optional[str]
    icp_score: Optional[int]
    research_summary: Optional[str]
    outreach_draft: Optional[str]
    
    # Documentation & SOW context
    proposal_id: Optional[str]
    reference_no: Optional[str]
    service_code: Optional[str]
    client_name: Optional[str]
    scope_markdown: Optional[str]
    subtotal_inr: Optional[float]
    gst_inr: Optional[float]
    total_inr: Optional[float]
    google_doc_url: Optional[str]
    pdf_path: Optional[str]
    
    # Project Management & Operations context
    project_id: Optional[str]
    project_name: Optional[str]
    task_id: Optional[str]
    sprint_tasks: Optional[List[Dict[str, Any]]]
    health_status: Optional[str]
    
    # Development Team context
    issue_number: Optional[int]
    issue_description: Optional[str]
    code_diff: Optional[str]
    branch_name: Optional[str]
    github_pr_url: Optional[str]
    test_results: Optional[str]
    
    # FinOps context
    invoice_id: Optional[str]
    invoice_no: Optional[str]
    month_year: Optional[str]
    revenue_summary: Optional[Dict[str, Any]]
    
    # Human-In-The-Loop & Governance
    approval_request_id: Optional[str]
    action_type: Optional[str]
    approval_status: Optional[str]  # 'pending', 'approved', 'rejected'
    reviewer_notes: Optional[str]
    next_step: Optional[str]
    audit_meta: Optional[Dict[str, Any]]
