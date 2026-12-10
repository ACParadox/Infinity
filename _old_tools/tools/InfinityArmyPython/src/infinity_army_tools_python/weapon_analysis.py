from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from functools import cache
from pathlib import Path
from typing import Any

from .display import has_continuous_damage_text, normalize_display_text
from .firefight import (
    FighterProfile,
    SideInput,
    WeaponProfile,
    apply_mod_cap,
    calculate_firefight,
)
from .json_io import write_json_atomic
from .measurements import weapon_range_centimeters_to_inches

WEAPON_ANALYSIS_DIRNAME = "weapon_analysis"
FIREFIGHT_RESULT_FILENAME = "firefight_result.json"

AMMO_PREFIXES = (
    "Monofilament",
    "Breaker",
    "Viral",
    "Shock",
    "Stun",
    "EXP",
    "DA",
    "T2",
    "AP",
    "N",
)

DISPLAY_PROPERTY_PREFIXES = ("Continuous Damage",)

HACKING_DEVICE_IDS_BY_NAME = {
    "hacking device": 100,
    "hacking device plus": 101,
    "killer hacking device": 145,
    "evo hacking device": 182,
}
HACKING_PROGRAM_FALLBACKS: tuple[dict[str, Any], ...] = (
    {
        "name": "Carbonite",
        "burst": "2",
        "damage": "7",
        "attack": "0",
        "special": "DA Ammo. State: IMM-B. Non-Lethal.",
        "devices": [100, 101],
        "target": ["TAG", "HI", "REM", "Hacker", "VH"],
    },
    {
        "name": "Oblivion",
        "burst": "2",
        "damage": "4",
        "attack": "0",
        "special": "AP Ammo. Non-Lethal. State: ISOLATED.",
        "devices": [100, 101],
        "target": ["TAG", "HI", "REM", "Hacker", "VH"],
    },
    {
        "name": "Spotlight",
        "burst": "2",
        "damage": "5",
        "attack": "0",
        "special": "AP Ammo. State: TARGETED. Non-Lethal.",
        "devices": [100, 101],
        "target": [],
    },
    {
        "name": "Total Control",
        "burst": "1",
        "damage": "4",
        "attack": "0",
        "special": "DA Ammo. Non-Lethal. State: POS/NORMAL.",
        "devices": [100, 101],
        "target": ["TAG"],
    },
    {
        "name": "Trinity",
        "burst": "3",
        "damage": "6",
        "attack": "+3",
        "special": "Target suffers 1 Wound for each failed SR.",
        "devices": [145],
        "target": ["Hacker"],
    },
)
RESET_WEAPON_PROFILE = WeaponProfile(
    weapon_id=None,
    name="Reset",
    burst=1,
    damage=None,
    ammunition=(),
    saving="",
    properties=("Reset", "Non-lethal"),
)


@dataclass(frozen=True)
class FirefightSimulationSummary:
    ok: bool
    output_dir: Path
    json_path: Path
    result: dict[str, Any] | None = None
    errors: tuple[str, ...] = ()


def default_weapon_analysis_dir(raw_dir: Path) -> Path:
    return raw_dir / WEAPON_ANALYSIS_DIRNAME


def _to_int(value: Any, default: int | None = None) -> int | None:
    if value is None:
        return default
    try:
        if value != value:
            return default
    except TypeError:
        pass
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    return text in {"true", "1", "yes"}


def _ammo_name_by_id(metadata: Mapping[str, Any]) -> dict[int, str]:
    names: dict[int, str] = {}
    for item in metadata.get("ammunitions", []) or []:
        if isinstance(item, Mapping):
            item_id = _to_int(item.get("id"))
            if item_id is not None and item.get("name") is not None:
                names[item_id] = str(item["name"])
    return names


def _normalize_ammo_token(token: str) -> str:
    normalized = token.strip()
    if normalized.lower() == "exp":
        return "EXP"
    if normalized.upper() in {"N", "AP", "DA", "T2", "EXP", "BTS"}:
        return normalized.upper()
    return normalized


