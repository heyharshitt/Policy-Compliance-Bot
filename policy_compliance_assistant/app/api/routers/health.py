from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "ok",
        "service": "policy-compliance-assistant"
    }