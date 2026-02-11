from __future__ import annotations

from app.domain.models import TemplateId
from app.domain.templates import ALL_TEMPLATES
from .ollama_client import OllamaClient
from .template_engine import TemplateEngine


class PromptAnalyzer:
    """High-level prompt formatting and LLM-assisted rewriting."""

    def __init__(self, template_engine: TemplateEngine | None = None, ollama: OllamaClient | None = None) -> None:
        self._template_engine = template_engine or TemplateEngine()
        self._ollama = ollama or OllamaClient()

    def reformat_local(self, prompt: str, template_id: TemplateId) -> str:
        """Reformat using local heuristics (no LLM)."""
        return self._template_engine.format_prompt(prompt, template_id)

    def reformat_with_ollama(self, prompt: str, template_id: TemplateId, model: str, instruction: str) -> str:
        """Reformat using an LLM via Ollama.

        :param prompt: Source prompt text.
        :param template_id: Target template.
        :param model: Ollama model name.
        :param instruction: Additional instruction (system-like) text.
        :return: LLM output (ideally filled template).
        """
        template = ALL_TEMPLATES[template_id].body
        llm_prompt = (
            f"{instruction.strip()}\n\n"
            "TARGET TEMPLATE:\n"
            f"{template}\n\n"
            "SOURCE PROMPT:\n"
            f"{prompt.strip()}\n\n"
            "OUTPUT (only the filled template):\n"
        )
        return self._ollama.generate(model=model, prompt=llm_prompt)
