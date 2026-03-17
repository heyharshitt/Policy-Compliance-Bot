from typing import Dict, Any

from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    GuardrailResult
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.guardrails import GUARDRAIL_PROMPT


llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=0,
).with_config(
    {
        "run_name": "guardrails_llm",
        "tags": ["agent:guardrails"]
    }
)

structured_llm = llm.with_structured_output(GuardrailResult)


def guardrail_node(state: GraphState) -> Dict[str, Any]:
    """
    Guardrail node that checks if a query is safe before retrieval.
    """

    user_query = state["user_query"]

    query_analysis = state.get("query_analysis")

    context = f"""
    User Query:
    {user_query}

    Query Analysis:
    Intent: {query_analysis.intent if query_analysis else "unknown"}
    Policy Domain: {query_analysis.policy_domain if query_analysis else "unknown"}
    """

    result: GuardrailResult = structured_llm.invoke(
        [
            {"role": "system", "content": GUARDRAIL_PROMPT},
            {"role": "user", "content": context},
        ],
        config={
            "run_name": "guardrails_node",
            "tags": ["node", "guardrails"]
        }
    )

    reasoning_trace = state.get("reasoning_trace", [])

    if result.is_safe:
        reasoning_trace.append("Guardrail check passed.")
    else:
        reasoning_trace.append(
            f"Guardrail blocked query: {result.reason}"
        )

    return {
        "guardrail_result": result,
        "reasoning_trace": reasoning_trace
    }