def _ammo_tokens(name: str | None) -> tuple[str, ...]:
    if not name:
        return ()
    tokens = [
        _normalize_ammo_token(token)
        for token in re.split(r"\s*(?:\+|/| and )\s*", str(name))
        if token.strip()
    ]
    return tuple(tokens) or (str(name),)


def _parse_range_bands(value: Any) -> tuple[tuple[int, int], ...]:
    bands = []
    if not isinstance(value, Mapping):
        return ()
    for band in value.values():
        if not isinstance(band, Mapping):
            continue
        max_range = _to_int(band.get("max"))
        mod = _to_int(band.get("mod"))
        max_range_inches = weapon_range_centimeters_to_inches(max_range)
        if max_range_inches is not None and mod is not None:
            bands.append((max_range_inches, mod))
    return tuple(sorted(set(bands)))


def _normalize_space(value: Any) -> str:
    return " ".join(str(value or "").replace("\xa0", " ").split())


@cache
def _normalize_property_text(value: Any) -> str:
    return " ".join(
        re.sub(
            r"[^a-z0-9+/\[\]-]+",
            " ",
            normalize_display_text(value).replace("\xa0", " ").casefold(),
        ).split()
    )


def _program_device_name(device_id: int) -> str:
    for name, known_id in HACKING_DEVICE_IDS_BY_NAME.items():
        if known_id == device_id:
            return " ".join(word.capitalize() for word in name.split())
    return str(device_id)


def _hacking_program_ammunition(special: str) -> tuple[str, ...]:
    text = special.casefold()
    tokens: list[str] = []
    for ammo in ("AP", "DA", "EXP", "T2", "Shock", "Viral", "Breaker"):
        if re.search(rf"\b{re.escape(ammo.casefold())}\b", text):
            tokens.append(_normalize_ammo_token(ammo))
    return tuple(tokens) or ("N",)


def _hacking_program_saving(ammunition: Sequence[str]) -> tuple[str, int]:
    saving = "BTS"
    saving_num = 1
    ammo_set = {ammo.upper() for ammo in ammunition}
    if "AP" in ammo_set:
        saving = "BTS/2"
    if "DA" in ammo_set:
        saving_num = max(saving_num, 2)
    if "EXP" in ammo_set:
        saving_num = max(saving_num, 3)
    return saving, saving_num


def _hacking_program_properties(program: Mapping[str, Any]) -> tuple[str, ...]:
    name = _normalize_space(program.get("name"))
    special = _normalize_space(program.get("special"))
    properties = ["Hacking Program", "Comms Attack", "No Cover"]
    if "non-lethal" in special.casefold():
        properties.append("Non-lethal")
    for state in re.findall(r"State:\s*([^.;,]+)", special, flags=re.IGNORECASE):
        normalized_state = _normalize_space(state).upper()
        if normalized_state:
            properties.append(f"State: {normalized_state}")
    for target in program.get("target") or ():
        normalized_target = _normalize_space(target).upper()
        if normalized_target:
            properties.append(f"Target: {normalized_target}")
    for device in program.get("devices") or ():
        device_id = _to_int(device)
        if device_id is not None:
            properties.append(f"Device: {_program_device_name(device_id)}")
    attack_mod = _to_int(program.get("attack"))
    if attack_mod:
        properties.append(f"Attack MOD {attack_mod:+d}")
    if name.casefold() == "trinity":
        properties.append("Killer Hacking")
    return tuple(dict.fromkeys(properties))


def _hacking_program_profile(program: Mapping[str, Any]) -> WeaponProfile | None:
    name = _normalize_space(program.get("name"))
    if not name:
        return None
    ammunition = _hacking_program_ammunition(_normalize_space(program.get("special")))
    saving, saving_num = _hacking_program_saving(ammunition)
    extra_id = _to_int(program.get("extra"))
    return WeaponProfile(
        weapon_id=-extra_id if extra_id is not None else None,
        name=name,
        burst=max(1, _to_int(program.get("burst"), 1) or 1),
        damage=_to_int(program.get("damage")),
        ammunition=ammunition,
        saving=saving,
        saving_num=saving_num,
        properties=_hacking_program_properties(program),
        range_bands=(),
    )


