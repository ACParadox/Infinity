from __future__ import annotations

import re
from typing import Any

CM_PER_GAME_INCH_STEP = 2.5
CANONICAL_WEAPON_RANGE_CM_TO_INCHES = {
    0: 0,
    20: 8,
    40: 16,
    60: 24,
    80: 32,
    100: 40,
    120: 48,
    240: 96,
}
CANONICAL_WEAPON_RANGE_INCHES = tuple(CANONICAL_WEAPON_RANGE_CM_TO_INCHES.values())


def _to_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def centimeters_to_game_inches(value: Any) -> int | None:
    number = _to_float(value)
    if number is None:
        return None
    return int(round(number / CM_PER_GAME_INCH_STEP))


def movement_centimeters_to_inches(value: Any) -> int | None:
    return centimeters_to_game_inches(value)


def weapon_range_centimeters_to_inches(value: Any) -> int | None:
    number = _to_int(value)
    if number is None:
        return None
    if number in CANONICAL_WEAPON_RANGE_CM_TO_INCHES:
        return CANONICAL_WEAPON_RANGE_CM_TO_INCHES[number]
    return max(0, ((number + 10) // 20) * 8)


def _normalize_existing_inches_text(value: str) -> str:
    normalized = re.sub(r"\"", " in", value)
    normalized = re.sub(r"\binches?\b", "in", normalized, flags=re.IGNORECASE)
    normalized = re.sub(r"\bin\s*\.\s*5\b", "in", normalized, flags=re.IGNORECASE)
    return " ".join(normalized.split())


_MOVEMENT_NUMBER_PATTERN = re.compile(
    r"(?<![A-Za-z0-9=])([+-]?)\s*(\d+(?:\.\d+)?)\s*(?:cm\b)?",
    flags=re.IGNORECASE,
)


def normalize_movement_extra(value: Any, *, force: bool = False) -> str:
    text = str(value or "").strip()
    if not text:
        return text
    if re.search(r"\b(?:in|inch|inches)\b|\"", text, flags=re.IGNORECASE):
        return _normalize_existing_inches_text(text)

    match = _MOVEMENT_NUMBER_PATTERN.search(text)
    if not match:
        return text

    raw_number = float(match.group(2))
    has_cm = re.search(r"\bcm\b", text, flags=re.IGNORECASE) is not None
    if not force and not has_cm:
        return text

    inches = movement_centimeters_to_inches(raw_number)
    if inches is None:
        return text
    sign = match.group(1) or ("+" if text.strip().startswith("+") else "")
    replacement = f"{sign}{inches} in"
    return f"{text[:match.start()]}{replacement}{text[match.end():]}".strip()


def normalize_forward_deployment_extra(value: Any) -> str:
    text = str(value or "").strip()
    if not text:
        return text
    if re.search(r"\b(?:in|inch|inches)\b|\"", text, flags=re.IGNORECASE):
        return _normalize_existing_inches_text(text)

    match = _MOVEMENT_NUMBER_PATTERN.search(text)
    if not match:
        return text
    raw_number = float(match.group(2))
    if raw_number in {4, 8} and "cm" not in text.casefold():
        inches = int(raw_number)
    else:
        inches = movement_centimeters_to_inches(raw_number)
    if inches is None:
        return text
    sign = match.group(1) or ("+" if text.strip().startswith("+") else "")
    replacement = f"{sign}{inches} in".strip()
    return f"{text[:match.start()]}{replacement}{text[match.end():]}".strip()
