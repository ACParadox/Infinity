from __future__ import annotations

import json
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from .config import (
    API_BASE_URL,
    DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS,
    DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS,
    DEFAULT_COST_FEATURE_MERGE_GROUPS,
    DEFAULT_FIRETEAM_CATEGORY_CAPS,
    DEFAULT_FIRETEAM_QUALITY_WEIGHTS,
    DEFAULT_FIRETEAM_SCORE_WEIGHTS,
    DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS,
    DEFAULT_PARQUET_DIR,
    DEFAULT_RAW_DIR,
    DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS,
    FIRETEAM_SCORE_WEIGHT_ALIASES,
    KNOWN_SWC_EXCEPTION_LABELS,
)
from .weapons_analysis_config import (
    WeaponsAnalysisConfig,
    default_weapons_analysis_config,
    load_weapons_analysis_config_file,
)

DEFAULT_CONFIG_PATH = Path("infinity_army_tools_config.json")


@dataclass(frozen=True)
class AppConfig:
    api_base_url: str
    json_output_dir: Path
    parquet_output_dir: Path
    weapon_scoring_weights: dict[str, float]
    weapons_analysis: WeaponsAnalysisConfig
    fireteam_score_weights: dict[str, float]
    fireteam_category_caps: dict[str, float]
    fireteam_quality_weights: dict[str, float]
    cost_feature_merge_groups: tuple[tuple[str, ...], ...]
    cost_bloat_zero_feature_patterns: tuple[str, ...]
    cost_bloat_half_feature_patterns: tuple[str, ...]
    known_swc_exceptions: dict[str, tuple[str, ...]]
    path: Path


def _resolve_config_path(path: Path) -> Path:
    return path if path.is_absolute() else Path.cwd() / path


def _resolve_output_dir(value: str | Path, *, config_path: Path) -> Path:
    output_dir = Path(value)
    if output_dir.is_absolute():
        return output_dir
    return (config_path.parent / output_dir).resolve()


def _score_weights(
    value: Any,
    *,
    defaults: Mapping[str, float],
    config_key: str,
    allowed_prefixes: tuple[str, ...] = (),
    aliases: Mapping[str, str] | None = None,
) -> dict[str, float]:
    weights = dict(defaults)
    alias_map = dict(aliases or {})
    if value is None:
        return weights
    if not isinstance(value, dict):
        raise ValueError(f"config key '{config_key}' must be a JSON object")

    def resolved_key(key: Any) -> str:
        text = str(key)
        if text == "range_band_15" and "range_band_16" in weights:
            return "range_band_16"
        return alias_map.get(text, text)

    unknown_keys = {
        key
        for key in value
        if resolved_key(key) not in weights
        and not any(str(key).casefold().startswith(prefix) for prefix in allowed_prefixes)
    }
    if unknown_keys:
        key_list = ", ".join(sorted(unknown_keys))
        raise ValueError(f"unknown {config_key} key(s): {key_list}")

    for key, raw_weight in value.items():
        if isinstance(raw_weight, bool) or not isinstance(raw_weight, int | float):
            raise ValueError(f"{config_key}.{key} must be a number")
        weights[resolved_key(key)] = float(raw_weight)
    return weights


def _weapon_scoring_weights(
    value: Any = None,
    *,
    defaults: Mapping[str, float] = DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS,
    config_key: str = "weapon_scoring_weights",
) -> dict[str, float]:
    return _score_weights(
        value,
        defaults=defaults,
        config_key=config_key,
        allowed_prefixes=("trait:", "ammo:"),
    )


def _resolve_config_file_path(value: Any, *, config_path: Path, config_key: str) -> Path | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"config key '{config_key}' must be a non-empty string")
    path = Path(value)
    if path.is_absolute():
        return path
    return (config_path.parent / path).resolve()


def _load_json_object_file(path: Path, *, config_key: str) -> dict[str, Any]:
    if not path.exists():
        raise ValueError(f"{config_key} file does not exist: {path}")
    with path.open("r", encoding="utf-8") as handle:
        payload: Any = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"{config_key} file must contain a JSON object: {path}")
    return payload


@dataclass(frozen=True)
class FireteamScoringConfig:
    score_weights: dict[str, float]
    category_caps: dict[str, float]
    quality_weights: dict[str, float]


