from typing import Dict, Any, List

from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    ComplianceResult,
    RetrievedDocument
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.reasoning import (
    REASONING_SYSTEM_PROMPT
)


llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=0,
).with_config(
    {
        "run_name": "reasoning_llm",
        "tags": ["agent:reasoning"]
    }
)

structured_llm = llm.with_structured_output(ComplianceResult)


def _format_documents(docs: List[RetrievedDocument]) -> str:
    """
    Convert retrieved documents into a readable context block for the LLM.
    """

    formatted_docs = []

    for i, doc in enumerate(docs, start=1):

        source = doc.source if doc.source else "Unknown Source"
        section = doc.section if doc.section else "Unknown Section"

        formatted_docs.append(
            f"""
Document {i}
Source: {source}
Section: {section}

Content:
{doc.content}
"""
        )

    return "\n".join(formatted_docs)


def reasoning_node(state: GraphState) -> Dict[str, Any]:
    """
    Compliance reasoning node.

    Uses retrieved policy documents to determine
    whether the user's request complies with company policy.
    """

    user_query = state["user_query"]

    retrieved_docs = state.get("retrieved_documents", [])

    if not retrieved_docs:

        reasoning_trace = state.get("reasoning_trace", [])

        reasoning_trace.append(
            "No policy documents retrieved. Unable to perform compliance reasoning."
        )

        return {
            "compliance_result": ComplianceResult(
                decision="INSUFFICIENT_INFORMATION",
                explanation="No relevant policy documents were retrieved.",
                policy_references=[],
                confidence_score=0.0
            ),
            "reasoning_trace": reasoning_trace
        }

    context = _format_documents(retrieved_docs)

    reasoning_input = f"""
    User Query:
    {user_query}

    Retrieved Policy Documents:
    {context}
    """

    result: ComplianceResult = structured_llm.invoke(
        [
            {"role": "system", "content": REASONING_SYSTEM_PROMPT},
            {"role": "user", "content": reasoning_input},
        ],
        config={
            "run_name": "reasoning_node",
            "tags": ["node", "reasoning"]
        }
    )

    reasoning_trace = state.get("reasoning_trace", [])

    reasoning_trace.append(
        f"Compliance decision: {result.decision} (confidence={result.confidence_score})"
    )

    return {
        "compliance_result": result,
        "reasoning_trace": reasoning_trace
    }