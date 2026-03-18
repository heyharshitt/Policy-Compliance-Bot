from typing import Dict, Any, List, Set
from langsmith import traceable

from policy_compliance_assistant.app.config.state import (
    GraphState,
    RetrievedDocument
)

from policy_compliance_assistant.app.tools.policy_retrieval_tool import (
    policy_retrieval_tool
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


def _normalize(text: str) -> str:
    """
    Normalize text for more robust matching.
    """
    return text.lower().replace("-", " ").replace("_", " ")


def fallback_retrieval_node(state: GraphState) -> Dict[str, Any]:
    """
    Retry retrieval with relaxed constraints (remove metadata filtering).
    """

    retry_count = state.get("retry_count", 0) + 1
    reasoning_trace = state.get("reasoning_trace", [])

    reasoning_trace.append(
        f"Retrying retrieval (attempt {retry_count}) with metadata filtering disabled."
    )

    return {
        "retry_count": retry_count,
        "use_metadata_filter": False,  # 🔥 disable domain filtering on retry
        "reasoning_trace": reasoning_trace,
    }


@traceable(name="retrieval_node", tags=["agent:retrieval"])
def retrieval_node(state: GraphState) -> Dict[str, Any]:
    """
    LangGraph node responsible for retrieving policy documents.

    Steps:
    1. Use retrieval query to call hybrid search
    2. Normalize documents into RetrievedDocument schema
    3. Deduplicate overlapping chunks
    4. Filter low quality chunks
    5. Apply metadata filtering (if enabled)
    6. Handle empty / error cases for graph routing
    """

    use_metadata_filter = state.get("use_metadata_filter", True)
    query_analysis = state.get("query_analysis")
    retry_count = state.get("retry_count", 0)
    reasoning_trace = state.get("reasoning_trace", [])
    retrieval_query = state.get("retrieval_query")

    if not retrieval_query:
        return {
            "retrieved_documents": [],
            "retrieval_status": "empty",
            "retry_count": retry_count,
            "reasoning_trace": reasoning_trace + [
                "No retrieval query provided."
            ],
        }

    # ---- Retrieval Tool Call ----
    try:
        tool_result = policy_retrieval_tool.invoke(
            {"query": retrieval_query},
            config={
                "run_name": "policy_retrieval_tool",
                "tags": ["tool", "retrieval"]
            }
        )
    except Exception as e:
        reasoning_trace.append(f"Retrieval error: {str(e)}")

        return {
            "retrieved_documents": [],
            "retrieval_status": "error",
            "retry_count": retry_count,
            "reasoning_trace": reasoning_trace,
        }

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

    # ---- Deduplicate ----
    retrieved_docs = _deduplicate_documents(retrieved_docs)

    # ---- Quality Filter ----
    retrieved_docs = _filter_documents(retrieved_docs)

    reasoning_trace.append(
        f"Retrieved {len(retrieved_docs)} policy document chunks before metadata filtering."
    )

    # ---- Metadata Filtering ----
    reasoning_trace.append(
        f"Metadata filtering enabled: {use_metadata_filter}"
    )

    if use_metadata_filter and query_analysis and query_analysis.policy_domain:
        domain = query_analysis.policy_domain
        normalized_domain = _normalize(domain)

        filtered_by_domain = [
            doc for doc in retrieved_docs
            if doc.source and normalized_domain in _normalize(doc.source)
        ]

        if filtered_by_domain:
            reasoning_trace.append(
                f"Filtered documents using policy domain: {domain}"
            )
            retrieved_docs = filtered_by_domain
        else:
            reasoning_trace.append(
                f"No documents matched domain '{domain}', keeping broader results."
            )

    # ---- Final Empty Check (CRITICAL POSITION) ----
    if not retrieved_docs:
        reasoning_trace.append("No relevant documents after filtering.")

        return {
            "retrieved_documents": [],
            "retrieval_status": "empty",
            "retry_count": retry_count,
            "reasoning_trace": reasoning_trace,
        }

    # ---- Success ----
    reasoning_trace.append(
        f"Final retrieved documents count: {len(retrieved_docs)}"
    )

    return {
        "retrieved_documents": retrieved_docs,
        "retrieval_status": "success",
        "retry_count": retry_count,
        "reasoning_trace": reasoning_trace,
    }