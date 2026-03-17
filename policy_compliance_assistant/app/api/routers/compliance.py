from fastapi import APIRouter

from policy_compliance_assistant.app.api.schemas import (
    QueryRequest,
    ComplianceResponse
)

from policy_compliance_assistant.app.api.guardrails import validate_query

from policy_compliance_assistant.app.graph.graph import (
    policy_compliance_graph
)


router = APIRouter(prefix="/compliance", tags=["Compliance"])

@router.post("/check", response_model=ComplianceResponse)
def check_compliance(request: QueryRequest):

    # -------------------------------------------------
    # 🛡️ PRE-GRAPH GUARDRAIL CHECK
    # -------------------------------------------------

    is_valid, reason = validate_query(request.query)

    if not is_valid:
        return ComplianceResponse(
            answer=f"⚠️ {reason}",
            citations=None,
            status="BLOCKED"
        )

    # -------------------------------------------------
    # ✅ SAFE → Invoke Graph
    # -------------------------------------------------

    try:

        result = policy_compliance_graph.invoke(
            {
                "user_query": request.query
            }
        )

        final_response = result.get("final_response")

        if not final_response:
            return ComplianceResponse(
                answer="Unable to determine compliance due to internal processing issue.",
                citations=None,
                status="ERROR"
            )

        return ComplianceResponse(
            answer=final_response.answer,
            citations=final_response.citations,
            status="SUCCESS"
        )

    except Exception:

        return ComplianceResponse(
            answer="An unexpected error occurred while processing your request.",
            citations=None,
            status="ERROR"
        )