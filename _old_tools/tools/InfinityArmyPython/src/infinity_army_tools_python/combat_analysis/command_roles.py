"""Lieutenant and Chain of Command role heuristics."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from ..weapon_analysis import (
    _to_int,
)
from .core import (
    _row_text,
    _to_float,
)
from .role_common import (
    _normalized_text,
)
from .role_heuristic_common import (
    _capped_component_score,
    _row_points_value,
)
from .weapon_scores import (
    _unit_profile_join_key,
)


def _lieutenant_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _append_lieutenant_component(
    breakdown: list[dict[str, Any]],
    *,
    component: str,
    category: str,
    score: float,
) -> None:
    if score == 0.0:
        return
    breakdown.append({"component": component, "category": category, "score": score})


def _simulation_is_lieutenant(row: Mapping[str, Any]) -> bool:
    return "lieutenant" in _row_text(row) or _normalized_text(str(row.get("Leadership") or "")) == "lt"


def _simulation_lieutenant_pair_key(row: Mapping[str, Any]) -> tuple[str, str]:
    unit_key = _normalized_text(str(row.get("profile_name") or row.get("isc") or row.get("unit_id") or ""))
    text = str(row.get("unit_option_name") or row.get("option_name") or row.get("profile_name") or "")
    text = re.sub(r"\bLieutenant\b(?:\s*\[[^\]]*\])?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bLT\b\.?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\[\s*\]", "", text)
    text = re.sub(r"\s+:", ":", text)
    text = re.sub(r"\s+,", ",", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"\s{2,}", " ", text)
    return unit_key, _normalized_text(text)


def _simulation_lieutenant_sectorial_key(row: Mapping[str, Any]) -> str:
    for key in ("sectorial_id", "sectorial", "faction_id", "faction"):
        value = row.get(key)
        if value is not None and str(value).strip():
            return _normalized_text(str(value))
    return ""


def _simulation_lieutenant_swc_delta_by_key(
    rows: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, ...], float]:
    non_lieutenant_swc_by_pair: dict[tuple[str, str], list[float]] = {}
    for row in rows:
        swc = _to_float(row.get("swc"))
        if swc is None:
            continue
        pair_key = _simulation_lieutenant_pair_key(row)
        if _simulation_is_lieutenant(row):
            continue
        non_lieutenant_swc_by_pair.setdefault(pair_key, []).append(float(swc))

    delta_by_key: dict[tuple[Any, ...], float] = {}
    for row in rows:
        if not _simulation_is_lieutenant(row):
            continue
        swc = _to_float(row.get("swc"))
        if swc is None:
            continue
        comparison = non_lieutenant_swc_by_pair.get(_simulation_lieutenant_pair_key(row))
        if not comparison:
            continue
        delta_by_key[_unit_profile_join_key(row)] = float(swc) - min(comparison)
    return delta_by_key


def _simulation_lieutenant_cheap_same_loadout_by_key(
    rows: Sequence[Mapping[str, Any]],
    *,
    cheap_points_max: float,
) -> dict[tuple[Any, ...], bool]:
    cheap_non_lieutenant_by_pair: set[tuple[str, tuple[str, str]]] = set()
    for row in rows:
        if _simulation_is_lieutenant(row):
            continue
        points = _row_points_value(row)
        if points is None or points > cheap_points_max:
            continue
        cheap_non_lieutenant_by_pair.add((_simulation_lieutenant_sectorial_key(row), _simulation_lieutenant_pair_key(row)))

    has_cheap_shell_by_key: dict[tuple[Any, ...], bool] = {}
    for row in rows:
        if not _simulation_is_lieutenant(row):
            continue
        lookup_key = (
            _simulation_lieutenant_sectorial_key(row),
            _simulation_lieutenant_pair_key(row),
        )
        if lookup_key in cheap_non_lieutenant_by_pair:
            has_cheap_shell_by_key[_unit_profile_join_key(row)] = True
    return has_cheap_shell_by_key


def _simulation_lieutenant_decoy_by_key(
    rows: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, ...], bool]:
    lieutenant_by_pair: set[tuple[str, tuple[str, str]]] = set()
    for row in rows:
        if not _simulation_is_lieutenant(row):
            continue
        lieutenant_by_pair.add((_simulation_lieutenant_sectorial_key(row), _simulation_lieutenant_pair_key(row)))

    decoy_by_key: dict[tuple[Any, ...], bool] = {}
    for row in rows:
        if _simulation_is_lieutenant(row):
            continue
        lookup_key = (
            _simulation_lieutenant_sectorial_key(row),
            _simulation_lieutenant_pair_key(row),
        )
        if lookup_key in lieutenant_by_pair:
            decoy_by_key[_unit_profile_join_key(row)] = True
    return decoy_by_key


def _simulation_lieutenant_same_wip_options_by_key(
    rows: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, ...], bool]:
    choices_by_sectorial_wip: dict[tuple[str, int], set[tuple[str, str]]] = {}
    for row in rows:
        if not _simulation_is_lieutenant(row):
            continue
        wip = _to_int(row.get("wip"))
        if wip is None:
            continue
        choices_by_sectorial_wip.setdefault(
            (_simulation_lieutenant_sectorial_key(row), int(wip)),
            set(),
        ).add(_simulation_lieutenant_pair_key(row))

    has_same_wip_options_by_key: dict[tuple[Any, ...], bool] = {}
    for row in rows:
        if not _simulation_is_lieutenant(row):
            continue
        wip = _to_int(row.get("wip"))
        if wip is None:
            continue
        choices = choices_by_sectorial_wip.get(
            (_simulation_lieutenant_sectorial_key(row), int(wip)),
            set(),
        )
        if len(choices) > 1:
            has_same_wip_options_by_key[_unit_profile_join_key(row)] = True
    return has_same_wip_options_by_key


def _lieutenant_wip_score(row: Mapping[str, Any], weights: Mapping[str, Any]) -> float:
    wip = _to_int(row.get("wip")) or 0
    if wip >= 16:
        return _lieutenant_weight(weights, "wip_16_plus", 1.0)
    if wip == 15:
        return _lieutenant_weight(weights, "wip_15", 0.75)
    if wip == 14:
        return _lieutenant_weight(weights, "wip_14", 0.5)
    return 0.0


def _lieutenant_points_efficiency_score(row: Mapping[str, Any], weights: Mapping[str, Any]) -> float:
    points = _row_points_value(row)
    if points is None:
        return 0.0
    if points <= 15:
        return _lieutenant_weight(weights, "points_15_or_less", 3.0)
    if points <= 22:
        return _lieutenant_weight(weights, "points_16_to_22", 2.5)
    if points <= 30:
        return _lieutenant_weight(weights, "points_23_to_30", 1.5)
    if points <= 40:
        return _lieutenant_weight(weights, "points_31_to_40", 0.5)
    return _lieutenant_weight(weights, "points_41_plus", 0.0)


def _lieutenant_swc_delta_score(delta: float | None, weights: Mapping[str, Any]) -> float:
    if delta is None:
        return 0.0
    if delta <= -1.0:
        return _lieutenant_weight(weights, "swc_rebate_1_or_better", 1.0)
    if delta <= -0.5:
        return _lieutenant_weight(weights, "swc_rebate_0_5", 0.5)
    if delta >= 1.0:
        return _lieutenant_weight(weights, "swc_surcharge_1_or_worse", -1.0)
    if delta >= 0.5:
        return _lieutenant_weight(weights, "swc_surcharge_0_5", -0.5)
    return 0.0


def _simulation_lieutenant_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
    *,
    swc_delta: float | None,
    has_cheap_same_loadout_non_lieutenant: bool = False,
    has_same_wip_lieutenant_options: bool = False,
) -> tuple[float, list[dict[str, Any]]]:
    if not _simulation_is_lieutenant(row):
        return 0.0, []

    weights = role_weights.get("lieutenant", {})
    text = _row_text(row)
    arm = _to_int(row.get("arm")) or 0
    wounds = _to_int(row.get("w")) or 1
    has_nwi = "no wound incapacitation" in text
    breakdown: list[dict[str, Any]] = []

    _append_lieutenant_component(
        breakdown,
        component="WIP quality",
        category="command",
        score=_lieutenant_wip_score(row, weights),
    )
    if "strategos" in text or "inspiring leadership" in text:
        _append_lieutenant_component(
            breakdown,
            component="Strategos / Inspiring Leadership",
            category="command",
            score=_lieutenant_weight(weights, "strategos_inspiring_leadership", 3.0),
        )
    if re.search(r"\blieutenant\s*\[[^\]]*\+1\s*order[^\]]*\]", text):
        _append_lieutenant_component(
            breakdown,
            component="Lieutenant +1 Order",
            category="command",
            score=_lieutenant_weight(weights, "lieutenant_plus_1_order", 3.0),
        )
    if re.search(r"\blieutenant\s*\[[^\]]*\+1\s*command\s*token[^\]]*\]", text):
        _append_lieutenant_component(
            breakdown,
            component="Lieutenant +1 Command Token",
            category="command",
            score=_lieutenant_weight(weights, "lieutenant_plus_1_command_token", 0.5),
        )

    _append_lieutenant_component(
        breakdown,
        component="points efficiency",
        category="efficiency",
        score=_lieutenant_points_efficiency_score(row, weights),
    )
    swc_score = _lieutenant_swc_delta_score(swc_delta, weights)
    _append_lieutenant_component(
        breakdown,
        component="SWC rebate / surcharge",
        category="efficiency",
        score=swc_score,
    )
    if swc_delta is not None:
        breakdown.append(
            {
                "component": "SWC delta vs equivalent non-LT",
                "category": "diagnostic",
                "score": swc_delta,
            }
        )

    if has_cheap_same_loadout_non_lieutenant:
        _append_lieutenant_component(
            breakdown,
            component="cheap non-LT with same loadout",
            category="safety",
            score=_lieutenant_weight(weights, "cheap_non_lieutenant_same_loadout", 1.0),
        )
    if has_same_wip_lieutenant_options:
        _append_lieutenant_component(
            breakdown,
            component="multiple same-WIP LT options in sectorial",
            category="safety",
            score=_lieutenant_weight(weights, "same_wip_lieutenant_options", 0.5),
        )

    if wounds >= 3 or (wounds >= 2 and has_nwi):
        _append_lieutenant_component(
            breakdown,
            component="3W or 2W + NWI",
            category="safety",
            score=_lieutenant_weight(weights, "high_durability", 1.25),
        )
    if "camouflage" in text or "camouflaged state" in text:
        _append_lieutenant_component(
            breakdown,
            component="Camouflage",
            category="safety",
            score=_lieutenant_weight(weights, "camouflage", 1.0),
        )
    if "holomask" in text or "holoprojector" in text:
        _append_lieutenant_component(
            breakdown,
            component="Holomask / Holoprojector",
            category="safety",
            score=_lieutenant_weight(weights, "holomask_holoprojector", 0.5),
        )
    if arm >= 5:
        _append_lieutenant_component(
            breakdown,
            component="ARM 5+",
            category="safety",
            score=_lieutenant_weight(weights, "arm_5_plus", 0.75),
        )
    elif arm >= 3:
        _append_lieutenant_component(
            breakdown,
            component="ARM 3-4",
            category="safety",
            score=_lieutenant_weight(weights, "arm_3_to_4", 0.5),
        )
    if re.search(r"\bmimetism\s*\[[^\]]*-\s*6[^\]]*\]", text):
        _append_lieutenant_component(
            breakdown,
            component="Mimetism -6",
            category="safety",
            score=_lieutenant_weight(weights, "mimetism_minus_6", 0.75),
        )
    elif re.search(r"\bmimetism\s*\[[^\]]*-\s*3[^\]]*\]", text):
        _append_lieutenant_component(
            breakdown,
            component="Mimetism -3",
            category="safety",
            score=_lieutenant_weight(weights, "mimetism_minus_3", 0.5),
        )
    if wounds >= 2 or has_nwi:
        _append_lieutenant_component(
            breakdown,
            component="2W / NWI",
            category="safety",
            score=_lieutenant_weight(weights, "two_wounds_or_nwi", 0.75),
        )
    if "decoy" in text:
        _append_lieutenant_component(
            breakdown,
            component="Decoy",
            category="safety",
            score=_lieutenant_weight(weights, "decoy", 0.5),
        )

    command_score = _capped_component_score(
        breakdown,
        category="command",
        cap=_lieutenant_weight(weights, "command_cap", 4.0),
    )
    efficiency_score = min(
        _lieutenant_weight(weights, "efficiency_cap", 3.0),
        sum(float(component.get("score") or 0.0) for component in breakdown if component.get("category") == "efficiency"),
    )
    safety_score = _capped_component_score(
        breakdown,
        category="safety",
        cap=_lieutenant_weight(weights, "safety_cap", 3.0),
    )
    score = max(
        0.0,
        min(
            _lieutenant_weight(weights, "max_score", 10.0),
            command_score + efficiency_score + safety_score,
        ),
    )
    breakdown.extend(
        [
            {"component": "command subtotal", "category": "subtotal", "score": command_score},
            {
                "component": "cost / SWC efficiency subtotal",
                "category": "subtotal",
                "score": efficiency_score,
            },
            {"component": "safety subtotal", "category": "subtotal", "score": safety_score},
            {"component": "Lieutenant final score", "category": "total", "score": score},
        ]
    )
    return score, breakdown


def _chain_of_command_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _append_chain_of_command_component(
    breakdown: list[dict[str, Any]],
    *,
    component: str,
    category: str,
    score: float,
) -> None:
    if score == 0.0:
        return
    breakdown.append({"component": component, "category": category, "score": score})


def _simulation_has_chain_of_command(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    leadership = _normalized_text(str(row.get("Leadership") or ""))
    return (
        "chain of command" in text
        or bool(re.search(r"\bcoc\b", text))
        or "chain of command" in leadership
        or bool(re.search(r"\bcoc\b", leadership))
    )


def _strip_chain_of_command_marker(text: str) -> str:
    text = re.sub(
        r"\bChain\s+of\s+Command\b(?:\s*[\[(][^\]\)]*[\]\)])?",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\bCoC\b\.?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\[\s*\]", "", text)
    text = re.sub(r"\(\s*\)", "", text)
    text = re.sub(r"\s+:", ":", text)
    text = re.sub(r"\s+,", ",", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip(" ,")


def _simulation_chain_of_command_pair_key(row: Mapping[str, Any]) -> tuple[str, str]:
    unit_key = _normalized_text(
        _strip_chain_of_command_marker(str(row.get("profile_name") or row.get("isc") or row.get("unit_id") or ""))
    )
    text = str(row.get("unit_option_name") or row.get("option_name") or row.get("profile_name") or "")
    return unit_key, _normalized_text(_strip_chain_of_command_marker(text))


def _simulation_chain_of_command_identical_profile_by_key(
    rows: Sequence[Mapping[str, Any]],
) -> dict[tuple[Any, ...], bool]:
    non_chain_of_command_by_pair: set[tuple[str, tuple[str, str]]] = set()
    for row in rows:
        if _simulation_has_chain_of_command(row):
            continue
        non_chain_of_command_by_pair.add(
            (
                _simulation_lieutenant_sectorial_key(row),
                _simulation_chain_of_command_pair_key(row),
            )
        )

    has_identical_non_chain_profile_by_key: dict[tuple[Any, ...], bool] = {}
    for row in rows:
        if not _simulation_has_chain_of_command(row):
            continue
        lookup_key = (
            _simulation_lieutenant_sectorial_key(row),
            _simulation_chain_of_command_pair_key(row),
        )
        if lookup_key in non_chain_of_command_by_pair:
            has_identical_non_chain_profile_by_key[_unit_profile_join_key(row)] = True
    return has_identical_non_chain_profile_by_key


def _chain_of_command_points_score(row: Mapping[str, Any], weights: Mapping[str, Any]) -> float:
    points = _row_points_value(row)
    if points is None:
        return 0.0
    if points <= 15:
        return _chain_of_command_weight(weights, "points_15_or_less", 6.0)
    if points <= 22:
        return _chain_of_command_weight(weights, "points_16_to_22", 5.0)
    if points <= 30:
        return _chain_of_command_weight(weights, "points_23_to_30", 3.5)
    if points <= 40:
        return _chain_of_command_weight(weights, "points_31_to_40", 1.5)
    return _chain_of_command_weight(weights, "points_41_plus", 0.0)


def _simulation_chain_of_command_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
    *,
    has_identical_non_chain_profile: bool = False,
) -> tuple[float, list[dict[str, Any]]]:
    if not _simulation_has_chain_of_command(row):
        return 0.0, []

    weights = role_weights.get("chain_of_command", {})
    text = _row_text(row)
    arm = _to_int(row.get("arm")) or 0
    wounds = _to_int(row.get("w")) or 1
    has_nwi = "no wound incapacitation" in text
    breakdown: list[dict[str, Any]] = []

    _append_chain_of_command_component(
        breakdown,
        component="points efficiency",
        category="cost",
        score=_chain_of_command_points_score(row, weights),
    )
    if has_identical_non_chain_profile:
        _append_chain_of_command_component(
            breakdown,
            component="identical non-Chain of Command profile",
            category="identity",
            score=_chain_of_command_weight(
                weights,
                "identical_non_chain_of_command_profile",
                1.0,
            ),
        )

    if wounds >= 3 or (wounds >= 2 and has_nwi):
        _append_chain_of_command_component(
            breakdown,
            component="3W or 2W + NWI",
            category="safety",
            score=_chain_of_command_weight(weights, "high_durability", 1.5),
        )
    if "camouflage" in text or "camouflaged state" in text:
        _append_chain_of_command_component(
            breakdown,
            component="Camouflage",
            category="safety",
            score=_chain_of_command_weight(weights, "camouflage", 1.25),
        )
    if "holomask" in text or "holoprojector" in text:
        _append_chain_of_command_component(
            breakdown,
            component="Holomask / Holoprojector",
            category="safety",
            score=_chain_of_command_weight(weights, "holomask_holoprojector", 0.75),
        )
    if arm >= 5:
        _append_chain_of_command_component(
            breakdown,
            component="ARM 5+",
            category="safety",
            score=_chain_of_command_weight(weights, "arm_5_plus", 1.0),
        )
    elif arm >= 3:
        _append_chain_of_command_component(
            breakdown,
            component="ARM 3-4",
            category="safety",
            score=_chain_of_command_weight(weights, "arm_3_to_4", 0.5),
        )
    if re.search(r"\bmimetism\s*\[[^\]]*-\s*6[^\]]*\]", text):
        _append_chain_of_command_component(
            breakdown,
            component="Mimetism -6",
            category="safety",
            score=_chain_of_command_weight(weights, "mimetism_minus_6", 1.0),
        )
    elif re.search(r"\bmimetism\s*\[[^\]]*-\s*3[^\]]*\]", text):
        _append_chain_of_command_component(
            breakdown,
            component="Mimetism -3",
            category="safety",
            score=_chain_of_command_weight(weights, "mimetism_minus_3", 0.5),
        )
    if wounds >= 2 or has_nwi:
        _append_chain_of_command_component(
            breakdown,
            component="2W / NWI",
            category="safety",
            score=_chain_of_command_weight(weights, "two_wounds_or_nwi", 1.0),
        )
    if "decoy" in text:
        _append_chain_of_command_component(
            breakdown,
            component="Decoy",
            category="safety",
            score=_chain_of_command_weight(weights, "decoy", 0.5),
        )

    cost_score = _capped_component_score(
        breakdown,
        category="cost",
        cap=_chain_of_command_weight(weights, "cost_cap", 6.0),
    )
    safety_score = _capped_component_score(
        breakdown,
        category="safety",
        cap=_chain_of_command_weight(weights, "safety_cap", 3.0),
    )
    identity_score = _capped_component_score(
        breakdown,
        category="identity",
        cap=_chain_of_command_weight(weights, "identity_cap", 1.0),
    )
    score = max(
        0.0,
        min(
            _chain_of_command_weight(weights, "max_score", 10.0),
            cost_score + safety_score + identity_score,
        ),
    )
    breakdown.extend(
        [
            {"component": "cost subtotal", "category": "subtotal", "score": cost_score},
            {"component": "safety subtotal", "category": "subtotal", "score": safety_score},
            {
                "component": "identity / opportunity-cost subtotal",
                "category": "subtotal",
                "score": identity_score,
            },
            {"component": "Chain of Command final score", "category": "total", "score": score},
        ]
    )
    return score, breakdown


__all__ = [
    "_lieutenant_weight",
    "_append_lieutenant_component",
    "_simulation_is_lieutenant",
    "_simulation_lieutenant_pair_key",
    "_simulation_lieutenant_sectorial_key",
    "_simulation_lieutenant_swc_delta_by_key",
    "_simulation_lieutenant_cheap_same_loadout_by_key",
    "_simulation_lieutenant_decoy_by_key",
    "_simulation_lieutenant_same_wip_options_by_key",
    "_lieutenant_wip_score",
    "_lieutenant_points_efficiency_score",
    "_lieutenant_swc_delta_score",
    "_simulation_lieutenant_breakdown",
    "_chain_of_command_weight",
    "_append_chain_of_command_component",
    "_simulation_has_chain_of_command",
    "_strip_chain_of_command_marker",
    "_simulation_chain_of_command_pair_key",
    "_simulation_chain_of_command_identical_profile_by_key",
    "_chain_of_command_points_score",
    "_simulation_chain_of_command_breakdown",
]
