from typing import Dict, Any, List

from policy_compliance_assistant.app.config.state import (
    ComplianceResult,
    RiskAssessment,
    RecommendationResult,
    FinalResponse
)


def _format_citations(policy_refs) -> List[str]:
    if not policy_refs:
        return []

    formatted = []
    for ref in policy_refs:
        if ref.section:
            formatted.append(f"{ref.source} - {ref.section}")
        else:
            formatted.append(ref.source)

    return list(dict.fromkeys(formatted))


def format_graph_response(result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert LangGraph output → UI-ready API response
    """

    final_response: FinalResponse = result.get("final_response")
    compliance: ComplianceResult = result.get("compliance_result")
    risk: RiskAssessment = result.get("risk_assessment")
    recommendation: RecommendationResult = result.get("recommendation_result")
    reasoning_trace = result.get("reasoning_trace")

    # -------------------------------------------------
    # Base response
    # -------------------------------------------------

    response = {
        "status": "SUCCESS",
        "answer": final_response.answer if final_response else "No response generated.",
    }

    # -------------------------------------------------
    # Compliance
    # -------------------------------------------------

    if compliance:
        response["decision"] = compliance.decision
        response["confidence_score"] = compliance.confidence_score
        response["citations"] = _format_citations(compliance.policy_references)

    else:
        response["citations"] = []

    # -------------------------------------------------
    # Risk
    # -------------------------------------------------

    if risk:
        response["risk_level"] = risk.risk_level
        response["risk_summary"] = risk.risk_summary

    # -------------------------------------------------
    # Recommendations
    # -------------------------------------------------

    if recommendation:
        response["recommendations"] = recommendation.recommendations
        response["escalation_required"] = recommendation.escalation_required

    # -------------------------------------------------
    # Debug (optional exposure)
    # -------------------------------------------------

    if reasoning_trace:
        response["reasoning_trace"] = reasoning_trace

    return response