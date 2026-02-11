from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional


TemplateId = Literal["ADVANCED", "BASIC"]


@dataclass(slots=True)
class ImageItem:
    """Represents one image in the gallery and its associated prompt state.

    :param path: Path to the image file.
    :param prompt_raw: Prompt extracted from the image metadata (if available).
    :param prompt_edited: User-edited prompt text.
    :param prompt_template_id: Selected template ID for formatting.
    :param llm_last_output: Last LLM output (e.g., Ollama response).
    :param notes: Optional notes for the item.
    """
    path: Path
    prompt_raw: str = ""
    prompt_edited: str = ""
    prompt_template_id: TemplateId = "BASIC"
    llm_last_output: str = ""
    notes: str = ""


@dataclass(slots=True)
class PromptTemplate:
    """Prompt reformat template.

    :param template_id: Template identifier.
    :param title: Display title.
    :param body: Template body.
    """
    template_id: TemplateId
    title: str
    body: str