def _fireteam_score_weight_payload(payload: dict[str, Any], *, allow_flat: bool) -> Any:
    has_weight_sections = any(
        key in payload
        for key in (
            "fireteam_score_weights",
            "fireteam_quality_weights",
            "primary_role_package_weights",
            "fireteam_efficiency_weights",
        )
    )
    if not has_weight_sections:
        return payload if allow_flat else None

    weights: dict[str, Any] = {}
    if "fireteam_score_weights" in payload:
        value = payload["fireteam_score_weights"]
        if not isinstance(value, dict):
            raise ValueError("config key 'fireteam_score_weights' must be a JSON object")
        weights.update(value)
    if "primary_role_package_weights" in payload:
        value = payload["primary_role_package_weights"]
        if not isinstance(value, dict):
            raise ValueError("config key 'primary_role_package_weights' must be a JSON object")
        weights.update({f"role_package_{key}": weight for key, weight in value.items()})
    if "fireteam_efficiency_weights" in payload:
        value = payload["fireteam_efficiency_weights"]
        if not isinstance(value, dict):
            raise ValueError("config key 'fireteam_efficiency_weights' must be a JSON object")
        weights.update(value)
    return weights


def _fireteam_score_weight_overrides_from_payload(payload: dict[str, Any]) -> Any:
    return _fireteam_score_weight_payload(payload, allow_flat=False)


def _fireteam_category_caps(
    value: Any = None,
    *,
    defaults: Mapping[str, float] = DEFAULT_FIRETEAM_CATEGORY_CAPS,
    config_key: str = "fireteam_category_caps",
) -> dict[str, float]:
    return _score_weights(value, defaults=defaults, config_key=config_key)


def _fireteam_quality_weights(
    value: Any = None,
    *,
    defaults: Mapping[str, float] = DEFAULT_FIRETEAM_QUALITY_WEIGHTS,
    config_key: str = "fireteam_quality_weights",
) -> dict[str, float]:
    return _score_weights(value, defaults=defaults, config_key=config_key)


def load_fireteam_scoring_config_file(
    path: Path,
    *,
    base_weights: Mapping[str, float] | None = None,
    base_category_caps: Mapping[str, float] | None = None,
    base_quality_weights: Mapping[str, float] | None = None,
    config_key: str = "fireteam_score_weights_path",
) -> FireteamScoringConfig:
    payload = _load_json_object_file(path, config_key=config_key)
    weights = _fireteam_score_weights(
        _fireteam_score_weight_payload(payload, allow_flat=True),
        defaults=base_weights or DEFAULT_FIRETEAM_SCORE_WEIGHTS,
        config_key=config_key,
    )
    category_caps = _fireteam_category_caps(
        payload.get("fireteam_category_caps"),
        defaults=base_category_caps or DEFAULT_FIRETEAM_CATEGORY_CAPS,
        config_key=f"{config_key}.fireteam_category_caps",
    )
    quality_weights = _fireteam_quality_weights(
        payload.get("fireteam_quality_weights"),
        defaults=base_quality_weights or DEFAULT_FIRETEAM_QUALITY_WEIGHTS,
        config_key=f"{config_key}.fireteam_quality_weights",
    )
    return FireteamScoringConfig(
        score_weights=weights,
        category_caps=category_caps,
        quality_weights=quality_weights,
    )


def load_fireteam_score_weights_file(
    path: Path,
    *,
    base_weights: Mapping[str, float] | None = None,
    config_key: str = "fireteam_score_weights_path",
) -> dict[str, float]:
    return load_fireteam_scoring_config_file(
        path,
        base_weights=base_weights,
        config_key=config_key,
    ).score_weights


def _fireteam_score_weights(
    value: Any = None,
    *,
    defaults: Mapping[str, float] = DEFAULT_FIRETEAM_SCORE_WEIGHTS,
    config_key: str = "fireteam_score_weights",
) -> dict[str, float]:
    return _score_weights(
        value,
        defaults=defaults,
        config_key=config_key,
        aliases=FIRETEAM_SCORE_WEIGHT_ALIASES,
    )


def _cost_feature_merge_groups(value: Any = None) -> tuple[tuple[str, ...], ...]:
    if value is None:
        return tuple(tuple(group) for group in DEFAULT_COST_FEATURE_MERGE_GROUPS)
    if not isinstance(value, list):
        raise ValueError("config key 'cost_feature_merge_groups' must be a JSON array")

    groups: list[tuple[str, ...]] = []
    for group_index, group in enumerate(value):
        if not isinstance(group, list) or not group:
            raise ValueError(
                f"cost_feature_merge_groups[{group_index}] must be a non-empty JSON array"
            )
        patterns: list[str] = []
        for pattern_index, pattern in enumerate(group):
            if not isinstance(pattern, str) or not pattern.strip():
                raise ValueError(
                    "cost_feature_merge_groups"
                    f"[{group_index}][{pattern_index}] must be a non-empty string"
                )
            patterns.append(pattern.strip())
        groups.append(tuple(patterns))
    return tuple(groups)


