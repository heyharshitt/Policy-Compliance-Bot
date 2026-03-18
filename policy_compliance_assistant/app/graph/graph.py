from langgraph.graph import StateGraph, END

from policy_compliance_assistant.app.config.state import GraphState

from policy_compliance_assistant.app.agents.query_agent import query_understanding_node
from policy_compliance_assistant.app.agents.retrieval_agent import (
    retrieval_node,
    fallback_retrieval_node
)
from policy_compliance_assistant.app.agents.guardrails_agent import guardrail_node
from policy_compliance_assistant.app.agents.compliance_agent import compliance_node
from policy_compliance_assistant.app.agents.response_agent import response_node
from policy_compliance_assistant.app.agents.interpretation_agent import interpretation_node
from policy_compliance_assistant.app.agents.risk_agent import risk_node
from policy_compliance_assistant.app.agents.recommendation_agent import recommendation_node


# -------------------------------
# Routers
# -------------------------------

def retrieval_router(state: GraphState):
    """
    Controls retrieval retry + failure routing.
    """

    status = state.get("retrieval_status")
    retry_count = state.get("retry_count", 0)
    reasoning_trace = state.get("reasoning_trace", [])

    # Defensive: missing status
    if not status:
        reasoning_trace.append("Missing retrieval status. Failing safely.")
        return "fail"

    if status == "success":
        return "success"

    if status in ["empty", "error"]:
        if retry_count < 2:
            reasoning_trace.append(
                f"Retrieval {status}. Triggering retry attempt {retry_count + 1}."
            )
            return "retry"

        reasoning_trace.append(
            f"Retrieval failed after {retry_count} attempts. Skipping downstream processing."
        )
        return "fail"

    # Unknown state safety
    reasoning_trace.append(f"Unknown retrieval status '{status}'. Failing safely.")
    return "fail"


def guardrail_router(state: GraphState):
    """
    Decide next step based on guardrail result.
    """

    guardrail_result = state.get("guardrail_result")
    reasoning_trace = state.get("reasoning_trace", [])

    # Defensive: missing guardrail result
    if not guardrail_result:
        reasoning_trace.append("Guardrail result missing. Defaulting to safe path.")
        return "safe"

    if not guardrail_result.is_safe:
        reasoning_trace.append("Query blocked by guardrails.")
        return "blocked"

    return "safe"


# -------------------------------
# Workflow Builder
# -------------------------------

def build_workflow():
    """
    Build LangGraph workflow for Policy Compliance Assistant
    """

    workflow = StateGraph(GraphState)

    # Nodes
    workflow.add_node("query_understanding", query_understanding_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("fallback_retrieval", fallback_retrieval_node)
    workflow.add_node("guardrails", guardrail_node)
    workflow.add_node("interpretation", interpretation_node)
    workflow.add_node("compliance", compliance_node)
    workflow.add_node("risk", risk_node)
    workflow.add_node("recommendation", recommendation_node)
    workflow.add_node("response", response_node)

    # Entry
    workflow.set_entry_point("query_understanding")

    # Flow
    workflow.add_edge("query_understanding", "guardrails")

    workflow.add_conditional_edges(
        "guardrails",
        guardrail_router,
        {
            "safe": "retrieval",
            "blocked": "response"
        }
    )

    workflow.add_conditional_edges(
        "retrieval",
        retrieval_router,
        {
            "success": "interpretation",
            "retry": "fallback_retrieval",
            "fail": "response"
        }
    )

    # Retry loop
    workflow.add_edge("fallback_retrieval", "retrieval")

    # Main pipeline
    workflow.add_edge("interpretation", "compliance")
    workflow.add_edge("compliance", "risk")
    workflow.add_edge("risk", "recommendation")
    workflow.add_edge("recommendation", "response")

    # Exit
    workflow.add_edge("response", END)

    # Compile
    app = workflow.compile().with_config(
        {
            "run_name": "policy_compliance_graph",
            "tags": ["langgraph", "policy-compliance"]
        }
    )

    return app


# Singleton instance
policy_compliance_graph = build_workflow()