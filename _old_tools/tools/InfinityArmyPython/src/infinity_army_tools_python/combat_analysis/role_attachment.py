"""Profile score attachment, deduplication, and transformation weighting."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from ..weapon_analysis import (
    _to_bool,
    _to_int,
)
from .core import (
    _json_names,
    _json_string_list,
    _normalize_scoring_key,
    _to_float,
)
from .role_common import (
    PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS,
    SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS,
    _mapping_records,
    _normalized_text,
)
from .role_specs import (
    default_simulation_score_roles,
)
from .weapon_scores import (
    _unit_profile_join_key,
)


def _simulation_profile_dedupe_value(row: Mapping[str, Any], column: str) -> Any:
    value = row.get(column)
    if column.endswith("_json"):
        return tuple(sorted(_json_string_list(value)))
    return value


SIMULATION_PROFILE_DEDUPE_COLUMNS = (
    "unit_id",
    "profile_id",
    "option_id",
    "isc",
    "profile_name",
    "option_name",
    "unit_option_name",
    "type",
    "bs",
    "cc",
    "ph",
    "wip",
    "arm",
    "bts",
    "w",
    "is_structure",
    "is_peripheral",
    "weapon_names_json",
    "skill_names_json",
    "equipment_names_json",
    "fireteams_json",
    "peripherals_json",
)


def _simulation_profile_dedupe_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    return tuple(_simulation_profile_dedupe_value(row, column) for column in SIMULATION_PROFILE_DEDUPE_COLUMNS)


def _dedupe_simulation_profile_rows(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    unique_rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for row in rows:
        key = _simulation_profile_dedupe_key(row)
        if key in seen:
            continue
        seen.add(key)
        unique_rows.append(dict(row))
    return unique_rows


SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS = (
    "isc",
    "profile_name",
    "option_id",
    "unit_option_name",
)


DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS = (
    "Hacking Device Plus / White Noise Access",
    "Cheap Order / Extra Order",
)


def _simulation_role_score_join_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    return tuple(row.get(column) for column in SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS)


def _clean_simulation_role_score_label(value: Any) -> str | None:
    if value is None:
        return None
    label = str(value).strip()
    if not label or label.casefold() in {"<na>", "nan", "none"}:
        return None
    return label


def _simulation_role_score_label(record: Mapping[str, Any]) -> str | None:
    for column in ("simulation_role_label", "role_label", "simulation_role_key"):
        label = _clean_simulation_role_score_label(record.get(column))
        if label is not None:
            return label
    return None


def _ordered_simulation_role_score_label_values(raw_labels: Iterable[Any]) -> tuple[str, ...]:
    discovered_labels = tuple(
        dict.fromkeys(label for raw_label in raw_labels if (label := _clean_simulation_role_score_label(raw_label)) is not None)
    )
    discovered = set(discovered_labels)
    preferred = [label for label in PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS if label in discovered]
    preferred_set = set(preferred)
    default_ordered = [
        spec.label for spec in default_simulation_score_roles() if spec.label in discovered and spec.label not in preferred_set
    ]
    ordered = [*preferred, *default_ordered]
    ordered_set = set(ordered)
    ordered.extend(label for label in discovered_labels if label not in ordered_set)
    return tuple(ordered)


def _ordered_simulation_role_score_labels(
    records: Sequence[Mapping[str, Any]],
) -> tuple[str, ...]:
    return _ordered_simulation_role_score_label_values(_simulation_role_score_label(record) for record in records)


def attach_simulation_role_scores_to_profiles(unit_profiles, simulation_scores):
    import pandas as pd

    profiles = unit_profiles.copy()
    if simulation_scores is None:
        return profiles
    if hasattr(simulation_scores, "columns") and hasattr(simulation_scores, "copy"):
        score_frame = simulation_scores.copy()
    else:
        score_frame = pd.DataFrame(_mapping_records(simulation_scores))
    if score_frame.empty:
        return profiles

    label_series = pd.Series([None] * len(score_frame), index=score_frame.index, dtype="object")
    for column in ("simulation_role_label", "role_label", "simulation_role_key"):
        if column not in score_frame.columns:
            continue
        cleaned = score_frame[column].map(_clean_simulation_role_score_label)
        label_series = label_series.where(label_series.notna(), cleaned)

    labels = _ordered_simulation_role_score_label_values(label_series)
    if not labels:
        return profiles

    stale_columns = {
        *labels,
        *DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS,
        *(spec.label for spec in default_simulation_score_roles()),
    }
    profiles = profiles.drop(
        columns=[column for column in stale_columns if column in profiles.columns],
        errors="ignore",
    )
    base_columns = list(profiles.columns)

    def _with_empty_role_columns() -> Any:
        enriched = profiles.copy()
        for label in labels:
            enriched[label] = pd.Series(pd.NA, index=enriched.index, dtype="Float64")
        return enriched

    join_columns = [
        column
        for column in SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS
        if column in profiles.columns
        and column in score_frame.columns
        and profiles[column].notna().any()
        and score_frame[column].notna().any()
    ]
    required_score_columns = {*join_columns, "role_score"}
    if not join_columns or not required_score_columns.issubset(score_frame.columns):
        return _with_empty_role_columns()

    if "role_has_candidate" in score_frame.columns:
        role_has_candidate = score_frame["role_has_candidate"].map(_to_bool)
    else:
        role_has_candidate = pd.Series(False, index=score_frame.index)
    score_frame = score_frame.loc[:, [*join_columns, "role_score"]].copy()
    score_frame["_simulation_role_label"] = label_series
    score_frame["_role_has_candidate"] = role_has_candidate
    score_frame["role_score"] = pd.to_numeric(score_frame["role_score"], errors="coerce")
    score_frame = score_frame[
        score_frame["_simulation_role_label"].isin(labels)
        & (
            (score_frame["role_score"] > 0.0)
            | (
                score_frame["_simulation_role_label"].isin(SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS)
                & score_frame["_role_has_candidate"]
                & score_frame["role_score"].eq(0.0)
            )
        )
    ]
    if score_frame.empty:
        return _with_empty_role_columns()

    grouped_scores = (
        score_frame.groupby(
            [*join_columns, "_simulation_role_label"],
            dropna=False,
            sort=False,
        )["role_score"]
        .max()
        .unstack("_simulation_role_label")
        .reindex(columns=list(labels))
        .reset_index()
    )
    enriched = profiles.merge(grouped_scores, on=join_columns, how="left", sort=False)
    fallback_columns_by_label: dict[str, str] = {}
    fallback_join_columns = [column for column in join_columns if column != "option_id"]
    fallback_labels = [label for label in labels if label in SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS]
    if "option_id" in join_columns and fallback_join_columns and fallback_labels:
        fallback_scores = (
            score_frame[score_frame["_simulation_role_label"].isin(fallback_labels)]
            .groupby(
                [*fallback_join_columns, "_simulation_role_label"],
                dropna=False,
                sort=False,
            )["role_score"]
            .max()
            .unstack("_simulation_role_label")
            .reindex(columns=fallback_labels)
            .reset_index()
        )
        fallback_columns_by_label = {label: f"_simulation_combat_fallback_{index}" for index, label in enumerate(fallback_labels)}
        fallback_scores = fallback_scores.rename(columns=fallback_columns_by_label)
        enriched = enriched.merge(
            fallback_scores,
            on=fallback_join_columns,
            how="left",
            sort=False,
        )
    for label in labels:
        if label not in enriched.columns:
            enriched[label] = pd.Series(pd.NA, index=enriched.index, dtype="Float64")
        else:
            values = pd.to_numeric(enriched[label], errors="coerce")
            fallback_column = fallback_columns_by_label.get(label)
            if fallback_column is not None:
                values = values.fillna(pd.to_numeric(enriched[fallback_column], errors="coerce"))
            enriched[label] = values.astype("Float64")
    return enriched.loc[:, [*base_columns, *labels]]


def _transmutation_text(row: Mapping[str, Any]) -> str:
    return " ".join(
        (
            *_json_names(row, "skill_names_json"),
            *_json_names(row, "equipment_names_json"),
            str(row.get("unit_option_name") or ""),
        )
    ).replace("\xa0", " ")


def _transmutation_value(row: Mapping[str, Any]) -> int | None:
    text = _transmutation_text(row)
    if not re.search(r"\btrans(?:mutation|formation)\b", text, flags=re.IGNORECASE):
        return None
    bracket_values = re.findall(
        r"\btrans(?:mutation|formation)\b[^\[]*\[([^\]]+)\]",
        text,
        flags=re.IGNORECASE,
    )
    for value in bracket_values:
        if match := re.search(r"-?\s*(\d+)", value):
            return int(match.group(1))
    return None


def _effective_profile_vita_str(row: Mapping[str, Any]) -> int:
    wounds = _to_int(row.get("w"))
    if wounds is None:
        wounds = _to_int(row.get("str"))
    return max(1, wounds or 1)


def _transformation_loadout_label(row: Mapping[str, Any]) -> str:
    unit_option = str(row.get("unit_option_name") or "")
    if match := re.match(r"\s*'([^']+)'", unit_option):
        return _normalize_scoring_key(match.group(1))
    if ":" in unit_option:
        return _normalize_scoring_key(unit_option.split(":", 1)[0])
    return _normalize_scoring_key(row.get("isc") or row.get("option_name") or unit_option)


def _transformation_group_key(row: Mapping[str, Any]) -> tuple[Any, ...] | None:
    option_id = row.get("option_id")
    if option_id is None:
        return None
    return (
        row.get("sectorial_id") or row.get("sectorial"),
        row.get("faction_id") or row.get("faction"),
        option_id,
        _transformation_loadout_label(row),
    )


_TRANSFORMATION_GENERIC_TOKENS = frozenset(
    {
        "aero",
        "agent",
        "armor",
        "battle",
        "full",
        "hexadome",
        "inactive",
        "interception",
        "legend",
        "mercenary",
        "operator",
        "optimate",
        "power",
        "ravaged",
        "squad",
        "symbiont",
        "troop",
        "troops",
        "unit",
        "wing",
    }
)


def _transformation_identity_tokens(row: Mapping[str, Any]) -> set[str]:
    text = _normalized_text(
        " ".join(
            (
                str(row.get("profile_name") or ""),
                _transformation_loadout_label(row),
            )
        )
    )
    return {token for token in re.findall(r"[a-z0-9]+", text) if len(token) > 3 and token not in _TRANSFORMATION_GENERIC_TOKENS}


def _has_escape_system_transmutation(row: Mapping[str, Any]) -> bool:
    return "escape system" in _normalized_text(_transmutation_text(row))


def _looks_like_transformation_operator(row: Mapping[str, Any]) -> bool:
    text = _normalized_text(" ".join((str(row.get("profile_name") or ""), str(row.get("unit_option_name") or ""))))
    return "operator" in text


def _same_transformation_option_scope(
    high_row: Mapping[str, Any],
    low_row: Mapping[str, Any],
) -> bool:
    return (
        (high_row.get("sectorial_id") or high_row.get("sectorial")) == (low_row.get("sectorial_id") or low_row.get("sectorial"))
        and (high_row.get("faction_id") or high_row.get("faction")) == (low_row.get("faction_id") or low_row.get("faction"))
        and high_row.get("option_id") is not None
        and high_row.get("option_id") == low_row.get("option_id")
    )


def _same_transformation_sectorial_scope(
    high_row: Mapping[str, Any],
    low_row: Mapping[str, Any],
) -> bool:
    return (high_row.get("sectorial_id") or high_row.get("sectorial")) == (
        low_row.get("sectorial_id") or low_row.get("sectorial")
    ) and (high_row.get("faction_id") or high_row.get("faction")) == (low_row.get("faction_id") or low_row.get("faction"))


def _add_transformation_weight_group(
    weight_groups: dict[tuple[Any, ...], dict[str, Any]],
    group_key: tuple[Any, ...],
    group_rows: Sequence[Mapping[str, Any]],
    transmutation_by_row_key: Mapping[tuple[Any, ...], int | None],
) -> None:
    row_keys = tuple(dict.fromkeys(_unit_profile_join_key(row) for row in group_rows))
    if len(row_keys) < 2:
        return
    numeric_rows = [
        (row, transmutation_by_row_key.get(_unit_profile_join_key(row)))
        for row in group_rows
        if transmutation_by_row_key.get(_unit_profile_join_key(row)) is not None
    ]
    if not numeric_rows:
        return
    high_row_keys = tuple(dict.fromkeys(_unit_profile_join_key(row) for row, _value in numeric_rows))
    low_row_keys = tuple(row_key for row_key in row_keys if row_key not in high_row_keys)
    if not low_row_keys:
        return
    total_vita_str = max(_effective_profile_vita_str(row) for row in group_rows)
    threshold = max(value for _row, value in numeric_rows if value is not None)
    high_units = min(max(threshold, 0), total_vita_str)
    if high_units <= 0:
        return
    high_weight = high_units / total_vita_str
    low_weight = 1.0 - high_weight
    if low_weight <= 0.0:
        return
    info = {
        "group_key": group_key,
        "row_keys": row_keys,
        "high_row_keys": high_row_keys,
        "low_row_keys": low_row_keys,
        "threshold": threshold,
        "total_vita_str": total_vita_str,
        "high_weight": high_weight,
        "low_weight": low_weight,
    }
    for row_key in row_keys:
        weight_groups.setdefault(row_key, info)


def _transformation_weight_groups(
    rows: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, ...], dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[Mapping[str, Any]]] = {}
    transmutation_by_row_key: dict[tuple[Any, ...], int | None] = {}
    for row in rows:
        group_key = _transformation_group_key(row)
        if group_key is None:
            continue
        row_key = _unit_profile_join_key(row)
        transmutation_by_row_key[row_key] = _transmutation_value(row)
        grouped.setdefault(group_key, []).append(row)

    weight_groups: dict[tuple[Any, ...], dict[str, Any]] = {}
    for group_key, group_rows in grouped.items():
        _add_transformation_weight_group(
            weight_groups,
            group_key,
            group_rows,
            transmutation_by_row_key,
        )

    numeric_rows = [
        row
        for row in rows
        if transmutation_by_row_key.get(_unit_profile_join_key(row)) is not None and _has_escape_system_transmutation(row)
    ]
    low_rows = [
        row
        for row in rows
        if transmutation_by_row_key.get(_unit_profile_join_key(row)) is None and _looks_like_transformation_operator(row)
    ]
    for high_row in numeric_rows:
        high_row_key = _unit_profile_join_key(high_row)
        if high_row_key in weight_groups:
            continue
        high_tokens = _transformation_identity_tokens(high_row)
        if not high_tokens:
            continue
        family_low_rows = [
            low_row
            for low_row in low_rows
            if _same_transformation_sectorial_scope(high_row, low_row)
            and high_tokens.intersection(_transformation_identity_tokens(low_row))
        ]
        matching_low_rows = [low_row for low_row in family_low_rows if _same_transformation_option_scope(high_row, low_row)]
        if not matching_low_rows and len(family_low_rows) == 1:
            matching_low_rows = family_low_rows
        if not matching_low_rows:
            continue
        _add_transformation_weight_group(
            weight_groups,
            ("escape-system", high_row_key),
            (high_row, *matching_low_rows),
            transmutation_by_row_key,
        )
    return weight_groups


def _apply_transformation_weighted_scores(
    records: Sequence[dict[str, Any]],
    rows: Sequence[Mapping[str, Any]],
) -> None:
    weight_groups_by_row_key = _transformation_weight_groups(rows)
    if not weight_groups_by_row_key:
        return

    records_by_row_role: dict[tuple[tuple[Any, ...], str], dict[str, Any]] = {}
    role_keys: set[str] = set()
    for record in records:
        row_key = _unit_profile_join_key(record)
        role_key = str(record.get("simulation_role_key") or record.get("role_key") or "")
        if not role_key:
            continue
        records_by_row_role[(row_key, role_key)] = record
        role_keys.add(role_key)

    group_infos: dict[tuple[Any, ...], Mapping[str, Any]] = {}
    for group_info in weight_groups_by_row_key.values():
        group_infos.setdefault(tuple(group_info["group_key"]), group_info)

    for group_info in group_infos.values():
        high_row_keys = set(group_info["high_row_keys"])
        low_row_keys = set(group_info["low_row_keys"])
        for role_key in role_keys:
            high_records = [
                record for row_key in high_row_keys if (record := records_by_row_role.get((row_key, role_key))) is not None
            ]
            low_records = [
                record for row_key in low_row_keys if (record := records_by_row_role.get((row_key, role_key))) is not None
            ]
            if not high_records or not low_records:
                continue

            high_score = max(
                (_to_float(record.get("role_score")) or 0.0 for record in high_records),
                default=0.0,
            )
            low_score = max(
                (_to_float(record.get("role_score")) or 0.0 for record in low_records),
                default=0.0,
            )
            high_weight = float(group_info["high_weight"])
            low_weight = float(group_info["low_weight"])
            weighted_score = (high_score * high_weight) + (low_score * low_weight)
            has_candidate = any(record.get("role_has_candidate") for record in (*high_records, *low_records))
            updated_records = list(high_records)
            updated_records.extend(
                record for record in low_records if weight_groups_by_row_key.get(_unit_profile_join_key(record)) is group_info
            )
            for record in updated_records:
                record["role_score"] = weighted_score
                record["role_has_candidate"] = bool(has_candidate)
                record["role_transformation_weighted"] = True
                record["role_transformation_threshold"] = group_info["threshold"]
                record["role_transformation_total_vita_str"] = group_info["total_vita_str"]
                record["role_transformation_high_weight"] = high_weight
                record["role_transformation_low_weight"] = low_weight
                record["role_transformation_high_score"] = high_score
                record["role_transformation_low_score"] = low_score


__all__ = [
    "_simulation_profile_dedupe_value",
    "SIMULATION_PROFILE_DEDUPE_COLUMNS",
    "_simulation_profile_dedupe_key",
    "_dedupe_simulation_profile_rows",
    "SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS",
    "DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS",
    "_simulation_role_score_join_key",
    "_clean_simulation_role_score_label",
    "_simulation_role_score_label",
    "_ordered_simulation_role_score_label_values",
    "_ordered_simulation_role_score_labels",
    "attach_simulation_role_scores_to_profiles",
    "_transmutation_text",
    "_transmutation_value",
    "_effective_profile_vita_str",
    "_transformation_loadout_label",
    "_transformation_group_key",
    "_TRANSFORMATION_GENERIC_TOKENS",
    "_transformation_identity_tokens",
    "_has_escape_system_transmutation",
    "_looks_like_transformation_operator",
    "_same_transformation_option_scope",
    "_same_transformation_sectorial_scope",
    "_add_transformation_weight_group",
    "_transformation_weight_groups",
    "_apply_transformation_weighted_scores",
]
