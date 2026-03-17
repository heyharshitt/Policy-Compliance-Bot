from typing import Dict, Any
from langchain_openai import ChatOpenAI
from policy_compliance_assistant.app.config.state import (
    GraphState,
    QueryAnalysis
)
from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.query import QUERY_PROMPT

# Initialize LLM
llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=0,
).with_config(
    {
        "run_name": "query_understanding_llm",
        "tags": ["agent:query_understanding"]
    }
)

# Use structured output aligned with Pydantic schema
structured_llm = llm.with_structured_output(QueryAnalysis)

def query_understanding_node(state: GraphState) -> Dict[str, Any]:
    """
    LangGraph node for query understanding.

    Reads the user query and produces:
    - structured query analysis
    - optimized retrieval query
    """

    user_query = state["user_query"]

    # Call LLM with structured output
    result: QueryAnalysis = structured_llm.invoke(
        [
            {"role": "system", "content": QUERY_PROMPT},
            {"role": "user", "content": user_query}
        ],
        config={
            "run_name": "query_understanding_node",
            "tags": ["node", "query"]
        }
    )

    # Build reasoning trace
    reasoning_trace = state.get("reasoning_trace", [])
    reasoning_trace.append(
        f"Query classified as intent={result.intent}, domain={result.policy_domain}"
    )

    return {
        "query_analysis": result,
        "retrieval_query": result.rewritten_query,
        "reasoning_trace": reasoning_trace
    }