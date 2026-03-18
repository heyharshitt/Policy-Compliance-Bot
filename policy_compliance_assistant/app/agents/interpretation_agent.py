from typing import Dict, Any, List
from langchain_openai import ChatOpenAI

from policy_compliance_assistant.app.config.state import (
    GraphState,
    PolicyInterpretation,
    RetrievedDocument
)

from policy_compliance_assistant.app.config.settings import OPENAI_MODEL
from policy_compliance_assistant.app.agents.prompts.reasoning import (
    INTERPRETATION_SYSTEM_PROMPT
)

llm = ChatOpenAI(model=OPENAI_MODEL, temperature=0)
structured_llm = llm.with_structured_output(PolicyInterpretation)


def _format_documents(docs: List[RetrievedDocument]) -> str:
    """
    Format documents with metadata for better grounding.
    """

    formatted = []

    for i, doc in enumerate(docs):
        source = doc.source or "Unknown Source"
        section = doc.section or "Unknown Section"

        formatted.append(
            f"[Document {i+1}]\n"
            f"Source: {source}\n"
            f"Section: {section}\n"
            f"Content:\n{doc.content}"
        )

    return "\n\n---\n\n".join(formatted)

def interpretation_node(state: GraphState) -> Dict[str, Any]:
    """
    Extract structured, decision-ready policy interpretation.
    """

    docs = state.get("retrieved_documents", [])
    reasoning_trace = state.get("reasoning_trace", [])

    if not docs:
        reasoning_trace.append("No documents available for interpretation.")

        return {
            "policy_interpretation": None,
            "reasoning_trace": reasoning_trace
        }

    context = _format_documents(docs)

    reasoning_trace.append(
        f"Formatting {len(docs)} documents for structured interpretation."
    )

    try:
        result = structured_llm.invoke([
            {"role": "system", "content": INTERPRETATION_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Extract structured policy interpretation from the following documents:\n\n"
                    f"{context}"
                )
            }
        ])

    except Exception as e:
        reasoning_trace.append(f"Interpretation error: {str(e)}")

        return {
            "policy_interpretation": None,
            "reasoning_trace": reasoning_trace
        }

    reasoning_trace.append("Structured policy interpretation completed.")

    return {
        "policy_interpretation": result,
        "reasoning_trace": reasoning_trace
    }