def hacking_program_profiles_from_metadata(metadata: Mapping[str, Any]) -> list[WeaponProfile]:
    source = metadata.get("hack") or HACKING_PROGRAM_FALLBACKS
    profiles: list[WeaponProfile] = []
    seen: set[str] = set()
    for program in source:
        if not isinstance(program, Mapping):
            continue
        profile = _hacking_program_profile(program)
        if profile is None:
            continue
        key = profile.display_name.casefold()
        if key in seen:
            continue
        seen.add(key)
        profiles.append(profile)
    return profiles


@cache
def weapon_has_property(weapon: WeaponProfile, text: str) -> bool:
    wanted = _normalize_property_text(text)
    return any(wanted in _normalize_property_text(prop) for prop in weapon.properties)


@cache
def is_hacking_program(weapon: WeaponProfile) -> bool:
    return weapon_has_property(weapon, "Hacking Program")


@cache
def is_comms_attack_weapon(weapon: WeaponProfile) -> bool:
    return is_hacking_program(weapon) or weapon_has_property(weapon, "Comms Attack")


@cache
def is_reset_weapon(weapon: WeaponProfile) -> bool:
    return weapon.name.casefold() == "reset" or weapon_has_property(weapon, "Reset")


def attack_mod_for_weapon(weapon: WeaponProfile) -> int:
    for prop in weapon.properties:
        if match := re.search(r"attack\s+mod\s*([+-]?\d+)", prop, flags=re.IGNORECASE):
            return int(match.group(1))
    return 0


def attack_attribute_for_weapon(weapon: WeaponProfile) -> str:
    if is_comms_attack_weapon(weapon) or is_reset_weapon(weapon):
        return "wip"
    for prop in weapon.properties:
        if match := re.search(
            r"\bbs\s*weapon\s*\(\s*(bs|cc|ph|wip)\s*\)",
            str(prop),
            flags=re.IGNORECASE,
        ):
            return match.group(1).casefold()
    return "cc" if weapon.is_cc else "bs"


def range_mod_for_weapon(weapon: WeaponProfile, distance: int | None) -> int | None:
    if is_comms_attack_weapon(weapon) or is_reset_weapon(weapon):
        return 0
    if distance is None or not weapon.range_bands:
        return 0
    for max_range, mod in sorted(weapon.range_bands):
        if distance <= max_range:
            return mod
    return None


def range_mod_with_x_visor(range_mod: int | None, *, has_x_visor: bool) -> int | None:
    if range_mod is None:
        return None
    if has_x_visor and range_mod < 0:
        return min(range_mod + 3, 0)
    return range_mod


def _row_has_x_visor(row: Mapping[str, Any]) -> bool:
    text = " ".join(
        str(value)
        for key in ("skill_names_json", "equipment_names_json")
        if (value := row.get(key)) is not None
    ).casefold()
    return "x-visor" in text or "x visor" in text


def weapon_profiles_from_metadata(metadata: Mapping[str, Any]) -> list[WeaponProfile]:
    ammo_names = _ammo_name_by_id(metadata)
    profiles: list[WeaponProfile] = []
    for weapon in metadata.get("weapons", []) or []:
        if not isinstance(weapon, Mapping):
            continue
        weapon_id = _to_int(weapon.get("id"))
        ammo_name = ammo_names.get(_to_int(weapon.get("ammunition")) or -1)
        damage = _to_int(weapon.get("damage"))
        profiles.append(
            WeaponProfile(
                weapon_id=weapon_id,
                name=_normalize_space(weapon.get("name") or weapon_id or "Unknown Weapon"),
                mode=_normalize_space(weapon.get("mode")) if weapon.get("mode") else None,
                burst=max(1, _to_int(weapon.get("burst"), 1) or 1),
                damage=damage,
                ammunition=_ammo_tokens(ammo_name),
                saving=str(weapon.get("saving") or ""),
                saving_num=max(1, _to_int(weapon.get("savingNum"), 1) or 1),
                properties=tuple(
                    _normalize_space(normalize_display_text(prop))
                    for prop in weapon.get("properties") or ()
                ),
                range_bands=_parse_range_bands(weapon.get("distance")),
            )
        )
    profiles.extend(hacking_program_profiles_from_metadata(metadata))
    return profiles


