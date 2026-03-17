from fastapi import APIRouter, HTTPException

from policy_compliance_assistant.app.api.schemas import (
    QueryRequest,
    ComplianceResponse
)

from policy_compliance_assistant.app.graph.graph import (
    policy_compliance_graph
)


router = APIRouter(prefix="/compliance", tags=["Compliance"])


@router.post("/check", response_model=ComplianceResponse)
def check_compliance(request: QueryRequest):
    """
    Main endpoint to check policy compliance.
    """

    try:

        result = policy_compliance_graph.invoke(
            {
                "user_query": request.query
            }
        )

        final_response = result.get("final_response")

        if not final_response:
            raise HTTPException(
                status_code=500,
                detail="Compliance reasoning failed."
            )

        return ComplianceResponse(
            answer=final_response.answer,
            citations=final_response.citations
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )