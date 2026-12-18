import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Environment-driven configuration for the project file extractor."""

    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen2.5:32b")
    OLLAMA_TIMEOUT: float = float(os.getenv("OLLAMA_TIMEOUT", "120"))
    MAX_INPUT_FILE_SIZE_MB: float = float(os.getenv("MAX_INPUT_FILE_SIZE_MB", "50"))
