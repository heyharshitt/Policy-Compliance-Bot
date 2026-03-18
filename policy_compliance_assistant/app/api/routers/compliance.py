from fastapi import APIRouter

from policy_compliance_assistant.app.api.schemas import (
    QueryRequest,
    ComplianceResponse
)

from policy_compliance_assistant.app.api.guardrails import validate_query

from policy_compliance_assistant.app.graph.graph import (
    policy_compliance_graph
)

from policy_compliance_assistant.app.api.formatter import (
    format_graph_response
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
            status="BLOCKED",
            answer=f"⚠️ {reason}",
            citations=None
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

        formatted = format_graph_response(result)

        # -------------------------------------------
        # 🔍 Debug Toggle
        # -------------------------------------------

        if not request.debug:
            formatted.pop("reasoning_trace", None)

        return ComplianceResponse(**formatted)

    except Exception as e:

        return ComplianceResponse(
            status="ERROR",
            answer="An unexpected error occurred while processing your request.",
            citations=None
        )