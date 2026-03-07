from typing import Any, Optional

from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

from backend.app.core.config import get_settings

def get_model(
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
    streaming: bool = False,
    **kwargs: Any
) -> BaseChatModel:
    """
    Get a configured LangChain chat model instance.
    Defaults to settings-configured provider and model.
    """
    settings = get_settings()
    
    _model_name = model_name or settings.default_model
    _temperature = temperature if temperature is not None else settings.temperature
    
    # Currently defaulting to OpenAI as primary provider
    # This can be extended to support Anthropic or others based on model_name prefix
    return ChatOpenAI(
        model=_model_name,
        temperature=_temperature,
        openai_api_key=settings.openai_api_key,
        streaming=streaming,
        **kwargs
    )
