"""LLM factory for switching between different model providers."""

from enum import Enum
from typing import Literal

from langchain_anthropic import ChatAnthropic
from langchain_mistralai import ChatMistralAI
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI


class ModelProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    CLAUDE = "claude"
    OLLAMA = "ollama"
    MISTRAL = "mistral"


def create_llm(
    provider: Literal["openai", "claude", "ollama", "mistral"],
    model: str | None = None,
    temperature: float = 0.0,
    **kwargs,
) -> ChatOpenAI | ChatAnthropic | ChatOllama | ChatMistralAI:
    """
    Create an LLM instance for the specified provider.

    Args:
        provider: The LLM provider ("openai", "claude", "ollama", or "mistral")
        model: The model name. If None, uses provider defaults.
        temperature: Temperature for model responses (0.0-1.0)
        **kwargs: Additional arguments to pass to the LLM constructor

    Returns:
        An initialized LLM instance

    Raises:
        ValueError: If provider is not supported
    """
    if provider == ModelProvider.OPENAI:
        default_model = model or "gpt-5.1"
        return ChatOpenAI(model=default_model, temperature=temperature, **kwargs)

    elif provider == ModelProvider.CLAUDE:
        default_model = model or "claude-3-5-sonnet-20241022"
        return ChatAnthropic(model=default_model, temperature=temperature, **kwargs)

    elif provider == ModelProvider.OLLAMA:
        default_model = model or "llama3.2"
        return ChatOllama(model=default_model, temperature=temperature, **kwargs)

    elif provider == ModelProvider.MISTRAL:
        default_model = model or "mistral-large-latest"
        return ChatMistralAI(model=default_model, temperature=temperature, **kwargs)

    else:
        raise ValueError(
            f"Unsupported provider: {provider}. "
            f"Supported: {', '.join([p.value for p in ModelProvider])}"
        )