def _cost_bloat_feature_patterns(
    value: Any = None,
    *,
    defaults: Sequence[str],
    config_key: str,
) -> tuple[str, ...]:
    if value is None:
        return tuple(defaults)
    if not isinstance(value, list):
        raise ValueError(f"config key '{config_key}' must be a JSON array")

    patterns: list[str] = []
    for index, pattern in enumerate(value):
        if not isinstance(pattern, str) or not pattern.strip():
            raise ValueError(f"{config_key}[{index}] must be a non-empty string")
        patterns.append(pattern.strip())
    return tuple(patterns)


def _known_swc_exception_pattern(value: str) -> str:
    return ", ".join(
        " ".join(part.replace("\xa0", " ").split())
        for part in value.split(",")
        if part.strip()
    )


def _known_swc_exception_key(value: str) -> str:
    cleaned = _known_swc_exception_pattern(value)
    ascii_text = unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii")
    return ascii_text.casefold()


def _known_swc_exceptions(
    value: Any = None,
    *,
    config_key: str = "known_swc_exceptions",
    default: tuple[str, ...] = (),
) -> tuple[str, ...]:
    if value is None:
        return default
    if not isinstance(value, list):
        raise ValueError(f"config key '{config_key}' must be a JSON array")

    patterns: list[str] = []
    seen: set[str] = set()
    for index, pattern in enumerate(value):
        if not isinstance(pattern, str) or not pattern.strip():
            raise ValueError(f"{config_key}[{index}] must be a non-empty string")
        cleaned = _known_swc_exception_pattern(pattern)
        key = _known_swc_exception_key(cleaned)
        if key in seen:
            continue
        seen.add(key)
        patterns.append(cleaned)
    return tuple(patterns)


def _merge_known_swc_exceptions(*pattern_groups: tuple[str, ...]) -> tuple[str, ...]:
    patterns: list[str] = []
    seen: set[str] = set()
    for group in pattern_groups:
        for pattern in group:
            key = _known_swc_exception_key(pattern)
            if key in seen:
                continue
            seen.add(key)
            patterns.append(pattern)
    return tuple(patterns)


def _known_swc_exception_groups(
    payload: dict[str, Any] | None = None,
) -> dict[str, tuple[str, ...]]:
    if payload is None:
        return {
            label: tuple(DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS[label])
            for label in KNOWN_SWC_EXCEPTION_LABELS
        }

    label_config_keys = {
        label: f"known_swc_exception_{label}" for label in KNOWN_SWC_EXCEPTION_LABELS
    }
    has_configured_exceptions = "known_swc_exceptions" in payload or any(
        config_key in payload for config_key in label_config_keys.values()
    )
    if not has_configured_exceptions:
        return {
            label: tuple(DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS[label])
            for label in KNOWN_SWC_EXCEPTION_LABELS
        }

    legacy_patterns = _known_swc_exceptions(
        payload.get("known_swc_exceptions"),
        config_key="known_swc_exceptions",
    )

    groups: dict[str, tuple[str, ...]] = {}
    for label, config_key in label_config_keys.items():
        label_patterns = _known_swc_exceptions(
            payload.get(config_key),
            config_key=config_key,
        )
        if label == "over_but_fair":
            label_patterns = _merge_known_swc_exceptions(legacy_patterns, label_patterns)
        groups[label] = label_patterns
    return groups


def _fireteam_score_weights_path(payload: dict[str, Any], *, config_path: Path) -> Path | None:
    canonical = payload.get("fireteam_score_weights_path")
    legacy = payload.get("fireteam_score_weights_file")
    if canonical is not None and legacy is not None and canonical != legacy:
        raise ValueError(
            "config keys 'fireteam_score_weights_path' and 'fireteam_score_weights_file' "
            "must not point to different files"
        )
    return _resolve_config_file_path(
        canonical if canonical is not None else legacy,
        config_path=config_path,
        config_key="fireteam_score_weights_path",
    )


def _scoring_weights_path(payload: dict[str, Any], *, config_path: Path) -> Path | None:
    canonical = payload.get("scoring_weights_path")
    legacy = payload.get("weapons_analysis_path")
    if canonical is not None and legacy is not None and canonical != legacy:
        raise ValueError(
            "config keys 'scoring_weights_path' and 'weapons_analysis_path' "
            "must not point to different files"
        )
    configured_path = _resolve_config_file_path(
        canonical if canonical is not None else legacy,
        config_path=config_path,
        config_key="scoring_weights_path",
    )
    if configured_path is not None:
        return configured_path
    default_path = (config_path.parent / "scoring_weights.json").resolve()
    return default_path if default_path.exists() else None


