"""SP-A1: Sender & Role Resolution node.

Classifies the sender of a thread's messages into a typed SenderClassification
using a structured LLM call. The LLM is injected via the module-level
`_classify_sender` function so tests can patch it without touching the graph.
"""

from backend.app.core.llm import build_llm
from backend.app.schemas.workflow.triage import SenderClassification


def _classify_sender(messages: list[str]) -> SenderClassification:
    """Call the LLM and return a typed SenderClassification.

    Isolated into a named function so tests can patch it at the module boundary.
    """
    llm = build_llm()
    structured_llm = llm.with_structured_output(SenderClassification)

    prompt = (
        "You are a property management AI assistant.\n"
        "Analyse the following messages and classify the sender:\n\n"
        + "\n---\n".join(messages)
    )
    return structured_llm.invoke(prompt)


def resolve_sender(state: dict) -> dict:
    """LangGraph node: classify the sender and update workflow state."""
    classification = _classify_sender(state["messages"])
    return {**state, "sender": classification}
