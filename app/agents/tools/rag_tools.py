from typing import List, Dict, Any
from langchain_core.tools import tool
from sqlalchemy import text
from langchain_openai import OpenAIEmbeddings
from app.database import AsyncSessionLocal
from app.config import settings

@tool
async def search_past_wixfox_projects(query: str, limit: int = 3) -> List[Dict[str, Any]]:
    """
    Searches past WixFox SOWs, case studies, and architecture patterns using pgvector cosine similarity.
    """
    if not settings.OPENAI_API_KEY:
        return [
            {
                "title": "Autonomous AI Agent Workforce for Logistics ERP",
                "doc_type": "past_sow",
                "content": "Implemented LangGraph supervisor with HITL interrupt gates for freight dispatch and automated invoicing. Fixed price: ₹2,50,000 INR."
            }
        ]

    embeddings = OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.OPENAI_API_KEY
    )
    query_vector = await embeddings.aembed_query(query)

    async with AsyncSessionLocal() as session:
        sql = text("""
            SELECT title, doc_type, content, 
                   1 - (embedding <=> :embedding::vector) as similarity
            FROM company_knowledge_vectors
            ORDER BY embedding <=> :embedding::vector
            LIMIT :limit
        """)
        result = await session.execute(sql, {"embedding": str(query_vector), "limit": limit})
        rows = result.fetchall()

        return [
            {
                "title": row.title,
                "doc_type": row.doc_type,
                "content": row.content,
                "similarity": float(row.similarity) if row.similarity is not None else 1.0
            }
            for row in rows
        ]
