# app/agent/llm/llms.py

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    GEMINI = "gemini"
    GROQ = "groq"


@dataclass(slots=True)
class LLMConfig:
    """
    Runtime config passed from your agent node or config layer.

    Example:
        LLMConfig(
            provider="gemini",
            model="gemini-3.1-flash-lite",
            api_key="...",
            temperature=0.0,
        )
    """
    provider: str
    model: Optional[str] = None
    api_key: Optional[str] = None
    temperature: float = 0.0
    streaming: bool = False
    max_tokens: Optional[int] = None
    extra: dict[str, Any] = field(default_factory=dict)


class LLMFactory:
    """
    Central factory for creating LangChain chat models.

    Use this from your agent nodes so provider/model selection stays in one place.
    """

    PROVIDER_CLASSES: ClassVar[dict[str, type]] = {
        LLMProvider.OPENAI.value: ChatOpenAI,
        LLMProvider.GEMINI.value: ChatGoogleGenerativeAI,
        LLMProvider.GROQ.value: ChatGroq,
    }

    DEFAULT_MODELS: ClassVar[dict[str, str]] = {
        # Fast / cheap defaults
        LLMProvider.OPENAI.value: "gpt-5.4-mini",
        LLMProvider.GEMINI.value: "gemini-3.1-flash-lite",
        LLMProvider.GROQ.value: "llama-3.1-8b-instant",
    }

    MODEL_OPTIONS: ClassVar[dict[str, list[str]]] = {
        LLMProvider.OPENAI.value: [
            "gpt-5-nano",       # smallest / cheapest,
            "gpt-5.4-mini",   # fast / low cost
            "gpt-5.4",        # stronger reasoning, still relatively efficient
            "gpt-5.5",        # higher tier
        ],
        LLMProvider.GEMINI.value: [
            "gemini-3.1-flash-lite",  # fast / efficient
            "gemini-3.1-flash",       # balanced
            "gemini-3.1-pro",         # stronger reasoning
        ],
        LLMProvider.GROQ.value: [
            "llama-3.1-8b-instant",     # fastest / cheapest default
            "llama-3.3-70b-versatile",  # stronger reasoning
        ],
    }

    @classmethod
    def normalize_provider(cls, provider: str) -> str:
        value = provider.strip().lower()
        if value not in cls.PROVIDER_CLASSES:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Supported: {list(cls.PROVIDER_CLASSES.keys())}"
            )
        return value

    @classmethod
    def get_provider_class(cls, provider: str) -> type:
        provider_key = cls.normalize_provider(provider)
        return cls.PROVIDER_CLASSES[provider_key]

    @classmethod
    def get_models(cls, provider: str) -> list[str]:
        provider_key = cls.normalize_provider(provider)
        return cls.MODEL_OPTIONS[provider_key]

    @classmethod
    def get_default_model(cls, provider: str) -> str:
        provider_key = cls.normalize_provider(provider)
        return cls.DEFAULT_MODELS[provider_key]

    @classmethod
    def create(
        cls,
        provider: str,
        model: str | None = None,
        api_key: str | None = None,
        *,
        temperature: float = 0.0,
        streaming: bool = False,
        **kwargs: Any,
    ):
        """
        Create a configured LangChain chat model instance.

        Extra kwargs are passed directly to the provider constructor.
        """
        provider_key = cls.normalize_provider(provider)
        model_name = model or cls.get_default_model(provider_key)

        if model_name not in cls.get_models(provider_key):
            raise ValueError(
                f"Unsupported model '{model_name}' for provider '{provider_key}'. "
                f"Supported: {cls.get_models(provider_key)}"
            )

        model_cls = cls.get_provider_class(provider_key)

        params: dict[str, Any] = {
            "model": model_name,
            "temperature": temperature,
            "streaming": streaming,
            **kwargs,
        }

        # Pass api_key directly when provided; otherwise let env vars work.
        if api_key:
            params["api_key"] = api_key

        # Remove None values so provider constructors stay clean.
        params = {k: v for k, v in params.items() if v is not None}

        return model_cls(**params)

    @classmethod
    def from_config(cls, config: LLMConfig | dict[str, Any]):
        """
        Build an LLM from a config object or a plain dict.
        """
        if isinstance(config, dict):
            config = LLMConfig(**config)

        return cls.create(
            provider=config.provider,
            model=config.model,
            api_key=config.api_key,
            temperature=config.temperature,
            streaming=config.streaming,
            **config.extra,
        )