def _strip_display_weapon_modifiers(display_name: str) -> tuple[str, tuple[str, ...]]:
    stripped = display_name.strip()
    modifiers: list[str] = []
    while match := re.search(r"\s*\[([^\[\]]+)\]\s*$", stripped):
        modifiers[:0] = [
            token.strip()
            for token in str(match.group(1)).split(",")
            if token.strip()
        ]
        stripped = stripped[: match.start()].strip()
    return stripped, tuple(modifiers)


def _strip_display_ammo_prefixes(display_name: str) -> tuple[str, tuple[str, ...]]:
    stripped = display_name.strip()
    prefixes: list[str] = []
    while True:
        lower = stripped.lower()
        matched_prefix = next(
            (
                prefix
                for prefix in AMMO_PREFIXES
                if lower.startswith(f"{prefix.lower()} ")
            ),
            None,
        )
        if matched_prefix is None:
            return stripped, tuple(prefixes)
        prefixes.append(matched_prefix)
        stripped = stripped[len(matched_prefix) + 1 :].strip()


def _strip_display_property_prefixes(display_name: str) -> tuple[str, tuple[str, ...]]:
    stripped = normalize_display_text(display_name).strip()
    properties: list[str] = []
    while True:
        lower = stripped.casefold()
        matched_prefix = next(
            (
                prefix
                for prefix in DISPLAY_PROPERTY_PREFIXES
                if lower.startswith(f"{prefix.casefold()} ")
            ),
            None,
        )
        if matched_prefix is None:
            return stripped, tuple(properties)
        properties.append(matched_prefix)
        stripped = stripped[len(matched_prefix) + 1 :].strip()


def _strip_display_ammo_prefix(display_name: str) -> tuple[str, str | None]:
    stripped, prefixes = _strip_display_ammo_prefixes(display_name)
    return stripped, prefixes[0] if prefixes else None


def _display_weapon_match_names(display_name: str) -> set[str]:
    normalized_display_name = normalize_display_text(display_name)
    names = {normalized_display_name.casefold()}
    modifier_stripped, _ = _strip_display_weapon_modifiers(normalized_display_name)
    names.add(modifier_stripped.casefold())
    property_stripped, _ = _strip_display_property_prefixes(modifier_stripped)
    names.add(property_stripped.casefold())
    ammo_stripped, _ = _strip_display_ammo_prefixes(property_stripped)
    names.add(ammo_stripped.casefold())
    return names


def _display_weapon_matches(option_weapon_name: str, requested_weapon_name: str) -> bool:
    option_names = _display_weapon_match_names(option_weapon_name)
    requested_names = _display_weapon_match_names(requested_weapon_name)
    return bool(option_names & requested_names)


def _with_ammo_prefix(weapon: WeaponProfile, prefix: str | None) -> WeaponProfile:
    if prefix is None:
        return weapon
    normalized = _normalize_ammo_token(prefix)
    ammo = tuple(dict.fromkeys((normalized, *weapon.ammunition)))
    saving = weapon.saving
    saving_num = weapon.saving_num
    if normalized == "AP":
        if saving.upper() == "ARM":
            saving = "ARM/2"
        elif saving.upper() == "BTS":
            saving = "BTS/2"
    elif normalized == "DA":
        saving_num = max(saving_num, 2)
    elif normalized == "EXP":
        saving_num = max(saving_num, 3)
    name = (
        f"{normalized} {weapon.name}"
        if not weapon.name.lower().startswith(normalized.lower())
        else weapon.name
    )
    return WeaponProfile(
        weapon_id=weapon.weapon_id,
        name=name,
        mode=weapon.mode,
        burst=weapon.burst,
        damage=weapon.damage,
        ammunition=ammo,
        saving=saving,
        saving_num=saving_num,
        properties=weapon.properties,
        range_bands=weapon.range_bands,
    )


