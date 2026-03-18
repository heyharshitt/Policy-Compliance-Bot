from langsmith import traceable
from policy_compliance_assistant.app.config.state import (
    GraphState,
    FinalResponse,
    PolicyReference
)
from pathlib import Path
from typing import List, Dict, Any


def _format_citations(citations: List[PolicyReference]) -> List[str]:
    """
    Format citations for response output:
    - Show document name only (remove path)
    - Include section if available
    """

    if not citations:
        return []

    seen = set()
    formatted = []

    for ref in citations:
        if not ref.source:
            continue

        file_name = Path(ref.source).name

        if ref.section:
            citation_str = f"{file_name} - Section: {ref.section}"
        else:
            citation_str = file_name

        if citation_str not in seen:
            seen.add(citation_str)
            formatted.append(citation_str)

    return formatted


@traceable(name="response_node", tags=["agent:response"])
def response_node(state: GraphState) -> Dict[str, Any]:
    """
    Final response generation node.

    Handles:
    - Guardrail blocked queries
    - Retrieval failure
    - Compliance-based responses
    """

    reasoning_trace = state.get("reasoning_trace", [])

    guardrail_result = state.get("guardrail_result")
    retrieval_status = state.get("retrieval_status")
    compliance_result = state.get("compliance_result")

    # -------------------------------------------------
    # Guardrail blocked query
    # -------------------------------------------------

    if guardrail_result and not guardrail_result.is_safe:

        answer = (
            "Your query cannot be processed because it violates system safety "
            "or policy usage guidelines."
        )

        if guardrail_result.reason:
            answer += f" Reason: {guardrail_result.reason}"

        reasoning_trace.append("Response generated for blocked query.")

        return {
            "final_response": FinalResponse(
                answer=answer,
                citations=None
            ),
            "reasoning_trace": reasoning_trace
        }

    # -------------------------------------------------
    # Retrieval failure 
    # -------------------------------------------------

    if retrieval_status in ["empty", "error"] and not compliance_result:

        reasoning_trace.append(
            "Retrieval failed. Generating fallback response without policy grounding."
        )

        return {
            "final_response": FinalResponse(
                answer=(
                    "I could not find relevant policy information to answer your question. "
                    "Please try rephrasing your query or provide more specific details."
                ),
                citations=None
            ),
            "reasoning_trace": reasoning_trace
        }

    # -------------------------------------------------
    # Missing compliance result
    # -------------------------------------------------

    if not compliance_result:

        reasoning_trace.append(
            "No compliance result available. Returning fallback response."
        )

        return {
            "final_response": FinalResponse(
                answer="Unable to determine compliance due to missing reasoning results.",
                citations=None
            ),
            "reasoning_trace": reasoning_trace
        }

    # -------------------------------------------------
    # Normal compliance response
    # -------------------------------------------------

    decision = compliance_result.decision
    explanation = compliance_result.explanation
    confidence = compliance_result.confidence_score
    citations = _format_citations(compliance_result.policy_references)

    # Decision formatting

    if decision == "ALLOWED":
        header = "✅ Allowed"

    elif decision == "NOT_ALLOWED":
        header = "❌ Not Allowed"

    elif decision == "CONDITIONALLY_ALLOWED":
        header = "⚠️ Conditionally Allowed"

    else:
        header = "ℹ️ Insufficient Information"

    answer = f"{header}\n\n{explanation}\n\nConfidence Score: {confidence:.2f}"

    reasoning_trace.append(
        f"Final response generated for decision: {decision}"
    )

    return {
        "final_response": FinalResponse(
            answer=answer,  # ✅ FIXED (was explanation before)
            decision=decision,
            confidence_score=confidence,
            citations=citations if citations else None
        ),
        "reasoning_trace": reasoning_trace
    }