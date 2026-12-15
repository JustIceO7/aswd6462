from typing import Optional
from .base import BaseProvider
from .gemini_provider import GeminiProvider

def get_llm_provider(provider_name: str, model_id: str, api_key: Optional[str] = None) -> BaseProvider:
    """
    Returns the appropriate LLM provider given specifications.
    """
    if provider_name == "gemini":
        return GeminiProvider(api_key, model_id)
    raise ValueError(f"Unknown provider: {provider_name}")