from typing import List, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field


# ----------------------------
# Query Understanding Output
# ----------------------------

class QueryAnalysis(BaseModel):
    """
    Structured output from Query Understanding Agent
    """

    intent: str = Field(
        description="Intent of the user query (policy_lookup, compliance_check, policy_explanation)"
    )

    policy_domain: Optional[str] = Field(
        default=None,
        description="Relevant policy domain such as hr_policy, cybersecurity_policy, data_governance"
    )

    rewritten_query: str = Field(
        description="Optimized query for retrieval"
    )

# ----------------------------
# Guardrails Schema
# ----------------------------
class GuardrailResult(BaseModel):
    """
    Result of guardrail safety checks
    """

    is_safe: bool = Field(
        description="Whether the query passed safety checks"
    )

    reason: Optional[str] = Field(
        default=None,
        description="Reason for blocking the query"
    )

# ----------------------------
# Retrieved Document Schema
# ----------------------------

class RetrievedDocument(BaseModel):
    """
    Represents one retrieved policy chunk
    """

    content: str
    source: Optional[str]
    section: Optional[str]
    chunk_id: Optional[str]

# ----------------------------
# Compliance Reasoning Output
# ----------------------------

class PolicyReference(BaseModel):
    """
    Represents a cited policy document and optional section/subsection
    """
    source: str
    section: Optional[str] = None

class ComplianceResult(BaseModel):
    """
    Output of the Compliance Reasoning Agent
    """

    decision: str = Field(
        description="Compliance decision (ALLOWED, NOT_ALLOWED, CONDITIONALLY_ALLOWED, INSUFFICIENT_INFORMATION)"
    )

    explanation: str = Field(
        description="Explanation of the compliance decision"
    )

    # Changed from List[str] -> List[PolicyReference]
    policy_references: List[PolicyReference] = Field(
        description="List of cited policy documents and sections"
    )

    confidence_score: float = Field(
        description="Confidence score of the compliance reasoning"
    )



# ----------------------------
# Policy Interpretation Output
# ----------------------------

class PolicyInterpretation(BaseModel):
    """
    Extracted meaning from retrieved policies relevant to the query
    """

    key_points: List[str] = Field(
        description="Key policy rules relevant to the query"
    )

    obligations: List[str] = Field(
        description="What the user must do according to policy"
    )

    prohibitions: List[str] = Field(
        description="What is explicitly not allowed"
    )


# ----------------------------
# Risk Assessment Output
# ----------------------------

class RiskAssessment(BaseModel):
    """
    Evaluates severity of potential compliance violation
    """

    risk_level: str = Field(
        description="LOW, MEDIUM, HIGH"
    )

    risk_summary: str = Field(
        description="Explanation of potential risk"
    )


# ----------------------------
# Recommendation Output
# ----------------------------

class RecommendationResult(BaseModel):
    """
    Suggested actions for compliance
    """

    recommendations: List[str] = Field(
        description="List of recommended compliant actions"
    )

    escalation_required: bool = Field(
        description="Whether issue should be escalated"
    )


# ----------------------------
# Final Response Schema
# ----------------------------

class FinalResponse(BaseModel):
    """
    Final answer returned to the user
    """
    answer: str
    decision: Optional[str] = None
    confidence_score: Optional[float] = None
    citations: Optional[List[str]] = []  


# ----------------------------
# LangGraph Shared State
# ----------------------------

class GraphState(TypedDict):
    """
    Shared state passed between LangGraph nodes
    """

    # user input
    user_query: str

    # query understanding
    query_analysis: Optional[QueryAnalysis]

    # retrieval query used for search
    retrieval_query: Optional[str]

    # guardrail result
    guardrail_result: Optional[GuardrailResult]

    # retrieved policy documents
    retrieved_documents: Optional[List[RetrievedDocument]]

    # compliance reasoning output
    compliance_result: Optional[ComplianceResult]

    # final response
    final_response: Optional[FinalResponse]

    # optional reasoning trace
    reasoning_trace: Optional[List[str]]

    # # evaluation results
    # evaluation_result: Optional[dict]

    # interpretation output
    policy_interpretation: Optional[PolicyInterpretation]

    # risk assessment
    risk_assessment: Optional[RiskAssessment]

    # recommendations
    recommendation_result: Optional[RecommendationResult]
    # control flow
    retrieval_status: Optional[str]  # "success" | "empty" | "error"
    retry_count: Optional[int]

    use_metadata_filter: Optional[bool]