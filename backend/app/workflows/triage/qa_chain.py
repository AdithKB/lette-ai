"""Q&A chain — answers property manager questions using KB + triage context."""

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from backend.app.workflows.triage.chain import get_llm


class QAOutput(BaseModel):
    answer: str = Field(description="Direct, helpful answer to the manager's question")
    sources: list[dict] = Field(
        default_factory=list,
        description="List of sources cited, each with 'type' and 'summary'"
    )
    suggested_followups: list[str] = Field(
        default_factory=list,
        description="2-3 natural follow-up questions the manager might ask"
    )


SYSTEM_PROMPT = """\
You are an AI assistant for a property manager at an Irish property management company.
The manager is asking you a question about their operations, properties, or triage queue.

Answer using ONLY the context provided below. Be specific, cite data points, and be actionable.
If the context doesn't contain enough information to fully answer, say what you can and note
what's missing.

Property Knowledge Base:
{kb_context}

Recent Triage Results (most recent first):
{triage_context}

Audit Log Summary:
{audit_context}

Instructions:
- Be concise and direct. Lead with the answer, not caveats.
- Reference specific triage items, property details, or audit entries when relevant.
- Suggest 2-3 follow-up questions the manager might want to ask.
- For each piece of information you use, note the source (knowledge_base, triage_result, or audit_log).\
"""

HUMAN_PROMPT = "{question}"


def build_qa_chain():
    llm = get_llm()
    structured_llm = llm.with_structured_output(QAOutput)
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])
    return prompt | structured_llm


async def run_qa(question: str, kb_context: str, triage_context: str, audit_context: str) -> QAOutput:
    chain = build_qa_chain()
    return await chain.ainvoke({
        "question": question,
        "kb_context": kb_context,
        "triage_context": triage_context,
        "audit_context": audit_context,
    })
