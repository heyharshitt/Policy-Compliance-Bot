from fastapi import FastAPI

from policy_compliance_assistant.app.api.routers import (
    health,
    compliance
)


def create_app() -> FastAPI:
    """
    Create FastAPI application.
    """

    app = FastAPI(
        title="AI Policy Compliance Assistant",
        description="Enterprise policy compliance reasoning system powered by LangGraph",
        version="1.0.0"
    )

    # Register routers
    app.include_router(health.router)
    app.include_router(compliance.router)

    return app


app = create_app()