from __future__ import annotations

import re
from typing import Dict, List, Tuple

from app.domain.models import TemplateId


class TemplateEngine:
    """Non-LLM prompt reformatter into structured templates.

    This class starts with simple heuristics and can be improved over time.
    """

    _CAMERA_PAT = re.compile(r"\b(\d{2,3}mm|f/\d(?:\.\d+)?|iso\s*\d+|shutter\s*\d+/\d+|aperture|bokeh)\b", re.I)
    _LIGHT_PAT = re.compile(r"\b(soft\s+light|rim\s+light|cinematic\s+lighting|studio\s+light|backlight|volumetric)\b", re.I)
    _STYLE_PAT = re.compile(r"\b(cinematic|editorial|photorealistic|film\s+grain|analog|hdr|noir|fashion)\b", re.I)
    _FRAMING_PAT = re.compile(r"\b(close[- ]up|medium\s+shot|wide\s+shot|full[- ]body|portrait)\b", re.I)

    def format_prompt(self, prompt: str, template_id: TemplateId) -> str:
        """Reformat a flat prompt into BASIC or ADVANCED templates.

        :param prompt: Input prompt (flat comma-separated or free text).
        :param template_id: Target template ID.
        :return: Structured prompt text.
        """
        p = (prompt or "").strip()
        if not p:
            return ""

        tokens = [t.strip() for t in re.split(r",|\n", p) if t.strip()]
        buckets: Dict[str, List[str]] = {
            "CAMERA": [],
            "LIGHTING": [],
            "STYLE": [],
            "FRAMING": [],
            "SUBJECT": [],
            "DETAILS": [],
            "QUALITY": [],
            "BACKGROUND": [],
        }

        for t in tokens:
            if self._CAMERA_PAT.search(t):
                buckets["CAMERA"].append(t)
            elif self._LIGHT_PAT.search(t):
                buckets["LIGHTING"].append(t)
            elif self._STYLE_PAT.search(t):
                buckets["STYLE"].append(t)
            elif self._FRAMING_PAT.search(t):
                buckets["FRAMING"].append(t)
            else:
                # naive: first few tokens -> SUBJECT, rest -> DETAILS
                if len(buckets["SUBJECT"]) < 3:
                    buckets["SUBJECT"].append(t)
                else:
                    buckets["DETAILS"].append(t)

        if template_id == "BASIC":
            return (
                "[QUALITY]\n" + ", ".join(buckets["QUALITY"]) + "\n\n"
                "[LIGHTING]\n" + ", ".join(buckets["LIGHTING"]) + "\n\n"
                "[SUBJECT]\n" + ", ".join(buckets["SUBJECT"]) + "\n\n"
                "[FRAMING]\n" + ", ".join(buckets["FRAMING"]) + "\n\n"
                "[DETAILS]\n" + ", ".join(buckets["DETAILS"]) + "\n\n"
                "[STYLE]\n" + ", ".join(buckets["STYLE"]) + "\n\n"
                "[BACKGROUND]\n" + ", ".join(buckets["BACKGROUND"]) + "\n\n"
                "[CAMERA]\n" + ", ".join(buckets["CAMERA"]) + "\n"
            )

        # ADVANCED: compact mapping
        return (
            "[Composition]\n"
            f"Shot type: {', '.join(buckets['FRAMING'])}\n"
            "Angle: \n"
            "Framing: \n\n"
            "[Character]\n"
            f"{', '.join(buckets['SUBJECT'])}\n\n"
            "[Clothing] and \n\n"
            "[Color palette]\n\n"
            "[Environment]\n"
            f"{', '.join(buckets['BACKGROUND'])}\n\n"
            "[Lighting style]\n"
            f"{', '.join(buckets['LIGHTING'])}\n\n"
            "[Mood, atmosphere, vibe]\n\n"
            "[Style / medium]\n"
            f"{', '.join(buckets['STYLE'] + buckets['DETAILS'] + buckets['CAMERA'])}\n"
        )