def load_app_config(path: Path = DEFAULT_CONFIG_PATH) -> AppConfig:
    config_path = _resolve_config_path(path)
    if not config_path.exists():
        weapons_analysis = default_weapons_analysis_config()
        return AppConfig(
            api_base_url=API_BASE_URL,
            json_output_dir=_resolve_output_dir(DEFAULT_RAW_DIR, config_path=config_path),
            parquet_output_dir=_resolve_output_dir(DEFAULT_PARQUET_DIR, config_path=config_path),
            weapon_scoring_weights=_weapon_scoring_weights(),
            weapons_analysis=weapons_analysis,
            fireteam_score_weights=_fireteam_score_weights(),
            fireteam_category_caps=_fireteam_category_caps(),
            fireteam_quality_weights=_fireteam_quality_weights(),
            cost_feature_merge_groups=_cost_feature_merge_groups(),
            cost_bloat_zero_feature_patterns=_cost_bloat_feature_patterns(
                defaults=DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS,
                config_key="cost_bloat_zero_feature_patterns",
            ),
            cost_bloat_half_feature_patterns=_cost_bloat_feature_patterns(
                defaults=DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS,
                config_key="cost_bloat_half_feature_patterns",
            ),
            known_swc_exceptions=_known_swc_exception_groups(),
            path=config_path,
        )

    with config_path.open("r", encoding="utf-8") as handle:
        payload: Any = json.load(handle)

    if not isinstance(payload, dict):
        raise ValueError(f"{config_path} must contain a JSON object")

    api_base_url = payload.get("api_base_url", API_BASE_URL)
    if not isinstance(api_base_url, str) or not api_base_url.strip():
        raise ValueError("config key 'api_base_url' must be a non-empty string")

    json_output_dir = payload.get("json_output_dir", str(DEFAULT_RAW_DIR))
    if not isinstance(json_output_dir, str) or not json_output_dir.strip():
        raise ValueError("config key 'json_output_dir' must be a non-empty string")

    parquet_output_dir = payload.get("parquet_output_dir", str(DEFAULT_PARQUET_DIR))
    if not isinstance(parquet_output_dir, str) or not parquet_output_dir.strip():
        raise ValueError("config key 'parquet_output_dir' must be a non-empty string")

    scoring_weights_path = _scoring_weights_path(payload, config_path=config_path)
    weapons_analysis = (
        load_weapons_analysis_config_file(scoring_weights_path)
        if scoring_weights_path is not None
        else default_weapons_analysis_config()
    )

    weapon_scoring_weights = _weapon_scoring_weights(
        payload.get("weapon_scoring_weights"),
        defaults=weapons_analysis.weapon_scoring_weights,
    )
    weapons_analysis = replace(
        weapons_analysis,
        weapon_scoring_weights=weapon_scoring_weights,
    )

    fireteam_score_weights_path = _fireteam_score_weights_path(payload, config_path=config_path)
    fireteam_scoring_config = (
        load_fireteam_scoring_config_file(fireteam_score_weights_path)
        if fireteam_score_weights_path is not None
        else FireteamScoringConfig(
            score_weights=_fireteam_score_weights(),
            category_caps=_fireteam_category_caps(),
            quality_weights=_fireteam_quality_weights(),
        )
    )
    fireteam_score_weights = _fireteam_score_weights(
        _fireteam_score_weight_overrides_from_payload(payload),
        defaults=fireteam_scoring_config.score_weights,
    )
    fireteam_category_caps = _fireteam_category_caps(
        payload.get("fireteam_category_caps"),
        defaults=fireteam_scoring_config.category_caps,
    )
    fireteam_quality_weights = _fireteam_quality_weights(
        payload.get("fireteam_quality_weights"),
        defaults=fireteam_scoring_config.quality_weights,
    )

    return AppConfig(
        api_base_url=api_base_url.rstrip("/"),
        json_output_dir=_resolve_output_dir(json_output_dir, config_path=config_path),
        parquet_output_dir=_resolve_output_dir(parquet_output_dir, config_path=config_path),
        weapon_scoring_weights=weapon_scoring_weights,
        weapons_analysis=weapons_analysis,
        fireteam_score_weights=fireteam_score_weights,
        fireteam_category_caps=fireteam_category_caps,
        fireteam_quality_weights=fireteam_quality_weights,
        cost_feature_merge_groups=_cost_feature_merge_groups(
            payload.get("cost_feature_merge_groups")
        ),
        cost_bloat_zero_feature_patterns=_cost_bloat_feature_patterns(
            payload.get("cost_bloat_zero_feature_patterns"),
            defaults=DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS,
            config_key="cost_bloat_zero_feature_patterns",
        ),
        cost_bloat_half_feature_patterns=_cost_bloat_feature_patterns(
            payload.get("cost_bloat_half_feature_patterns"),
            defaults=DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS,
            config_key="cost_bloat_half_feature_patterns",
        ),
        known_swc_exceptions=_known_swc_exception_groups(payload),
        path=config_path,
    )
