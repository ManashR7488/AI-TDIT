from __future__ import annotations

import os
from dotenv import load_dotenv
# Load environment variables from .env file
load_dotenv()


class Settings:
    """
    Central application configuration.
    """
    PINCHTAB_TOKEN = os.getenv("PINCHTAB_TOKEN", "")

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-5-nano")

    @classmethod
    def get_llm_api_key(cls, provider: str) -> str:
        provider = provider.lower()
        if provider in ("google", "gemini"):
            return cls.GOOGLE_API_KEY
        elif provider == "openai":
            return cls.OPENAI_API_KEY
        elif provider == "groq":
            return cls.GROQ_API_KEY
        raise ValueError(f"Unsupported LLM provider: {provider}")

    

    