def _with_ammo_prefixes(weapon: WeaponProfile, prefixes: Sequence[str]) -> WeaponProfile:
    resolved = weapon
    for prefix in prefixes:
        resolved = _with_ammo_prefix(resolved, prefix)
    return resolved


def weapon_with_bonus_ammo(weapon: WeaponProfile, ammo: str | None) -> WeaponProfile:
    if ammo is None:
        return weapon
    normalized = normalize_display_text(ammo).strip()
    if normalized.casefold() == "exp":
        normalized = "EXP"
    elif normalized.upper() in {"N", "AP", "DA", "T2", "EXP"}:
        normalized = normalized.upper()
    elif normalized.casefold() in {"shock", "continuous damage", "viral"}:
        normalized = " ".join(word.capitalize() for word in normalized.casefold().split())

    ammunition = tuple(dict.fromkeys((normalized, *weapon.ammunition)))
    saving = weapon.saving
    saving_num = weapon.saving_num
    properties = list(weapon.properties)
    if normalized == "AP":
        if saving.upper() == "ARM":
            saving = "ARM/2"
        elif saving.upper() == "BTS":
            saving = "BTS/2"
    elif normalized == "DA":
        saving_num = max(saving_num, 2)
    elif normalized == "EXP":
        saving_num = max(saving_num, 3)
    elif normalized.casefold() == "viral":
        saving = "BTS"
        saving_num = max(saving_num, 2)
        if not any(prop.casefold() == "bioweapon (da+shock)" for prop in properties):
            properties.append("Bioweapon (DA+SHOCK)")
    elif normalized.casefold() == "continuous damage" and not any(
        has_continuous_damage_text(prop) for prop in properties
    ):
        properties.append("Continuous Damage")

    name = (
        weapon.name
        if normalized.casefold() == "continuous damage" or weapon.name.casefold().startswith(normalized.casefold())
        else f"{normalized} {weapon.name}"
    )
    return WeaponProfile(
        weapon_id=weapon.weapon_id,
        name=name,
        mode=weapon.mode,
        burst=weapon.burst,
        damage=weapon.damage,
        ammunition=ammunition,
        saving=saving,
        saving_num=saving_num,
        properties=tuple(properties),
        range_bands=weapon.range_bands,
    )


def _with_display_modifiers(
    weapon: WeaponProfile,
    modifiers: Sequence[str],
    *,
    display_name: str,
) -> WeaponProfile:
    if not modifiers:
        return weapon

    resolved = weapon
    burst = resolved.burst
    properties = list(resolved.properties)
    for modifier in modifiers:
        normalized = normalize_display_text(modifier.strip())
        lower = normalized.casefold()
        if match := re.search(r"\+\s*(\d+)\s*b\b", lower):
            bonus = int(match.group(1))
            burst += bonus
            properties.append(f"Burst Bonus +{bonus}")
            continue
        if match := re.search(r"\+\s*(\d+)\s*sd\b", lower):
            properties.append(f"Special Dice +{int(match.group(1))}")
            continue
        if lower == "continuous damage" and not any(has_continuous_damage_text(prop) for prop in properties):
            properties.append("Continuous Damage")
            continue
        if lower.upper() in {prefix.upper() for prefix in AMMO_PREFIXES}:
            resolved = _with_ammo_prefix(resolved, normalized)

    return WeaponProfile(
        weapon_id=resolved.weapon_id,
        name=normalize_display_text(display_name),
        mode=resolved.mode,
        burst=burst,
        damage=resolved.damage,
        ammunition=resolved.ammunition,
        saving=resolved.saving,
        saving_num=resolved.saving_num,
        properties=tuple(properties),
        range_bands=resolved.range_bands,
    )


def _weapon_matches(weapon: WeaponProfile, name: str, mode: str | None) -> bool:
    if weapon.name.casefold() != name.casefold():
        return False
    if mode is None:
        return True
    return str(weapon.mode or "").casefold() == mode.casefold()


def resolve_weapon_profile(
    metadata: Mapping[str, Any],
    weapon_name: str,
    *,
    mode: str | None = None,
) -> WeaponProfile:
    return resolve_weapon_profile_from_profiles(
        weapon_profiles_from_metadata(metadata),
        weapon_name,
        mode=mode,
    )


