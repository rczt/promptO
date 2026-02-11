from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

import requests


@dataclass(slots=True)
class OllamaConfig:
    """Configuration for Ollama HTTP calls."""

    base_url: str = "http://localhost:11434"
    timeout_s: float = 120.0


class OllamaClient:
    """Minimal Ollama client for text generation."""

    def __init__(self, config: OllamaConfig | None = None) -> None:
        self._cfg = config or OllamaConfig()

    def generate(self, model: str, prompt: str) -> str:
        """Generate a text response.

        :param model: Model name (e.g. ``gemma3n``).
        :param prompt: Prompt to send.
        :return: Response text.
        :raises requests.HTTPError: On non-2xx response.
        """
        url = f"{self._cfg.base_url}/api/generate"
        payload: Dict[str, Any] = {"model": model, "prompt": prompt, "stream": False}
        r = requests.post(url, json=payload, timeout=self._cfg.timeout_s)
        r.raise_for_status()
        data = r.json()
        return str(data.get("response", "")).strip()
