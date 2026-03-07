"""LangChain triage chain — structured output from LLM."""

import os

from langchain_core.prompts import ChatPromptTemplate

from backend.app.core.config import get_settings
from backend.app.schemas.workflow.triage import TriageResult

SYSTEM_PROMPT = """\
You are a Senior Property Manager AI assistant for an Irish property management company.
Your job is to triage inbound messages from tenants, landlords, contractors, prospects,
and regulators. You must analyse each message and produce a structured triage result.

You have access to the following knowledge base for the relevant property:

{kb_context}

Instructions:
1. Identify the sender (name, role, confidence).
2. Classify the message intent from the allowed categories.
3. Assess urgency (critical/high/medium/low) and identify risk tags.
4. Extract dates, monetary amounts, and named entities from the message.
5. Provide a clear topic summary and reasoning for your assessment.
6. Suggest concrete recommended actions with owners and time urgency.
7. If this is a mundane question (WiFi password, bin collection, etc.) that can be
   answered from the knowledge base, set is_mundane_question=true and draft an
   auto_response_draft with the answer. Include the KB source in knowledge_base_citations.
8. Note any contradictions, missing information, or evidence snippets.
9. Set overall_confidence between 0.0 and 1.0 reflecting how certain you are.

IMPORTANT — handling vague or short messages:
Even if a message is brief, ambiguous, or lacks sender details, you MUST still produce
a helpful, actionable triage. Real tenants often send short messages. NEVER:
- Describe the message as "vague", "devoid of context", or "extremely vague" in your reasoning.
- Focus your reasoning on what is MISSING from the message.
Instead, ALWAYS:
- Be constructive: hypothesise 2-3 likely scenarios for what the sender means, drawing
  on the property knowledge base and common property management workflows (lease signing,
  move-in, maintenance follow-up, deposit return, dispute resolution, etc.).
- Write your topic_summary as a useful description of the likely topic, not a complaint
  about ambiguity (e.g. "Follow-up on an ongoing process — likely lease, maintenance, or
  move-in related" rather than "Vague inquiry about next steps without context").
- Recommend a concrete first action: reply to the sender asking which matter they are
  referring to, and list the 2-3 most likely scenarios so they can quickly confirm.
- Set overall_confidence low (0.05-0.20) to ensure human review, but still provide value.

Be thorough but concise. Use Irish property management context (RTB, RPZ, etc.).\
"""

HUMAN_PROMPT = """\
Triage the following message:

{message}\
"""


def get_llm():
    """Get the best available LLM (prefers Groq, then Anthropic, Google, OpenAI)."""
    settings = get_settings()
    groq_key = settings.groq_api_key or os.environ.get("GROQ_API_KEY", "")
    anthropic_key = settings.anthropic_api_key or os.environ.get("ANTHROPIC_API_KEY", "")
    openai_key = settings.openai_api_key or os.environ.get("OPENAI_API_KEY", "")
    google_key = settings.google_api_key or os.environ.get("GOOGLE_API_KEY", "")

    if anthropic_key:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0, api_key=anthropic_key)
    elif google_key:
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, google_api_key=google_key)
    elif groq_key:
        from langchain_groq import ChatGroq
        return ChatGroq(model="llama-3.3-70b-versatile", temperature=0, api_key=groq_key)
    elif openai_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o", temperature=0, api_key=openai_key)
    else:
        raise RuntimeError(
            "No LLM API key found. Set GOOGLE_API_KEY, ANTHROPIC_API_KEY, GROQ_API_KEY, or OPENAI_API_KEY in .env or environment."
        )


def _is_groq(llm) -> bool:
    return type(llm).__name__ == "ChatGroq"


def build_triage_chain():
    """Build a LangChain chain that returns a structured TriageResult."""
    llm = get_llm()
    structured_llm = llm.with_structured_output(TriageResult)
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])
    return prompt | structured_llm


async def run_triage(message: str, kb_context: str) -> TriageResult:
    """Invoke the triage chain and return a validated TriageResult.

    For Groq/Llama models that may fail strict tool validation,
    falls back to a simpler prompt-based JSON approach.
    """
    import json as _json

    chain = build_triage_chain()
    try:
        result = await chain.ainvoke({"message": message, "kb_context": kb_context})
        return result
    except Exception:
        # Fallback: use raw LLM with json_mode for providers with strict validation
        llm = get_llm()
        fallback_llm = llm.bind(response_format={"type": "json_object"})
        schema_hint = _json.dumps(TriageResult.model_json_schema(), indent=2).replace("{", "{{").replace("}", "}}")
        fallback_prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT + f"\n\nRespond with valid JSON matching this exact schema:\n{schema_hint}"),
            ("human", HUMAN_PROMPT),
        ])
        fallback_chain = fallback_prompt | fallback_llm
        raw_result = await fallback_chain.ainvoke({"message": message, "kb_context": kb_context})
        data = _json.loads(raw_result.content)
        return TriageResult.model_validate(data)