def resolve_weapon_profile_from_profiles(
    profiles: Sequence[WeaponProfile],
    weapon_name: str,
    *,
    mode: str | None = None,
) -> WeaponProfile:
    for profile in profiles:
        if _weapon_matches(profile, weapon_name, mode):
            return profile

    modifier_stripped_name, suffix_modifiers = _strip_display_weapon_modifiers(weapon_name)
    property_stripped_name, prefix_modifiers = _strip_display_property_prefixes(
        modifier_stripped_name
    )
    modifiers = (*prefix_modifiers, *suffix_modifiers)
    for profile in profiles:
        if _weapon_matches(profile, property_stripped_name, mode):
            return _with_display_modifiers(profile, modifiers, display_name=weapon_name)

    stripped_name, prefixes = _strip_display_ammo_prefixes(property_stripped_name)
    if prefixes:
        for profile in profiles:
            if _weapon_matches(profile, stripped_name, mode):
                prefixed = _with_ammo_prefixes(profile, prefixes)
                return _with_display_modifiers(
                    prefixed,
                    modifiers,
                    display_name=weapon_name,
                )
    raise ValueError(f"weapon {weapon_name!r} was not found in metadata")


def _load_weapon_names(row: Mapping[str, Any]) -> list[str]:
    raw = row.get("weapon_names_json")
    if raw is None:
        return []
    try:
        loaded = json.loads(str(raw))
    except json.JSONDecodeError:
        return []
    return [str(item) for item in loaded if item is not None]


def resolve_row_weapon(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    weapon_name: str | None = None,
    *,
    mode: str | None = None,
    weapon_profiles: Sequence[WeaponProfile] | None = None,
) -> WeaponProfile:
    row_weapon_names = _load_weapon_names(row)
    if weapon_name and row_weapon_names and not any(
        _display_weapon_matches(row_weapon_name, weapon_name)
        for row_weapon_name in row_weapon_names
    ):
        raise ValueError(
            f"weapon {weapon_name!r} is not on selected option; "
            f"available weapons: {', '.join(row_weapon_names)}"
        )
    candidates = [weapon_name] if weapon_name else _load_weapon_names(row)
    errors: list[str] = []
    profiles = weapon_profiles if weapon_profiles is not None else weapon_profiles_from_metadata(metadata)
    for candidate in candidates:
        if candidate is None:
            continue
        try:
            profile = resolve_weapon_profile_from_profiles(profiles, candidate, mode=mode)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        if not profile.is_cc or weapon_name is not None:
            return profile
    for candidate in candidates:
        if candidate is None:
            continue
        try:
            return resolve_weapon_profile_from_profiles(profiles, candidate, mode=mode)
        except ValueError as exc:
            errors.append(str(exc))
    raise ValueError("; ".join(errors) if errors else "row has no resolvable weapon")


def resolve_fighter_weapon(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    weapon_name: str | None = None,
    *,
    mode: str | None = None,
    allow_external: bool = False,
) -> WeaponProfile:
    if allow_external and weapon_name:
        return resolve_weapon_profile(metadata, weapon_name, mode=mode)
    return resolve_row_weapon(metadata, row, weapon_name, mode=mode)


def _profile_trait_names(row: Mapping[str, Any]) -> frozenset[str]:
    names: list[str] = []
    for column in ("skill_names_json", "equipment_names_json"):
        raw = row.get(column)
        if raw is None:
            continue
        try:
            values = json.loads(str(raw))
        except json.JSONDecodeError:
            continue
        if isinstance(values, list):
            names.extend(normalize_display_text(value).strip().casefold() for value in values if value is not None)
    return frozenset(names)


