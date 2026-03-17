from typing import Dict, Any, List

from policy_compliance_assistant.app.config.state import (
    GraphState,
    FinalResponse
)


def _format_citations(citations: List[str]) -> List[str]:
    """
    Normalize citations for response output.
    """

    if not citations:
        return []

    unique = list(dict.fromkeys(citations))

    return unique


def response_node(state: GraphState) -> Dict[str, Any]:
    """
    Final response generation node.

    Converts compliance results into a user-facing response.
    """

    reasoning_trace = state.get("reasoning_trace", [])

    guardrail_result = state.get("guardrail_result")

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
    # Compliance result
    # -------------------------------------------------

    compliance_result = state.get("compliance_result")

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

    decision = compliance_result.decision
    explanation = compliance_result.explanation
    confidence = compliance_result.confidence_score
    citations = _format_citations(compliance_result.policy_references)

    # -------------------------------------------------
    # Decision formatting
    # -------------------------------------------------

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
            answer=answer,
            citations=citations if citations else None
        ),
        "reasoning_trace": reasoning_trace
    }