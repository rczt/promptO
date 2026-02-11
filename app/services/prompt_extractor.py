from __future__ import annotations

from pathlib import Path

from app.external.load_image_prompt import load_image_prompt


class PromptExtractor:
    """Extracts prompts from images (PNG metadata from ComfyUI)."""

    def extract_from_image(self, image_path: Path) -> str:
        """Extract a prompt from the given image path.

        For non-PNG images or if metadata is missing, returns an empty string.

        :param image_path: Path to an image file.
        :return: Extracted prompt text or empty string.
        """
        try:
            if image_path.suffix.lower() != ".png":
                return ""
            return load_image_prompt(str(image_path)) or ""
        except Exception:
            return ""
