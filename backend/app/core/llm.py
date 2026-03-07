"""LLM provider factory for the Lette AI backend.

Builds a LangChain chat model from the current Settings.
Centralised here so workflow nodes never hard-code model selection.
"""

from functools import lru_cache

from langchain_core.language_models import BaseChatModel

from backend.app.core.config import get_settings


@lru_cache(maxsize=1)
def build_llm() -> BaseChatModel:
    """Return a configured LangChain chat model based on runtime settings."""
    settings = get_settings()
    from langchain_google_genai import ChatGoogleGenerativeAI  # type: ignore[import]

    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        google_api_key=settings.google_api_key,
        temperature=0,
    )


def reset_llm_cache() -> None:
    """Test helper — force rebuild of LLM client after env changes."""
    build_llm.cache_clear()
