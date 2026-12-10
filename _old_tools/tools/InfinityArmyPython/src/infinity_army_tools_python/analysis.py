from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Mapping, Sequence
from typing import Any

from .config import (
    DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS,
    KNOWN_SWC_EXCEPTION_LABELS,
)
from .display import normalize_display_text
from .measurements import (
    movement_centimeters_to_inches,
    normalize_forward_deployment_extra,
    normalize_movement_extra,
)
from .models import Target
from .normalize import as_list, compact_json
from .parquet_io import TABLE_COLUMNS, records_to_dataframe

PROFILE_TYPE_MAP = {
    1: "LI",
    2: "MI",
    3: "HI",
    4: "TAG",
    5: "REM",
    6: "SK",
    7: "WB",
    8: "VH",
}

CLASSIFICATION_MAP = {
    0: "Others",
    1: "Garrison Troops",
    2: "Line Troops",
    3: "Spec. Trained Troops",
    4: "Veteran Troops",
    5: "Elite Troops",
    6: "Headquarters Troops",
    7: "Mechanized Troops",
    8: "Support Troops",
    10: "Character",
    11: "Mercenary Troops",
    12: "Garrison Troops",
}

AMMO_EXTRA_NAMES = {
    "AP",
    "DA",
    "EXP",
    "Shock",
    "T2",
    "Viral",
    "Breaker",
    "PARA",
    "E/M",
    "Eclipse",
    "Smoke",
    "Stun",
    "Monofilament",
    "Adhesive",
    "Continuous Damage",
}

CHARACTERISTIC_NAME_FALLBACK = {
    1: "Cube",
    2: "No Cube",
    20: "Cube 2.0",
    21: "Hackable",
}

HACKABLE_PROFILE_TYPES = {"HI", "VH", "REM", "TAG"}
SPECIALIST_SKILL_NAMES = {
    "doctor",
    "engineer",
    "forward observer",
    "hacker",
    "paramedic",
    "specialist operative",
}
INACTIVE_SYMBIONT_ARMOR_PROFILE_NAME = "inactive symbiont armor"
INACTIVE_SYMBIONT_ARMOR_NULL_COLUMNS = {
    "points",
    "predicted_swc",
    "delta_prediction",
}
INACTIVE_SYMBIONT_ARMOR_NA_COLUMNS = {
    "swc",
    "swc_heuristic_rules_json",
    "known_swc_exception",
}
WHITE_NOISE_TERMS = {
    "white noise",
    "hacking device plus",
    "hacking device (+)",
    "hacking device +",
    "hacking device+",
}
REGULAR_HACKING_PROGRAMS = ("Oblivion", "Spotlight", "Carbonite", "Total Control")
KILLER_HACKING_PROGRAMS = ("Trinity",)
CC_AMMO_WEIGHT_KEYS = (
    ("continuous damage", "cc_ammo_continuous_damage"),
    ("e/m", "cc_ammo_e_m"),
    ("e m", "cc_ammo_e_m"),
    ("exp", "cc_ammo_exp"),
    ("viral", "cc_ammo_viral"),
    ("shock", "cc_ammo_shock"),
    ("t2", "cc_ammo_t2"),
    ("para", "cc_ammo_para"),
    ("da", "cc_ammo_da"),
    ("ap", "cc_ammo_ap"),
)


