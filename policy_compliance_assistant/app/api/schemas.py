from pydantic import BaseModel
from typing import Optional, List


class QueryRequest(BaseModel):
    """
    Incoming user query
    """

    query: str


class ComplianceResponse(BaseModel):
    """
    API response returned to the client
    """

    answer: str
    citations: Optional[List[str]] = None
    status: str