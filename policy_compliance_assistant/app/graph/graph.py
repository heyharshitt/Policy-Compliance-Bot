from langgraph.graph import StateGraph, END

from policy_compliance_assistant.app.config.state import GraphState

from policy_compliance_assistant.app.agents.query_agent import query_understanding_node
from policy_compliance_assistant.app.agents.retrieval_agent import retrieval_node
from policy_compliance_assistant.app.agents.guardrails_agent import guardrail_node
from policy_compliance_assistant.app.agents.reasoning_agent import reasoning_node
from policy_compliance_assistant.app.agents.response_agent import response_node

def guardrail_router(state: GraphState):
    """
    Decide next step based on guardrail result.
    """

    guardrail_result = state.get("guardrail_result")

    if guardrail_result and not guardrail_result.is_safe:
        return "blocked"

    return "safe"

def build_workflow():
    """
    Build LangGraph workflow for Policy Compliance Assistant
    """

    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node("query_understanding", query_understanding_node)
    workflow.add_node("retrieval", retrieval_node)
    workflow.add_node("guardrails", guardrail_node)
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("response", response_node)

    # Define entry point
    workflow.set_entry_point("query_understanding")

    # Define edges
    workflow.add_edge("query_understanding", "guardrails")
    workflow.add_conditional_edges(
        "guardrails",
        guardrail_router,
        {
            "safe": "retrieval",
            "blocked": "response"
        }
    )    
    workflow.add_edge("retrieval", "reasoning")
    workflow.add_edge("reasoning", "response")
    workflow.add_edge("response", END)

    # Compile graph
    app = workflow.compile().with_config(
        {
            "run_name": "policy_compliance_graph",
            "tags": ["langgraph", "policy-compliance"]
        }
    )

    return app


# Create compiled graph instance
policy_compliance_graph = build_workflow()