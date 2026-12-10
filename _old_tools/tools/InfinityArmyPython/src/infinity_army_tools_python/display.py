from __future__ import annotations

import re
from typing import Any


def normalize_display_text(value: Any) -> str:
    text = str(value)
    return re.sub(
        r"\bcontinous damage\b",
        "Continuous Damage",
        text,
        flags=re.IGNORECASE,
    )


def has_continuous_damage_text(value: Any) -> bool:
    return "continuous damage" in normalize_display_text(value).casefold()
