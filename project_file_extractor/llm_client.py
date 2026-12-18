"""Ollama HTTP client used by the project file extractor."""

import os

import requests

from config import Config


class OllamaClient:
    """Thin synchronous client for a local Ollama server."""

    def __init__(self, base_url: str = None, model: str = None, timeout: float = None):
        self.base_url = (base_url or os.getenv("OLLAMA_HOST") or Config.OLLAMA_HOST).rstrip("/")
        self.model = model or Config.OLLAMA_MODEL
        self.timeout = timeout or Config.OLLAMA_TIMEOUT
        self.session = requests.Session()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.session.close()
        return False

    def check_connection(self) -> bool:
        """Return True when the Ollama server answers on /api/tags."""
        try:
            response = self.session.get(
                f"{self.base_url}/api/tags", timeout=self.timeout
            )
            response.raise_for_status()
            return response.status_code == 200
        except requests.RequestException:
            return False

    def list_models(self) -> list:
        """Return the names of all models available on the server."""
        response = self.session.get(f"{self.base_url}/api/tags", timeout=self.timeout)
        response.raise_for_status()
        models = response.json().get("models", [])
        return [m.get("name") for m in models if isinstance(m, dict) and m.get("name")]

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.0) -> str:
        """Generate a completion for *prompt* and return the reply text."""
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        if not isinstance(temperature, (int, float)) or not (0 <= temperature <= 1):
            raise ValueError("temperature must be between 0 and 1")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": temperature,
        }
        if system_prompt:
            payload["system"] = system_prompt

        response = self.session.post(
            f"{self.base_url}/api/generate", json=payload, timeout=self.timeout
        )
        response.raise_for_status()
        return response.json().get("response", "")