def _to_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _slug(value: Any) -> str:
    text = str(value or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "none"


def _json_list(value: Sequence[Mapping[str, Any]]) -> str:
    return compact_json(list(value))


def _metadata_index(metadata: Mapping[str, Any], key: str) -> dict[int, Mapping[str, Any]]:
    indexed: dict[int, Mapping[str, Any]] = {}
    for item in as_list(metadata.get(key)):
        if isinstance(item, Mapping):
            item_id = _to_int(item.get("id"))
            if item_id is not None and item_id not in indexed:
                indexed[item_id] = item
    return indexed


def _extra_names(payload: Mapping[str, Any]) -> dict[int, str]:
    filters = _as_mapping(payload.get("filters"))
    names: dict[int, str] = {}
    for item in as_list(filters.get("extras")):
        if isinstance(item, Mapping):
            item_id = _to_int(item.get("id"))
            if item_id is not None and item.get("name") is not None:
                names[item_id] = str(item.get("name"))
    return names


def _filter_names_by_id(payload: Mapping[str, Any], key: str) -> dict[int, str]:
    filters = _as_mapping(payload.get("filters"))
    names: dict[int, str] = {}
    for item in as_list(filters.get(key)):
        if isinstance(item, Mapping):
            item_id = _to_int(item.get("id"))
            if item_id is not None and item.get("name") is not None:
                names[item_id] = str(item.get("name"))
    return names


def _find_mapping_by_id(items: Sequence[Any], item_id: int | None) -> Mapping[str, Any] | None:
    if item_id is None:
        return None
    for item in items:
        item_map = _as_mapping(item)
        if _to_int(item_map.get("id")) == item_id:
            return item_map
    return None


def _extra_values(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _extra_display_name(value: Any, extra_names_by_id: Mapping[int, str] | None = None) -> str | None:
    value_map = _as_mapping(value)
    if value_map:
        for key in ("name", "value", "label"):
            name = value_map.get(key)
            if name is not None and str(name).strip():
                return normalize_display_text(name)
        extra_id = _to_int(value_map.get("id"))
    else:
        extra_id = _to_int(value)

    if extra_names_by_id and extra_id in extra_names_by_id:
        return normalize_display_text(extra_names_by_id[extra_id])

    if isinstance(value, str):
        text = value.strip()
        if text and (_to_int(text) is None or text.startswith(("+", "-"))):
            return normalize_display_text(text)
    return None


def _characteristic_names(
    payload: Mapping[str, Any],
    *sources: Mapping[str, Any],
) -> list[str]:
    catalog = {**CHARACTERISTIC_NAME_FALLBACK, **_filter_names_by_id(payload, "chars")}
    names: list[str] = []
    for source in sources:
        source_map = _as_mapping(source)
        filters = _as_mapping(source_map.get("filters"))
        values = as_list(source_map.get("chars")) + as_list(filters.get("chars"))
        for value in values:
            value_map = _as_mapping(value)
            if value_map:
                item_id = _to_int(value_map.get("id"))
                name = value_map.get("name") or catalog.get(item_id or -1)
            else:
                item_id = _to_int(value)
                name = catalog.get(item_id or -1)
            if name is not None:
                names.append(str(name))
    return names


def _faction_names(metadata: Mapping[str, Any]) -> dict[int, str]:
    names: dict[int, str] = {}
    for item in as_list(metadata.get("factions")):
        if isinstance(item, Mapping):
            item_id = _to_int(item.get("id"))
            if item_id is not None:
                names[item_id] = str(item.get("name") or item_id)
    return names


def _target_parent_names(metadata: Mapping[str, Any], targets: Sequence[Target]) -> dict[int, str | None]:
    names = _faction_names(metadata)
    return {
        target.id: names.get(target.parent_id) if target.parent_id is not None else None
        for target in targets
    }


def _sectorial_name(target: Target, faction_name: str | None) -> str:
    if target.parent_id == target.id or (faction_name is not None and target.name == faction_name):
        return f"Vanilla {faction_name or target.name}"
    return target.name


def _category_name(value: Any) -> str | None:
    category_id = _to_int(value)
    if category_id is None:
        return str(value) if value is not None else "Others"
    return CLASSIFICATION_MAP.get(category_id, f"classification_{category_id}")


def _profile_type_name(value: Any) -> str | None:
    type_id = _to_int(value)
    if type_id is None:
        return str(value) if value is not None else None
    return PROFILE_TYPE_MAP.get(type_id, f"UNKNOWN_{type_id}")


def _stripped_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _item_ref(
    item: Any,
    *,
    item_kind: str,
    metadata_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    item_map = _as_mapping(item)
    item_id = _to_int(item_map.get("id") if item_map else item)
    metadata = metadata_by_id.get(item_id or -1, {})
    name = item_map.get("name") or metadata.get("name")
    extra = item_map.get("extra")
    raw_extra_names = [
        extra_name
        for value in _extra_values(extra)
        if (extra_name := _extra_display_name(value, extra_names_by_id)) is not None
    ]
    extra_names = [
        _normalize_extra_name_for_item(name, extra_name)
        for extra_name in raw_extra_names
    ]
    return {
        "item_kind": item_kind,
        "item_id": item_id,
        "name": name,
        "order": _to_int(item_map.get("order")),
        "quantity": _to_int(item_map.get("q")),
        "extra": extra,
        "extra_names": extra_names,
        "extra_names_json": compact_json(extra_names),
        "extra_json": compact_json(extra) if extra is not None else None,
        "payload": item,
    }


def _normalize_extra_name_for_item(item_name: Any, extra_name: Any) -> str:
    normalized_name = _search_text(item_name)
    extra_text = str(extra_name or "")
    has_cm_or_cm_step = bool(
        re.search(
            r"\bcm\b|(?<![\d=])(?:2\.5|5|7\.5|10|12\.5|15|17\.5|20|25|30)(?!\d)",
            extra_text,
            flags=re.IGNORECASE,
        )
    )
    if "forward deployment" in normalized_name:
        return normalize_forward_deployment_extra(extra_text)
    if normalized_name in {"climb", "jump"}:
        return normalize_movement_extra(extra_text, force=has_cm_or_cm_step)
    if "dodge" in normalized_name:
        return normalize_movement_extra(extra_text, force=has_cm_or_cm_step)
    return extra_text


def _weapon_ref(
    item: Any,
    weapon_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    ref = _item_ref(
        item,
        item_kind="weapon",
        metadata_by_id=weapon_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    metadata = weapon_by_id.get(ref["item_id"] or -1, {})
    mode = metadata.get("mode")
    ammunition = metadata.get("ammunition")
    properties = as_list(metadata.get("properties"))
    variant_key = "|".join(
        [
            f"weapon:{ref['item_id']}",
            f"mode:{_slug(mode)}",
            f"ammo:{_slug(ammunition)}",
            f"burst:{metadata.get('burst') or ''}",
            f"damage:{metadata.get('damage') or ''}",
            "props:" + _slug(",".join(map(str, sorted(properties, key=str)))),
        ]
    )
    return {
        **ref,
        "weapon_id": ref["item_id"],
        "weapon_name": ref["name"],
        "weapon_mode": mode,
        "ammunition": ammunition,
        "burst": metadata.get("burst"),
        "damage": metadata.get("damage"),
        "saving": metadata.get("saving"),
        "properties": properties,
        "properties_json": compact_json(properties),
        "weapon_variant_key": variant_key,
    }


def _skill_ref(
    item: Any,
    skill_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    ref = _item_ref(
        item,
        item_kind="skill",
        metadata_by_id=skill_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    extra = ref.get("extra")
    variant_key = f"skill:{ref['item_id']}|extra:{_slug(compact_json(extra) if extra is not None else '')}"
    return {
        **ref,
        "skill_id": ref["item_id"],
        "skill_name": ref["name"],
        "skill_variant_key": variant_key,
    }


def _equip_ref(
    item: Any,
    equip_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str] | None = None,
) -> dict[str, Any]:
    ref = _item_ref(
        item,
        item_kind="equip",
        metadata_by_id=equip_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    return {
        **ref,
        "equip_id": ref["item_id"],
        "equip_name": ref["name"],
    }


def _refs_from_items(
    source: Mapping[str, Any],
    key: str,
    *,
    item_kind: str,
    metadata_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str] | None = None,
) -> list[dict[str, Any]]:
    refs: list[dict[str, Any]] = []
    for item in as_list(source.get(key)):
        if item_kind == "weapon":
            refs.append(_weapon_ref(item, metadata_by_id, extra_names_by_id))
        elif item_kind == "skill":
            refs.append(_skill_ref(item, metadata_by_id, extra_names_by_id))
        elif item_kind == "equip":
            refs.append(_equip_ref(item, metadata_by_id, extra_names_by_id))
        else:
            refs.append(
                _item_ref(
                    item,
                    item_kind=item_kind,
                    metadata_by_id=metadata_by_id,
                    extra_names_by_id=extra_names_by_id,
                )
            )
    return refs


def _display_name_with_extras(
    ref: Mapping[str, Any],
    *name_keys: str,
    skip_extras: set[str] | None = None,
) -> str | None:
    name = next((ref.get(key) for key in name_keys if ref.get(key) is not None), None)
    if name is None:
        return None
    skipped = {normalize_display_text(value).casefold() for value in (skip_extras or set())}
    extras = [
        normalize_display_text(extra)
        for extra in ref.get("extra_names") or []
        if normalize_display_text(extra).casefold() not in skipped
    ]
    suffix = f" [{', '.join(extras)}]" if extras else ""
    return f"{normalize_display_text(name)}{suffix}"


def _names_json(refs: Sequence[Mapping[str, Any]]) -> str:
    names = [
        name
        for ref in refs
        if (name := _display_name_with_extras(ref, "name")) is not None
    ]
    return compact_json(names)


def _attack_ammo(skill_refs: Sequence[Mapping[str, Any]], attack_name: str) -> str | None:
    for ref in skill_refs:
        if str(ref.get("skill_name") or ref.get("name") or "").lower() != attack_name.lower():
            continue
        for name in ref.get("extra_names") or []:
            display_name = normalize_display_text(name)
            if display_name in AMMO_EXTRA_NAMES:
                return display_name
    return None


DEPLOYABLE_UNIT_OPTION_WEAPON_TERMS = (
    "deployable",
    "mine",
    "crazykoala",
    "crazy koala",
    "dazer",
    "drop bear",
    "madtrap",
    "mad trap",
    "pitcher",
    "deployable repeater",
    "armed turret",
    "armed turrets",
    "wildparrot",
    "wild parrot",
    "wilparrot",
    "wil parrot",
    "fastpanda",
    "fast panda",
)
ALWAYS_DISPLAY_UNIT_OPTION_WEAPON_TERMS = (
    *DEPLOYABLE_UNIT_OPTION_WEAPON_TERMS,
    "direct template",
    "jammer",
)
GENERIC_UNIT_OPTION_SIDEARM_WEAPON_NAMES = (
    "pistol",
    "cc weapon",
    "close combat weapon",
    "knife",
)


def _unit_option_weapon_search_text(ref: Mapping[str, Any]) -> str:
    return " ".join(
        [
            str(ref.get("weapon_name") or ref.get("name") or ""),
            " ".join(map(str, ref.get("properties") or [])),
        ]
    ).casefold()


def _is_deployable_weapon(ref: Mapping[str, Any]) -> bool:
    text = _unit_option_weapon_search_text(ref)
    return any(term in text for term in DEPLOYABLE_UNIT_OPTION_WEAPON_TERMS)


def _is_always_display_unit_option_weapon(ref: Mapping[str, Any]) -> bool:
    text = _unit_option_weapon_search_text(ref)
    return any(term in text for term in ALWAYS_DISPLAY_UNIT_OPTION_WEAPON_TERMS)


def _is_unit_option_sidearm_weapon(ref: Mapping[str, Any]) -> bool:
    name = str(ref.get("weapon_name") or ref.get("name") or "").strip().casefold()
    return name in GENERIC_UNIT_OPTION_SIDEARM_WEAPON_NAMES


def _weapon_display_name(ref: Mapping[str, Any], skill_refs: Sequence[Mapping[str, Any]]) -> str | None:
    name = ref.get("weapon_name") or ref.get("name")
    if name is None:
        return None
    display = str(name)
    if _is_deployable_weapon(ref):
        return _display_name_with_extras(ref, "weapon_name", "name")

    lower_name = display.lower()
    properties = ",".join(map(str, ref.get("properties") or [])).lower()
    if "cc weapon" in lower_name or "cc" in properties:
        ammo = _attack_ammo(skill_refs, "CC Attack")
    else:
        ammo = _attack_ammo(skill_refs, "BS Attack")
    should_prefix_ammo = bool(ammo and not display.lower().startswith(f"{ammo.lower()} "))
    display_with_extras = _display_name_with_extras(
        ref,
        "weapon_name",
        "name",
        skip_extras={ammo} if should_prefix_ammo and ammo else None,
    )
    if display_with_extras is None:
        return None
    if should_prefix_ammo:
        return f"{ammo} {display_with_extras}"
    return display_with_extras


def _weapon_names_json(
    weapon_refs: Sequence[Mapping[str, Any]],
    skill_refs: Sequence[Mapping[str, Any]],
) -> str:
    names = [
        name
        for ref in weapon_refs
        if (name := _weapon_display_name(ref, skill_refs)) is not None
    ]
    return compact_json(names)


def _has_characteristic(characteristic_names: Sequence[str], *names: str) -> bool:
    wanted = {name.lower() for name in names}
    return any(name.lower() in wanted for name in characteristic_names)


def _has_cube(profile: Mapping[str, Any], characteristic_names: Sequence[str]) -> bool:
    if profile.get("str") is True:
        return False
    if _has_characteristic(characteristic_names, "No Cube"):
        return False
    return _has_characteristic(characteristic_names, "Cube", "Cube 2.0")


def _is_hackable(profile_type: str | None) -> bool:
    return profile_type in HACKABLE_PROFILE_TYPES


def _is_non_specialist_chain_of_command(ref: Mapping[str, Any]) -> bool:
    name = str(ref.get("skill_name") or ref.get("name") or "")
    text = " ".join([name, *map(str, ref.get("extra_names") or [])]).casefold()
    return "chain of command" in text and "non specialist" in text


def _is_specialist(skill_refs: Sequence[Mapping[str, Any]]) -> bool:
    for ref in skill_refs:
        name = str(ref.get("skill_name") or ref.get("name") or "").strip()
        normalized_name = name.casefold()
        if _is_non_specialist_chain_of_command(ref):
            continue
        if normalized_name == "chain of command":
            return True
        if normalized_name in SPECIALIST_SKILL_NAMES:
            return True
    return False


def _flatten_text(value: Any) -> str:
    if isinstance(value, Mapping):
        return " ".join(_flatten_text(item) for item in value.values())
    if isinstance(value, Sequence) and not isinstance(value, str | bytes):
        return " ".join(_flatten_text(item) for item in value)
    return str(value or "")


def _search_text(value: Any) -> str:
    ascii_text = unicodedata.normalize("NFKD", normalize_display_text(value or "")).encode("ascii", "ignore").decode("ascii")
    text = ascii_text.casefold().replace("+", " plus ")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _has_skill(skill_refs: Sequence[Mapping[str, Any]], skill_name: str) -> bool:
    wanted = _search_text(skill_name)
    return any(wanted in _search_text(_flatten_text(ref)) for ref in skill_refs)


def _forward_deployment_value(skill_refs: Sequence[Mapping[str, Any]]) -> int | None:
    best: int | None = None
    for ref in skill_refs:
        raw_text = _flatten_text(ref)
        text = _search_text(raw_text)
        if "forward deployment" not in text:
            continue

        numbers = {int(value) for value in re.findall(r"\b(4|8|10|20)\b", raw_text)}
        if numbers.intersection({8, 20}):
            best = 8
        elif numbers.intersection({4, 10}) and best != 8:
            best = 4
        elif best is None:
            best = 4
    return best


def _search_texts(
    *ref_groups: Sequence[Mapping[str, Any]],
    characteristic_names: Sequence[str] = (),
) -> list[str]:
    texts = [
        _search_text(_flatten_text(ref))
        for refs in ref_groups
        for ref in refs
    ]
    texts.extend(_search_text(name) for name in characteristic_names)
    return [text for text in texts if text]


def _raw_texts(
    *ref_groups: Sequence[Mapping[str, Any]],
    characteristic_names: Sequence[str] = (),
) -> list[str]:
    texts = [
        _flatten_text(ref)
        for refs in ref_groups
        for ref in refs
    ]
    texts.extend(str(name) for name in characteristic_names)
    return [text for text in texts if text]


def _has_text(texts: Sequence[str], *phrases: str) -> bool:
    return any(_search_text(phrase) in text for text in texts for phrase in phrases)


def _has_cautious_movement_access(profile_type: str | None, texts: Sequence[str]) -> bool:
    if profile_type in {"TAG", "VH"}:
        return False
    return not _has_text(texts, "Motorcycle", "Motorbike")


def _has_prone_access(profile_type: str | None, texts: Sequence[str]) -> bool:
    if profile_type in {"TAG", "VH"}:
        return False
    if _has_text(texts, "Aerial", "Motorcycle", "Motorbike"):
        return False
    return True


def _silhouette_step_below_5(silhouette: int | None) -> int:
    if silhouette is None:
        return 0
    return max(5 - silhouette, 0)


def _plus_values(raw_text: str) -> list[int]:
    return [int(value) for value in re.findall(r"(?:\+|plus)\s*(\d+)", raw_text, re.IGNORECASE)]


def _ref_extra_text(ref: Mapping[str, Any]) -> str:
    extra_names = " ".join(map(str, ref.get("extra_names") or []))
    return extra_names or _flatten_text(ref)


def _movement_bonus_value(refs: Sequence[Mapping[str, Any]], keyword: str) -> int:
    wanted = _search_text(keyword)
    values: list[int] = []
    for ref in refs:
        if wanted not in _search_text(_flatten_text(ref)):
            continue
        values.extend(_plus_values(_ref_extra_text(ref)))
    return max(values) if values else 0


def _is_dodge_movement_ref(ref: Mapping[str, Any]) -> bool:
    text = _search_text(_flatten_text(ref))
    extra_text = _ref_extra_text(ref)
    extra_search = _search_text(extra_text)
    return (
        bool(re.search(r"(?:\+|plus)\s*\d+\s*(?:\"|inch|inches)\b", extra_text, re.IGNORECASE))
        or "movement" in text
        or "move" in text
        or "movement" in extra_search
        or "move" in extra_search
    )


def _dodge_movement_bonus(skill_refs: Sequence[Mapping[str, Any]]) -> int:
    values: list[int] = []
    for ref in skill_refs:
        text = _search_text(_flatten_text(ref))
        if "dodge" not in text:
            continue
        plus_values = _plus_values(_ref_extra_text(ref))
        if _is_dodge_movement_ref(ref):
            values.extend(plus_values)
        else:
            values.extend(value for value in plus_values if value <= 2)
    return max(values) if values else 0


def _dodge_mod_bonus(skill_refs: Sequence[Mapping[str, Any]]) -> int:
    values: list[int] = []
    for ref in skill_refs:
        text = _search_text(_flatten_text(ref))
        if "dodge" not in text:
            continue
        if _is_dodge_movement_ref(ref):
            continue
        values.extend(value for value in _plus_values(_ref_extra_text(ref)) if value > 2)
    return max(values) if values else 0


def _has_smoke_access(weapon_refs: Sequence[Mapping[str, Any]]) -> bool:
    texts = _search_texts(weapon_refs)
    return _has_text(texts, "Smoke Grenades", "Smoke Grenade Launcher")


def _has_eclipse_access(weapon_refs: Sequence[Mapping[str, Any]]) -> bool:
    texts = _search_texts(weapon_refs)
    return _has_text(texts, "Eclipse Grenade", "Eclipse Grenade Launcher")


def _has_discoballer_access(weapon_refs: Sequence[Mapping[str, Any]]) -> bool:
    texts = _search_texts(weapon_refs)
    return _has_text(texts, "Discoballer", "Disco Baller")


def _has_white_noise_access(
    *ref_groups: Sequence[Mapping[str, Any]],
    characteristic_names: Sequence[str] = (),
) -> bool:
    searchable_values = [
        _flatten_text(ref)
        for refs in ref_groups
        for ref in refs
    ]
    searchable_values.extend(characteristic_names)
    return any(
        term in str(value).casefold()
        for value in searchable_values
        for term in WHITE_NOISE_TERMS
    )


def _compact_json_list(value: Any) -> list[Any]:
    if value is None:
        return []
    try:
        loaded = json.loads(str(value))
    except (TypeError, ValueError, json.JSONDecodeError):
        return []
    return loaded if isinstance(loaded, list) else []


def _swc_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _is_inactive_symbiont_armor_profile_name(value: Any) -> bool:
    return INACTIVE_SYMBIONT_ARMOR_PROFILE_NAME in _search_text(value)


def _apply_inactive_symbiont_armor_na_values(row: dict[str, Any]) -> None:
    if not _is_inactive_symbiont_armor_profile_name(row.get("profile_name")):
        return
    for column in INACTIVE_SYMBIONT_ARMOR_NULL_COLUMNS:
        row[column] = None
    for column in INACTIVE_SYMBIONT_ARMOR_NA_COLUMNS:
        row[column] = "N/A"


def _profile_summary_values(row: Mapping[str, Any]) -> list[str]:
    values: list[str] = []
    for key in (
        "isc",
        "profile_name",
        "option_name",
        "unit_option_name",
        "type",
    ):
        value = row.get(key)
        if value is not None:
            values.append(str(value))
    for key in (
        "skill_names_json",
        "equipment_names_json",
        "weapon_names_json",
        "has_vision_control",
    ):
        values.extend(str(item) for item in _compact_json_list(row.get(key)))
    return values


def _summary_text(values: Sequence[str]) -> str:
    return _search_text(" ".join(values))


def _has_raw_phrase(values: Sequence[str], phrase: str) -> bool:
    phrase_text = _search_text(phrase)
    return any(phrase_text in _search_text(value) for value in values)


def _modifier_key(value: Any) -> str:
    return re.sub(r"\s+", "", str(value).casefold()) if str(value).startswith("+") else (
        " ".join(str(value).casefold().split())
    )


def _modifier_values_for_name(values: Sequence[str], name: str) -> set[str]:
    name_pattern = r"\s+".join(re.escape(part) for part in str(name).split())
    pattern = re.compile(rf"\b{name_pattern}\s*\[([^\]]+)\]", flags=re.IGNORECASE)
    modifiers: set[str] = set()
    for value in values:
        for match in pattern.finditer(str(value)):
            parts = re.split(r"\s*(?:,|\|)\s*", match.group(1))
            modifiers.update(_modifier_key(part) for part in parts if part.strip())
    return modifiers


def _has_named_modifier(values: Sequence[str], name: str, modifier: str) -> bool:
    return _modifier_key(modifier) in _modifier_values_for_name(values, name)


def _has_msv_level(values: Sequence[str], level: int) -> bool:
    for value in values:
        raw = str(value).casefold()
        compact = re.sub(r"[^a-z0-9]+", "", raw)
        if f"msv{level}" in compact:
            return True
        if "multispectralvisor" not in compact and "multispectral visor" not in raw:
            continue
        if re.search(rf"\bvisor\s+(?:l|level)?\s*{level}\b", raw):
            return True
    return False


def _has_mimetism(values: Sequence[str], modifier: str) -> bool:
    return any(
        "mimetism" in str(value).casefold() and modifier in str(value)
        for value in values
    )


def _summary_column(labels: Sequence[str]) -> str:
    return ", ".join(dict.fromkeys(label for label in labels if label))


def _leadership_summary(values: Sequence[str]) -> str:
    text = _summary_text(values)
    labels: list[str] = []
    if "lieutenant" in text or re.search(r"\blt\b", text):
        labels.append("LT")
    if "chain of command" in text:
        labels.append("CoC")
    if "warhorse" in text:
        labels.append("Warhorse")
    if re.search(r"\bnco\b", text):
        labels.append("NCO")
    if "tactical awareness" in text or "tacaware" in text or "tacware" in text:
        labels.append("Tacaware")
    if "strategos" in text:
        labels.append("Strategos")
    if "inspiring leadership" in text:
        labels.append("Inspiring Leadership")
    if "counterintelligence" in text:
        labels.append("Counterintelligence")
    return _summary_column(labels)


def _offense_summary(values: Sequence[str]) -> str:
    labels: list[str] = []
    if _has_msv_level(values, 1):
        labels.append("MSV1")
    if _has_msv_level(values, 2):
        labels.append("MSV2")
    if _has_msv_level(values, 3):
        labels.append("MSV3")
    if _has_raw_phrase(values, "Marksmanship"):
        labels.append("Marksmanship")
    for modifier in ("-3", "+1B", "+1SD", "Continuous Damage"):
        if _has_named_modifier(values, "BS Attack", modifier):
            labels.append(f"BS Attack [{modifier}]")
    return _summary_column(labels)


def _defense_summary(values: Sequence[str]) -> str:
    labels: list[str] = []
    if _has_mimetism(values, "-3"):
        labels.append("mim3")
    if _has_mimetism(values, "-6"):
        labels.append("mim6")
    if _has_raw_phrase(values, "Nanoscreen"):
        labels.append("nanoscreen")
    for modifier in ("ARM", "Enhanced", "AP"):
        if _has_named_modifier(values, "Immunity", modifier):
            labels.append(f"Immunity ({modifier})")
    for phrase in (
        "Remote Presence",
        "Regeneration",
        "Camouflage",
        "No Wound Incapacitation",
        "Dogged",
    ):
        if _has_raw_phrase(values, phrase):
            labels.append(phrase)
    return _summary_column(labels)


def _aro_summary(values: Sequence[str]) -> str:
    labels: list[str] = []
    for phrase in ("Neurocinetics", "Total Reaction", "Sapper"):
        if _has_raw_phrase(values, phrase):
            labels.append(phrase)
    if _has_named_modifier(values, "BS Attack", "+1SD"):
        labels.append("BS Attack [+1SD]")
    return _summary_column(labels)


def _add_swc_prediction_and_summary_columns(rows: list[dict[str, Any]]) -> None:
    from .cost_analysis import (
        swc_cost_heuristic,
        swc_profile_category_flags,
    )

    for row in rows:
        if _is_inactive_symbiont_armor_profile_name(row.get("profile_name")):
            row["predicted_swc"] = None
            row["delta_prediction"] = None
            row["swc_heuristic_rules_json"] = "N/A"
        else:
            predicted_swc, rules = swc_cost_heuristic(row)
            row["predicted_swc"] = predicted_swc
            actual_swc = _swc_float(row.get("swc"))
            row["delta_prediction"] = (
                round(actual_swc - predicted_swc, 3) if actual_swc is not None else None
            )
            row["swc_heuristic_rules_json"] = compact_json(rules)
        row.update(swc_profile_category_flags(row))
        _apply_inactive_symbiont_armor_na_values(row)

        values = _profile_summary_values(row)
        row["Leadership"] = _leadership_summary(values)
        row["Offense"] = _offense_summary(values)
        row["Defense"] = _defense_summary(values)
        row["ARO"] = _aro_summary(values)


def _has_vision_control(
    weapon_refs: Sequence[Mapping[str, Any]],
    skill_refs: Sequence[Mapping[str, Any]],
    equipment_refs: Sequence[Mapping[str, Any]],
) -> str:
    found: set[str] = set()
    main_weapon_markers = {
        (ref.get("weapon_name"), ref.get("weapon_variant_key"))
        for ref in _main_weapon_refs(weapon_refs)
    }
    has_visible_plain_grenade_launcher = any(
        (ref.get("weapon_name"), ref.get("weapon_variant_key")) in main_weapon_markers
        and "grenade launcher" in (text := _search_text(_weapon_display_name(ref, skill_refs) or ""))
        and "smoke grenade launcher" not in text
        and "eclipse grenade launcher" not in text
        for ref in weapon_refs
    )
    for ref in weapon_refs:
        text = _search_text(_weapon_display_name(ref, skill_refs) or "")
        is_main_weapon = (ref.get("weapon_name"), ref.get("weapon_variant_key")) in main_weapon_markers
        if "smoke grenade launcher" in text:
            if is_main_weapon or not has_visible_plain_grenade_launcher:
                found.add("Smoke Grenade Launcher")
        elif "smoke grenades" in text or "smoke grenade" in text:
            found.add("Smoke Grenades")

        if "eclipse grenade launcher" in text:
            if is_main_weapon or not has_visible_plain_grenade_launcher:
                found.add("Eclipse Grenade Launcher")
        elif "eclipse grenade" in text:
            found.add("Eclipse Grenade")
        if "discoballer" in text or "disco baller" in text or "disco ball" in text:
            found.add("Disco Baller")

    searchable_refs = [*skill_refs, *equipment_refs, *weapon_refs]
    searchable_texts = _search_texts(searchable_refs)
    if any(
        term in _flatten_text(ref).casefold()
        for ref in searchable_refs
        for term in WHITE_NOISE_TERMS
    ):
        found.add("White Noise")
    if _has_text(searchable_texts, "Hacking Device Plus"):
        found.add("Hacking Device Plus")

    values: list[str] = []
    for value in (
        "Smoke Grenades",
        "Smoke Grenade Launcher",
        "Eclipse Grenade",
        "Eclipse Grenade Launcher",
        "Disco Baller",
        "Hacking Device Plus",
        "White Noise",
    ):
        if value in found:
            values.append(value)
    return compact_json(values)


def _dedupe_refs(refs: Sequence[Mapping[str, Any]], *keys: str) -> list[Mapping[str, Any]]:
    seen: set[tuple[Any, ...]] = set()
    deduped: list[Mapping[str, Any]] = []
    for ref in refs:
        marker = tuple(ref.get(key) for key in keys) if keys else tuple(sorted(ref.items()))
        if marker in seen:
            continue
        seen.add(marker)
        deduped.append(ref)
    return deduped


def _main_weapon_refs(weapon_refs: Sequence[Mapping[str, Any]], limit: int = 2) -> list[Mapping[str, Any]]:
    deduped = _dedupe_refs(weapon_refs, "weapon_name", "weapon_variant_key")
    display_weapons = [
        ref
        for ref in deduped
        if not _is_unit_option_sidearm_weapon(ref) or _is_always_display_unit_option_weapon(ref)
    ]
    non_cc = [
        ref
        for ref in deduped
        if "cc weapon" not in str(ref.get("weapon_name") or "").lower()
        and "cc" not in ",".join(map(str, ref.get("properties") or [])).lower()
    ]
    selected = list(display_weapons or (non_cc or deduped)[:limit])
    selected_markers = {
        (ref.get("weapon_name"), ref.get("weapon_variant_key")) for ref in selected
    }
    for ref in deduped:
        marker = (ref.get("weapon_name"), ref.get("weapon_variant_key"))
        if marker in selected_markers or not _is_always_display_unit_option_weapon(ref):
            continue
        selected.append(ref)
        selected_markers.add(marker)
    return selected


UNIT_OPTION_PROFILE_SKILL_TAG_EXCLUDES = {
    "bs attack",
    "cc attack",
    "irregular",
    "regular",
    "warhorse",
}


def _unit_option_skill_refs(
    profile_skill_refs: Sequence[Mapping[str, Any]],
    option_skill_refs: Sequence[Mapping[str, Any]],
) -> list[Mapping[str, Any]]:
    profile_display_refs = [
        ref
        for ref in profile_skill_refs
        if _search_text(ref.get("skill_name") or ref.get("name")) not in UNIT_OPTION_PROFILE_SKILL_TAG_EXCLUDES
    ]
    if not option_skill_refs:
        return profile_display_refs
    return [*profile_display_refs, *option_skill_refs]


def _describe_unit_option(
    *,
    option_name: Any,
    profile_name: Any,
    skill_refs: Sequence[Mapping[str, Any]],
    equipment_refs: Sequence[Mapping[str, Any]],
    weapon_refs: Sequence[Mapping[str, Any]],
) -> str:
    display_name = str(option_name or profile_name or "Unknown")
    title = f"'{display_name}'"

    tag_names: list[str] = []
    seen_tag_names: set[str] = set()
    for ref, name_keys in [
        *(
            (ref, ("skill_name", "name"))
            for ref in _dedupe_refs(skill_refs, "skill_name", "skill_variant_key")
        ),
        *(
            (ref, ("equip_name", "name"))
            for ref in _dedupe_refs(equipment_refs, "equip_name", "item_id", "extra_names_json")
        ),
    ]:
        name = _display_name_with_extras(ref, *name_keys)
        if name is None or name in seen_tag_names:
            continue
        tag_names.append(str(name))
        seen_tag_names.add(str(name))
    tags = f" [{', '.join(tag_names)}]" if tag_names else ""

    weapon_names = [
        str(name)
        for ref in _main_weapon_refs(weapon_refs)
        if (name := _weapon_display_name(ref, skill_refs)) is not None
    ]
    weapons = ", ".join(weapon_names) or "-"
    return f"{title}{tags}: [{weapons}]"


def _describe_option_name(
    *,
    option_name: Any,
    profile_name: Any,
    skill_refs: Sequence[Mapping[str, Any]],
    equipment_refs: Sequence[Mapping[str, Any]],
) -> str:
    display_name = str(option_name or profile_name or "Unknown")
    tag_names: list[str] = []
    seen_tag_names: set[str] = set()
    for ref, name_keys in [
        *(
            (ref, ("skill_name", "name"))
            for ref in _dedupe_refs(skill_refs, "skill_name", "skill_variant_key")
        ),
        *(
            (ref, ("equip_name", "name"))
            for ref in _dedupe_refs(equipment_refs, "equip_name", "item_id", "extra_names_json")
        ),
    ]:
        name = _display_name_with_extras(ref, *name_keys)
        if name is None or name in seen_tag_names:
            continue
        tag_names.append(str(name))
        seen_tag_names.add(str(name))
    return f"{display_name} [{', '.join(tag_names)}]" if tag_names else display_name


def _has_lieutenant_marker(
    skill_refs: Sequence[Mapping[str, Any]],
    *,
    has_lieutenant_order: bool,
) -> bool:
    if has_lieutenant_order:
        return True
    return any("lieutenant" in _search_text(_flatten_text(ref)) for ref in skill_refs)


def _matches_known_swc_exception_name(
    name_pattern: str,
    *,
    name_values: Sequence[str],
    context_values: Sequence[str],
) -> bool:
    if any(name_pattern in value for value in name_values):
        return True

    context_candidates = [name_pattern]
    if name_pattern.startswith("in "):
        context_candidates.append(name_pattern[3:])
    return any(
        candidate == value
        or (
            (compact_candidate := candidate.replace(" ", ""))
            and compact_candidate == value.replace(" ", "")
        )
        for candidate in context_candidates
        for value in context_values
    )


def _known_swc_qualifier_candidates(qualifier_text: str) -> tuple[str, ...]:
    candidates = [qualifier_text]
    if qualifier_text.startswith("in "):
        candidates.append(qualifier_text[3:].strip())
    if qualifier_text.endswith(" skill"):
        candidates.append(qualifier_text.removesuffix(" skill").strip())

    unique_candidates: list[str] = []
    seen: set[str] = set()
    for candidate in candidates:
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        unique_candidates.append(candidate)
    return tuple(unique_candidates)


def _matches_known_swc_exception(
    *,
    patterns: Sequence[str],
    option_name: Any,
    profile_name: Any,
    unit_option_name: Any,
    profile_type: Any,
    sectorial_name: Any,
    faction_name: Any,
    skill_refs: Sequence[Mapping[str, Any]],
    weapon_refs: Sequence[Mapping[str, Any]],
    has_lieutenant_order: bool,
) -> bool:
    name_values = [
        _search_text(value)
        for value in (option_name, profile_name, unit_option_name)
        if value is not None and str(value).strip()
    ]
    weapon_values = [
        _search_text(name)
        for ref in weapon_refs
        if (name := _weapon_display_name(ref, skill_refs)) is not None
    ]
    sectorial_values = [
        _search_text(value)
        for value in (sectorial_name,)
        if value is not None and str(value).strip()
    ]
    faction_values = [
        _search_text(value)
        for value in (faction_name,)
        if value is not None and str(value).strip()
    ]
    context_values = [*sectorial_values, *faction_values]
    qualifier_values = [
        *name_values,
        *weapon_values,
        *(_search_text(value) for value in (profile_type,) if value is not None),
        *context_values,
        *(_search_text(_flatten_text(ref)) for ref in skill_refs),
    ]
    has_lieutenant = _has_lieutenant_marker(
        skill_refs,
        has_lieutenant_order=has_lieutenant_order,
    )

    for raw_pattern in patterns:
        parts = [part.strip() for part in str(raw_pattern).split(",") if part.strip()]
        if not parts:
            continue
        name_pattern = _search_text(parts[0])
        if not name_pattern or not _matches_known_swc_exception_name(
            name_pattern,
            name_values=name_values,
            context_values=sectorial_values,
        ):
            continue

        matched = True
        for qualifier in parts[1:]:
            qualifier_text = _search_text(qualifier)
            if qualifier_text == "lieutenant":
                matched = matched and has_lieutenant
            else:
                is_negative = qualifier_text.startswith("without ")
                if is_negative:
                    qualifier_text = qualifier_text.removeprefix("without ").strip()
                qualifier_candidates = _known_swc_qualifier_candidates(qualifier_text)
                qualifier_matched = any(
                    candidate in value
                    or (
                        (compact_candidate := candidate.replace(" ", ""))
                        and compact_candidate in value.replace(" ", "")
                    )
                    for candidate in qualifier_candidates
                    for value in qualifier_values
                )
                matched = matched and (not qualifier_matched if is_negative else qualifier_matched)
            if not matched:
                break
        if matched:
            return True
    return False


def _known_swc_exception_groups(
    known_swc_exceptions: Mapping[str, Sequence[str]] | Sequence[str] | None,
) -> dict[str, tuple[str, ...]]:
    if known_swc_exceptions is None:
        return {
            label: tuple(DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS[label])
            for label in KNOWN_SWC_EXCEPTION_LABELS
        }
    if isinstance(known_swc_exceptions, Mapping):
        return {
            label: tuple(known_swc_exceptions.get(label, ()))
            for label in KNOWN_SWC_EXCEPTION_LABELS
        }
    return {
        label: tuple(known_swc_exceptions) if label == "over_but_fair" else ()
        for label in KNOWN_SWC_EXCEPTION_LABELS
    }


def _known_swc_exception_label(
    *,
    groups: Mapping[str, Sequence[str]],
    option_name: Any,
    profile_name: Any,
    unit_option_name: Any,
    profile_type: Any,
    sectorial_name: Any,
    faction_name: Any,
    skill_refs: Sequence[Mapping[str, Any]],
    weapon_refs: Sequence[Mapping[str, Any]],
    has_lieutenant_order: bool,
) -> str:
    for label in KNOWN_SWC_EXCEPTION_LABELS:
        if _matches_known_swc_exception(
            patterns=groups.get(label, ()),
            option_name=option_name,
            profile_name=profile_name,
            unit_option_name=unit_option_name,
            profile_type=profile_type,
            sectorial_name=sectorial_name,
            faction_name=faction_name,
            skill_refs=skill_refs,
            weapon_refs=weapon_refs,
            has_lieutenant_order=has_lieutenant_order,
        ):
            return label
    return "N/A"


def _swc_value(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if text == "-":
        return "0"
    if text.startswith("+"):
        return f"-{text[1:].strip()}"
    return text


def _order_count(option: Mapping[str, Any], order_type: str) -> int | None:
    total = 0
    found = False
    for order in as_list(option.get("orders")):
        order_map = _as_mapping(order)
        if str(order_map.get("type") or "").upper() == order_type:
            found = True
            total += _to_int(order_map.get("total")) or 0
    return total if found else None


def _has_order(option: Mapping[str, Any], order_type: str) -> bool:
    return bool(_order_count(option, order_type))


def _fireteam_rows(
    payload: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    source_file: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for source_key in ("fireteams", "fireteamChart"):
        raw_source = payload.get(source_key)
        if source_key == "fireteamChart":
            chart = _as_mapping(raw_source)
            teams = as_list(chart.get("teams")) if chart else []
        else:
            teams = as_list(raw_source)
        for index, item in enumerate(teams, start=1):
            item_map = _as_mapping(item)
            if source_key == "fireteamChart" and item_map:
                team_name = item_map.get("name") or item_map.get("label")
                wildcard_team = "wildcard" in str(team_name or "").casefold()
                for unit_index, unit_item in enumerate(as_list(item_map.get("units")), start=1):
                    unit_item_map = _as_mapping(unit_item)
                    role = unit_item_map.get("comment") or ("wildcard" if wildcard_team else "member")
                    rows.append(
                        {
                            "game": game,
                            "target_id": target_id,
                            "fireteam_id": index * 1000 + unit_index,
                            "fireteam_name": team_name,
                            "fireteam_kind": source_key,
                            "unit_id": None,
                            "profile_id": None,
                            "option_id": None,
                            "role": role,
                            "minimum_count": _to_int(unit_item_map.get("min") or unit_item_map.get("minimum")),
                            "maximum_count": _to_int(unit_item_map.get("max") or unit_item_map.get("maximum")),
                            "counts_as_json": compact_json(item_map.get("type")),
                            "wildcard": True if wildcard_team else None,
                            "requirement_json": compact_json(unit_item),
                            "payload_json": compact_json(item),
                            "source_file": source_file,
                            "unit_slug": unit_item_map.get("slug"),
                            "unit_name": unit_item_map.get("name"),
                            "unit_comment": unit_item_map.get("comment"),
                            "fireteam_types": as_list(item_map.get("type")),
                        }
                    )
                continue
            rows.append(
                {
                    "game": game,
                    "target_id": target_id,
                    "fireteam_id": _to_int(item_map.get("id")) or index,
                    "fireteam_name": item_map.get("name") or item_map.get("label"),
                    "fireteam_kind": source_key,
                    "unit_id": _to_int(item_map.get("unit") or item_map.get("unit_id")),
                    "profile_id": _to_int(item_map.get("profile") or item_map.get("profile_id")),
                    "option_id": _to_int(item_map.get("option") or item_map.get("option_id")),
                    "role": item_map.get("role") or item_map.get("type"),
                    "minimum_count": _to_int(item_map.get("min") or item_map.get("minimum")),
                    "maximum_count": _to_int(item_map.get("max") or item_map.get("maximum")),
                    "counts_as_json": compact_json(item_map.get("countsAs"))
                    if "countsAs" in item_map
                    else None,
                    "wildcard": item_map.get("wildcard")
                    if isinstance(item_map.get("wildcard"), bool)
                    else None,
                    "requirement_json": compact_json(item_map.get("requirements"))
                    if "requirements" in item_map
                    else None,
                    "payload_json": compact_json(item),
                    "source_file": source_file,
                }
            )
    return rows


def _relation_record(
    payload: Any,
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None = None,
    profile_id: int | None = None,
    option_scope: str | None = None,
    option_id: int | None = None,
    relation_kind: str,
    owner: str,
    source_file: str,
) -> dict[str, Any]:
    payload_map = _as_mapping(payload)
    related_value = payload_map.get("id") if payload_map else payload
    return {
        "game": game,
        "target_id": target_id,
        "unit_id": unit_id,
        "profile_group_id": profile_group_id,
        "profile_id": profile_id,
        "option_scope": option_scope,
        "option_id": option_id,
        "relation_kind": relation_kind,
        "related_unit_id": _to_int(payload_map.get("unit_id") or payload_map.get("unit")),
        "related_profile_id": _to_int(payload_map.get("profile_id") or payload_map.get("profile")),
        "related_option_id": _to_int(payload_map.get("option_id") or payload_map.get("option")),
        "related_item_id": _to_int(payload_map.get("item_id") or related_value),
        "related_item_kind": payload_map.get("item_kind"),
        "required": payload_map.get("required") if isinstance(payload_map.get("required"), bool) else None,
        "quantity": _to_int(payload_map.get("q") or payload_map.get("quantity")),
        "owner": owner,
        "payload_json": compact_json(payload),
        "source_file": source_file,
    }


def _relation_rows_for_unit(
    unit: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    source_file: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for relation in as_list(unit.get("relations")):
        rows.append(
            _relation_record(
                relation,
                game=game,
                target_id=target_id,
                unit_id=unit_id,
                relation_kind="unknown",
                owner="unit",
                source_file=source_file,
            )
        )
    return rows


def _relation_rows_for_source(
    source: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None,
    profile_id: int | None = None,
    option_scope: str | None = None,
    option_id: int | None = None,
    owner: str,
    source_file: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for key, relation_kind in (("peripheral", "peripheral"), ("includes", "include")):
        for item in as_list(source.get(key)):
            rows.append(
                _relation_record(
                    item,
                    game=game,
                    target_id=target_id,
                    unit_id=unit_id,
                    profile_group_id=profile_group_id,
                    profile_id=profile_id,
                    option_scope=option_scope,
                    option_id=option_id,
                    relation_kind=relation_kind,
                    owner=owner,
                    source_file=source_file,
                )
            )
    return rows


def _unit_summary(
    unit: Mapping[str, Any],
    *,
    weapon_by_id: Mapping[int, Mapping[str, Any]],
    skill_by_id: Mapping[int, Mapping[str, Any]],
    equip_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str],
    group_id: int | None = None,
    profile_id: int | None = None,
    option_id: int | None = None,
) -> dict[str, Any]:
    groups = as_list(unit.get("profileGroups"))
    group = _find_mapping_by_id(groups, group_id) or next(
        (item for item in groups if isinstance(item, Mapping)),
        {},
    )
    profiles = as_list(group.get("profiles"))
    options = as_list(group.get("options"))
    profile = _find_mapping_by_id(profiles, profile_id) or next(
        (item for item in profiles if isinstance(item, Mapping)),
        {},
    )
    option = _find_mapping_by_id(options, option_id) or next(
        (item for item in options if isinstance(item, Mapping)),
        {},
    )
    move = as_list(profile.get("move"))
    profile_skills = _refs_from_items(
        profile,
        "skills",
        item_kind="skill",
        metadata_by_id=skill_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    option_skills = _refs_from_items(
        option,
        "skills",
        item_kind="skill",
        metadata_by_id=skill_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    profile_weapons = _refs_from_items(
        profile,
        "weapons",
        item_kind="weapon",
        metadata_by_id=weapon_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    option_weapons = _refs_from_items(
        option,
        "weapons",
        item_kind="weapon",
        metadata_by_id=weapon_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    profile_equipment = _refs_from_items(
        profile,
        "equip",
        item_kind="equip",
        metadata_by_id=equip_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    option_equipment = _refs_from_items(
        option,
        "equip",
        item_kind="equip",
        metadata_by_id=equip_by_id,
        extra_names_by_id=extra_names_by_id,
    )
    weapon_refs = profile_weapons + option_weapons
    skill_refs = profile_skills + option_skills
    return {
        "unit_id": _to_int(unit.get("id")),
        "isc": unit.get("isc"),
        "name": unit.get("name"),
        "profile_group_id": _to_int(group.get("id")),
        "profile_id": _to_int(profile.get("id")),
        "option_id": _to_int(option.get("id")),
        "option_name": option.get("name"),
        "points": _to_int(option.get("points")),
        "swc": option.get("swc"),
        "attributes": {
            "move": move,
            "cc": _to_int(profile.get("cc")),
            "bs": _to_int(profile.get("bs")),
            "ph": _to_int(profile.get("ph")),
            "wip": _to_int(profile.get("wip")),
            "arm": _to_int(profile.get("arm")),
            "bts": _to_int(profile.get("bts")),
            "w": _to_int(profile.get("w")),
            "s": _to_int(profile.get("s")),
            "ava": _to_int(profile.get("ava")),
            "type": _profile_type_name(profile.get("type")),
        },
        "skills": skill_refs,
        "weapons": weapon_refs,
        "weapon_names": [
            name
            for ref in weapon_refs
            if (name := _weapon_display_name(ref, skill_refs)) is not None
        ],
        "main_weapons": _main_weapon_refs(weapon_refs),
        "equipment": profile_equipment + option_equipment,
    }


def _related_unit_ids(items: Sequence[Any]) -> list[int]:
    ids: list[int] = []
    for item in items:
        item_map = _as_mapping(item)
        related_value = (
            item_map.get("unit_id")
            or item_map.get("unit")
            or item_map.get("related_unit_id")
            or item_map.get("item_id")
            or item_map.get("id")
            if item_map
            else item
        )
        item_id = _to_int(related_value)
        if item_id is not None and item_id not in ids:
            ids.append(item_id)
    return ids


def _summary_key(summary: Mapping[str, Any]) -> tuple[int | None, int | None, int | None]:
    return (
        _to_int(summary.get("unit_id")),
        _to_int(summary.get("profile_group_id")),
        _to_int(summary.get("option_id")),
    )


def _summary_points(summary: Mapping[str, Any]) -> int:
    return _to_int(summary.get("points")) or 0


def _dedupe_summaries(summaries: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    deduped: list[Mapping[str, Any]] = []
    seen: set[tuple[int | None, int | None, int | None]] = set()
    for summary in summaries:
        key = _summary_key(summary)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(summary)
    return deduped


def _best_summary(summaries: Sequence[Mapping[str, Any]]) -> Mapping[str, Any] | None:
    if not summaries:
        return None
    return max(
        summaries,
        key=lambda summary: (
            _summary_points(summary),
            _to_int(summary.get("unit_id")) or -1,
            _to_int(summary.get("option_id")) or -1,
        ),
    )


def _summaries_for_ids(
    ids: Sequence[int],
    unit_summaries: Mapping[int, Mapping[str, Any]],
) -> list[Mapping[str, Any]]:
    return [unit_summaries[item_id] for item_id in ids if item_id in unit_summaries]


def _summary_for_include(
    unit: Mapping[str, Any],
    item: Any,
    *,
    unit_summaries: Mapping[int, Mapping[str, Any]],
    weapon_by_id: Mapping[int, Mapping[str, Any]],
    skill_by_id: Mapping[int, Mapping[str, Any]],
    equip_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str],
) -> Mapping[str, Any] | None:
    item_map = _as_mapping(item)
    related_unit_id = _to_int(
        item_map.get("unit_id") or item_map.get("unit") or item_map.get("related_unit_id")
    )
    if related_unit_id is not None:
        return unit_summaries.get(related_unit_id)
    group_id = _to_int(item_map.get("group") or item_map.get("profile_group_id"))
    profile_id = _to_int(item_map.get("profile") or item_map.get("profile_id"))
    option_id = _to_int(item_map.get("option") or item_map.get("option_id"))
    if group_id is None and profile_id is None and option_id is None:
        return None
    return _unit_summary(
        unit,
        weapon_by_id=weapon_by_id,
        skill_by_id=skill_by_id,
        equip_by_id=equip_by_id,
        extra_names_by_id=extra_names_by_id,
        group_id=group_id,
        profile_id=profile_id,
        option_id=option_id,
    )


def _include_summaries(
    unit: Mapping[str, Any],
    sources: Sequence[Mapping[str, Any]],
    *,
    unit_summaries: Mapping[int, Mapping[str, Any]],
    weapon_by_id: Mapping[int, Mapping[str, Any]],
    skill_by_id: Mapping[int, Mapping[str, Any]],
    equip_by_id: Mapping[int, Mapping[str, Any]],
    extra_names_by_id: Mapping[int, str],
) -> list[Mapping[str, Any]]:
    summaries: list[Mapping[str, Any]] = []
    for source in sources:
        for item in as_list(source.get("includes")):
            summary = _summary_for_include(
                unit,
                item,
                unit_summaries=unit_summaries,
                weapon_by_id=weapon_by_id,
                skill_by_id=skill_by_id,
                equip_by_id=equip_by_id,
                extra_names_by_id=extra_names_by_id,
            )
            if summary is not None:
                summaries.append(summary)
    return _dedupe_summaries(summaries)


def _fireteam_refs_for_unit(
    fireteam_rows: Sequence[Mapping[str, Any]],
    *,
    unit_id: int | None,
    unit_slug: Any = None,
    unit_names: Sequence[Any] = (),
    profile_id: int | None,
    option_id: int | None,
) -> list[Mapping[str, Any]]:
    direct: list[Mapping[str, Any]] = []
    global_wildcards: list[Mapping[str, Any]] = []
    slug = str(unit_slug or "").casefold()
    names = {str(name).casefold() for name in unit_names if name is not None}
    for row in fireteam_rows:
        is_global_wildcard = row.get("wildcard") is True and not any(
            row.get(key) is not None for key in ("unit_id", "profile_id", "option_id", "unit_slug")
        )
        if is_global_wildcard:
            global_wildcards.append({**row, "match_reason": "global_wildcard"})
            continue
        row_slug = str(row.get("unit_slug") or "").casefold()
        row_name = str(row.get("unit_name") or "").casefold()
        if (
            row.get("unit_id") == unit_id
            or row.get("profile_id") == profile_id
            or row.get("option_id") == option_id
            or (row_slug and row_slug == slug)
            or (row_name and row_name in names)
        ):
            direct.append({**row, "match_reason": "direct"})

    if any(row.get("wildcard") is True for row in direct):
        return [{**row, "match_reason": "wildcard_unit"} for row in fireteam_rows]
    return direct + global_wildcards


def _unique_units(unit_list: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    seen: set[str] = set()
    unique: list[Mapping[str, Any]] = []
    for unit in unit_list:
        key = json.dumps(
            unit,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            default=str,
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(unit)
    return unique


def _unit_belongs_to_target(unit: Mapping[str, Any], target_id: int) -> bool:
    faction_ids = {_to_int(value) for value in as_list(unit.get("factions"))}
    faction_ids.discard(None)
    return target_id in faction_ids


def build_analysis_records(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    game: str = "N5",
    known_swc_exceptions: Mapping[str, Sequence[str]] | Sequence[str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    weapon_by_id = _metadata_index(metadata, "weapons")
    skill_by_id = _metadata_index(metadata, "skills")
    equip_by_id = _metadata_index(metadata, "equips")
    resolved_known_swc_exception_groups = _known_swc_exception_groups(known_swc_exceptions)
    faction_names = _faction_names(metadata)
    parent_names = _target_parent_names(metadata, targets)
    target_by_id = {target.id: target for target in targets}

    fireteams: list[dict[str, Any]] = []
    relations: list[dict[str, Any]] = []
    analysis: list[dict[str, Any]] = []

    for target_id, payload in sorted(unit_payloads.items()):
        target = target_by_id.get(target_id) or Target(
            id=target_id,
            name=str(target_id),
            parent_id=None,
            source="manual",
        )
        source_file = f"{target_id}.json"
        extra_names_by_id = _extra_names(payload)
        fireteam_rows = _fireteam_rows(payload, game=game, target_id=target_id, source_file=source_file)
        fireteams.extend(fireteam_rows)
        unit_list = _unique_units(
            [unit for unit in as_list(payload.get("units")) if isinstance(unit, Mapping)]
        )
        unit_list = [unit for unit in unit_list if _unit_belongs_to_target(unit, target_id)]
        unit_summaries = {
            unit_id: _unit_summary(
                unit,
                weapon_by_id=weapon_by_id,
                skill_by_id=skill_by_id,
                equip_by_id=equip_by_id,
                extra_names_by_id=extra_names_by_id,
            )
            for unit in unit_list
            if (unit_id := _to_int(unit.get("id"))) is not None
        }
        unit_option_summaries: dict[int, list[Mapping[str, Any]]] = {}
        for unit in unit_list:
            unit_id = _to_int(unit.get("id"))
            if unit_id is None:
                continue
            for group in as_list(unit.get("profileGroups")):
                group_map = _as_mapping(group)
                if not group_map:
                    continue
                group_id = _to_int(group_map.get("id"))
                for option in as_list(group_map.get("options")) or [{}]:
                    option_map = _as_mapping(option)
                    unit_option_summaries.setdefault(unit_id, []).append(
                        _unit_summary(
                            unit,
                            weapon_by_id=weapon_by_id,
                            skill_by_id=skill_by_id,
                            equip_by_id=equip_by_id,
                            extra_names_by_id=extra_names_by_id,
                            group_id=group_id,
                            option_id=_to_int(option_map.get("id")),
                        )
                    )
        best_unit_summaries = {
            unit_id: summary
            for unit_id, summaries in unit_option_summaries.items()
            if (summary := _best_summary(summaries)) is not None
        }
        parent_summaries_by_child_key: dict[tuple[int | None, int | None, int | None], list[Mapping[str, Any]]] = {}
        parent_summaries_by_unit_id: dict[int, list[Mapping[str, Any]]] = {}
        required_summaries_by_unit_id: dict[int, list[Mapping[str, Any]]] = {}
        for main_unit in unit_list:
            main_unit_id = _to_int(main_unit.get("id"))
            if main_unit_id is None:
                continue
            for main_group in as_list(main_unit.get("profileGroups")):
                if not isinstance(main_group, Mapping):
                    continue
                main_group_id = _to_int(main_group.get("id"))
                sources: list[tuple[Mapping[str, Any], int | None, int | None]] = []
                for profile_source in as_list(main_group.get("profiles")):
                    profile_source_map = _as_mapping(profile_source)
                    if profile_source_map:
                        sources.append((profile_source_map, _to_int(profile_source_map.get("id")), None))
                for option_source in as_list(main_group.get("options")):
                    option_source_map = _as_mapping(option_source)
                    if option_source_map:
                        sources.append((option_source_map, None, _to_int(option_source_map.get("id"))))
                for source, source_profile_id, source_option_id in sources:
                    source_summary = _unit_summary(
                        main_unit,
                        weapon_by_id=weapon_by_id,
                        skill_by_id=skill_by_id,
                        equip_by_id=equip_by_id,
                        extra_names_by_id=extra_names_by_id,
                        group_id=main_group_id,
                        profile_id=source_profile_id,
                        option_id=source_option_id,
                    )
                    child_summaries = _include_summaries(
                        main_unit,
                        [source],
                        unit_summaries=unit_summaries,
                        weapon_by_id=weapon_by_id,
                        skill_by_id=skill_by_id,
                        equip_by_id=equip_by_id,
                        extra_names_by_id=extra_names_by_id,
                    )
                    for child_summary in child_summaries:
                        key = _summary_key(child_summary)
                        parent_summaries_by_child_key.setdefault(key, []).append(source_summary)
                        child_unit_id = _to_int(child_summary.get("unit_id"))
                        if child_unit_id is not None and child_unit_id != main_unit_id:
                            parent_summaries_by_unit_id.setdefault(child_unit_id, []).append(source_summary)
        for relation in as_list(payload.get("relations")):
            relation_map = _as_mapping(relation)
            member_ids = _related_unit_ids(as_list(relation_map.get("units")))
            member_summaries = [
                summary
                for member_id in member_ids
                if (summary := best_unit_summaries.get(member_id) or unit_summaries.get(member_id)) is not None
            ]
            parent_summary = _best_summary(member_summaries)
            if parent_summary is None:
                continue
            parent_unit_id = _to_int(parent_summary.get("unit_id"))
            for member_summary in member_summaries:
                member_unit_id = _to_int(member_summary.get("unit_id"))
                if member_unit_id is None:
                    continue
                required_summaries_by_unit_id.setdefault(member_unit_id, []).extend(
                    summary
                    for summary in member_summaries
                    if _to_int(summary.get("unit_id")) != member_unit_id
                )
                if member_unit_id != parent_unit_id:
                    parent_summaries_by_unit_id.setdefault(member_unit_id, []).append(parent_summary)

        for unit in unit_list:
            unit_id = _to_int(unit.get("id"))
            relations.extend(
                _relation_rows_for_unit(
                    unit,
                    game=game,
                    target_id=target_id,
                    unit_id=unit_id,
                    source_file=source_file,
                )
            )
            for group in as_list(unit.get("profileGroups")):
                if not isinstance(group, Mapping):
                    continue
                group_id = _to_int(group.get("id"))
                profiles = [profile for profile in as_list(group.get("profiles")) if isinstance(profile, Mapping)]
                options = [option for option in as_list(group.get("options")) if isinstance(option, Mapping)]
                if not options:
                    options = [{}]
                for profile in profiles or [{}]:
                    profile_id = _to_int(profile.get("id"))
                    profile_skill_refs = _refs_from_items(
                        profile,
                        "skills",
                        item_kind="skill",
                        metadata_by_id=skill_by_id,
                        extra_names_by_id=extra_names_by_id,
                    )
                    profile_weapon_refs = _refs_from_items(
                        profile,
                        "weapons",
                        item_kind="weapon",
                        metadata_by_id=weapon_by_id,
                        extra_names_by_id=extra_names_by_id,
                    )
                    profile_equip_refs = _refs_from_items(
                        profile,
                        "equip",
                        item_kind="equip",
                        metadata_by_id=equip_by_id,
                        extra_names_by_id=extra_names_by_id,
                    )
                    profile_peripherals = _refs_from_items(
                        profile,
                        "peripheral",
                        item_kind="peripheral",
                        metadata_by_id={},
                    )
                    relations.extend(
                        _relation_rows_for_source(
                            profile,
                            game=game,
                            target_id=target_id,
                            unit_id=unit_id,
                            profile_group_id=group_id,
                            profile_id=profile_id,
                            owner="profile",
                            source_file=source_file,
                        )
                    )
                    move = as_list(profile.get("move"))
                    profile_type = _profile_type_name(profile.get("type"))
                    for option in options:
                        option_id = _to_int(option.get("id"))
                        raw_move_first = _to_int(move[0]) if len(move) > 0 else None
                        raw_move_second = _to_int(move[1]) if len(move) > 1 else None
                        move_first = movement_centimeters_to_inches(raw_move_first)
                        move_second = movement_centimeters_to_inches(raw_move_second)
                        arm = _to_int(profile.get("arm"))
                        bts = _to_int(profile.get("bts"))
                        wounds_or_structure = _to_int(profile.get("w"))
                        ph = _to_int(profile.get("ph"))
                        wip = _to_int(profile.get("wip"))
                        cc = _to_int(profile.get("cc"))
                        is_impetuous = _has_order(option, "IMPETUOUS")
                        option_scope = "profile_group" if option else None
                        option_skill_refs = _refs_from_items(
                            option,
                            "skills",
                            item_kind="skill",
                            metadata_by_id=skill_by_id,
                            extra_names_by_id=extra_names_by_id,
                        )
                        option_weapon_refs = _refs_from_items(
                            option,
                            "weapons",
                            item_kind="weapon",
                            metadata_by_id=weapon_by_id,
                            extra_names_by_id=extra_names_by_id,
                        )
                        option_equip_refs = _refs_from_items(
                            option,
                            "equip",
                            item_kind="equip",
                            metadata_by_id=equip_by_id,
                            extra_names_by_id=extra_names_by_id,
                        )
                        option_peripherals = _refs_from_items(
                            option,
                            "peripheral",
                            item_kind="peripheral",
                            metadata_by_id={},
                        )
                        relations.extend(
                            _relation_rows_for_source(
                                option,
                                game=game,
                                target_id=target_id,
                                unit_id=unit_id,
                                profile_group_id=group_id,
                                option_scope=option_scope,
                                option_id=option_id,
                                owner="option",
                                source_file=source_file,
                            )
                        )
                        weapon_refs = profile_weapon_refs + option_weapon_refs
                        equipment_refs = profile_equip_refs + option_equip_refs
                        peripheral_refs = profile_peripherals + option_peripherals
                        skill_refs = profile_skill_refs + option_skill_refs
                        include_summaries = _include_summaries(
                            unit,
                            [profile, option],
                            unit_summaries=unit_summaries,
                            weapon_by_id=weapon_by_id,
                            skill_by_id=skill_by_id,
                            equip_by_id=equip_by_id,
                            extra_names_by_id=extra_names_by_id,
                        )
                        peripheral_summaries = include_summaries if peripheral_refs else _summaries_for_ids(
                            _related_unit_ids(peripheral_refs),
                            unit_summaries,
                        )
                        required_summaries = _dedupe_summaries(
                            include_summaries
                            + _summaries_for_ids(
                                _related_unit_ids(as_list(unit.get("relations"))),
                                unit_summaries,
                            )
                            + required_summaries_by_unit_id.get(unit_id or -1, [])
                        )
                        parent_candidates = (
                            parent_summaries_by_child_key.get((unit_id, group_id, option_id), [])
                            + parent_summaries_by_child_key.get((unit_id, group_id, None), [])
                            + parent_summaries_by_unit_id.get(unit_id or -1, [])
                        )
                        parent_unit = _best_summary(parent_candidates)
                        fireteam_refs = _fireteam_refs_for_unit(
                            fireteam_rows,
                            unit_id=unit_id,
                            unit_slug=unit.get("slug"),
                            unit_names=[
                                unit.get("isc"),
                                unit.get("name"),
                                group.get("isc"),
                                profile.get("name"),
                                option.get("name"),
                            ],
                            profile_id=profile_id,
                            option_id=option_id,
                        )
                        faction_name = parent_names.get(target_id) or faction_names.get(target.parent_id or -1)
                        characteristic_names = _characteristic_names(
                            payload,
                            unit,
                            profile,
                            option,
                        )
                        has_cube = _has_cube(profile, characteristic_names)
                        bs = _to_int(profile.get("bs"))
                        silhouette = _to_int(profile.get("s"))
                        option_display_name = _describe_option_name(
                            option_name=option.get("name"),
                            profile_name=profile.get("name"),
                            skill_refs=skill_refs,
                            equipment_refs=equipment_refs,
                        )
                        unit_option_display_name = _describe_unit_option(
                            option_name=option.get("name"),
                            profile_name=profile.get("name"),
                            skill_refs=_unit_option_skill_refs(
                                profile_skill_refs,
                                option_skill_refs,
                            ),
                            equipment_refs=equipment_refs,
                            weapon_refs=weapon_refs,
                        )
                        profile_display_name = _stripped_text(profile.get("name"))
                        analysis.append(
                            {
                                "sectorial_id": target_id,
                                "sectorial": _sectorial_name(target, faction_name),
                                "faction_id": target.parent_id,
                                "faction": faction_name,
                                "unit_id": unit_id,
                                "isc": unit.get("isc"),
                                "unit_factions_json": compact_json(as_list(unit.get("factions"))),
                                "profile_group_id": group_id,
                                "profile_id": profile_id,
                                "profile_name": profile_display_name,
                                "category": _category_name(group.get("category")),
                                "type": profile_type,
                                "move_first": move_first,
                                "move_second": move_second,
                                "cc": cc,
                                "bs": bs,
                                "ph": ph,
                                "wip": wip,
                                "arm": arm,
                                "bts": bts,
                                "w": wounds_or_structure,
                                "s": silhouette,
                                "ava": _to_int(profile.get("ava")),
                                "is_structure": profile.get("str")
                                if isinstance(profile.get("str"), bool)
                                else None,
                                "option_id": option_id,
                                "option_name": option_display_name,
                                "unit_option_name": unit_option_display_name,
                                "points": _to_int(option.get("points")),
                                "swc": _swc_value(option.get("swc")),
                                "known_swc_exception": _known_swc_exception_label(
                                    groups=resolved_known_swc_exception_groups,
                                    option_name=option_display_name,
                                    profile_name=profile_display_name,
                                    unit_option_name=unit_option_display_name,
                                    profile_type=profile_type,
                                    sectorial_name=_sectorial_name(target, faction_name),
                                    faction_name=faction_name,
                                    skill_refs=skill_refs,
                                    weapon_refs=weapon_refs,
                                    has_lieutenant_order=_has_order(option, "LIEUTENANT"),
                                ),
                                "is_irregular": _has_order(option, "IRREGULAR"),
                                "is_impetuous": is_impetuous,
                                "is_peripheral": parent_unit is not None,
                                "has_cube": has_cube,
                                "is_hackable": _is_hackable(profile_type),
                                "is_specialist": _is_specialist(skill_refs),
                                "has_vision_control": _has_vision_control(
                                    weapon_refs,
                                    skill_refs,
                                    equipment_refs,
                                ),
                                "skill_names_json": _names_json(skill_refs),
                                "equipment_names_json": _names_json(equipment_refs),
                                "weapon_names_json": _weapon_names_json(weapon_refs, skill_refs),
                                "peripherals_json": compact_json(peripheral_summaries),
                                "fireteams_json": compact_json(fireteam_refs),
                                "parent_unit": compact_json(parent_unit) if parent_unit is not None else "null",
                                "required_units_json": compact_json(required_summaries),
                            }
                        )

    _add_swc_prediction_and_summary_columns(analysis)

    return {
        "unit_profiles": analysis,
    }


def build_analysis_tables(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    game: str = "N5",
    known_swc_exceptions: Mapping[str, Sequence[str]] | Sequence[str] | None = None,
) -> dict[str, Any]:
    records = build_analysis_records(
        metadata=metadata,
        unit_payloads=unit_payloads,
        targets=targets,
        game=game,
        known_swc_exceptions=known_swc_exceptions,
    )
    return {
        name: records_to_dataframe(rows, TABLE_COLUMNS[name])
        for name, rows in records.items()
    }
