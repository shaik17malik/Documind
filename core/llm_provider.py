from typing import Optional

import requests
from google import genai

from config.settings import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
)


class LLMProviderError(Exception):
    """Raised when the configured LLM provider is unavailable or misconfigured."""


class LLMProvider:
    """Unified interface for Google Gemini and local Ollama inference."""

    def __init__(
        self,
        provider: str = LLM_PROVIDER,
        gemini_api_key: str = GEMINI_API_KEY,
        gemini_model: str = GEMINI_MODEL,
        ollama_base_url: str = OLLAMA_BASE_URL,
        ollama_model: str = OLLAMA_MODEL,
    ):
        self.provider = provider.lower()
        self.gemini_api_key = gemini_api_key
        self.gemini_model = gemini_model
        self.ollama_base_url = ollama_base_url.rstrip("/")
        self.ollama_model = ollama_model

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "gemini":
            return self._generate_gemini(system_prompt, user_prompt)
        if self.provider == "ollama":
            return self._generate_ollama(system_prompt, user_prompt)
        raise LLMProviderError(f"Unsupported LLM provider: '{self.provider}'.")

    def _generate_gemini(self, system_prompt: str, user_prompt: str) -> str:
        if not self.gemini_api_key or self.gemini_api_key == "your_gemini_api_key_here":
            raise LLMProviderError(
                "GEMINI_API_KEY is not configured. Please set it in your .env file or Settings."
            )
        try:
            client = genai.Client(api_key=self.gemini_api_key)
            response = client.models.generate_content(
                model=self.gemini_model,
                contents=f"{system_prompt}\n\n{user_prompt}",
            )
            text = getattr(response, "text", None)
            if not text:
                raise LLMProviderError("Gemini returned an empty response.")
            return text.strip()
        except LLMProviderError:
            raise
        except Exception as exc:
            raise LLMProviderError(f"Gemini API error: {exc}") from exc

    def _generate_ollama(self, system_prompt: str, user_prompt: str) -> str:
        url = f"{self.ollama_base_url}/api/chat"
        payload = {
            "model": self.ollama_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        }
        try:
            resp = requests.post(url, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()
            content = data.get("message", {}).get("content", "")
            if not content:
                raise LLMProviderError("Ollama returned an empty response.")
            return content.strip()
        except requests.exceptions.ConnectionError as exc:
            raise LLMProviderError(
                f"Could not connect to Ollama at {self.ollama_base_url}. Ensure Ollama is running."
            ) from exc
        except Exception as exc:
            raise LLMProviderError(f"Ollama error: {exc}") from exc

    def check_status(self) -> tuple[bool, str]:
        """Check whether the configured provider appears ready."""
        if self.provider == "gemini":
            if not self.gemini_api_key or self.gemini_api_key == "your_gemini_api_key_here":
                return False, "GEMINI_API_KEY not set"
            return True, f"Gemini ({self.gemini_model}) configured"
        if self.provider == "ollama":
            try:
                resp = requests.get(f"{self.ollama_base_url}/api/tags", timeout=3)
                if resp.status_code == 200:
                    return True, f"Ollama ({self.ollama_model}) connected"
                return False, f"Ollama returned HTTP {resp.status_code}"
            except Exception:
                return False, f"Ollama unreachable at {self.ollama_base_url}"
        return False, f"Unknown provider: {self.provider}"