def profile_from_row(row: Mapping[str, Any], *, cover_save_mod: int = 0) -> FighterProfile:
    is_structure = _to_bool(row.get("is_structure"))
    wounds = (_to_int(row.get("str")) if is_structure else None) or _to_int(row.get("w")) or 1
    traits = _profile_trait_names(row)
    has_enhanced_immunity = "immunity [enhanced]" in traits
    nwi_extra_wounds = int("no wound incapacitation" in traits or "nwi" in traits)
    wounds += nwi_extra_wounds
    return FighterProfile(
        name=str(row.get("unit_option_name") or row.get("isc") or "Unknown"),
        arm=_to_int(row.get("arm"), 0) or 0,
        bts=_to_int(row.get("bts"), 0) or 0,
        ph=_to_int(row.get("ph"), 10) or 10,
        wounds=wounds,
        is_structure=is_structure,
        cover_save_mod=cover_save_mod,
        immunity_critical="immunity [critical]" in traits,
        immunity_arm=has_enhanced_immunity or "immunity [arm]" in traits,
        immunity_bts=has_enhanced_immunity or "immunity [bts]" in traits,
        immunity_ap="immunity [ap]" in traits,
        immunity_continuous_damage="immunity [continuous damage]" in traits,
        immunity_isolated="immunity [isolated]" in traits,
        nwi_extra_wounds=nwi_extra_wounds,
    )


def _string_contains(series, value: str):
    return series.fillna("").astype(str).str.casefold().str.contains(re.escape(value.casefold()))


def _casefold(value: Any) -> str:
    return str(value or "").casefold()


def find_unit_option(
    unit_profiles,
    *,
    unit: str,
    option: str | None = None,
    sectorial: str | None = None,
):
    df = unit_profiles
    search_columns = [
        column
        for column in ("isc", "profile_name", "option_name", "unit_option_name")
        if column in df.columns
    ]
    if not search_columns:
        raise ValueError("unit profiles have no searchable unit name columns")
    mask = None
    for column in search_columns:
        column_mask = _string_contains(df[column], unit)
        mask = column_mask if mask is None else mask | column_mask
    if option:
        option_columns = [
            column for column in ("option_name", "unit_option_name") if column in df.columns
        ]
        if not option_columns:
            raise ValueError("unit profiles have no searchable option name columns")
        option_mask = None
        for column in option_columns:
            column_mask = _string_contains(df[column], option)
            option_mask = column_mask if option_mask is None else option_mask | column_mask
        mask = mask & option_mask
    if sectorial and "sectorial" in df.columns:
        mask = mask & _string_contains(df["sectorial"], sectorial)
    matches = df[mask].copy()
    if matches.empty:
        raise ValueError(
            f"no unit option matched unit={unit!r}, "
            f"option={option!r}, sectorial={sectorial!r}"
        )

    unit_key = unit.casefold()
    option_key = option.casefold() if option else None
    sectorial_key = sectorial.casefold() if sectorial else None

    def score(row: Mapping[str, Any]) -> int:
        value = 0
        if _casefold(row.get("isc")) == unit_key:
            value += 100
        if _casefold(row.get("unit_option_name")) == unit_key:
            value += 50
        if option_key and _casefold(row.get("option_name")) == option_key:
            value += 40
        if option_key and _casefold(row.get("unit_option_name")) == option_key:
            value += 20
        if sectorial_key and _casefold(row.get("sectorial")) == sectorial_key:
            value += 10
        return value

    matches["_match_score"] = matches.apply(score, axis=1)
    sort_columns = [
        column
        for column in ("_match_score", "sectorial", "unit_id", "option_id", "option_name")
        if column in matches.columns
    ]
    matches = matches.sort_values(
        sort_columns,
        ascending=[False] + [True] * (len(sort_columns) - 1),
    )
    row = matches.iloc[0].drop(labels=["_match_score"])
    return row, len(matches)


def success_value_for_weapon(
    row: Mapping[str, Any],
    weapon: WeaponProfile,
    *,
    distance: int | None,
    extra_mod: int = 0,
    target_in_cover: bool = False,
) -> int:
    attribute_key = attack_attribute_for_weapon(weapon)
    attribute = _to_int(row.get(attribute_key), 0) or 0
    range_mod = range_mod_for_weapon(weapon, distance)
    range_mod = range_mod_with_x_visor(range_mod, has_x_visor=_row_has_x_visor(row))
    if range_mod is None:
        return 0
    cover_attack_mod = (
        -3
        if (
            target_in_cover
            and not weapon.is_cc
            and not weapon.is_direct_template
            and not is_comms_attack_weapon(weapon)
            and not is_reset_weapon(weapon)
        )
        else 0
    )
    return apply_mod_cap(attribute, range_mod, extra_mod, attack_mod_for_weapon(weapon), cover_attack_mod)


