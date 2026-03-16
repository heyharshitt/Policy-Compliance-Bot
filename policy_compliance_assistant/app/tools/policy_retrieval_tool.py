from typing import Dict, List
from langchain_core.tools import tool

from policy_compliance_assistant.app.retrieval.hybrid_search import HybridSearch


# Initialize HybridSearch once (avoid reloading FAISS every call)
hybrid_search = HybridSearch()


@tool
def policy_retrieval_tool(query: str) -> Dict[str, List[Dict]]:
    """
    Retrieve relevant policy document chunks for a compliance query.
    Uses hybrid search (FAISS semantic + BM25 lexical).

    Returns structured policy context for downstream reasoning agents.
    """

    docs = hybrid_search.retrieve(query)

    results = [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source"),
            "section": doc.metadata.get("section"),
            "chunk_id": doc.metadata.get("chunk_id")
        }
        for doc in docs
    ]

    return {"documents": results}