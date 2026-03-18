from typing import Dict, Any
from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    RecommendationResult
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.reasoning import (
    RECOMMENDATION_SYSTEM_PROMPT
)

llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
structured_llm = llm.with_structured_output(RecommendationResult)

def _format_recommendation_input(compliance_result, risk_assessment, interpretation) -> str:
    parts = []

    parts.append(f"Decision: {compliance_result.decision}")
    parts.append(f"Explanation: {compliance_result.explanation}")

    if risk_assessment:
        parts.append(f"Risk Level: {risk_assessment.risk_level}")
        parts.append(f"Risk Summary: {risk_assessment.risk_summary}")

    if interpretation:
        if getattr(interpretation, "conditions", None):
            parts.append("\nConditions:")
            for c in interpretation.conditions:
                parts.append(f"- {c}")

        if getattr(interpretation, "obligations", None):
            parts.append("\nObligations:")
            for o in interpretation.obligations:
                parts.append(f"- {o}")

    return "\n".join(parts)

def recommendation_node(state: GraphState) -> Dict[str, Any]:
    """
    Recommendation node.

    Converts compliance decision + risk into actionable guidance.
    """

    compliance_result = state.get("compliance_result")
    risk_assessment = state.get("risk_assessment")
    interpretation = state.get("policy_interpretation")
    reasoning_trace = state.get("reasoning_trace", [])

    # -------------------------------------------------
    # Guard: No compliance result
    # -------------------------------------------------

    if not compliance_result:

        updated_trace = reasoning_trace + [
            "No compliance result available. Skipping recommendations."
        ]

        return {
            "recommendation_result": None,
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Deterministic Overrides (🔥 critical)
    # -------------------------------------------------

    if compliance_result.decision == "NOT_ALLOWED":

        updated_trace = reasoning_trace + [
            "Recommendations: Blocking action due to NOT_ALLOWED decision."
        ]

        return {
            "recommendation_result": RecommendationResult(
                recommendations=[
                    "Do not proceed with the requested action.",
                    "Review relevant policy guidelines to understand the restriction.",
                    "Consider alternative approaches that comply with policy.",
                    "Consult compliance or legal team if unsure."
                ],
                escalation_required=True
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Build input
    # -------------------------------------------------

    recommendation_input = _format_recommendation_input(
        compliance_result,
        risk_assessment,
        interpretation
    )

    # -------------------------------------------------
    # LLM Invocation
    # -------------------------------------------------

    try:
        result = structured_llm.invoke([
            {"role": "system", "content": RECOMMENDATION_SYSTEM_PROMPT},
            {"role": "user", "content": recommendation_input}
        ])

    except Exception as e:

        updated_trace = reasoning_trace + [
            f"Recommendation error: {str(e)}"
        ]

        return {
            "recommendation_result": RecommendationResult(
                recommendations=[
                    "Unable to generate recommendations due to a system error.",
                    "Consult a compliance officer before proceeding."
                ],
                escalation_required=True
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Trace
    # -------------------------------------------------

    updated_trace = reasoning_trace + [
        f"Generated {len(result.recommendations)} recommendations"
    ]

    return {
        "recommendation_result": result,
        "reasoning_trace": updated_trace
    }