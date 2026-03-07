"""Lightweight LLM classifier — triage vs question."""

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from backend.app.workflows.triage.chain import get_llm


class ClassificationOutput(BaseModel):
    mode: str  # "triage" or "question"
    reasoning: str


SYSTEM_PROMPT = """\
You are a message classifier for a property management inbox system.

Determine if the input is:
- "triage": An inbound message FROM a tenant, landlord, contractor, prospect, or regulator
  that needs to be triaged (maintenance requests, complaints, legal notices, payment issues,
  questions about the property like WiFi passwords, bin collection, etc.)
- "question": A question FROM the property manager/operator ABOUT their data, portfolio,
  triage queue, or operations (e.g. "what are the next steps?", "summarize critical issues",
  "how many open items do we have?", "what should I prioritize today?")

Key signals for "question" (property manager asking):
- Asks about summaries, priorities, next steps, status, or workload
- References "my" properties, "our" issues, or operational questions
- Asks for analysis or recommendations about the portfolio
- Meta-questions about the triage queue itself

Key signals for "triage" (inbound message to classify):
- Reports a problem, makes a request, or asks about property details (WiFi, bins, lease)
- Contains tenant/sender identity clues (name, unit number, role)
- Legal notices, complaints, payment issues
- Any message that sounds like it was sent BY a resident/contractor/regulator

When in doubt, classify as "triage" — it is the more common case.\
"""

HUMAN_PROMPT = "Classify this input:\n\n{message}"


def build_classifier_chain():
    llm = get_llm()
    structured_llm = llm.with_structured_output(ClassificationOutput)
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])
    return prompt | structured_llm


async def classify_message(message: str) -> ClassificationOutput:
    chain = build_classifier_chain()
    return await chain.ainvoke({"message": message})
