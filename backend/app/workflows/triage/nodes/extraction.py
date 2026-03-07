"""SP-A2: Intent & Structured Extraction node.

Extracts message intent, topic, entities, dates, amounts, and evidence snippets
using a structured LLM call. The private `_extract_structured_data` function
is the patch point for tests.
"""

from backend.app.core.llm import build_llm
from backend.app.schemas.workflow.triage import SenderClassification, StructuredExtraction


def _extract_structured_data(
    messages: list[str],
    sender: SenderClassification,
) -> StructuredExtraction:
    """Call the LLM and return a typed StructuredExtraction."""
    llm = build_llm()
    structured_llm = llm.with_structured_output(StructuredExtraction)

    sender_context = f"Sender: {sender.actor_type.value} (confidence {sender.confidence_score:.0%})"
    prompt = (
        "You are a property management AI assistant.\n"
        f"{sender_context}\n\n"
        "Extract structured information from the following messages:\n\n"
        + "\n---\n".join(messages)
    )
    return structured_llm.invoke(prompt)


def extract_intent(state: dict) -> dict:
    """LangGraph node: extract intent and structured fields, update state."""
    extraction = _extract_structured_data(state["messages"], state["sender"])
    return {**state, "extraction": extraction}
