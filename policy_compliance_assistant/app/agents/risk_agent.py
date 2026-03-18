from typing import Dict, Any
from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    RiskAssessment
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.reasoning import (
    RISK_SYSTEM_PROMPT
)

llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
structured_llm = llm.with_structured_output(RiskAssessment)

def _format_risk_input(compliance_result, interpretation) -> str:
    parts = []

    parts.append(f"Decision: {compliance_result.decision}")
    parts.append(f"Explanation: {compliance_result.explanation}")

    if interpretation:
        if getattr(interpretation, "conditions", None):
            parts.append("\nConditions:")
            for c in interpretation.conditions:
                parts.append(f"- {c}")

        if getattr(interpretation, "ambiguities", None):
            parts.append("\nAmbiguities:")
            for a in interpretation.ambiguities:
                parts.append(f"- {a}")

    return "\n".join(parts)

def risk_node(state: GraphState) -> Dict[str, Any]:
    """
    Risk assessment node.

    Produces decision-aware, policy-grounded risk evaluation.
    """

    compliance_result = state.get("compliance_result")
    interpretation = state.get("policy_interpretation")
    reasoning_trace = state.get("reasoning_trace", [])

    # -------------------------------------------------
    # No compliance → no risk
    # -------------------------------------------------

    if not compliance_result:

        updated_trace = reasoning_trace + [
            "No compliance result available. Skipping risk assessment."
        ]

        return {
            "risk_assessment": None,
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Deterministic baseline (🔥 important)
    # -------------------------------------------------

    if compliance_result.decision == "NOT_ALLOWED":

        updated_trace = reasoning_trace + [
            "Risk set to HIGH due to NOT_ALLOWED decision."
        ]

        return {
            "risk_assessment": RiskAssessment(
                risk_level="HIGH",
                risk_summary="The action violates policy and may lead to compliance or security consequences."
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Build input for LLM
    # -------------------------------------------------

    risk_input = _format_risk_input(compliance_result, interpretation)

    # -------------------------------------------------
    # LLM Invocation
    # -------------------------------------------------

    try:
        result = structured_llm.invoke([
            {"role": "system", "content": RISK_SYSTEM_PROMPT},
            {"role": "user", "content": risk_input}
        ])

    except Exception as e:

        updated_trace = reasoning_trace + [
            f"Risk assessment error: {str(e)}"
        ]

        return {
            "risk_assessment": RiskAssessment(
                risk_level="MEDIUM",
                risk_summary="Unable to fully assess risk due to system error."
            ),
            "reasoning_trace": updated_trace
        }

    # -------------------------------------------------
    # Trace
    # -------------------------------------------------

    updated_trace = reasoning_trace + [
        f"Risk assessed as {result.risk_level}"
    ]

    return {
        "risk_assessment": result,
        "reasoning_trace": updated_trace
    }