from typing import Dict, Any, List, Set
from langsmith import traceable
from policy_compliance_assistant.app.config.state import (
    GraphState,
    RetrievedDocument
)

from policy_compliance_assistant.app.tools.policy_retrieval_tool import (
    policy_retrieval_tool
)

from policy_compliance_assistant.app.agents.prompts.retrieval import (
    RETRIEVAL_SYSTEM_PROMPT
)


def _deduplicate_documents(docs: List[RetrievedDocument]) -> List[RetrievedDocument]:
    """
    Remove duplicate policy chunks based on chunk_id or content.
    """

    seen: Set[str] = set()
    unique_docs: List[RetrievedDocument] = []

    for doc in docs:

        key = doc.chunk_id if doc.chunk_id else doc.content[:100]

        if key not in seen:
            seen.add(key)
            unique_docs.append(doc)

    return unique_docs


def _filter_documents(docs: List[RetrievedDocument]) -> List[RetrievedDocument]:
    """
    Remove very small or irrelevant chunks that may pollute reasoning.
    """

    filtered_docs = []

    for doc in docs:

        if not doc.content:
            continue

        if len(doc.content.strip()) < 50:
            continue

        filtered_docs.append(doc)

    return filtered_docs

@traceable(name="retrieval_node", tags=["agent:retrieval"])
def retrieval_node(state: GraphState) -> Dict[str, Any]:
    """
    LangGraph node responsible for retrieving policy documents.

    Steps:
    1. Use retrieval query to call hybrid search
    2. Normalize documents into RetrievedDocument schema
    3. Deduplicate overlapping chunks
    4. Filter low quality chunks
    5. Update reasoning trace
    """

    retrieval_query = state.get("retrieval_query")

    if not retrieval_query:
        return {
            "retrieved_documents": [],
            "reasoning_trace": state.get("reasoning_trace", []) + [
                "No retrieval query provided."
            ],
        }

    # Call retrieval tool
    tool_result = policy_retrieval_tool.invoke(
        {"query": retrieval_query},
        config={
            "run_name": "policy_retrieval_tool",
            "tags": ["tool", "retrieval"]
        }
    )

    raw_docs = tool_result.get("documents", [])

    retrieved_docs: List[RetrievedDocument] = []

    for doc in raw_docs:

        retrieved_docs.append(
            RetrievedDocument(
                content=doc.get("content"),
                source=doc.get("source"),
                section=doc.get("section"),
                chunk_id=doc.get("chunk_id"),
            )
        )

    # Deduplicate
    retrieved_docs = _deduplicate_documents(retrieved_docs)

    # Filter low relevance chunks
    retrieved_docs = _filter_documents(retrieved_docs)

    reasoning_trace = state.get("reasoning_trace", [])

    reasoning_trace.append(
        f"Retrieved {len(retrieved_docs)} relevant policy document chunks."
    )

    return {
        "retrieved_documents": retrieved_docs,
        "reasoning_trace": reasoning_trace,
    }