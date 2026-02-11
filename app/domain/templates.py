from __future__ import annotations

from .models import PromptTemplate

TEMPLATE_ADVANCED = PromptTemplate(
    template_id="ADVANCED",
    title="Template ADVANCED",
    body=(
        "[Composition]\n"
        "Shot type: \n"
        "Angle: \n"
        "Framing:\n\n"
        "[Character]\n\n"
        "[Clothing] and \n\n"
        "[Color palette]\n\n"
        "[Environment]\n\n"
        "[Lighting style]\n\n"
        "[Mood, atmosphere, vibe]\n\n"
        "[Style / medium]\n"
    ),
)

TEMPLATE_BASIC = PromptTemplate(
    template_id="BASIC",
    title="Template BASIC",
    body=(
        "[QUALITY]\n"
        "[LIGHTING]\n"
        "[SUBJECT]\n"
        "[FRAMING]\n"
        "[DETAILS]\n"
        "[STYLE]\n"
        "[BACKGROUND]\n"
        "[CAMERA]\n"
    ),
)

ALL_TEMPLATES = {
    "ADVANCED": TEMPLATE_ADVANCED,
    "BASIC": TEMPLATE_BASIC,
}
