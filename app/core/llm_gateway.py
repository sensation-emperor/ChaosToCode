import json

import httpx

from app.config import settings
from app.utils.logger import get_logger
from app.utils.security import sanitize_text_input, validate_json_manifest

logger = get_logger(__name__)


def extract_manifest_text(data) -> str:
    """Pull the model's reply text out of a common LLM API response body.

    Supports the shapes of popular local/OpenAI-compatible endpoints:
    - {"response": "..."}            (Ollama generate)
    - {"choices": [{"message": {"content": "..."}}]}  (OpenAI chat)
    - {"content": "..."}             (simple wrappers)
    """
    if isinstance(data, str):
        return data
    if not isinstance(data, dict):
        raise ValueError("unsupported LLM response shape")
    if isinstance(data.get("response"), str):
        return data["response"]
    if isinstance(data.get("content"), str):
        return data["content"]
    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message") if isinstance(choices[0], dict) else None
        if isinstance(message, dict) and isinstance(message.get("content"), str):
            return message["content"]
        if isinstance(choices[0], dict) and isinstance(choices[0].get("text"), str):
            return choices[0]["text"]
    raise ValueError("no completion text found in LLM response")


def parse_manifest(text: str) -> list:
    """Parse a JSON array out of the model reply, tolerating markdown fences
    and prose around the JSON block."""
    if not isinstance(text, str):
        raise ValueError("manifest text must be a string")

    cleaned = text.strip()

    # Strip markdown code fences if present.
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        # Drop the first fence line (``` or ```json) and the trailing fence.
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().endswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        # Fall back to the first [...] block found in the text.
        start = cleaned.find("[")
        end = cleaned.rfind("]")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("no JSON array found in LLM reply")
        parsed = json.loads(cleaned[start : end + 1])

    if not isinstance(parsed, list):
        raise ValueError("manifest must be a JSON array")
    return parsed


class LLMGateway:
    """
    Gateway to communicate with the LLM securely and asynchronously.
    Handles input validation and returns a validated boundary manifest.
    """

    def __init__(
        self,
        endpoint: str = settings.LLM_ENDPOINT,
        api_key: str = settings.LLM_API_KEY,
    ):
        self.endpoint = endpoint
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        self.timeout = httpx.Timeout(10.0, connect=5.0)
        self.client = httpx.AsyncClient(timeout=self.timeout, http2=True)

    async def post_boundary_request(self, prompt: str) -> list:
        # Validate and sanitize prompt before sending
        sanitized_prompt = sanitize_text_input(prompt)
        payload = {
            "prompt": sanitized_prompt,
            "max_tokens": 1500,
            "temperature": 0.0,
        }

        try:
            response = await self.client.post(
                self.endpoint, json=payload, headers=self.headers
            )
            response.raise_for_status()
            data = response.json()

            # Extract the model's reply text from the response body and
            # parse the JSON boundary manifest out of it.
            manifest = parse_manifest(extract_manifest_text(data))

            # Validate manifest JSON structure
            if not validate_json_manifest(manifest):
                logger.error("Invalid JSON manifest structure received from LLM")
                raise ValueError("Invalid JSON manifest from LLM")

            return manifest
        except httpx.HTTPStatusError as e:
            logger.error(
                f"LLM HTTP error: {e.response.status_code} {e.response.text}"
            )
            raise
        except Exception as e:
            logger.error(f"Unexpected error communicating with LLM: {e}")
            raise

    async def close(self):
        await self.client.aclose()