def simulate_unit_option_firefight(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    active_unit: str,
    reactive_unit: str,
    active_option: str | None = None,
    reactive_option: str | None = None,
    active_sectorial: str | None = None,
    reactive_sectorial: str | None = None,
    active_weapon: str | None = None,
    reactive_weapon: str | None = None,
    active_weapon_mode: str | None = None,
    reactive_weapon_mode: str | None = None,
    distance: int | None = 15,
    active_mod: int = 0,
    reactive_mod: int = 0,
    active_in_cover: bool = True,
    reactive_in_cover: bool = True,
    active_burst: int | None = None,
    reactive_burst: int | None = 1,
    orders: int = 1,
    max_bucket: int = 3,
) -> dict[str, Any]:
    active_row, active_matches = find_unit_option(
        unit_profiles,
        unit=active_unit,
        option=active_option,
        sectorial=active_sectorial,
    )
    reactive_row, reactive_matches = find_unit_option(
        unit_profiles,
        unit=reactive_unit,
        option=reactive_option,
        sectorial=reactive_sectorial,
    )
    active_weapon_profile = resolve_fighter_weapon(
        metadata,
        active_row,
        active_weapon,
        mode=active_weapon_mode,
        allow_external=True,
    )
    reactive_weapon_profile = resolve_row_weapon(
        metadata,
        reactive_row,
        reactive_weapon,
        mode=reactive_weapon_mode,
    )
    active_profile = profile_from_row(
        active_row,
        cover_save_mod=3 if active_in_cover else 0,
    )
    reactive_profile = profile_from_row(
        reactive_row,
        cover_save_mod=3 if reactive_in_cover else 0,
    )
    active_success_value = success_value_for_weapon(
        active_row,
        active_weapon_profile,
        distance=distance,
        extra_mod=active_mod,
        target_in_cover=reactive_in_cover,
    )
    reactive_success_value = success_value_for_weapon(
        reactive_row,
        reactive_weapon_profile,
        distance=distance,
        extra_mod=reactive_mod,
        target_in_cover=active_in_cover,
    )
    active_side = SideInput(
        name=active_profile.name,
        profile=active_profile,
        action_type="attack",
        burst=active_burst or active_weapon_profile.burst,
        success_value=active_success_value,
        weapon=active_weapon_profile,
    )
    reactive_side = SideInput(
        name=reactive_profile.name,
        profile=reactive_profile,
        action_type="attack",
        burst=reactive_burst or reactive_weapon_profile.burst,
        success_value=reactive_success_value,
        weapon=reactive_weapon_profile,
    )
    result = calculate_firefight(
        active_side,
        reactive_side,
        orders=orders,
        max_bucket=max_bucket,
    )
    return {
        "active": {
            "unit": active_side.name,
            "sectorial": str(active_row.get("sectorial")),
            "weapon": asdict(active_weapon_profile),
            "success_value": active_success_value,
            "burst": active_side.burst,
            "matched_rows": active_matches,
        },
        "reactive": {
            "unit": reactive_side.name,
            "sectorial": str(reactive_row.get("sectorial")),
            "weapon": asdict(reactive_weapon_profile),
            "success_value": reactive_success_value,
            "burst": reactive_side.burst,
            "matched_rows": reactive_matches,
        },
        "distance": distance,
        "orders": orders,
        "result": result.to_dict(),
    }


def write_firefight_result(
    output_dir: Path,
    result: Mapping[str, Any],
) -> FirefightSimulationSummary:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / FIREFIGHT_RESULT_FILENAME
    write_json_atomic(json_path, dict(result), pretty=True)
    return FirefightSimulationSummary(
        ok=True,
        output_dir=output_dir,
        json_path=json_path,
        result=dict(result),
    )
