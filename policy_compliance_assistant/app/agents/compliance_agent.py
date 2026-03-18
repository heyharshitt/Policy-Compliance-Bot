from typing import Dict, Any, List
import os

from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    ComplianceResult,
    RetrievedDocument,
    PolicyReference
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.reasoning import (
    COMPLIANCE_SYSTEM_PROMPT
)


llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=0,
).with_config(
    {
        "run_name": "reasoning_llm",
        "tags": ["agent:reasoning"]
    }
)

structured_llm = llm.with_structured_output(ComplianceResult)

def _clean_source(source: str) -> str:
    import os
    filename = os.path.basename(source)
    name, _ = os.path.splitext(filename)
    return name

def _format_interpretation(interp, retrieved_docs) -> str:
    """
    Convert structured interpretation into LLM-readable format
    WITH explicit citation grounding.
    """

    parts = []

    # -----------------------------------
    # Attach source mapping (IMPORTANT)
    # -----------------------------------
    source_map = {}
    for doc in retrieved_docs:
        if doc.chunk_id:
            source_map[doc.chunk_id] = {
                "source": _clean_source(doc.source) if doc.source else "Unknown",
                "section": doc.section or "Unknown"
            }

    # -----------------------------------
    # Clauses (if present)
    # -----------------------------------
    if getattr(interp, "clauses", None):
        parts.append("Clauses:")
        for c in interp.clauses:
            src = source_map.get(getattr(c, "chunk_id", None), {})
            parts.append(
                f"- ({c.type}) {c.text} "
                f"[Source: {src.get('source', 'Unknown')}, Section: {src.get('section', 'Unknown')}]"
            )

    # -----------------------------------
    # Obligations
    # -----------------------------------
    if getattr(interp, "obligations", None):
        parts.append("\nObligations:")
        for o in interp.obligations:
            parts.append(f"- {o}")

    # -----------------------------------
    # Prohibitions
    # -----------------------------------
    if getattr(interp, "prohibitions", None):
        parts.append("\nProhibitions:")
        for p in interp.prohibitions:
            parts.append(f"- {p}")

    # -----------------------------------
    # Conditions / Exceptions / Ambiguities
    # -----------------------------------
    if getattr(interp, "conditions", None):
        parts.append("\nConditions:")
        for cond in interp.conditions:
            parts.append(f"- {cond}")

    if getattr(interp, "exceptions", None):
        parts.append("\nExceptions:")
        for ex in interp.exceptions:
            parts.append(f"- {ex}")

    if getattr(interp, "ambiguities", None):
        parts.append("\nAmbiguities:")
        for amb in interp.ambiguities:
            parts.append(f"- {amb}")

    return "\n".join(parts)

def compliance_node(state: GraphState) -> Dict[str, Any]:
    """
    Compliance decision node based on structured policy interpretation.
    Citations are preserved from retrieved_documents.
    """

    user_query = state["user_query"]
    policy_interpretation = state.get("policy_interpretation")
    reasoning_trace = state.get("reasoning_trace", [])
    retrieved_docs: List[RetrievedDocument] = state.get("retrieved_documents", [])

    # -------------------------------------------------
    # No interpretation → cannot decide
    # -------------------------------------------------
    if not policy_interpretation:
        updated_trace = reasoning_trace + [
            "No policy interpretation available. Cannot perform compliance reasoning."
        ]
        return {
            "compliance_result": ComplianceResult(
                decision="INSUFFICIENT_INFORMATION",
                explanation="No relevant policy interpretation available.",
                policy_references=[],
                confidence_score=0.0
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Format interpretation for LLM
    # -------------------------------------------------
    context = _format_interpretation(policy_interpretation, retrieved_docs)

    reasoning_input = f"""
User Query:
{user_query}

Policy Interpretation:
{context}
"""

    # -------------------------------------------------
    # LLM Invocation
    # -------------------------------------------------
    try:
        result: ComplianceResult = structured_llm.invoke(
            [
                {"role": "system", "content": COMPLIANCE_SYSTEM_PROMPT},
                {"role": "user", "content": reasoning_input},
            ],
            config={
                "run_name": "reasoning_node",
                "tags": ["node", "reasoning"]
            }
        )

    except Exception as e:
        updated_trace = reasoning_trace + [
            f"Compliance reasoning error: {str(e)}"
        ]
        return {
            "compliance_result": ComplianceResult(
                decision="INSUFFICIENT_INFORMATION",
                explanation="Error occurred during compliance evaluation.",
                policy_references=[],
                confidence_score=0.0
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Preserve citations from retrieved_documents
    # Strip 'raw_data/' and '.docx' from source
    # -------------------------------------------------
    policy_refs: List[PolicyReference] = []
    for doc in retrieved_docs:
        if doc.source:
            filename = os.path.basename(doc.source)  # remove path
            name, _ext = os.path.splitext(filename)  # remove extension
            policy_refs.append(PolicyReference(source=name, section=doc.section))

    # -------------------------------------------------
    # Update result with preserved citations
    # -------------------------------------------------
    result.policy_references = policy_refs

    updated_trace = reasoning_trace + [
        f"Compliance decision: {result.decision} (confidence={result.confidence_score})"
    ]

    return {
        "compliance_result": result,
        "reasoning_trace": updated_trace
    }