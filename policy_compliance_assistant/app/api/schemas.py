from pydantic import BaseModel
from typing import Optional, List


class QueryRequest(BaseModel):
    """
    Incoming user query
    """
    query: str
    debug: Optional[bool] = False


class ComplianceResponse(BaseModel):
    """
    UI-ready response returned to the client
    """

    status: str  # SUCCESS | ERROR | BLOCKED

    # core result
    decision: Optional[str] = None
    confidence_score: Optional[float] = None

    # user-facing summary
    answer: str

    # risk
    risk_level: Optional[str] = None
    risk_summary: Optional[str] = None

    # recommendations
    recommendations: Optional[List[str]] = None
    escalation_required: Optional[bool] = None

    # citations
    citations: Optional[List[str]] = None

    # optional debug
    reasoning_trace: Optional[List[str]] = None