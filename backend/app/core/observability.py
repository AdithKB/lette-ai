from typing import Any, Optional
from langfuse import Langfuse
from backend.app.core.config import get_settings

_langfuse_client: Optional[Langfuse] = None

def get_langfuse() -> Langfuse:
    """Singleton instance of Langfuse client."""
    global _langfuse_client
    if _langfuse_client is None:
        settings = get_settings()
        if settings.langfuse_public_key and settings.langfuse_secret_key:
            _langfuse_client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host
            )
        else:
            # Fallback for local development if not configured
            _langfuse_client = Langfuse()
    return _langfuse_client

def get_langfuse_callback():
    """Get the LangChain callback handler for Langfuse."""
    from langfuse.langchain import CallbackHandler
    settings = get_settings()
    if settings.langfuse_public_key and settings.langfuse_secret_key:
        return CallbackHandler(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            host=settings.langfuse_host
        )
    return None
