"""
config.py - Centralized settings loader using python-dotenv.

All environment variables are validated here. Import `settings` everywhere
instead of calling os.getenv() directly.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root (same directory as this file)
_env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=_env_path, override=False)

logger = logging.getLogger(__name__)


class Settings:
    """Application-wide settings derived from environment variables."""

    # LLM provider
    MODEL_PROVIDER: str = os.getenv("MODEL_PROVIDER", "openai")

    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Ollama
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

    # Search
    SERPER_API_KEY: str = os.getenv("SERPER_API_KEY", "")

    # Output
    OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "output"))

    def validate(self) -> None:
        """Raise ValueError if required keys are missing."""
        if self.MODEL_PROVIDER == "openai" and not self.OPENAI_API_KEY:
            raise ValueError(
                "OPENAI_API_KEY is not set. "
                "Copy .env.example to .env and fill in your keys."
            )
        if not self.SERPER_API_KEY:
            logger.warning(
                "SERPER_API_KEY is not set. Web search will be unavailable."
            )
        # Ensure output directory exists
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
