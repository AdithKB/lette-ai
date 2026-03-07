from typing import Any, Optional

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
    from langchain_google_genai import ChatGoogleGenerativeAI
    
    _model_name = model_name or settings.llm_model
    _temperature = temperature if temperature is not None else 0.0
    
    return ChatGoogleGenerativeAI(
        model=_model_name,
        temperature=_temperature,
        google_api_key=settings.google_api_key,
        streaming=streaming,
        **kwargs
    )
