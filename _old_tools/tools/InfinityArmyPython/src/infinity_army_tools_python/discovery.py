from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Mapping
from typing import Any

from .config import FALLBACK_N5_TARGETS, N5_EXCLUDED_TARGET_IDS, N5_EXCLUDED_TARGET_NAMES
from .errors import DiscoveryError
from .models import Target


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    return int(value)


def _target_name_key(value: Any) -> str:
    normalized = unicodedata.normalize("NFKD", str(value).replace("\xa0", " "))
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^0-9a-z]+", " ", ascii_text.casefold()).strip()


N5_EXCLUDED_TARGET_NAME_KEYS = frozenset(
    _target_name_key(name) for name in N5_EXCLUDED_TARGET_NAMES
)


def _is_excluded_target_name(name: Any) -> bool:
    return _target_name_key(name) in N5_EXCLUDED_TARGET_NAME_KEYS


def targets_from_metadata(
    metadata: Mapping[str, Any],
    *,
    include_discontinued: bool = True,
    excluded_ids: frozenset[int] = N5_EXCLUDED_TARGET_IDS,
) -> list[Target]:
    factions = metadata.get("factions")
    if not isinstance(factions, list):
        raise DiscoveryError("metadata does not contain a factions list")

    targets: list[Target] = []
    for item in factions:
        if not isinstance(item, Mapping):
            raise DiscoveryError("metadata factions entries must be JSON objects")
        try:
            target_id = int(item["id"])
            name = str(item["name"])
        except (KeyError, TypeError, ValueError) as exc:
            raise DiscoveryError(f"invalid faction entry in metadata: {item!r}") from exc

        if target_id in excluded_ids:
            continue
        if _is_excluded_target_name(name):
            continue
        if target_id > 10000:
            continue
        discontinued = item.get("discontinued")
        if discontinued is True and not include_discontinued:
            continue
        targets.append(
            Target(
                id=target_id,
                name=name,
                parent_id=_optional_int(item.get("parent")),
                slug=item.get("slug"),
                discontinued=discontinued if isinstance(discontinued, bool) else None,
                logo=item.get("logo"),
                source="metadata",
            )
        )

    return sorted(targets, key=lambda target: target.id)


def fallback_targets() -> list[Target]:
    return [
        Target(
            id=int(item["id"]),
            name=str(item["name"]),
            parent_id=_optional_int(item.get("parent_id")),
            source="fallback",
        )
        for item in FALLBACK_N5_TARGETS
        if not _is_excluded_target_name(item.get("name"))
    ]


def merge_targets(
    discovered: Iterable[Target],
    fallback: Iterable[Target],
    *,
    include_discontinued: bool = True,
) -> list[Target]:
    merged: dict[int, Target] = {}
    for target in fallback:
        if _is_excluded_target_name(target.name):
            continue
        if target.discontinued is True and not include_discontinued:
            continue
        merged[target.id] = target

    for target in discovered:
        if _is_excluded_target_name(target.name):
            continue
        if target.discontinued is True and not include_discontinued:
            continue
        merged[target.id] = target

    return sorted(merged.values(), key=lambda target: target.id)
