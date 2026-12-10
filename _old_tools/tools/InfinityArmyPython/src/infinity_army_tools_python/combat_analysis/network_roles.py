"""Repeater-network, hacking-access, and TinBot role heuristics."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from ..weapon_analysis import (
    _to_int,
)
from .core import (
    _json_names,
    _row_text,
)
from .role_common import (
    _normalized_text,
)
from .role_heuristic_common import (
    _binary_derived_role_score,
    _network_has_deployable_repeater,
    _network_has_exact_loadout_name,
    _network_has_fastpanda,
    _network_has_fireteam_access,
    _network_has_pitcher,
    _network_is_hacker_or_killer_hacker,
    _network_projector_names,
    _row_points_value,
)


def _network_projector_section(
    weights: Mapping[str, Any],
    key: str,
) -> Mapping[str, Any]:
    section = weights.get(key, {})
    return section if isinstance(section, Mapping) else {}


def _network_projector_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _network_has_tinbot_repeater(row: Mapping[str, Any]) -> bool:
    return any("tinbot" in name and "repeater" in name for name in _network_projector_names(row, ("equipment_names_json",)))


def _network_has_repeater(row: Mapping[str, Any]) -> bool:
    return _network_has_exact_loadout_name(
        row,
        ("Repeater",),
        columns=("equipment_names_json",),
    ) or _network_has_tinbot_repeater(row)


def _network_append_component(
    breakdown: list[dict[str, Any]],
    *,
    component: str,
    category: str,
    score: float,
    method: str | None = None,
) -> None:
    if score <= 0.0:
        return
    item: dict[str, Any] = {"component": component, "category": category, "score": score}
    if method is not None:
        item["method"] = method
    breakdown.append(item)


def _network_repeater_like_projection(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, Any],
    *,
    method_key: str,
    label: str,
    has_tool: bool,
) -> tuple[float, list[dict[str, Any]]]:
    if not has_tool:
        return 0.0, []

    base = _network_projector_weight(weights, "base", 5.0)
    modifier_cap = _network_projector_weight(weights, "modifier_cap", 5.0)
    method_cap = _network_projector_weight(weights, "cap", 5.0)
    move_first = float(_to_int(row.get("move_first"), 4) or 4)
    move_second = float(_to_int(row.get("move_second"), 4) or 4)
    move_total = move_first + move_second
    modifier_components: list[dict[str, Any]] = []

    if move_first >= 6:
        _network_append_component(
            modifier_components,
            component="MOV first 6+",
            category="modifier",
            score=_network_projector_weight(weights, "move_first_6_plus", 1.0),
            method=method_key,
        )
    if move_total >= 10:
        _network_append_component(
            modifier_components,
            component="MOV total 10+",
            category="modifier",
            score=_network_projector_weight(weights, "move_total_10_plus", 1.0),
            method=method_key,
        )
    if "climbing plus" in text or "super-jump" in text or "super jump" in text:
        _network_append_component(
            modifier_components,
            component="Climbing Plus / Super-Jump",
            category="modifier",
            score=_network_projector_weight(weights, "climbing_plus_or_super_jump", 0.5),
            method=method_key,
        )
    points = _row_points_value(row)
    if points is not None and points <= _network_projector_weight(
        weights,
        "cheap_platform_points_threshold",
        18.0,
    ):
        _network_append_component(
            modifier_components,
            component="cheap platform",
            category="modifier",
            score=_network_projector_weight(weights, "cheap_platform_bonus", 2.0),
            method=method_key,
        )
    if _network_has_fireteam_access(row):
        _network_append_component(
            modifier_components,
            component="Fireteam access",
            category="modifier",
            score=_network_projector_weight(weights, "fireteam_access_bonus", 2.0),
            method=method_key,
        )

    raw_modifier = sum(float(component["score"]) for component in modifier_components)
    modifier = min(modifier_cap, raw_modifier)
    score = min(method_cap, base + modifier)
    details = [
        {"component": f"{label} base", "category": "base", "method": method_key, "score": base},
        *modifier_components,
        {
            "component": f"{label} modifier subtotal",
            "category": "subtotal",
            "method": method_key,
            "score": modifier,
        },
        {
            "component": f"{label} method score",
            "category": "method",
            "method": method_key,
            "score": score,
        },
    ]
    return score, details


def _network_fastpanda_projection(
    row: Mapping[str, Any],
    weights: Mapping[str, Any],
) -> tuple[float, list[dict[str, Any]]]:
    if not _network_has_fastpanda(row):
        return 0.0, []

    base = _network_projector_weight(weights, "base", 7.0)
    modifier_cap = _network_projector_weight(weights, "fireteam_modifier_cap", 3.0)
    method_cap = _network_projector_weight(weights, "cap", 7.0)
    modifier_components: list[dict[str, Any]] = []
    if _network_has_fireteam_access(row):
        _network_append_component(
            modifier_components,
            component="Fireteam access",
            category="modifier",
            score=_network_projector_weight(weights, "fireteam_access_bonus", 3.0),
            method="fastpanda",
        )
    raw_modifier = sum(float(component["score"]) for component in modifier_components)
    modifier = min(modifier_cap, raw_modifier)
    score = min(method_cap, base + modifier)
    details = [
        {"component": "FastPanda base", "category": "base", "method": "fastpanda", "score": base},
        *modifier_components,
        {
            "component": "FastPanda modifier subtotal",
            "category": "subtotal",
            "method": "fastpanda",
            "score": modifier,
        },
        {
            "component": "FastPanda method score",
            "category": "method",
            "method": "fastpanda",
            "score": score,
        },
    ]
    return score, details


def _network_pitcher_bs_reliability(bs: int, weights: Mapping[str, Any]) -> float:
    configured = _network_projector_section(weights, "bs_reliability")
    if bs >= 15:
        score = _network_projector_weight(configured, "15_plus", 1.0)
    elif bs >= 14:
        score = _network_projector_weight(configured, "14", 0.75)
    elif bs >= 13:
        score = _network_projector_weight(configured, "13", 0.5)
    elif bs >= 12:
        score = _network_projector_weight(configured, "12", 0.25)
    else:
        score = 0.0
    return min(_network_projector_weight(weights, "bs_reliability_cap", 1.0), score)


def _network_pitcher_has_plus_variant(row: Mapping[str, Any], variant: str) -> bool:
    normalized_variant = _normalized_text(variant)
    return any("pitcher" in name and normalized_variant in name for name in _network_projector_names(row, ("weapon_names_json",)))


def _network_text_has_bs_attack_bonus(text: str, bonus: str) -> bool:
    normalized_bonus = _normalized_text(bonus)
    return bool(
        re.search(rf"\bbs attack\b[^\n;]*{re.escape(normalized_bonus)}", text)
        or re.search(rf"{re.escape(normalized_bonus)}[^\n;]*\bbs attack\b", text)
    )


def _network_pitcher_projection(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, Any],
) -> tuple[float, list[dict[str, Any]]]:
    if not _network_has_pitcher(row):
        return 0.0, []

    base = _network_projector_weight(weights, "base", 4.0)
    bs_reliability = _network_pitcher_bs_reliability(_to_int(row.get("bs"), 10) or 10, weights)
    attack_modifier_cap = _network_projector_weight(weights, "attack_modifier_cap", 5.0)
    method_cap = _network_projector_weight(weights, "cap", 10.0)
    modifier_components: list[dict[str, Any]] = []

    if _network_text_has_bs_attack_bonus(text, "+1b") or _network_pitcher_has_plus_variant(row, "+1b"):
        _network_append_component(
            modifier_components,
            component="BS Attack +1B",
            category="modifier",
            score=_network_projector_weight(weights, "bs_attack_plus_1b", 2.0),
            method="pitcher",
        )
    if _network_text_has_bs_attack_bonus(text, "+1sd") or _network_pitcher_has_plus_variant(row, "+1sd"):
        _network_append_component(
            modifier_components,
            component="BS Attack +1SD",
            category="modifier",
            score=_network_projector_weight(weights, "bs_attack_plus_1sd", 2.5),
            method="pitcher",
        )
    if "triangulated fire" in text:
        _network_append_component(
            modifier_components,
            component="Triangulated Fire",
            category="modifier",
            score=_network_projector_weight(weights, "triangulated_fire", 3.0),
            method="pitcher",
        )
    if "x-visor" in text or "x visor" in text:
        _network_append_component(
            modifier_components,
            component="X-Visor",
            category="modifier",
            score=_network_projector_weight(weights, "x_visor", 4.0),
            method="pitcher",
        )
    if _network_has_fireteam_access(row):
        _network_append_component(
            modifier_components,
            component="Fireteam access",
            category="modifier",
            score=_network_projector_weight(weights, "fireteam_access", 2.0),
            method="pitcher",
        )

    raw_attack_modifier = sum(float(component["score"]) for component in modifier_components)
    attack_modifier = min(attack_modifier_cap, raw_attack_modifier)
    score = min(method_cap, base + bs_reliability + attack_modifier)
    details = [
        {"component": "Pitcher base", "category": "base", "method": "pitcher", "score": base},
        {
            "component": "Pitcher BS reliability",
            "category": "modifier",
            "method": "pitcher",
            "score": bs_reliability,
        },
        *modifier_components,
        {
            "component": "Pitcher attack modifier subtotal",
            "category": "subtotal",
            "method": "pitcher",
            "score": attack_modifier,
        },
        {
            "component": "Pitcher method score",
            "category": "method",
            "method": "pitcher",
            "score": score,
        },
    ]
    return score, details


def _combat_instinct_hacker_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    text = _row_text(row)
    return _binary_derived_role_score(
        role_weights,
        key="combat_instinct_hacker",
        component="Combat Instinct Hacker",
        matches="combat instinct" in text and _network_is_hacker_or_killer_hacker(text),
    )


def _hacking_device_plus_or_white_noise_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    text = _row_text(row)
    return _binary_derived_role_score(
        role_weights,
        key="hacking_device_plus_or_white_noise_access",
        component="HD+/White Noise",
        matches="hacking device plus" in text or "white noise" in text,
    )


def _tinbot_support_firewall_modifier(row: Mapping[str, Any]) -> int | None:
    modifiers: list[int] = []
    for name in _json_names(row, "equipment_names_json"):
        normalized = _normalized_text(name)
        if "tinbot" not in normalized or "firewall" not in normalized:
            continue
        if re.search(r"-\s*6\b", normalized):
            modifiers.append(6)
        elif re.search(r"-\s*3\b", normalized):
            modifiers.append(3)
    return max(modifiers, default=None)


def _tinbot_support_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    modifier = _tinbot_support_firewall_modifier(row)
    if modifier is None:
        return 0.0, None, []
    component = f"Firewall -{modifier}"
    default_score = 10.0 if modifier == 6 else 4.0
    score = max(
        0.0,
        min(
            10.0,
            float(role_weights.get("tinbot_support", {}).get(component, default_score)),
        ),
    )
    return (
        score,
        component,
        [
            {
                "component": component,
                "category": "tinbot_support",
                "score": score,
            }
        ],
    )


def _network_secondary_bonus(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, Any],
    *,
    repeater_tool_count: int,
    has_deployable_repeater: bool,
) -> tuple[float, list[dict[str, Any]]]:
    components: list[dict[str, Any]] = []
    if repeater_tool_count >= 2:
        _network_append_component(
            components,
            component="additional Repeater-like tool",
            category="secondary_bonus",
            score=_network_projector_weight(weights, "additional_repeater_like_tool", 1.0),
        )
    if _network_is_hacker_or_killer_hacker(text):
        _network_append_component(
            components,
            component="also Hacker or Killer Hacker",
            category="secondary_bonus",
            score=_network_projector_weight(weights, "also_hacker_or_killer_hacker", 1.0),
        )
    if "minelayer" in text and has_deployable_repeater:
        _network_append_component(
            components,
            component="Minelayer with Deployable Repeater",
            category="secondary_bonus",
            score=_network_projector_weight(weights, "minelayer_with_deployable_repeater", 3.0),
        )
    bonus = min(
        _network_projector_weight(weights, "cap", 3.0),
        sum(float(component["score"]) for component in components),
    )
    components.append(
        {
            "component": "secondary network bonus subtotal",
            "category": "subtotal",
            "score": bonus,
        }
    )
    components.append(
        {
            "component": "Repeater-like tool count",
            "category": "diagnostic",
            "score": float(repeater_tool_count),
        }
    )
    return bonus, components


def _simulation_network_projector_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    text = _row_text(row)
    weights = role_weights.get("network_projector", {})
    repeater_weights = _network_projector_section(weights, "repeater")
    deployable_weights = _network_projector_section(weights, "deployable_repeater")
    fastpanda_weights = _network_projector_section(weights, "fastpanda")
    pitcher_weights = _network_projector_section(weights, "pitcher")
    has_repeater = _network_has_repeater(row)
    has_deployable_repeater = _network_has_deployable_repeater(row)
    has_fastpanda = _network_has_fastpanda(row)
    has_pitcher = _network_has_pitcher(row)

    method_results: list[tuple[str, str, float, list[dict[str, Any]]]] = []
    method_results.append(
        (
            "Repeater",
            "repeater",
            *_network_repeater_like_projection(
                row,
                text,
                repeater_weights,
                method_key="repeater",
                label="Repeater",
                has_tool=has_repeater,
            ),
        )
    )
    method_results.append(
        (
            "Deployable Repeater",
            "deployable_repeater",
            *_network_repeater_like_projection(
                row,
                text,
                deployable_weights,
                method_key="deployable_repeater",
                label="Deployable Repeater",
                has_tool=has_deployable_repeater,
            ),
        )
    )
    method_results.append(("FastPanda", "fastpanda", *_network_fastpanda_projection(row, fastpanda_weights)))
    method_results.append(("Pitcher", "pitcher", *_network_pitcher_projection(row, text, pitcher_weights)))

    best_label, best_key, best_score, _ = max(method_results, key=lambda result: result[2])
    if best_score <= 0.0:
        return 0.0, None, []

    repeater_tool_count = sum(int(value) for value in (has_repeater, has_deployable_repeater, has_fastpanda, has_pitcher))
    secondary_bonus, secondary_details = _network_secondary_bonus(
        row,
        text,
        _network_projector_section(weights, "secondary_bonus"),
        repeater_tool_count=repeater_tool_count,
        has_deployable_repeater=has_deployable_repeater,
    )
    final_cap = _network_projector_weight(weights, "final_cap", 10.0)
    score = min(final_cap, best_score + secondary_bonus)
    breakdown: list[dict[str, Any]] = []
    for _, _, _, details in method_results:
        breakdown.extend(details)
    breakdown.extend(
        [
            {
                "component": "best projection method",
                "category": "subtotal",
                "method": best_key,
                "score": best_score,
            },
            *secondary_details,
            {
                "component": "Network Projector final score",
                "category": "total",
                "method": best_key,
                "score": score,
            },
        ]
    )
    return score, best_label, breakdown


__all__ = [
    "_network_projector_section",
    "_network_projector_weight",
    "_network_has_tinbot_repeater",
    "_network_has_repeater",
    "_network_append_component",
    "_network_repeater_like_projection",
    "_network_fastpanda_projection",
    "_network_pitcher_bs_reliability",
    "_network_pitcher_has_plus_variant",
    "_network_text_has_bs_attack_bonus",
    "_network_pitcher_projection",
    "_combat_instinct_hacker_score",
    "_hacking_device_plus_or_white_noise_score",
    "_tinbot_support_firewall_modifier",
    "_tinbot_support_score",
    "_network_secondary_bonus",
    "_simulation_network_projector_breakdown",
]
