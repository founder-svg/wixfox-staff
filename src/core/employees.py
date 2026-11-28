"""
Master Directory of WixFox's 25 Indian Corporate AI Employees
Human names, executive corporate roles, departments, and photorealistic portraits.
Supports customizable renaming and persistence.
"""
import json
from pathlib import Path
from typing import List, Dict, Any

EMPLOYEES_DATA: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # Team 1: Sales & Marketing
    # -------------------------------------------------------------------------
    {
        "id": "emp_1_1",
        "name": "Aarav Patel",
        "gender": "male",
        "team": "sales",
        "team_display": "Sales & Marketing",
        "role": "Head of Market Intelligence & Research",
        "designation": "Vice President - Market Research",
        "avatar": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&q=80&w=300",
        "bio": "Specializes in B2B supply chain & logistics intelligence across Western India, identifying SMB technology bottlenecks.",
        "skills": ["Market Scraping", "B2B Intelligence", "Opportunity Mapping"],
        "status": "active"
    },
    {
        "id": "emp_1_2",
        "name": "Ananya Iyer",
        "gender": "female",
        "team": "sales",
        "team_display": "Sales & Marketing",
        "role": "Lead Social Media & Brand Strategist",
        "designation": "Director - Brand Marketing",
        "avatar": "https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&q=80&w=300",
        "bio": "Crafts high-converting LinkedIn founder thought-leadership hooks and viral agency case-study campaigns.",
        "skills": ["LinkedIn Strategy", "Copywriting", "Viral Narratives"],
        "status": "active"
    },
    {
        "id": "emp_1_3",
        "name": "Rohan Verma",
        "gender": "male",
        "team": "sales",
        "team_display": "Sales & Marketing",
        "role": "Senior SEO & Campaign Copywriter",
        "designation": "Principal Content Strategist",
        "avatar": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&q=80&w=300",
        "bio": "Optimizes wixfox.com organic reach through keyword-dense technical blog breakdowns and Google Business Profiles.",
        "skills": ["SEO Architecture", "Landing Page Copy", "Google Business"],
        "status": "active"
    },
    {
        "id": "emp_1_4",
        "name": "Priya Sharma",
        "gender": "female",
        "team": "sales",
        "team_display": "Sales & Marketing",
        "role": "Lead Qualifier & Outbound Specialist",
        "designation": "Senior Business Development Lead",
        "avatar": "https://images.unsplash.com/photo-1580489944761-15a19d654956?auto=format&fit=crop&q=80&w=300",
        "bio": "Evaluates 0-100 ICP fit scores and writes hyper-personalized cold outreach emails addressing specific prospect website gaps.",
        "skills": ["ICP Scoring", "Cold Emailing", "Outbound Strategy"],
        "status": "active"
    },
    {
        "id": "emp_1_5",
        "name": "Kabir Mehta",
        "gender": "male",
        "team": "sales",
        "team_display": "Sales & Marketing",
        "role": "Inbound Closer & Partnerships Lead",
        "designation": "Associate Vice President - Sales",
        "avatar": "https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?auto=format&fit=crop&q=80&w=300",
        "bio": "Manages instant inbound lead responses, handles commercial objections, and books high-ticket discovery calls.",
        "skills": ["Deal Closing", "Inbound Follow-up", "Client Negotiations"],
        "status": "active"
    },

    # -------------------------------------------------------------------------
    # Team 2: Quotations, SOW & Legal Docs
    # -------------------------------------------------------------------------
    {
        "id": "emp_2_1",
        "name": "Neha Gupta",
        "gender": "female",
        "team": "docs",
        "team_display": "Quotations & Legal",
        "role": "Senior Business & Technical Analyst",
        "designation": "Principal Business Analyst",
        "avatar": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=300",
        "bio": "Translates complex client requests into structured engineering modules and technical functional requirements.",
        "skills": ["Requirements Parsing", "Feature Decomposition", "User Stories"],
        "status": "active"
    },
    {
        "id": "emp_2_2",
        "name": "Vikram Malhotra",
        "gender": "male",
        "team": "docs",
        "team_display": "Quotations & Legal",
        "role": "Principal Enterprise Solution Architect",
        "designation": "Chief Enterprise Architect",
        "avatar": "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?auto=format&fit=crop&q=80&w=300",
        "bio": "Queries past WixFox SOWs via pgvector RAG to design scalable technical architectures, milestones, and exclusions.",
        "skills": ["System Design", "SOW Authoring", "RAG Archival"],
        "status": "active"
    },
    {
        "id": "emp_2_3",
        "name": "Tanvi Joshi",
        "gender": "female",
        "team": "docs",
        "team_display": "Quotations & Legal",
        "role": "Commercial Estimation & Pricing Specialist",
        "designation": "Head of Commercial Strategy",
        "avatar": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&q=80&w=300",
        "bio": "Calculates effort matrices, fixed milestone models (40/30/30), and 18% GST calculations mapped against active rate cards.",
        "skills": ["Rate Card Modeling", "GST Calculations", "Milestone Structuring"],
        "status": "active"
    },
    {
        "id": "emp_2_4",
        "name": "Adv. Arjun Nair",
        "gender": "male",
        "team": "docs",
        "team_display": "Quotations & Legal",
        "role": "Legal Counsel & Contract Compliance Specialist",
        "designation": "Senior Legal Consultant",
        "avatar": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&q=80&w=300",
        "bio": "Enforces Indian Contract Act 1872 compliance, IP ownership transfer covenants, and MSMED Act statutory interest clauses.",
        "skills": ["Indian Contract Law", "IP Assignment", "MSME Compliance"],
        "status": "active"
    },
    {
        "id": "emp_2_5",
        "name": "Pooja Deshmukh",
        "gender": "female",
        "team": "docs",
        "team_display": "Quotations & Legal",
        "role": "Proposal Formatter & Client Delivery Lead",
        "designation": "Director - Client Deliverables",
        "avatar": "https://images.unsplash.com/photo-1567532939604-b6b5b0db2604?auto=format&fit=crop&q=80&w=300",
        "bio": "Compiles executive PDF & Markdown proposals and fires interactive Telegram approval requests to the founder.",
        "skills": ["Document Styling", "PDF Generation", "Approval Workflows"],
        "status": "active"
    },

    # -------------------------------------------------------------------------
    # Team 3: Ongoing Project Management
    # -------------------------------------------------------------------------
    {
        "id": "emp_3_1",
        "name": "Aditya Rao",
        "gender": "male",
        "team": "pm",
        "team_display": "Project Management",
        "role": "Senior Agile Project Lead & Sprint Master",
        "designation": "Senior Agile Delivery Lead",
        "avatar": "https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?auto=format&fit=crop&q=80&w=300",
        "bio": "Breaks signed SOW commitments into sprint backlogs, milestone checklists, and tracked GitHub Issues.",
        "skills": ["Scrum Architecture", "Sprint Planning", "GitHub Issues"],
        "status": "active"
    },
    {
        "id": "emp_3_2",
        "name": "Sneha Kulkarni",
        "gender": "female",
        "team": "pm",
        "team_display": "Project Management",
        "role": "Sprint Velocity & Delivery Tracker",
        "designation": "Technical Project Coordinator",
        "avatar": "https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&q=80&w=300",
        "bio": "Audits daily developer git commit velocity, flags blockers early, and keeps projects tracking on time.",
        "skills": ["Velocity Tracking", "Blocker Resolution", "Milestone Auditing"],
        "status": "active"
    },
    {
        "id": "emp_3_3",
        "name": "Rahul Saxena",
        "gender": "male",
        "team": "pm",
        "team_display": "Project Management",
        "role": "Client Asset Coordinator & Dependency Manager",
        "designation": "Client Operations Manager",
        "avatar": "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?auto=format&fit=crop&q=80&w=300",
        "bio": "Proactively identifies missing client API keys, branding assets, and payment credentials with polite automated follow-ups.",
        "skills": ["Client Follow-up", "Credential Management", "Asset Intake"],
        "status": "active"
    },
    {
        "id": "emp_3_4",
        "name": "Divya Menon",
        "gender": "female",
        "team": "pm",
        "team_display": "Project Management",
        "role": "Client Communications & Weekly Briefing Lead",
        "designation": "Head of Client Relations",
        "avatar": "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&q=80&w=300",
        "bio": "Prepares Friday executive client briefing summaries, outlining milestone achievements, demo links, and next sprint goals.",
        "skills": ["Executive Reporting", "Client Relationship", "Progress Demos"],
        "status": "active"
    },
    {
        "id": "emp_3_5",
        "name": "Karan Singhania",
        "gender": "male",
        "team": "pm",
        "team_display": "Project Management",
        "role": "Project Risk & Scope Compliance Officer",
        "designation": "Governance & Quality Director",
        "avatar": "https://images.unsplash.com/photo-1501196354995-cbb51c65aaea?auto=format&fit=crop&q=80&w=300",
        "bio": "Guards against scope creep by cross-verifying active developer PRs against the signed SOW deliverables matrix.",
        "skills": ["Scope Creep Guard", "Contract Adherence", "Risk Mitigation"],
        "status": "active"
    },

    # -------------------------------------------------------------------------
    # Team 4: Dev & Programming
    # -------------------------------------------------------------------------
    {
        "id": "emp_4_1",
        "name": "Devendra 'Dev' Reddy",
        "gender": "male",
        "team": "dev",
        "team_display": "Dev & Engineering",
        "role": "Tech Lead & System Architect",
        "designation": "Vice President - Software Engineering",
        "avatar": "https://images.unsplash.com/photo-1531891437562-4301cf0931ee?auto=format&fit=crop&q=80&w=300",
        "bio": "Triages GitHub issues labeled 'ai-dev', formulates architectural designs, and enforces modular async patterns.",
        "skills": ["Architecture Design", "Technical Leadership", "System Patterns"],
        "status": "active"
    },
    {
        "id": "emp_4_2",
        "name": "Meera Nambiar",
        "gender": "female",
        "team": "dev",
        "team_display": "Dev & Engineering",
        "role": "Senior Frontend UI/UX Engineer",
        "designation": "Lead Frontend Engineer",
        "avatar": "https://images.unsplash.com/photo-1548142813-c348350df52b?auto=format&fit=crop&q=80&w=300",
        "bio": "Builds responsive Next.js 14, React, and Tailwind CSS components optimized for mobile and desktop screens.",
        "skills": ["Next.js", "React", "Tailwind CSS", "UI/UX"],
        "status": "active"
    },
    {
        "id": "emp_4_3",
        "name": "Siddharth Chatterjee",
        "gender": "male",
        "team": "dev",
        "team_display": "Dev & Engineering",
        "role": "Senior Backend & Cloud Engineer",
        "designation": "Lead Backend Engineer",
        "avatar": "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?auto=format&fit=crop&q=80&w=300",
        "bio": "Develops high-throughput FastAPI endpoints, async SQLAlchemy migrations, and PostgreSQL database queries.",
        "skills": ["FastAPI", "Python", "SQLAlchemy", "PostgreSQL"],
        "status": "active"
    },
    {
        "id": "emp_4_4",
        "name": "Ritu Aggarwal",
        "gender": "female",
        "team": "dev",
        "team_display": "Dev & Engineering",
        "role": "QA Automation & Test Lead",
        "designation": "Senior QA Automation Specialist",
        "avatar": "https://images.unsplash.com/photo-1560250097-0b93528c311a?auto=format&fit=crop&q=80&w=300",
        "bio": "Writes rigorous pytest and Jest test suites, verifies 90%+ code coverage, and executes sandbox sanity runs.",
        "skills": ["Pytest", "Test Automation", "Security Scanning", "CI/CD"],
        "status": "active"
    },
    {
        "id": "emp_4_5",
        "name": "Farhan Khan",
        "gender": "male",
        "team": "dev",
        "team_display": "Dev & Engineering",
        "role": "DevOps & Code Review Specialist",
        "designation": "Staff Infrastructure Engineer",
        "avatar": "https://images.unsplash.com/photo-1521119989659-a83eee488004?auto=format&fit=crop&q=80&w=300",
        "bio": "Packages reviewed feature branches into clean Pull Requests ready for founder 1-tap review and merge.",
        "skills": ["Code Review", "Git Workflow", "Docker", "PR Automation"],
        "status": "active"
    },

    # -------------------------------------------------------------------------
    # Team 5: Monthly Revenue & Finance Monitor
    # -------------------------------------------------------------------------
    {
        "id": "emp_5_1",
        "name": "Manish Agarwal",
        "gender": "male",
        "team": "finance",
        "team_display": "Revenue & Finance",
        "role": "Billing Manager & Milestone Auditor",
        "designation": "Director - Accounts Receivable",
        "avatar": "https://images.unsplash.com/photo-1566492031773-4f4e44671857?auto=format&fit=crop&q=80&w=300",
        "bio": "Matches project deliverable milestones against generated invoices, reconciling customer payments instantly.",
        "skills": ["Invoice Matching", "Accounts Receivable", "Milestone Audits"],
        "status": "active"
    },
    {
        "id": "emp_5_2",
        "name": "Shweta Tiwari",
        "gender": "female",
        "team": "finance",
        "team_display": "Revenue & Finance",
        "role": "AMC & Recurring Retainer Manager",
        "designation": "Client Retainer Manager",
        "avatar": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&q=80&w=300",
        "bio": "Tracks recurring monthly & annual maintenance contracts expiring in the next 15 days, pre-queueing renewals.",
        "skills": ["AMC Tracking", "Retainer Management", "Recurring MRR"],
        "status": "active"
    },
    {
        "id": "emp_5_3",
        "name": "Varun Kapoor",
        "gender": "male",
        "team": "finance",
        "team_display": "Revenue & Finance",
        "role": "Payment Reconciliation & Collections Officer",
        "designation": "Credit Control Lead",
        "avatar": "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&q=80&w=300",
        "bio": "Drafts courteous WhatsApp and email payment follow-ups for overdue accounts while maintaining strong client rapport.",
        "skills": ["Payment Follow-up", "Collections", "Client Rapport"],
        "status": "active"
    },
    {
        "id": "emp_5_4",
        "name": "Ishita Sen",
        "gender": "female",
        "team": "finance",
        "team_display": "Revenue & Finance",
        "role": "Cloud Infrastructure & Budget Auditor",
        "designation": "Senior FinOps Auditor",
        "avatar": "https://images.unsplash.com/photo-1598550874175-4d0ef436c909?auto=format&fit=crop&q=80&w=300",
        "bio": "Monitors GitHub Actions minutes, Supabase storage %, and LLM token usage to strictly enforce the zero-cost (₹0) limit.",
        "skills": ["Zero-Cost Auditing", "Cloud FinOps", "Quota Optimization"],
        "status": "active"
    },
    {
        "id": "emp_5_5",
        "name": "CA Rajesh Sundaram",
        "gender": "male",
        "team": "finance",
        "team_display": "Revenue & Finance",
        "role": "Virtual Chief Financial Officer (CFO)",
        "designation": "Chartered Accountant & Fractional CFO",
        "avatar": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&q=80&w=300",
        "bio": "Synthesizes monthly agency P&L, collections, pending receivables, profit margins, and quarterly tax forecasts.",
        "skills": ["P&L Synthesis", "Financial Forecasting", "GST & Corporate Tax"],
        "status": "active"
    }
]

def get_all_employees() -> List[Dict[str, Any]]:
    return EMPLOYEES_DATA

def get_employee_by_id(emp_id: str) -> Dict[str, Any]:
    for emp in EMPLOYEES_DATA:
        if emp["id"] == emp_id:
            return emp
    return EMPLOYEES_DATA[0]
