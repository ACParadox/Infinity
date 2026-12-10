from __future__ import annotations

import json

import pytest

from infinity_army_tools_python.config import DEFAULT_FIRETEAM_SCORE_WEIGHTS
from infinity_army_tools_python.fireteams import (
    OPTIMAL_FIRETEAM_COLUMNS,
    OPTIMAL_FIRETEAMS_FILENAME,
    FireteamMember,
    build_fireteam,
    build_optimal_fireteams,
    build_optimal_fireteams_to_output,
    fireteam_member_from_profile_row,
    parse_sectorial_fireteam_chart,
)
from infinity_army_tools_python.models import Target


def member(
    label: str,
    *,
    unit_name: str | None = None,
    unit_slug: str | None = None,
    option_name: str | None = None,
    skills: tuple[str, ...] = (),
) -> FireteamMember:
    return FireteamMember(
        label=label,
        unit_name=unit_name or label,
        unit_slug=unit_slug,
        profile_name=unit_name or label,
        option_name=option_name or label,
        unit_option_name=option_name or label,
        skills=skills,
    )


def chart_payload() -> dict:
    return {
        "fireteamChart": {
            "spec": {"CORE": 1, "HARIS": 2, "DUO": 256},
            "teams": [
                {
                    "name": "Fennec Fireteams",
                    "type": ["HARIS", "CORE"],
                    "units": [
                        {"min": 1, "max": 3, "name": "FENNEC", "slug": "fennec"},
                        {"min": 0, "max": 2, "name": "GRIFFIN", "comment": "(Fennec)", "slug": "griffin"},
                    ],
                },
                {
                    "name": "Any Patrol",
                    "type": ["DUO"],
                    "units": [
                        {"min": 0, "max": 2, "name": "WARDEN", "slug": "warden"},
                        {"min": 0, "max": 2, "name": "RANGER", "slug": "ranger"},
                    ],
                },
                {
                    "name": "Wildcards",
                    "type": [],
                    "units": [
                        {"min": 0, "max": 1, "name": "DOC", "slug": "doc"},
                    ],
                },
                {
                    "name": "Reinforcement Fireteams",
                    "type": ["CORE"],
                    "units": [{"min": 1, "max": 5, "name": "RESERVE", "slug": "reserve"}],
                },
            ],
        }
    }


def record_supports_fireteam_type(record: dict, fireteam_type: str) -> bool:
    labels = str(record.get("fireteam type", "")).casefold().replace("/", " ").split()
    return fireteam_type.casefold() in labels


def test_parse_sectorial_chart_extracts_limits_wildcards_and_ignores_reinforcements() -> None:
    chart = parse_sectorial_fireteam_chart(chart_payload(), sectorial_id=104)

    assert chart.sectorial_id == 104
    assert chart.limit_for("CORE") == 1
    assert chart.limit_for("HARIS") == 2
    assert chart.limit_for("DUO") is None
    assert [table.name for table in chart.tables] == [
        "Fennec Fireteams",
        "Any Patrol",
        "Wildcards",
    ]
    assert chart.wildcard_rules[0].name == "DOC"


def test_build_haris_with_minimum_wildcard_and_bonus_keyword() -> None:
    result = build_fireteam(
        chart_payload(),
        fireteam_type="HARIS",
        table_name="Fennec Fireteams",
        members=[
            member("Fennec Paramedic", unit_name="Fennec", unit_slug="fennec"),
            member("Griffin NCO", unit_name="Griffin", unit_slug="griffin"),
            member("Doctor", unit_name="Doc", unit_slug="doc"),
        ],
        sectorial_id=104,
    )

    assert result.ok, result.errors
    assert result.fireteam is not None
    assert result.fireteam.fireteam_type == "HARIS"
    assert result.fireteam.table_name == "Fennec Fireteams"
    assert [match.rule.name for match in result.fireteam.member_matches] == ["FENNEC", "GRIFFIN", "DOC"]
    assert result.fireteam.has_fireteam_bonus_level_2
    assert result.fireteam.bonus_groups[0].label == "Fennec"
    assert result.fireteam.bonus_groups[0].member_count == 2


def test_core_accepts_three_to_five_members() -> None:
    result = build_fireteam(
        chart_payload(),
        fireteam_type="CORE",
        table_name="Fennec Fireteams",
        members=[
            member("Fennec 1", unit_name="Fennec", unit_slug="fennec"),
            member("Fennec 2", unit_name="Fennec", unit_slug="fennec"),
            member("Fennec 3", unit_name="Fennec", unit_slug="fennec"),
            member("Griffin 1", unit_name="Griffin", unit_slug="griffin"),
            member("Griffin 2", unit_name="Griffin", unit_slug="griffin"),
        ],
    )
    too_small = build_fireteam(
        chart_payload(),
        fireteam_type="CORE",
        table_name="Fennec Fireteams",
        members=[
            member("Fennec", unit_name="Fennec", unit_slug="fennec"),
            member("Griffin", unit_name="Griffin", unit_slug="griffin"),
        ],
    )

    assert result.ok, result.errors
    assert result.fireteam is not None
    assert len(result.fireteam.members) == 5
    assert too_small.errors == ("CORE requires 3-5 troopers",)


def test_all_min_zero_table_allows_any_listed_units_but_still_requires_table_member() -> None:
    valid = build_fireteam(
        chart_payload(),
        fireteam_type="DUO",
        table_name="Any Patrol",
        members=[
            member("Warden", unit_name="Warden", unit_slug="warden"),
            member("Ranger", unit_name="Ranger", unit_slug="ranger"),
        ],
    )
    invalid_wildcards_only = build_fireteam(
        chart_payload(),
        fireteam_type="DUO",
        table_name="Any Patrol",
        members=[
            member("Doc 1", unit_name="Doc", unit_slug="doc"),
            member("Doc 2", unit_name="Doc", unit_slug="doc"),
        ],
    )

    assert valid.ok, valid.errors
    assert not invalid_wildcards_only.ok
    assert "min/max and required" in invalid_wildcards_only.errors[0]


def test_required_asterisk_group_with_min_zero_needs_one_required_chart_row() -> None:
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 1},
            "teams": [
                {
                    "name": "Neoterra Fireteams",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 0, "max": 5, "name": "ORC", "required": True, "slug": "orc-troops"},
                        {"min": 0, "max": 5, "name": "BOLT", "required": True, "slug": "neoterra-bolts"},
                        {"min": 0, "max": 1, "name": "MACHINIST", "slug": "machinists"},
                        {"min": 0, "max": 2, "name": "BLOCKER", "slug": "blockers"},
                    ],
                }
            ],
        }
    }

    missing_required = build_fireteam(
        chart,
        fireteam_type="HARIS",
        table_name="Neoterra Fireteams",
        members=[
            member("Machinist", unit_name="Machinist", unit_slug="machinists"),
            member("Blocker 1", unit_name="Blocker", unit_slug="blockers"),
            member("Blocker 2", unit_name="Blocker", unit_slug="blockers"),
        ],
    )
    valid = build_fireteam(
        chart,
        fireteam_type="HARIS",
        table_name="Neoterra Fireteams",
        members=[
            member("Bolt", unit_name="Bolt", unit_slug="neoterra-bolts"),
            member("Machinist", unit_name="Machinist", unit_slug="machinists"),
            member("Blocker", unit_name="Blocker", unit_slug="blockers"),
        ],
    )

    assert not missing_required.ok
    assert "required chart row" in missing_required.errors[0]
    assert valid.ok, valid.errors


def test_fto_chart_entry_requires_fto_option_name() -> None:
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Aquila Duo",
                    "type": ["DUO"],
                    "units": [
                        {"min": 1, "max": 1, "name": "AQUILA", "comment": "FTO", "slug": "aquila-guard"},
                        {"min": 1, "max": 1, "name": "DOC", "slug": "doc"},
                    ],
                }
            ],
        }
    }

    non_fto = build_fireteam(
        chart,
        fireteam_type="DUO",
        table_name="Aquila Duo",
        members=[
            member("Aquila Lt", unit_name="Aquila", unit_slug="aquila-guard", option_name="AQUILA Lieutenant"),
            member("Doctor", unit_name="Doc", unit_slug="doc"),
        ],
    )
    fto = build_fireteam(
        chart,
        fireteam_type="DUO",
        table_name="Aquila Duo",
        members=[
            member("Aquila FTO", unit_name="Aquila", unit_slug="aquila-guard", option_name="AQUILA FTO Lieutenant"),
            member("Doctor", unit_name="Doc", unit_slug="doc"),
        ],
    )

    assert not non_fto.ok
    assert "Aquila Lt" in non_fto.errors[0]
    assert fto.ok, fto.errors


def test_sectorial_fireteam_type_quota_is_enforced() -> None:
    result = build_fireteam(
        chart_payload(),
        fireteam_type="HARIS",
        table_name="Fennec Fireteams",
        members=[
            member("Fennec", unit_name="Fennec", unit_slug="fennec"),
            member("Griffin", unit_name="Griffin", unit_slug="griffin"),
            member("Doc", unit_name="Doc", unit_slug="doc"),
        ],
        existing_fireteams=[{"sectorial_id": 104, "fireteam_type": "HARIS"}, {"sectorial_id": 104, "kind": "HARIS"}],
        sectorial_id=104,
    )

    assert not result.ok
    assert result.errors == ("HARIS fireteam limit of 2 has already been reached",)


def test_profile_row_conversion_and_ineligible_troopers_are_rejected() -> None:
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Fusilier Duo",
                    "type": ["DUO"],
                    "units": [{"min": 2, "max": 2, "name": "FUSILIER", "slug": "fusiliers"}],
                }
            ],
        }
    }
    controller = fireteam_member_from_profile_row(
        {
            "profile_name": "FUSILIER",
            "option_name": "FUSILIER",
            "unit_option_name": "FUSILIER",
            "unit_slug": "fusiliers",
            "skill_names_json": json.dumps(["Regular"]),
            "equipment_names_json": "[]",
            "weapon_names_json": "[]",
            "peripherals_json": json.dumps([{"unit_id": 1000, "name": "Auxbot"}]),
        }
    )
    infiltrator = member(
        "Fusilier Infiltrator",
        unit_name="Fusilier",
        unit_slug="fusiliers",
        skills=("Infiltration",),
    )

    result = build_fireteam(
        chart,
        fireteam_type="DUO",
        table_name="Fusilier Duo",
        members=[controller, infiltrator],
    )

    assert not result.ok
    assert any("Peripheral Controller" in error for error in result.errors)
    assert any("Infiltration" in error for error in result.errors)


def test_ancillary_peripheral_does_not_block_chart_listed_member() -> None:
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Armored Duo",
                    "type": ["DUO"],
                    "units": [{"min": 1, "max": 2, "name": "TIKBALANG", "slug": "tikbalangs"}],
                }
            ],
        }
    }
    tikbalang = fireteam_member_from_profile_row(
        {
            "profile_name": "TIKBALANGS, Armored Chasseurs Regiment",
            "option_name": "TIKBALANG",
            "unit_option_name": "TIKBALANG",
            "unit_slug": "tikbalangs",
            "skill_names_json": json.dumps(["Remote Presence"]),
            "equipment_names_json": "[]",
            "weapon_names_json": "[]",
            "peripherals_json": json.dumps(
                [
                    {
                        "name": "CRABBOT",
                        "skills": [{"name": "Peripheral", "extra_names": ["Ancillary"]}],
                    }
                ]
            ),
        }
    )

    result = build_fireteam(
        chart,
        fireteam_type="DUO",
        table_name="Armored Duo",
        members=[tikbalang, member("Tikbalang Support", unit_name="Tikbalang", unit_slug="tikbalangs")],
    )

    assert not tikbalang.is_controller
    assert result.ok, result.errors


def profile_row(
    sectorial: str,
    profile_name: str,
    unit_option_name: str,
    *,
    ava: int = 5,
    points: int = 20,
    skills: list[str] | None = None,
    equipment: list[str] | None = None,
    weapons: list[str] | None = None,
    is_specialist: bool = False,
    has_vision_control: bool = False,
    move_first: int = 4,
    move_second: int = 4,
    bs: int = 13,
    ph: int = 11,
    weapon_type: str = "Borderline Wpn",
    active: float = 0.0,
    aro: float = 0.0,
    short: float = 0.0,
    medium: float = 0.0,
    long: float = 0.0,
    unit_type: str = "LI",
    wounds: int = 1,
    is_hackable: bool = False,
    is_structure: bool = False,
    is_irregular: bool = False,
) -> dict:
    return {
        "sectorial": sectorial,
        "profile_name": profile_name,
        "option_name": unit_option_name,
        "unit_option_name": unit_option_name,
        "type": unit_type,
        "ava": ava,
        "points": points,
        "bs": bs,
        "ph": ph,
        "w": wounds,
        "move_first": move_first,
        "move_second": move_second,
        "is_specialist": is_specialist,
        "has_vision_control": has_vision_control,
        "Weapon Type": weapon_type,
        "is_hackable": is_hackable,
        "is_structure": is_structure,
        "is_irregular": is_irregular,
        "skill_names_json": json.dumps(skills or []),
        "equipment_names_json": json.dumps(equipment or []),
        "weapon_names_json": json.dumps(weapons or []),
        "peripherals_json": "[]",
        "fireteams_json": "[]",
        "parent_unit": "null",
    }


def test_build_optimal_fireteams_scores_advantages_and_writes_outputs(tmp_path) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Fennecs",
            "FENNEC Paramedic",
            skills=["Paramedic"],
            weapons=["Spitfire", "Nanopulser"],
            is_specialist=True,
            active=7.0,
            short=6.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN NCO Feuerbach",
            points=31,
            skills=["NCO"],
            equipment=["Multispectral Visor L1"],
            weapons=["Feuerbach"],
            active=6.0,
            aro=7.0,
            long=7.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Docs",
            "DOC Doctor",
            skills=["Doctor"],
            is_specialist=True,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=3,
    )
    haris_records = [
        record
        for record in records
        if record["fireteam table name"] == "Fennec Fireteams"
        and record_supports_fireteam_type(record, "haris")
    ]

    assert haris_records
    best = next((record for record in haris_records if record["has_reactive_attack"]), haris_records[0])
    assert best["same speed"]
    assert best["support specialist"]
    assert best["has_active_attack"]
    assert best["has_reactive_attack"]
    assert best["short range"]
    assert best["long range"]
    assert best["order bonus"]
    assert best["FT Bonus Level 2"]
    assert best["FT Plan"] == "reactive_aro_anchor"
    assert " - " in best["FT unit 1"] or " - " in best["FT unit 2"] or " - " in best["FT unit 3"]
    debug = json.loads(str(best["score_debug"]))
    assert debug["selected_display_names"] == [
        str(best[f"FT unit {index}"]).split(" - ", 1)[0]
        for index in range(1, best["number of units in FT"] + 1)
    ]
    assert debug["member_count_from_selected_members"] == best["number of units in FT"]
    assert debug["member_count_written_to_output"] == best["number of units in FT"]
    assert len(debug["all_ft_unit_labels_written_to_workbook"]) == best["number of units in FT"]
    assert set(debug) >= {
        "selected_member_ids",
        "selected_option_ids",
        "team_flags",
        "per_member_flags",
        "raw_category_scores_before_caps",
        "category_caps_applied",
        "post_cap_positive_score",
        "size_normalization_factor",
        "uncapped_negative_contributions",
        "expensive_team_penalty_reducers",
        "final_score",
        "FT Plan",
        "plan_candidates",
    }
    assert debug["FT Plan"] == best["FT Plan"]
    assert any(candidate["matched"] for candidate in debug["plan_candidates"])

    summary = build_optimal_fireteams_to_output(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=pd.DataFrame(unit_profiles),
        output_dir=tmp_path,
        max_results_per_table_type=2,
    )

    assert summary.ok, summary.errors
    assert summary.parquet_path == tmp_path / OPTIMAL_FIRETEAMS_FILENAME
    assert summary.parquet_path.exists()
    assert summary.parquet_path.with_suffix(".xlsx").exists()
    exported = pd.read_parquet(summary.parquet_path)
    assert list(exported.columns) == OPTIMAL_FIRETEAM_COLUMNS
    assert "FT Plan" in exported.columns
    assert "score_debug" in exported.columns
    exported_debug = json.loads(str(exported.iloc[0]["score_debug"]))
    assert exported_debug["member_count_written_to_output"] == exported.iloc[0]["number of units in FT"]
    assert len(exported) == summary.row_count


def test_fireteam_scoring_cache_preserves_optimal_records() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Fennecs",
            "FENNEC Heavy Machine Gun",
            points=31,
            skills=["Marksmanship"],
            weapons=["Heavy Machine Gun"],
            active=7.5,
            long=7.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Fennecs",
            "FENNEC Paramedic",
            points=13,
            skills=["Paramedic"],
            weapons=["Combi Rifle"],
            is_specialist=True,
            active=5.5,
            medium=5.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN Feuerbach",
            points=31,
            skills=["Neurocinetics"],
            weapons=["Feuerbach"],
            aro=7.0,
            long=7.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN Spitfire",
            points=32,
            skills=["Multispectral Visor L1"],
            weapons=["Spitfire"],
            active=7.0,
            medium=7.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Docs",
            "DOC Doctor",
            points=15,
            skills=["Doctor"],
            is_specialist=True,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            "WARDEN Missile Launcher",
            points=34,
            weapons=["Missile Launcher"],
            aro=7.0,
            long=7.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Rangers",
            "RANGER Engineer",
            points=18,
            skills=["Engineer"],
            equipment=["GizmoKit"],
            is_specialist=True,
        ),
    ]
    options = {
        "metadata": metadata,
        "unit_payloads": {101: chart_payload()},
        "targets": targets,
        "unit_profiles": unit_profiles,
        "max_results_per_table_type": 10,
        "max_candidates_per_rule": 4,
        "max_candidate_pool": 8,
        "max_combinations_per_table_type": 300,
    }

    uncached = build_optimal_fireteams(**options, use_scoring_cache=False)
    cached = build_optimal_fireteams(**options)

    assert uncached
    assert cached == uncached
    assert any(json.loads(str(record["score_debug"]))["plan_candidates"] for record in cached)


def any_patrol_duo_record(
    unit_profiles: list[dict],
    fireteam_score_weights: dict[str, float] | None = None,
    fireteam_quality_weights: dict[str, float] | None = None,
) -> dict:
    records = build_optimal_fireteams(
        metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
        unit_payloads={101: chart_payload()},
        targets=[Target(id=101, name="PanOceania", parent_id=101)],
        unit_profiles=unit_profiles,
        fireteam_score_weights=fireteam_score_weights,
        fireteam_quality_weights=fireteam_quality_weights,
        max_results_per_table_type=10,
    )
    return next(record for record in records if record["fireteam table name"] == "Any Patrol")


def role_package_record(unit_profiles: list[dict]) -> dict:
    fireteam_type = "DUO" if len(unit_profiles) == 2 else "HARIS"
    profile_counts: dict[str, int] = {}
    for profile in unit_profiles:
        profile_name = str(profile["profile_name"])
        profile_counts[profile_name] = profile_counts.get(profile_name, 0) + 1
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256, "HARIS": 2},
            "teams": [
                {
                    "name": "Role Package",
                    "type": [fireteam_type],
                    "units": [
                        {"min": count, "max": count, "name": profile_name}
                        for profile_name, count in profile_counts.items()
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
        unit_payloads={101: chart},
        targets=[Target(id=101, name="PanOceania", parent_id=101)],
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )
    return next(record for record in records if record["fireteam table name"] == "Role Package")


def role_package_score(unit_profiles: list[dict]) -> float:
    return float(role_package_record(unit_profiles)["FT score"])


def record_unit_text(record: dict) -> str:
    return " ".join(str(record[f"FT unit {index}"]) for index in range(1, 6))


def test_score_debug_preserves_duplicate_display_names_and_selected_members() -> None:
    duplicate_profile = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Rifle",
        ava=2,
        points=12,
        weapons=["Combi Rifle"],
        active=6.5,
        medium=6.5,
    )
    duplicate_profile.update({"unit_id": 10, "profile_id": 20, "option_id": 30})
    record = any_patrol_duo_record(
        [duplicate_profile]
    )

    debug = json.loads(str(record["score_debug"]))
    assert record["number of units in FT"] == 2
    assert debug["selected_display_names"] == ["WARDEN Rifle", "WARDEN Rifle"]
    assert debug["selected_option_ids"] == [30, 30]
    assert debug["member_count_from_selected_members"] == 2
    assert debug["member_count_written_to_output"] == 2
    assert len(debug["selected_member_ids"]) == 2
    assert len(set(debug["selected_member_ids"])) == 2
    assert len(debug["all_ft_unit_labels_written_to_workbook"]) == 2
    assert str(record["FT unit 1"]).startswith("WARDEN Rifle")
    assert str(record["FT unit 2"]).startswith("WARDEN Rifle")
    assert not record["FT unit 3"]


def test_new_fireteam_weight_keys_are_backed_by_real_flags() -> None:
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update(
        {
            "plan_command_shell": 0.2,
            "command_piece": 0.2,
            "chain_of_command": 0.2,
            "cheap_command_shell": 0.2,
            "tag_support": 1.0,
            "tag_plus_real_engineer": 1.0,
            "tag_plus_fast_remote": 1.0,
            "secondary_mixed_active_reactive": 0.2,
            "secondary_double_threat": 0.2,
            "duplicate_premium_weapon": -0.8,
            "duplicate_premium_weapon_in_pure_tag_duo": -0.3,
        }
    )

    standalone_command_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Chain of Command",
                ava=1,
                points=18,
                skills=["Chain of Command"],
                is_specialist=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ],
        fireteam_score_weights=weights,
    )
    assert not standalone_command_record["plan: command shell"]
    assert standalone_command_record["command piece"]
    assert standalone_command_record["Chain of Command"]
    assert standalone_command_record["cheap command shell"]

    nco_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN NCO",
                ava=1,
                points=18,
                skills=["NCO"],
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ],
        fireteam_score_weights=weights,
    )
    assert not nco_record["command piece"]
    assert not nco_record["cheap command shell"]
    assert nco_record["order bonus"]

    protected_command_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Lieutenant",
                ava=1,
                points=18,
                skills=["Lieutenant"],
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Chain of Command",
                ava=1,
                points=18,
                skills=["Chain of Command"],
                is_specialist=True,
            ),
        ],
        fireteam_score_weights=weights,
    )
    assert protected_command_record["plan: command shell"]

    tag_support_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN TAG Heavy Machine Gun",
                ava=1,
                bs=14,
                points=80,
                weapons=["Heavy Machine Gun"],
                unit_type="TAG",
                is_structure=True,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Engineer REM",
                ava=1,
                points=18,
                move_first=6,
                skills=["Engineer"],
                unit_type="REM",
                is_specialist=True,
            ),
        ],
        fireteam_score_weights=weights,
    )
    tag_debug = json.loads(str(tag_support_record["score_debug"]))
    assert tag_support_record["TAG support"]
    assert tag_support_record["TAG plus real Engineer"]
    assert tag_support_record["TAG plus fast REM"]
    assert tag_debug["raw_category_scores_before_caps"]["support_score"] == pytest.approx(1.0)
    assert tag_debug["raw_category_scores_before_caps"]["direct_synergy_score"] == pytest.approx(1.0)
    assert tag_debug["raw_category_scores_before_caps"]["efficiency_score"] == pytest.approx(1.0)

    mixed_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Heavy Machine Gun",
                ava=1,
                points=35,
                skills=["Multispectral Visor L1"],
                weapons=["Heavy Machine Gun"],
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Feuerbach",
                ava=1,
                points=28,
                skills=["Neurocinetics"],
                weapons=["Feuerbach"],
                aro=7.0,
                long=7.0,
            ),
        ],
        fireteam_score_weights=weights,
    )
    assert mixed_record["secondary mixed active/reactive"]

    double_threat_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Heavy Machine Gun",
                ava=1,
                points=50,
                weapons=["Heavy Machine Gun"],
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Spitfire",
                ava=1,
                points=50,
                weapons=["Spitfire"],
            ),
        ],
        fireteam_score_weights=weights,
    )
    assert double_threat_record["secondary double threat"]

    pure_tag_duplicate_record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN TAG Heavy Machine Gun",
                ava=1,
                points=70,
                weapons=["Heavy Machine Gun"],
                unit_type="TAG",
                is_structure=True,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER TAG Heavy Machine Gun",
                ava=1,
                points=70,
                weapons=["Heavy Machine Gun"],
                unit_type="TAG",
                is_structure=True,
            ),
        ],
        fireteam_score_weights=weights,
    )
    assert not pure_tag_duplicate_record["duplicate premium weapon"]
    assert pure_tag_duplicate_record["duplicate premium weapon in pure TAG Duo"]


def test_fireteam_plan_classifies_main_gunfighting_command_and_tag_purposes() -> None:
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Heavy Machine Gun",
                    ava=1,
                    points=35,
                    skills=["Multispectral Visor L1"],
                    weapons=["Heavy Machine Gun"],
                    active=7.0,
                    long=7.0,
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "long_range_active_gunfighting"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Feuerbach",
                    ava=1,
                    points=28,
                    skills=["Neurocinetics"],
                    weapons=["Feuerbach"],
                    aro=7.0,
                    long=7.0,
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "reactive_aro_anchor"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Lieutenant",
                    ava=1,
                    points=18,
                    skills=["Lieutenant"],
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER Chain of Command",
                    ava=1,
                    points=18,
                    skills=["Chain of Command"],
                    is_specialist=True,
                ),
            ]
        )["FT Plan"]
        == "command_shell"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN TAG",
                    ava=1,
                    points=70,
                    weapons=["Heavy Machine Gun"],
                    active=7.0,
                    long=7.0,
                    unit_type="TAG",
                    is_structure=True,
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER Engineer",
                    ava=1,
                    points=18,
                    skills=["Engineer"],
                    equipment=["GizmoKit"],
                    is_specialist=True,
                ),
            ]
        )["FT Plan"]
        == "tag_support"
    )


def test_fireteam_plan_classifies_specialist_gunfighters_and_utility_duos() -> None:
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Forward Observer HMG",
                    ava=1,
                    points=35,
                    skills=["Forward Observer", "Multispectral Visor L1"],
                    weapons=["Heavy Machine Gun"],
                    is_specialist=True,
                    active=7.0,
                    long=7.0,
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "long_range_active_gunfighting"
    )
    bare_spitfire_specialist = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Forward Observer Spitfire",
                ava=1,
                points=32,
                skills=["Forward Observer"],
                weapons=["Spitfire"],
                is_specialist=True,
                active=7.0,
                medium=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )
    assert bare_spitfire_specialist["FT Plan"] == "specialist_attack_package"
    assert bare_spitfire_specialist["budget midfield assault piece"]
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Specialist Breacher",
                    ava=1,
                    points=22,
                    skills=["Specialist Operative", "Martial Arts L2"],
                    weapons=["Boarding Shotgun"],
                    is_specialist=True,
                    short=7.0,
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "short_range_assault"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Disco Baller",
                    ava=1,
                    points=13,
                    weapons=["Disco Baller"],
                    has_vision_control=True,
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "utility_delivery_package"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Pitcher",
                    ava=1,
                    points=13,
                    weapons=["Pitcher"],
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "utility_delivery_package"
    )


def test_fireteam_plan_classifies_mixed_double_threat_and_cheap_dz_defense() -> None:
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Heavy Machine Gun",
                    ava=1,
                    points=35,
                    skills=["Multispectral Visor L1"],
                    weapons=["Heavy Machine Gun"],
                    active=7.0,
                    long=7.0,
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER Feuerbach",
                    ava=1,
                    points=28,
                    skills=["Neurocinetics"],
                    weapons=["Feuerbach"],
                    aro=7.0,
                    long=7.0,
                ),
            ]
        )["FT Plan"]
        == "reactive_aro_anchor"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Heavy Machine Gun",
                    ava=1,
                    points=50,
                    weapons=["Heavy Machine Gun"],
                    active=7.0,
                    long=7.0,
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER Spitfire",
                    ava=1,
                    points=50,
                    weapons=["Spitfire"],
                    active=7.0,
                    medium=7.0,
                ),
            ]
        )["FT Plan"]
        == "long_range_active_gunfighting"
    )
    assert (
        any_patrol_duo_record(
            [
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN Sensor",
                    ava=1,
                    points=13,
                    skills=["Sensor"],
                ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
            ]
        )["FT Plan"]
        == "cheap_dz_defense"
    )


def test_primary_aro_with_template_fallback_stays_reactive_anchor_and_disco_is_penalized() -> None:
    duo = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Black AIR",
                ava=1,
                points=32,
                skills=["Neurocinetics", "Multispectral Visor L2", "Mimetism [-3]"],
                weapons=["MULTI Sniper Rifle", "Nanopulser"],
                aro=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Disco Baller",
                ava=1,
                points=13,
                weapons=["Disco Baller"],
                has_vision_control=True,
            ),
        ]
    )

    assert duo["FT Plan"] == "reactive_aro_anchor"
    assert duo["primary ARO piece"]
    assert not duo["midfield assault piece"]
    assert duo["ARO-focused Disco/Eclipse"]


def test_long_active_with_direct_support_beats_command_soup() -> None:
    long_active_with_support = [
        profile_row(
            "Vanilla PanOceania",
            "ACTIVE",
            "ACTIVE Heavy Machine Gun",
            ava=1,
            points=34,
            skills=["Multispectral Visor L1"],
            weapons=["Heavy Machine Gun"],
            active=7.0,
            long=7.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "UTILITY",
            "UTILITY Sensor Vision Specialist",
            ava=1,
            points=13,
            skills=["Forward Observer", "Sensor"],
            weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
            is_specialist=True,
            has_vision_control=True,
        ),
        profile_row(
            "Vanilla PanOceania",
            "DEFENSE",
            "DEFENSE Paramedic Drop Bears",
            ava=1,
            points=12,
            skills=["Paramedic"],
            weapons=["Drop Bears", "Nanopulser"],
            is_specialist=True,
        ),
    ]
    command_soup = [
        profile_row(
            "Vanilla PanOceania",
            "COMMAND",
            "COMMAND MULTI Marksman Chain of Command",
            ava=1,
            points=32,
            skills=["Counterintelligence", "Chain of Command", "Specialist Operative"],
            weapons=["MULTI Marksman Rifle", "Nanopulser"],
            is_specialist=True,
            active=6.0,
            medium=6.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "ACTIVE",
            "ACTIVE Heavy Machine Gun",
            ava=1,
            points=34,
            weapons=["Heavy Machine Gun"],
            active=7.0,
            long=7.0,
        ),
        long_active_with_support[1],
    ]

    assert role_package_score(long_active_with_support) > role_package_score(command_soup)


def test_midfield_specialist_attacker_with_support_beats_extra_random_gun() -> None:
    crux_like_attacker = profile_row(
        "Vanilla PanOceania",
        "ASSAULT",
        "ASSAULT Spitfire Specialist",
        ava=1,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]", "Climbing Plus"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    cheap_sensor_vision = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY Sensor Vision Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
        has_vision_control=True,
    )
    direct_support = profile_row(
        "Vanilla PanOceania",
        "SUPPORT",
        "SUPPORT Paramedic",
        ava=1,
        points=12,
        skills=["Paramedic"],
        weapons=["Nanopulser"],
        is_specialist=True,
    )
    random_gun = profile_row(
        "Vanilla PanOceania",
        "RANDOM",
        "RANDOM Heavy Machine Gun",
        ava=1,
        points=31,
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )

    assert role_package_score([crux_like_attacker, cheap_sensor_vision, direct_support]) > role_package_score(
        [crux_like_attacker, random_gun, cheap_sensor_vision]
    )


def test_aro_anchor_wants_defense_not_random_utility() -> None:
    aro_anchor = profile_row(
        "Vanilla PanOceania",
        "ANCHOR",
        "ANCHOR MULTI Sniper",
        ava=1,
        points=32,
        skills=["Neurocinetics", "Mimetism [-3]"],
        weapons=["MULTI Sniper Rifle", "Nanopulser"],
        aro=7.0,
        long=7.0,
    )
    minelayer = profile_row(
        "Vanilla PanOceania",
        "DEFENSE",
        "DEFENSE Minelayer",
        ava=1,
        points=14,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )
    cheap_paramedic = profile_row(
        "Vanilla PanOceania",
        "SUPPORT",
        "SUPPORT Paramedic",
        ava=1,
        points=12,
        skills=["Paramedic"],
        weapons=["Nanopulser"],
        is_specialist=True,
    )
    generic_specialist = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY Generic Specialist",
        ava=1,
        points=18,
        skills=["Specialist Operative"],
        is_specialist=True,
    )
    expensive_named_utility = profile_row(
        "Vanilla PanOceania",
        "NAMED",
        "NAMED Utility Character",
        ava=1,
        points=31,
        skills=["Counterintelligence", "NCO"],
        weapons=["Combi Rifle"],
    )

    assert role_package_score([aro_anchor, minelayer, cheap_paramedic]) > role_package_score(
        [aro_anchor, generic_specialist, expensive_named_utility]
    )


def test_command_shell_requires_actual_shell() -> None:
    command_piece = profile_row(
        "Vanilla PanOceania",
        "COMMAND",
        "COMMAND Lieutenant",
        ava=1,
        points=25,
        skills=["Lieutenant", "Counterintelligence"],
        weapons=["Combi Rifle", "Nanopulser"],
    )
    cheap_coc = profile_row(
        "Vanilla PanOceania",
        "COC",
        "COC Cheap Chain of Command",
        ava=1,
        points=8,
        skills=["Chain of Command"],
        weapons=["Nanopulser"],
    )
    cheap_defense = profile_row(
        "Vanilla PanOceania",
        "DEFENSE",
        "DEFENSE Mine Guard",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine"],
    )
    primary_hmg = profile_row(
        "Vanilla PanOceania",
        "ACTIVE",
        "ACTIVE Heavy Machine Gun",
        ava=1,
        points=34,
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    generic_specialist = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY Generic Specialist",
        ava=1,
        points=18,
        skills=["Specialist Operative"],
        is_specialist=True,
    )

    shell = role_package_record([command_piece, cheap_coc, cheap_defense])
    soup = role_package_record([command_piece, primary_hmg, generic_specialist])

    shell_debug = json.loads(str(shell["score_debug"]))
    assert any(
        candidate["plan"] == "command_shell" and candidate["matched"]
        for candidate in shell_debug["plan_candidates"]
    )
    assert soup["FT Plan"] != "command_shell"
    assert float(shell["FT score"]) > float(soup["FT score"])


def test_tag_support_prefers_actual_support() -> None:
    tag = profile_row(
        "Vanilla PanOceania",
        "TAG",
        "TAG Heavy Machine Gun",
        ava=1,
        bs=14,
        points=75,
        weapons=["Heavy Machine Gun"],
        unit_type="TAG",
        is_structure=True,
        active=7.0,
        long=7.0,
    )
    real_engineer = profile_row(
        "Vanilla PanOceania",
        "SUPPORT",
        "SUPPORT Engineer",
        ava=1,
        points=18,
        skills=["Engineer"],
        equipment=["GizmoKit"],
        is_specialist=True,
    )
    expensive_same_role = profile_row(
        "Vanilla PanOceania",
        "ACTIVE",
        "ACTIVE Heavy Machine Gun",
        ava=1,
        points=52,
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
        unit_type="HI",
        wounds=2,
    )

    assert role_package_score([tag, real_engineer]) > role_package_score([tag, expensive_same_role])


def test_cheap_support_shell_beats_expensive_duo_support() -> None:
    griffin_hmg = profile_row(
        "Vanilla PanOceania",
        "ANCHOR",
        "ANCHOR Heavy Machine Gun",
        ava=1,
        points=34,
        skills=["Multispectral Visor L1"],
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    cheap_sensor_vision = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY FO Sensor Discoball",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
        has_vision_control=True,
    )
    cheap_paramedic = profile_row(
        "Vanilla PanOceania",
        "PARAMEDIC",
        "PARAMEDIC Cheap",
        ava=1,
        points=12,
        skills=["Paramedic"],
        weapons=["Nanopulser"],
        is_specialist=True,
    )
    expensive_paramedic = profile_row(
        "Vanilla PanOceania",
        "FIREFLY",
        "FIREFLY Expensive Paramedic",
        ava=1,
        points=25,
        skills=["Paramedic", "Tactical Awareness"],
        weapons=["Submachine Gun", "Panzerfaust"],
        is_specialist=True,
    )

    assert role_package_score([griffin_hmg, cheap_sensor_vision, cheap_paramedic]) > role_package_score(
        [griffin_hmg, expensive_paramedic]
    )


def test_ft_master_requires_bracket_target() -> None:
    magistrate = profile_row(
        "Vanilla PanOceania",
        "MAGISTRATE",
        "MAGISTRATE FT Master",
        ava=1,
        points=21,
        skills=["Counterintelligence", "FT Master [Jackals]", "Chain of Command"],
        weapons=["Combi Rifle", "Nanopulser"],
        is_specialist=True,
    )
    jackal = profile_row(
        "Vanilla PanOceania",
        "JACKALS",
        "JACKAL Cheap Target",
        ava=1,
        points=6,
        weapons=["Light Rocket Launcher", "Boarding Pistol"],
        is_irregular=True,
    )
    beasthunter = profile_row(
        "Vanilla PanOceania",
        "BEASTHUNTER",
        "BEASTHUNTER Unrelated",
        ava=1,
        points=7,
        weapons=["Heavy Flamethrower", "Panzerfaust"],
        is_irregular=True,
    )

    assert role_package_score([magistrate, jackal]) > role_package_score([magistrate, beasthunter])


def test_expensive_support_should_not_carry_cheap_hmg() -> None:
    best_anchor = profile_row(
        "Vanilla PanOceania",
        "GRIFFIN",
        "GRIFFIN Heavy Machine Gun",
        ava=1,
        points=34,
        skills=["Multispectral Visor L1"],
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    cheap_hmg = profile_row(
        "Vanilla PanOceania",
        "FENNEC",
        "FENNEC Heavy Machine Gun",
        ava=1,
        points=23,
        weapons=["Heavy Machine Gun"],
        active=6.5,
        long=6.5,
    )
    cheap_sensor_vision = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY FO Sensor Discoball",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
        has_vision_control=True,
    )
    cheap_paramedic = profile_row(
        "Vanilla PanOceania",
        "PARAMEDIC",
        "PARAMEDIC Cheap",
        ava=1,
        points=12,
        skills=["Paramedic"],
        weapons=["Nanopulser"],
        is_specialist=True,
    )
    expensive_named_utility = profile_row(
        "Vanilla PanOceania",
        "HARPER",
        "DR. HARPER Expensive Doctor",
        ava=1,
        points=27,
        skills=["Doctor", "Chain of Command"],
        weapons=["Combi Rifle", "Nanopulser"],
        is_specialist=True,
    )

    assert role_package_score([best_anchor, cheap_sensor_vision, cheap_paramedic]) > role_package_score(
        [expensive_named_utility, cheap_hmg, cheap_sensor_vision]
    )


def test_tag_prefers_pathfinder_over_second_gunfighter() -> None:
    tag = profile_row(
        "Vanilla PanOceania",
        "TIKBALANG",
        "TIKBALANG Heavy Machine Gun",
        ava=1,
        bs=14,
        points=75,
        weapons=["Heavy Machine Gun"],
        unit_type="TAG",
        is_structure=True,
        active=7.0,
        long=7.0,
    )
    pathfinder = profile_row(
        "Vanilla PanOceania",
        "PATHFINDER",
        "PATHFINDER Sensor Specialist",
        ava=1,
        points=15,
        move_first=6,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Deployable Repeater"],
        unit_type="REM",
        is_specialist=True,
        is_structure=True,
    )
    bulleteer_spitfire = profile_row(
        "Vanilla PanOceania",
        "BULLETEER",
        "BULLETEER Spitfire",
        ava=1,
        points=25,
        move_first=6,
        weapons=["Spitfire"],
        unit_type="REM",
        is_structure=True,
        active=7.0,
        medium=7.0,
        long=6.5,
    )

    assert role_package_score([tag, pathfinder]) > role_package_score([tag, bulleteer_spitfire])


def test_fennec_missile_is_not_strong_aro_anchor() -> None:
    fennec_missile = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Missile Launcher",
        ava=1,
        points=18,
        weapons=["Missile Launcher"],
        aro=6.5,
        long=6.5,
    )
    cheap_mine = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Mine Guard",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )

    record = any_patrol_duo_record([fennec_missile, cheap_mine])
    debug = json.loads(str(record["score_debug"]))
    missile_debug = next(member for member in debug["per_member_flags"] if "Missile" in member["display_name"])

    assert not record["primary ARO piece"]
    assert record["weak ARO piece"]
    assert not missile_debug["flags"]["cheap_dz_defense_shell"]
    assert missile_debug["flags"]["aro_anchor_quality"] < 1.0


def test_real_aro_beats_fennec_missile() -> None:
    real_aro = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN MULTI Sniper",
        ava=1,
        points=32,
        skills=["Neurocinetics", "Multispectral Visor L2"],
        weapons=["MULTI Sniper Rifle", "Nanopulser"],
        aro=7.0,
        long=7.0,
    )
    fennec_missile = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Missile Launcher",
        ava=1,
        points=18,
        weapons=["Missile Launcher"],
        aro=6.5,
        long=6.5,
    )
    cheap_mine = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Mine Guard",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )

    assert role_package_score([real_aro, cheap_mine]) > role_package_score([fennec_missile, cheap_mine])


def test_fennec_hmg_is_budget_active() -> None:
    fennec_hmg = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Heavy Machine Gun",
        ava=1,
        points=23,
        weapons=["Heavy Machine Gun"],
        active=6.5,
        long=6.5,
    )
    cheap_sensor = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Sensor Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )

    record = any_patrol_duo_record([fennec_hmg, cheap_sensor])
    debug = json.loads(str(record["score_debug"]))
    hmg_debug = next(member for member in debug["per_member_flags"] if "Machine Gun" in member["display_name"])

    assert not record["primary active piece"]
    assert record["budget active piece"]
    assert 1.0 <= hmg_debug["flags"]["active_anchor_quality"] < 2.0


def test_bs_attack_minus_three_quality_weight_can_make_active_and_aro_anchors() -> None:
    active_anchor = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Heavy Machine Gun BS Attack [-3]",
        ava=1,
        bs=12,
        points=23,
        skills=["BS Attack [-3]"],
        weapons=["Heavy Machine Gun"],
        active=6.5,
        long=6.5,
    )
    cheap_sensor = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Sensor Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )

    active_record = any_patrol_duo_record(
        [active_anchor, cheap_sensor],
        fireteam_quality_weights={"bs_attack_minus_3": 0.8},
    )
    active_debug = json.loads(str(active_record["score_debug"]))
    active_flags = next(
        member["flags"]
        for member in active_debug["per_member_flags"]
        if "Heavy Machine Gun" in member["display_name"]
    )

    assert active_record["primary active piece"]
    assert active_flags["active_anchor_quality"] >= 2.0

    aro_anchor = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Missile Launcher BS Attack [-3]",
        ava=1,
        bs=13,
        points=32,
        skills=["BS Attack [-3]"],
        weapons=["Missile Launcher"],
        aro=6.5,
        long=6.5,
    )
    aro_record = any_patrol_duo_record(
        [aro_anchor, cheap_sensor],
        fireteam_quality_weights={"bs_attack_minus_3": 0.8},
    )
    aro_debug = json.loads(str(aro_record["score_debug"]))
    aro_flags = next(
        member["flags"]
        for member in aro_debug["per_member_flags"]
        if "Missile Launcher" in member["display_name"]
    )

    assert aro_record["primary ARO piece"]
    assert aro_flags["aro_anchor_quality"] >= 2.0


def test_griffin_hmg_beats_fennec_hmg_shell() -> None:
    griffin_hmg = profile_row(
        "Vanilla PanOceania",
        "ANCHOR",
        "ANCHOR Heavy Machine Gun",
        ava=1,
        points=34,
        skills=["Multispectral Visor L1"],
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    fennec_hmg = profile_row(
        "Vanilla PanOceania",
        "BUDGET",
        "BUDGET Heavy Machine Gun",
        ava=1,
        points=23,
        weapons=["Heavy Machine Gun"],
        active=6.5,
        long=6.5,
    )
    cheap_sensor = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY Sensor Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )
    cheap_mine = profile_row(
        "Vanilla PanOceania",
        "DEFENSE",
        "DEFENSE Mine Guard",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )

    assert role_package_score([griffin_hmg, cheap_sensor, cheap_mine]) > role_package_score(
        [fennec_hmg, cheap_sensor, cheap_mine]
    )


def test_static_aro_and_active_piece_conflict() -> None:
    static_sniper_aro = profile_row(
        "Vanilla PanOceania",
        "BLACK AIR",
        "BLACK AIR MULTI Sniper",
        ava=1,
        points=32,
        skills=["Neurocinetics", "Multispectral Visor L2"],
        weapons=["MULTI Sniper Rifle", "Nanopulser"],
        aro=7.0,
        long=7.0,
    )
    active_hmg = profile_row(
        "Vanilla PanOceania",
        "ACTIVE",
        "ACTIVE Heavy Machine Gun",
        ava=1,
        points=34,
        skills=["Multispectral Visor L1"],
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    cheap_mine = profile_row(
        "Vanilla PanOceania",
        "DEFENSE",
        "DEFENSE Mine Guard",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )

    conflict = role_package_record([static_sniper_aro, active_hmg, cheap_mine])
    supported = role_package_record([static_sniper_aro, cheap_mine])

    assert conflict["static long ARO plus active anchor"]
    assert float(supported["FT score"]) > float(conflict["FT score"])


def test_static_aro_plus_forward_assault_is_penalized() -> None:
    crux_spitfire = profile_row(
        "Vanilla PanOceania",
        "CRUX",
        "CRUX Spitfire Specialist",
        ava=1,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    cheap_sensor_vision = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY FO Sensor Discoball",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
        has_vision_control=True,
    )
    cheap_paramedic = profile_row(
        "Vanilla PanOceania",
        "PARAMEDIC",
        "PARAMEDIC Cheap",
        ava=1,
        points=12,
        skills=["Paramedic"],
        weapons=["Nanopulser"],
        is_specialist=True,
    )
    static_sniper_aro = profile_row(
        "Vanilla PanOceania",
        "BLACK AIR",
        "BLACK AIR MULTI Sniper",
        ava=1,
        points=31,
        skills=["Neurocinetics", "Multispectral Visor L2"],
        weapons=["MULTI Sniper Rifle", "Nanopulser"],
        aro=7.0,
        long=7.0,
    )

    assert role_package_score([crux_spitfire, cheap_sensor_vision, cheap_paramedic]) > role_package_score(
        [crux_spitfire, static_sniper_aro]
    )


def test_forward_assault_and_static_aro_conflict() -> None:
    crux_spitfire = profile_row(
        "Vanilla PanOceania",
        "CRUX",
        "CRUX Spitfire Specialist",
        ava=1,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    static_sniper_aro = profile_row(
        "Vanilla PanOceania",
        "BLACK AIR",
        "BLACK AIR MULTI Sniper",
        ava=1,
        points=32,
        skills=["Neurocinetics", "Multispectral Visor L2"],
        weapons=["MULTI Sniper Rifle", "Nanopulser"],
        aro=7.0,
        long=7.0,
    )

    record = role_package_record([crux_spitfire, static_sniper_aro])

    assert record["static ARO plus forward assault Duo"]
    assert record["static long ARO plus forward active conflict"]


def test_tag_prefers_pathfinder_over_bulleteer() -> None:
    tag = profile_row(
        "Vanilla PanOceania",
        "TIKBALANG",
        "TIKBALANG Heavy Machine Gun",
        ava=1,
        bs=14,
        points=75,
        weapons=["Heavy Machine Gun"],
        unit_type="TAG",
        is_structure=True,
        active=7.0,
        long=7.0,
    )
    pathfinder = profile_row(
        "Vanilla PanOceania",
        "PATHFINDER",
        "PATHFINDER Sensor Specialist",
        ava=1,
        points=15,
        move_first=6,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Deployable Repeater"],
        unit_type="REM",
        is_specialist=True,
        is_structure=True,
    )
    bulleteer_spitfire = profile_row(
        "Vanilla PanOceania",
        "BULLETEER",
        "BULLETEER Spitfire",
        ava=1,
        points=25,
        move_first=6,
        skills=["Mimetism [-6]"],
        weapons=["Spitfire"],
        unit_type="REM",
        is_structure=True,
        active=7.0,
        medium=7.0,
        long=6.5,
    )

    pathfinder_record = role_package_record([tag, pathfinder])
    bulleteer_record = role_package_record([tag, bulleteer_spitfire])

    assert pathfinder_record["TAG plus Pathfinder-style support"]
    assert bulleteer_record["TAG plus fast active REM competitor"]
    assert bulleteer_record["TAG plus Mimetism REM active competitor"]
    assert float(pathfinder_record["FT score"]) > float(bulleteer_record["FT score"])


def test_missing_level2_penalizes_elite_duo() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Bonus Alternatives",
                    "type": ["DUO"],
                    "units": [
                        {"min": 0, "max": 2, "name": "CRUX", "comment": "(Fennec)"},
                        {"min": 0, "max": 2, "name": "FENNEC"},
                        {"min": 0, "max": 2, "name": "HETKARI"},
                    ],
                }
            ],
        }
    }
    crux = profile_row(
        "Vanilla PanOceania",
        "CRUX",
        "CRUX Spitfire Specialist",
        ava=1,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    fennec = profile_row(
        "Vanilla PanOceania",
        "FENNEC",
        "FENNEC Sensor",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )
    hetkari = profile_row(
        "Vanilla PanOceania",
        "HETKARI",
        "HETKARI Heavy Machine Gun",
        ava=1,
        points=36,
        skills=["Multispectral Visor L1"],
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[crux, fennec, hetkari],
        max_results_per_table_type=10,
    )
    bonus_record = next(record for record in records if all(term in record_unit_text(record) for term in ("CRUX", "FENNEC")))
    non_bonus_record = next(
        record for record in records if all(term in record_unit_text(record) for term in ("CRUX", "HETKARI"))
    )

    assert bonus_record["FT Bonus Level 2"]
    assert non_bonus_record["missing expected FT Bonus Level 2 with elite anchor"]
    assert non_bonus_record["elite non-bonus pair"]
    assert float(bonus_record["FT score"]) > float(non_bonus_record["FT score"])


def test_best_anchor_plus_cheap_support_beats_support_soup() -> None:
    best_anchor = profile_row(
        "Vanilla PanOceania",
        "HETKARI",
        "HETKARI Heavy Machine Gun",
        ava=1,
        points=36,
        weapons=["Heavy Machine Gun"],
        active=7.0,
        long=7.0,
    )
    cheap_hmg = profile_row(
        "Vanilla PanOceania",
        "FENNEC",
        "FENNEC Heavy Machine Gun",
        ava=1,
        points=23,
        weapons=["Heavy Machine Gun"],
        active=6.5,
        long=6.5,
    )
    cheap_sensor_specialist = profile_row(
        "Vanilla PanOceania",
        "UTILITY",
        "UTILITY FO Sensor",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )
    cheap_mine = profile_row(
        "Vanilla PanOceania",
        "MINE",
        "MINE Cheap Defense",
        ava=1,
        points=10,
        skills=["Minelayer"],
        weapons=["Mine", "Nanopulser"],
    )
    expensive_named_utility = profile_row(
        "Vanilla PanOceania",
        "UTILITY HERO",
        "UTILITY HERO Expensive",
        ava=1,
        points=27,
        skills=["Doctor", "Counterintelligence"],
        weapons=["Combi Rifle"],
        is_specialist=True,
    )

    assert role_package_score([best_anchor, cheap_sensor_specialist, cheap_mine]) > role_package_score(
        [cheap_hmg, expensive_named_utility, cheap_sensor_specialist]
    )


def test_long_range_aro_piece_is_penalized_in_short_or_midfield_active_plan() -> None:
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights["long_range_aro_in_active_plan"] = -2.0

    no_aro = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Specialist Breacher",
                ava=1,
                points=24,
                skills=["Specialist Operative", "Martial Arts L2"],
                weapons=["Boarding Shotgun"],
                is_specialist=True,
                short=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ],
        fireteam_score_weights=weights,
    )
    with_aro_records = build_optimal_fireteams(
        metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
        unit_payloads={101: chart_payload()},
        targets=[Target(id=101, name="PanOceania", parent_id=101)],
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Specialist Breacher",
                ava=1,
                points=24,
                skills=["Specialist Operative", "Martial Arts L2"],
                weapons=["Boarding Shotgun"],
                is_specialist=True,
                short=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Feuerbach",
                ava=1,
                points=28,
                skills=["Neurocinetics"],
                weapons=["Feuerbach"],
                aro=7.0,
                long=7.0,
            ),
        ],
        fireteam_score_weights=weights,
        max_results_per_table_type=10,
    )
    with_aro = next(record for record in with_aro_records if record["fireteam table name"] == "Any Patrol")

    assert with_aro["long-range ARO in active plan"]
    assert with_aro["FT score"] < no_aro["FT score"]


def test_explicit_active_weapon_ranking_keeps_multi_red_fury_when_scores_are_missing() -> None:
    records = build_optimal_fireteams(
        metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
        unit_payloads={101: chart_payload()},
        targets=[Target(id=101, name="PanOceania", parent_id=101)],
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "HETKARI Missile Launcher",
                ava=1,
                bs=14,
                points=47,
                skills=["Marksmanship", "Combat Instinct"],
                weapons=["Missile Launcher", "Breaker Pistol", "AP Submachine Gun"],
                unit_type="HI",
                wounds=2,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "HETKARI MULTI Red Fury",
                ava=1,
                bs=14,
                points=48,
                skills=["Marksmanship", "Combat Instinct"],
                weapons=["MULTI Red Fury", "Breaker Pistol", "E/Marat"],
                unit_type="HI",
                wounds=2,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ],
        max_candidates_per_rule=1,
        max_candidate_pool=2,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    assert any("MULTI Red Fury" in str(duo[f"FT unit {index}"]) for index in range(1, 6))
    assert not any("Missile Launcher" in str(duo[f"FT unit {index}"]) for index in range(1, 6))


def test_three_member_core_haris_recommendations_use_combined_type() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC Paramedic", ava=2, skills=["Paramedic"]),
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC Spitfire", ava=2, weapons=["Spitfire"], active=7.0),
        profile_row("Vanilla PanOceania", "Griffins", "GRIFFIN Feuerbach", ava=2, weapons=["Feuerbach"], aro=7.0),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=20,
    )

    three_member_records = [
        record
        for record in records
        if record["fireteam table name"] == "Fennec Fireteams"
        and record["number of units in FT"] == 3
        and record_supports_fireteam_type(record, "core")
    ]

    assert three_member_records
    assert {record["fireteam type"] for record in three_member_records} == {"core/haris"}
    rosters = {
        tuple(
            sorted(
                str(record[f"FT unit {index}"]).split(" - ", 1)[0]
                for index in range(1, 4)
            )
        )
        for record in three_member_records
    }
    assert len(rosters) == len(three_member_records)


def test_wildcard_coverage_uses_retained_recommendations_not_discarded_combinations() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Patrol",
                    "type": ["DUO"],
                    "units": [
                        {"min": 0, "max": 1, "name": "WARDEN"},
                        {"min": 0, "max": 1, "name": "RANGER"},
                    ],
                },
                {
                    "name": "Wildcards",
                    "type": [],
                    "units": [{"min": 0, "max": 1, "name": "PATHFINDER DRONBOT"}],
                },
            ],
        }
    }
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights["active_plus_aro_split_roles"] = 10.0

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "WARDEN",
                "WARDEN Heavy Machine Gun",
                ava=1,
                points=35,
                weapons=["Heavy Machine Gun"],
                active=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "RANGER",
                "RANGER Feuerbach",
                ava=1,
                points=35,
                weapons=["Feuerbach"],
                aro=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "PATHFINDER DRONBOT",
                "PATHFINDER DRONBOT",
                ava=1,
                points=15,
                skills=["Forward Observer", "Sensor"],
                equipment=["Repeater"],
                is_specialist=True,
            ),
        ],
        fireteam_score_weights=weights,
        max_results_per_table_type=1,
        max_candidates_per_rule=3,
        max_candidate_pool=3,
    )

    assert len(records) > 1
    assert any(
        "PATHFINDER DRONBOT" in str(record[f"FT unit {index}"])
        for record in records
        for index in range(1, 6)
    )


def test_build_optimal_fireteams_scores_total_cost_and_cheap_member() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC HMG", ava=1, points=60, active=8.0),
        profile_row("Vanilla PanOceania", "Griffins", "GRIFFIN Feuerbach", ava=1, points=55, aro=8.0),
        profile_row(
            "Vanilla PanOceania",
            "Docs",
            "DOC Paramedic",
            ava=1,
            points=15,
            skills=["Paramedic"],
            is_specialist=True,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=5,
    )

    haris = next(record for record in records if record_supports_fireteam_type(record, "haris"))
    assert haris["2+ super expensive units"]
    assert haris["100+ total points"]
    assert haris["expensive team coherent plan"]
    assert haris["cheap member"]


def test_fireteam_range_flags_require_bs13_weapon_access_or_short_range_exceptions() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            "WARDEN Combi Rifle",
            ava=1,
            bs=12,
            weapons=["Combi Rifle"],
            active=8.0,
            short=7.0,
            medium=7.0,
            long=7.0,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Rangers",
            "RANGER Chain Rifle",
            ava=1,
            bs=10,
            weapon_type="Poor Weapon (any other weapon)",
            weapons=["Chain Rifle"],
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    warden_unit = next(str(duo[f"FT unit {index}"]) for index in range(1, 3) if "WARDEN" in str(duo[f"FT unit {index}"]))
    ranger_unit = next(str(duo[f"FT unit {index}"]) for index in range(1, 3) if "RANGER" in str(duo[f"FT unit {index}"]))

    assert duo["attack presence"]
    assert not duo["has_active_attack"]
    assert duo["short range"]
    assert not duo["medium range"]
    assert not duo["long range"]
    assert "active attack" not in warden_unit
    assert "short range" not in warden_unit
    assert "short range" in ranger_unit


@pytest.mark.parametrize(
    ("weapon", "expected_active", "expected_reactive", "expected_medium", "expected_long"),
    [
        ("Heavy Machine Gun", True, False, True, True),
        ("AP Heavy Machine Gun", True, False, True, True),
        ("AP Spitfire", True, False, True, False),
        ("Spitfire", True, False, True, False),
        ("Red Fury", True, False, True, False),
        ("MULTI Marksman Rifle", False, False, True, False),
        ("MULTI Rifle", False, False, False, False),
        ("Mk12", False, False, False, False),
        ("Feuerbach", False, True, True, True),
        ("Missile Launcher", False, True, False, True),
        ("Heavy Rocket Launcher", False, True, False, True),
        ("MULTI Sniper Rifle", False, True, True, True),
        ("Sniper Rifle", False, True, True, True),
        ("Viral Sniper Rifle", False, True, True, True),
        ("Plasma Sniper Rifle", False, True, True, True),
        ("Plasma Rifle", False, False, True, False),
        ("Panzerfaust", False, False, False, False),
        ("Portable Autocannon", True, True, True, True),
        ("HRMC", True, False, True, True),
    ],
)
def test_explicit_fireteam_weapons_count_even_without_attack_scores(
    weapon: str,
    expected_active: bool,
    expected_reactive: bool,
    expected_medium: bool,
    expected_long: bool,
) -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            f"WARDEN {weapon}",
            ava=1,
            bs=13,
            points=45,
            weapons=[weapon],
        ),
        profile_row("Vanilla PanOceania", "Rangers", "RANGER Observer", ava=1),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    assert duo["has_active_attack"] is expected_active
    assert duo["has_reactive_attack"] is expected_reactive
    assert duo["medium range"] is expected_medium
    assert duo["long range"] is expected_long


def test_disposable_panzerfaust_does_not_create_primary_attack_or_aro_roles() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            "WARDEN Firefly",
            ava=1,
            bs=13,
            points=22,
            skills=["Engineer", "NCO"],
            weapons=["Submachine Gun", "Panzerfaust", "D-Charges", "AP Mine"],
            is_specialist=True,
            aro=8.0,
            long=8.0,
        ),
        profile_row("Vanilla PanOceania", "Rangers", "RANGER Observer", ava=1),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    firefly_unit = next(str(duo[f"FT unit {index}"]) for index in range(1, 3) if "Firefly" in str(duo[f"FT unit {index}"]))
    assert not duo["has_reactive_attack"]
    assert not duo["primary ARO piece"]
    assert not duo["long range anchor"]
    assert not duo["long range"]
    assert duo["deployable defense"]
    assert "primary ARO" not in firefly_unit
    assert "reactive attack" not in firefly_unit
    assert "long anchor" not in firefly_unit


def test_active_only_high_burst_weapons_do_not_create_reactive_or_aro_roles() -> None:
    records = build_optimal_fireteams(
        metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
        unit_payloads={101: chart_payload()},
        targets=[Target(id=101, name="PanOceania", parent_id=101)],
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Crux Knight Spitfire",
                ava=1,
                bs=13,
                points=32,
                skills=["Specialist Operative", "Albedo [-6]", "Climbing Plus"],
                weapons=["Spitfire", "Nanopulser", "Drop Bears"],
                is_specialist=True,
                active=7.0,
                aro=8.0,
                short=7.0,
                medium=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    crux_unit = next(
        str(duo[f"FT unit {index}"])
        for index in range(1, 3)
        if "Crux Knight Spitfire" in str(duo[f"FT unit {index}"])
    )

    assert duo["has_active_attack"]
    assert duo["primary active piece"]
    assert duo["high-burst active piece"]
    assert duo["elite active piece"]
    assert duo["midfield assault piece"]
    assert duo["short range assault piece"]
    assert duo["specialist attacker"]
    assert duo["deployable defense"]
    assert not duo["has_reactive_attack"]
    assert not duo["primary ARO piece"]
    assert not duo["active and reactive same piece"]
    assert not duo["active plus ARO split roles"]
    assert not duo["secondary mixed active/reactive"]
    assert "active attack" in crux_unit
    assert "primary active" in crux_unit
    assert "high-burst active" in crux_unit
    assert "elite active" in crux_unit
    assert "midfield assault" in crux_unit
    assert "short assault" in crux_unit
    assert "specialist attacker" in crux_unit
    assert "deployable defense" in crux_unit
    assert "reactive attack" not in crux_unit
    assert "primary ARO" not in crux_unit


def test_midfield_assault_quality_gates_primary_budget_and_long_active_mismatch() -> None:
    crux = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Crux Knight Spitfire",
        ava=1,
        bs=13,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]", "Climbing Plus"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    cheap_hmg = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Line HMG",
        ava=1,
        bs=12,
        points=23,
        weapons=["Heavy Machine Gun"],
        active=6.5,
        medium=6.5,
        long=6.5,
    )
    crux_record = any_patrol_duo_record([crux, cheap_hmg])
    crux_debug = json.loads(str(crux_record["score_debug"]))
    crux_flags = next(
        member["flags"]
        for member in crux_debug["per_member_flags"]
        if "Crux Knight" in member["display_name"]
    )

    assert crux_record["FT Plan"] == "midfield_assault"
    assert crux_record["primary midfield assault piece"]
    assert crux_record["long-range active in midfield plan"]
    assert crux_record["non-elite long-range active in midfield plan"]
    assert crux_flags["midfield_assault_quality"] >= 2.0
    assert crux_flags["primary_midfield_assault"]

    quinn = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Quinn FO",
        ava=1,
        bs=13,
        points=20,
        skills=["Forward Observer", "Multispectral Visor L1"],
        weapons=["MULTI Marksman Rifle", "Flash Pulse", "D-Charges", "Disco Baller"],
        is_specialist=True,
        medium=6.5,
    )
    cheap_sensor = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Sensor Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )
    quinn_record = any_patrol_duo_record([quinn, cheap_sensor])
    quinn_debug = json.loads(str(quinn_record["score_debug"]))
    quinn_flags = next(
        member["flags"]
        for member in quinn_debug["per_member_flags"]
        if "Quinn" in member["display_name"]
    )

    assert quinn_record["FT Plan"] == "specialist_attack_package"
    assert quinn_record["budget midfield assault piece"] or quinn_record["weak midfield assault piece"]
    assert not quinn_record["primary midfield assault piece"]
    assert 0 < quinn_flags["midfield_assault_quality"] < 2.0
    assert quinn_flags["budget_midfield_assault"] or quinn_flags["weak_midfield_assault"]

    budget_midfield = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Budget Midfield",
        ava=1,
        bs=13,
        points=20,
        skills=["Multispectral Visor L1"],
        weapons=["MULTI Marksman Rifle", "Drop Bears"],
        medium=6.5,
    )
    budget_record = any_patrol_duo_record([budget_midfield, cheap_sensor])
    assert budget_record["FT Plan"] == "budget_midfield_assault"
    assert budget_record["budget midfield assault piece"]


def test_bs_attack_minus_three_quality_weight_can_make_midfield_assault_primary() -> None:
    midfield_specialist = profile_row(
        "Vanilla PanOceania",
        "Wardens",
        "WARDEN Midfield Specialist BS Attack [-3]",
        ava=1,
        bs=13,
        points=20,
        skills=["Forward Observer", "BS Attack [-3]"],
        weapons=["MULTI Marksman Rifle", "D-Charges"],
        is_specialist=True,
        medium=6.5,
    )
    cheap_sensor = profile_row(
        "Vanilla PanOceania",
        "Rangers",
        "RANGER Sensor Specialist",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse"],
        is_specialist=True,
    )

    record = any_patrol_duo_record(
        [midfield_specialist, cheap_sensor],
        fireteam_quality_weights={"bs_attack_minus_3": 1.3},
    )
    debug = json.loads(str(record["score_debug"]))
    midfield_flags = next(
        member["flags"]
        for member in debug["per_member_flags"]
        if "Midfield Specialist" in member["display_name"]
    )

    assert record["primary midfield assault piece"]
    assert midfield_flags["midfield_assault_quality"] >= 2.0


def test_generic_hacker_is_not_cheap_dz_defense_without_fireteam_payoff() -> None:
    record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Hacker",
                ava=1,
                points=18,
                skills=["Hacker"],
                equipment=["Hacking Device"],
                weapons=["Combi Rifle"],
                is_specialist=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )
    debug = json.loads(str(record["score_debug"]))
    hacker_flags = next(member["flags"] for member in debug["per_member_flags"] if "Hacker" in member["display_name"])

    assert not record["cheap DZ defense shell"]
    assert record["hacker in Fireteam without clear payoff"]
    assert record["hacker without good gun/repeater network"]
    assert record["hacker only gets Fireteam SD"]
    assert not hacker_flags["hacker_good_in_fireteam"]


def test_duplicate_same_vision_type_is_penalized() -> None:
    crux = profile_row(
        "Vanilla PanOceania",
        "CRUX",
        "CRUX Spitfire Specialist",
        ava=1,
        bs=13,
        points=32,
        skills=["Specialist Operative", "Albedo [-6]"],
        weapons=["Spitfire", "Nanopulser", "Drop Bears"],
        is_specialist=True,
        active=7.0,
        short=7.0,
        medium=7.0,
    )
    first_discoballer = profile_row(
        "Vanilla PanOceania",
        "FENNEC ONE",
        "FENNEC FO Disco 1",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
    )
    second_discoballer = profile_row(
        "Vanilla PanOceania",
        "FENNEC TWO",
        "FENNEC FO Disco 2",
        ava=1,
        points=13,
        skills=["Forward Observer", "Sensor"],
        weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
        is_specialist=True,
    )

    record = role_package_record([crux, first_discoballer, second_discoballer])
    debug = json.loads(str(record["score_debug"]))

    assert record["duplicate same vision control type"]
    assert debug["uncapped_negative_contributions"]["duplicate_same_vision_control_type"] < 0


def test_static_aro_vision_and_expensive_short_range_filler_are_penalized() -> None:
    record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Black AIR Sniper",
                ava=1,
                bs=13,
                points=29,
                skills=["Neurocinetics", "Mimetism [-3]", "Multispectral Visor L2"],
                weapons=["MULTI Sniper Rifle", "Nanopulser"],
                aro=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Expensive Short Utility",
                ava=1,
                points=27,
                skills=["Specialist Operative"],
                weapons=["Combi Rifle", "Nanopulser", "Disco Baller"],
                is_specialist=True,
                short=6.5,
            ),
        ]
    )

    assert record["FT Plan"] == "reactive_aro_anchor"
    assert record["vision control in static ARO plan"]
    assert record["vision control without active/specialist plan"]
    assert record["expensive short-range filler in ARO team"]


def test_doctor_support_for_elite_vita_anchor_uses_elite_vita_gate() -> None:
    record = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Hetkari HMG",
                ava=1,
                bs=14,
                points=36,
                skills=["Marksmanship"],
                weapons=["Heavy Machine Gun"],
                unit_type="HI",
                wounds=2,
                active=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Doctor",
                ava=1,
                points=18,
                skills=["Doctor [ReRoll -3]"],
                weapons=["Combi Rifle", "MediKit"],
                is_specialist=True,
            ),
        ]
    )
    debug = json.loads(str(record["score_debug"]))

    assert record["doctor support for elite VITA"]
    assert record["elite VITA anchor plus doctor"]
    assert record["elite VITA anchor plus good doctor"]
    assert "expensive_doctor_or_paramedic_for_nonelite_anchor" not in debug["uncapped_negative_contributions"]


@pytest.mark.parametrize("skill", ["Neurocinetics", "Total Reaction"])
def test_active_only_high_burst_weapons_can_react_with_conversion_skills(skill: str) -> None:
    duo = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                f"WARDEN Spitfire {skill}",
                ava=1,
                bs=13,
                points=32,
                skills=[skill],
                weapons=["Spitfire"],
                active=7.0,
                aro=7.0,
                medium=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )

    assert duo["has_reactive_attack"]
    assert duo["primary ARO piece"]


def test_bs_attack_plus_one_sd_does_not_make_spitfire_an_aro_piece() -> None:
    duo = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Spitfire BS Attack [+1SD]",
                ava=1,
                bs=13,
                points=32,
                skills=["BS Attack [+1SD]"],
                weapons=["Spitfire"],
                active=7.0,
                aro=7.0,
                medium=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )

    assert duo["has_active_attack"]
    assert duo["primary active piece"]
    assert not duo["has_reactive_attack"]
    assert not duo["primary ARO piece"]


def test_bs_attack_plus_one_sd_with_primary_aro_weapon_can_make_reactive_piece() -> None:
    duo = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Spitfire Feuerbach BS Attack [+1SD]",
                ava=1,
                bs=13,
                points=36,
                skills=["BS Attack [+1SD]"],
                weapons=["Spitfire", "Feuerbach"],
                active=7.0,
                aro=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )

    assert duo["has_active_attack"]
    assert duo["has_reactive_attack"]
    assert duo["primary ARO piece"]
    assert duo["active and reactive same piece"]


@pytest.mark.parametrize("weapon", ["Heavy Machine Gun", "Red Fury", "Spitfire"])
def test_bs_attack_plus_one_sd_with_active_only_weapon_is_not_reactive_piece(weapon: str) -> None:
    duo = any_patrol_duo_record(
        [
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                f"WARDEN {weapon} BS Attack [+1SD]",
                ava=1,
                bs=13,
                points=34,
                skills=["BS Attack [+1SD]"],
                weapons=[weapon],
                active=7.0,
                aro=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Filler", ava=1, points=8),
        ]
    )

    assert duo["has_active_attack"]
    assert not duo["has_reactive_attack"]
    assert not duo["primary ARO piece"]


def test_high_burst_and_secondary_active_weapon_flags_are_split() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]

    def duo_for_weapon(weapon: str) -> dict:
        records = build_optimal_fireteams(
            metadata=metadata,
            unit_payloads={101: chart_payload()},
            targets=targets,
            unit_profiles=[
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    f"WARDEN {weapon}",
                    ava=1,
                    bs=13,
                    points=35,
                        skills=["Multispectral Visor L1"],
                        weapons=[weapon],
                        active=7.0,
                        medium=7.0,
                    ),
                profile_row("Vanilla PanOceania", "Rangers", "RANGER Observer", ava=1),
            ],
            max_results_per_table_type=10,
        )
        return next(record for record in records if record["fireteam table name"] == "Any Patrol")

    hmg_duo = duo_for_weapon("Red Fury")
    sniper_duo = duo_for_weapon("Plasma Rifle")

    assert hmg_duo["high-burst active piece"]
    assert not hmg_duo["secondary active piece"]
    assert sniper_duo["secondary active piece"]
    assert not sniper_duo["high-burst active piece"]
    assert hmg_duo["FT score"] > sniper_duo["FT score"]


def test_quinn_style_multi_rifle_discoball_is_not_primary_active_or_deployable_defense() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Quinn",
                ava=1,
                bs=13,
                points=22,
                skills=["Forward Observer"],
                equipment=["Multispectral Visor L1"],
                weapons=["MULTI Rifle", "Flash Pulse", "D-Charges", "Disco Baller", "Boarding Pistol [+1B]"],
                is_specialist=True,
                has_vision_control=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Observer", ava=1),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    quinn_unit = next(str(duo[f"FT unit {index}"]) for index in range(1, 3) if "Quinn" in str(duo[f"FT unit {index}"]))
    assert duo["vision control"]
    assert "vision control synergy" not in duo
    assert not duo["has_active_attack"]
    assert not duo["primary active piece"]
    assert not duo["elite active piece"]
    assert not duo["deployable defense"]
    assert "active attack" not in quinn_unit
    assert "primary active" not in quinn_unit
    assert "elite active" not in quinn_unit
    assert "deployable defense" not in quinn_unit


def test_smoke_plus_msv_attack_counts_without_generic_vision_synergy() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]

    def duo_for_support_weapon(weapon: str) -> dict:
        records = build_optimal_fireteams(
            metadata=metadata,
            unit_payloads={101: chart_payload()},
            targets=targets,
            unit_profiles=[
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN MSV Heavy Machine Gun",
                    ava=1,
                    bs=13,
                    points=35,
                    equipment=["Multispectral Visor L1"],
                    weapons=["Heavy Machine Gun"],
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    f"RANGER {weapon}",
                    ava=1,
                    weapons=[weapon],
                    has_vision_control=True,
                ),
            ],
            max_results_per_table_type=10,
        )
        return next(record for record in records if record["fireteam table name"] == "Any Patrol")

    disco_duo = duo_for_support_weapon("Disco Baller")
    smoke_duo = duo_for_support_weapon("Smoke Grenade")

    assert "vision control synergy" not in disco_duo
    assert "vision control synergy" not in smoke_duo
    assert disco_duo["vision control"]
    assert disco_duo["discoball plus gunfighter"]
    assert not disco_duo["smoke plus MSV attack"]
    assert smoke_duo["smoke plus MSV attack"]


def test_discoball_does_not_count_as_gunfighter_support_for_aro_only_plan() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Feuerbach",
                ava=1,
                bs=13,
                points=35,
                skills=["Neurocinetics"],
                weapons=["Feuerbach"],
                aro=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Disco Baller",
                ava=1,
                points=13,
                weapons=["Disco Baller"],
                has_vision_control=True,
            ),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")

    assert duo["primary ARO piece"]
    assert duo["vision control"]
    assert duo["ARO-focused Disco/Eclipse"]
    assert not duo["discoball plus gunfighter"]


def test_cheaper_members_scale_fireteam_score_below_twenty_points() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Support Pair",
                    "type": ["DUO"],
                    "units": [
                        {"min": 1, "max": 1, "name": "WARDEN"},
                        {"min": 1, "max": 1, "name": "RANGER"},
                    ],
                }
            ],
        }
    }
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights["cheap_member"] = 1.0

    def cheap_member_value_for_support_points(points: int) -> float:
        records = build_optimal_fireteams(
            metadata=metadata,
            unit_payloads={101: chart},
            targets=targets,
            unit_profiles=[
                profile_row("Vanilla PanOceania", "Wardens", "WARDEN", ava=1, points=30),
                profile_row("Vanilla PanOceania", "Rangers", f"RANGER {points}", ava=1, points=points),
            ],
            fireteam_score_weights=weights,
            max_results_per_table_type=10,
        )
        duo = next(record for record in records if record["fireteam table name"] == "Support Pair")
        assert duo["cheap member"]
        assert float(duo["FT score"]) == pytest.approx(0.7)
        return float(json.loads(str(duo["score_debug"]))["team_flags"]["cheap_member"])

    assert cheap_member_value_for_support_points(18) == pytest.approx(1.2)
    assert cheap_member_value_for_support_points(8) == pytest.approx(2.2)
    assert cheap_member_value_for_support_points(8) > cheap_member_value_for_support_points(18)


def test_cheap_vision_sensor_specialist_scores_above_pricier_tacaware_doctor_support() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "Support Pair",
                    "type": ["DUO"],
                    "units": [
                        {"min": 1, "max": 1, "name": "WARDEN", "slug": "warden"},
                        {"min": 1, "max": 1, "name": "RANGER", "slug": "ranger"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Heavy Machine Gun",
                ava=1,
                bs=13,
                points=35,
                skills=["Multispectral Visor L1"],
                weapons=["Heavy Machine Gun"],
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Cheap Forward Observer Sensor Disco Baller",
                ava=1,
                points=13,
                skills=["Forward Observer", "Sensor"],
                weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
                is_specialist=True,
                has_vision_control=True,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Bipandra Tactical Awareness Doctor",
                ava=1,
                points=25,
                skills=["Doctor", "Tactical Awareness"],
                weapons=["Combi Rifle", "MediKit"],
                is_specialist=True,
            ),
        ],
        max_candidates_per_rule=3,
        max_candidate_pool=5,
        max_results_per_table_type=10,
    )

    cheap_duo = next(
        record
        for record in records
        if any("Disco Baller" in str(record[f"FT unit {index}"]) for index in range(1, 6))
    )
    doctor_duo = next(
        record
        for record in records
        if any("Tactical Awareness Doctor" in str(record[f"FT unit {index}"]) for index in range(1, 6))
    )

    assert cheap_duo["cheap vision control"]
    assert cheap_duo["cheap utility specialist"]
    assert cheap_duo["sensor"]
    assert doctor_duo["doctor/paramedic support"]
    assert doctor_duo["order bonus"]
    assert cheap_duo["FT score"] > doctor_duo["FT score"]


def test_fireteam_positive_score_is_normalized_by_member_count() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256, "HARIS": 2},
            "teams": [
                {
                    "name": "Patrol",
                    "type": ["DUO", "HARIS"],
                    "units": [
                        {"min": 1, "max": 1, "name": "WARDEN", "slug": "warden"},
                        {"min": 1, "max": 2, "name": "RANGER", "slug": "ranger"},
                    ],
                }
            ],
        }
    }
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights["vision_control"] = 3.0
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Smoke",
                ava=1,
                weapons=["Smoke Grenade"],
                has_vision_control=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER", ava=2),
        ],
        fireteam_score_weights=weights,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam type"] == "duo")
    haris = next(record for record in records if record_supports_fireteam_type(record, "haris"))

    assert duo["vision control"]
    assert haris["vision control"]
    assert duo["FT score"] > haris["FT score"]


def test_duplicate_vision_control_is_penalized_instead_of_rewarded() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "Support Haris",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 1, "max": 1, "name": "WARDEN", "slug": "warden"},
                        {"min": 2, "max": 2, "name": "RANGER", "slug": "ranger"},
                    ],
                }
            ],
        }
    }
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update({"vision_control": 3.0, "redundant_vision_control": -1.0})
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row("Vanilla PanOceania", "Wardens", "WARDEN", ava=1),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Disco Baller",
                ava=2,
                weapons=["Disco Baller"],
                has_vision_control=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER Plain", ava=2),
        ],
        fireteam_score_weights=weights,
        max_candidates_per_rule=3,
        max_candidate_pool=5,
        max_results_per_table_type=10,
    )

    one_disco = next(
        record
        for record in records
        if sum(str(record[f"FT unit {index}"]).count("Disco Baller") for index in range(1, 6)) == 1
    )
    two_disco = next(
        record
        for record in records
        if sum(str(record[f"FT unit {index}"]).count("Disco Baller") for index in range(1, 6)) == 2
    )

    assert not one_disco["redundant vision control"]
    assert two_disco["redundant vision control"]
    assert one_disco["FT score"] > two_disco["FT score"]


def test_duplicate_hackers_are_penalized_and_vision_support_scores_higher() -> None:
    metadata = {"factions": [{"id": 107, "parent": 101, "name": "Kestrel Colonial Force"}]}
    targets = [Target(id=107, name="Kestrel Colonial Force", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "COLCORP Fireteams",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 1, "max": 1, "name": "MAGISTRATE", "slug": "magistrate"},
                        {"min": 2, "max": 2, "name": "FENNEC", "slug": "fennec"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={107: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Kestrel Colonial Force",
                "BCA Magistrates",
                "MAGISTRATE Chain of Command",
                ava=1,
                points=21,
                skills=["Counterintelligence", "Specialist Operative", "Chain of Command"],
                weapons=["Combi Rifle", "Nanopulser"],
                is_specialist=True,
            ),
            profile_row(
                "Kestrel Colonial Force",
                "Fennecs",
                "FENNEC Hacker",
                ava=2,
                points=13,
                skills=["Hacker"],
                equipment=["Hacking Device"],
                weapons=["Submachine Gun", "E/Mitter", "FastPanda"],
                is_specialist=True,
            ),
            profile_row(
                "Kestrel Colonial Force",
                "Fennecs",
                "FENNEC Forward Observer Sensor Disco Baller",
                ava=2,
                points=13,
                skills=["Forward Observer", "Sensor"],
                weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
                is_specialist=True,
                has_vision_control=True,
            ),
        ],
        max_results_per_table_type=20,
    )

    duplicate_hackers = next(
        record
        for record in records
        if sum("FENNEC Hacker" in str(record[f"FT unit {index}"]) for index in range(1, 4)) == 2
    )
    vision_support = next(
        record
        for record in records
        if any("Disco Baller" in str(record[f"FT unit {index}"]) for index in range(1, 4))
        and any("FENNEC Hacker" in str(record[f"FT unit {index}"]) for index in range(1, 4))
    )

    assert duplicate_hackers["redundant hackers"]
    assert not duplicate_hackers["TinBot in hacking team"]
    assert not vision_support["redundant hackers"]
    assert vision_support["vision control"]
    assert vision_support["cheap vision control"]
    assert vision_support["FT score"] > duplicate_hackers["FT score"]
    assert any("redundant hacker" in str(duplicate_hackers[f"FT unit {index}"]) for index in range(1, 4))


@pytest.mark.parametrize(
    ("skill", "column", "label"),
    [
        ("Doctor", "redundant doctor/paramedic", "redundant doctor/paramedic"),
        ("Engineer", "redundant engineer/gizmokit", "redundant engineer/gizmokit"),
    ],
)
def test_duplicate_medical_or_repair_support_is_penalized(skill: str, column: str, label: str) -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "Support Team",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 1, "max": 1, "name": "WARDEN", "slug": "warden"},
                        {"min": 2, "max": 2, "name": "RANGER", "slug": "ranger"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row("Vanilla PanOceania", "Wardens", "WARDEN Heavy Machine Gun", ava=1, weapons=["Heavy Machine Gun"]),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                f"RANGER {skill}",
                ava=2,
                points=18,
                skills=[skill],
                is_specialist=True,
            ),
        ],
        max_results_per_table_type=10,
    )

    haris = next(record for record in records if record["fireteam table name"] == "Support Team")
    assert haris[column]
    assert any(label in str(haris[f"FT unit {index}"]) for index in range(1, 4))


def test_duplicate_premium_weapons_are_penalized_and_mixed_hmg_feuerbach_keeps_active_flag() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "Griffin Fireteam",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 2, "max": 2, "name": "GRIFFIN", "slug": "griffin"},
                        {"min": 1, "max": 1, "name": "DOC", "slug": "doc"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Griffins",
                "GRIFFIN Feuerbach",
                ava=2,
                points=31,
                equipment=["Multispectral Visor L1"],
                weapons=["Feuerbach", "Pulzar"],
                aro=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Griffins",
                "GRIFFIN Heavy Machine Gun",
                ava=2,
                points=34,
                equipment=["Multispectral Visor L1"],
                weapons=["Heavy Machine Gun", "Pulzar"],
                active=7.0,
                medium=7.0,
                long=7.0,
            ),
            profile_row(
                "Vanilla PanOceania",
                "Docs",
                "DOC Doctor",
                ava=1,
                points=22,
                skills=["Doctor"],
                weapons=["Combi Rifle", "Nanopulser"],
                is_specialist=True,
            ),
        ],
        max_results_per_table_type=20,
    )

    double_feuerbach = next(
        record
        for record in records
        if sum("GRIFFIN Feuerbach" in str(record[f"FT unit {index}"]) for index in range(1, 4)) == 2
    )
    hmg_plus_feuerbach = next(
        record
        for record in records
        if any("GRIFFIN Heavy Machine Gun" in str(record[f"FT unit {index}"]) for index in range(1, 4))
        and any("GRIFFIN Feuerbach" in str(record[f"FT unit {index}"]) for index in range(1, 4))
    )

    assert double_feuerbach["duplicate premium weapon"]
    assert not hmg_plus_feuerbach["duplicate premium weapon"]
    assert hmg_plus_feuerbach["has_active_attack"]
    assert hmg_plus_feuerbach["static long ARO plus active anchor"]
    assert any("duplicate premium weapon" in str(double_feuerbach[f"FT unit {index}"]) for index in range(1, 4))


def test_tag_hmg_engineer_fireteam_gets_coherent_plan_credit_without_scores() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            "WARDEN TAG AP Heavy Machine Gun",
            ava=1,
            bs=14,
            points=85,
            weapons=["AP Heavy Machine Gun"],
            unit_type="TAG",
            wounds=3,
            is_structure=True,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Rangers",
            "RANGER Engineer",
            ava=1,
            points=20,
            skills=["Engineer"],
            is_specialist=True,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    assert duo["has_active_attack"]
    assert duo["primary active piece"]
    assert duo["TAG active piece"]
    assert duo["engineer support for TAG/REM"]
    assert duo["TAG plus engineer"]
    assert duo["100+ total points"]
    assert duo["expensive team coherent plan"]


def test_expensive_team_coherent_plan_reduces_only_cost_penalties() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update(
        {
            "hundred_plus_total_points": -1.2,
            "two_plus_super_expensive_units": -1.0,
            "expensive_team_has_coherent_plan": 1.0,
        }
    )

    def records_for_tag(points: int) -> list[dict]:
        return build_optimal_fireteams(
            metadata=metadata,
            unit_payloads={101: chart_payload()},
            targets=targets,
            unit_profiles=[
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN TAG Heavy Machine Gun",
                    ava=1,
                    bs=14,
                    points=points,
                    weapons=["Heavy Machine Gun"],
                    unit_type="TAG",
                    wounds=3,
                    is_structure=True,
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER Engineer",
                    ava=1,
                    points=20,
                    skills=["Engineer"],
                    is_specialist=True,
                ),
            ],
            fireteam_score_weights=weights,
            max_results_per_table_type=10,
        )

    non_expensive_duo = next(
        record for record in records_for_tag(70) if record["fireteam table name"] == "Any Patrol"
    )
    expensive_duo = next(
        record for record in records_for_tag(85) if record["fireteam table name"] == "Any Patrol"
    )

    assert not non_expensive_duo["100+ total points"]
    assert not non_expensive_duo["2+ super expensive units"]
    assert not non_expensive_duo["expensive team coherent plan"]
    assert non_expensive_duo["FT score"] == pytest.approx(0.0)
    assert expensive_duo["100+ total points"]
    assert expensive_duo["expensive team coherent plan"]
    assert expensive_duo["FT score"] == pytest.approx(-0.2)


def test_expensive_same_range_attackers_do_not_get_coherent_plan_reducer() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update(
        {
            "hundred_plus_total_points": -1.2,
            "two_plus_super_expensive_units": -1.0,
            "expensive_team_has_coherent_plan": 1.0,
        }
    )

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN HMG",
                ava=1,
                bs=13,
                points=55,
                weapons=["Heavy Machine Gun"],
            ),
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER AP HMG",
                ava=1,
                bs=13,
                points=55,
                weapons=["AP Heavy Machine Gun"],
            ),
        ],
        fireteam_score_weights=weights,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    assert duo["100+ total points"]
    assert duo["2+ super expensive units"]
    assert not duo["expensive team coherent plan"]
    assert duo["FT score"] == pytest.approx(-2.2)


def test_two_seventy_point_tags_receive_large_extra_penalty() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update(
        {
            "hundred_plus_total_points": -1.5,
            "two_plus_super_expensive_units": -1.0,
            "two_plus_60_point_tags": -1.5,
            "two_plus_70_point_tags": -4.0,
            "expensive_team_has_coherent_plan": 0.6,
        }
    )

    def duo_for_tag_points(points: int) -> dict:
        records = build_optimal_fireteams(
            metadata=metadata,
            unit_payloads={101: chart_payload()},
            targets=targets,
            unit_profiles=[
                profile_row(
                    "Vanilla PanOceania",
                    "Wardens",
                    "WARDEN TAG Heavy Machine Gun",
                    ava=1,
                    bs=14,
                    points=points,
                    weapons=["Heavy Machine Gun"],
                    unit_type="TAG",
                    wounds=3,
                    is_structure=True,
                ),
                profile_row(
                    "Vanilla PanOceania",
                    "Rangers",
                    "RANGER TAG Heavy Machine Gun",
                    ava=1,
                    bs=14,
                    points=points,
                    weapons=["Heavy Machine Gun"],
                    unit_type="TAG",
                    wounds=3,
                    is_structure=True,
                ),
            ],
            fireteam_score_weights=weights,
            max_results_per_table_type=10,
        )
        return next(record for record in records if record["fireteam table name"] == "Any Patrol")

    sixty_point_tags = duo_for_tag_points(60)
    seventy_point_tags = duo_for_tag_points(70)

    assert sixty_point_tags["2+ 60-point TAGs"]
    assert not sixty_point_tags["2+ 70-point TAGs"]
    assert seventy_point_tags["2+ 70-point TAGs"]
    assert not seventy_point_tags["2+ 60-point TAGs"]
    assert seventy_point_tags["FT score"] < sixty_point_tags["FT score"]
    assert seventy_point_tags["FT score"] <= -5.0


def test_midfield_assault_piece_counts_multi_marksman_drop_bears_and_albedo() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Fennecs",
            "FENNEC",
            ava=2,
            points=15,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN Crux Knight FTO",
            ava=1,
            bs=13,
            points=36,
            weapons=["MULTI Marksman Rifle", "Drop Bears"],
            equipment=["Albedo"],
            is_specialist=True,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    haris = next(record for record in records if record_supports_fireteam_type(record, "haris"))
    assert not haris["has_active_attack"]
    assert not haris["primary active piece"]
    assert haris["secondary active piece"]
    assert haris["midfield assault piece"]
    assert haris["deployable defense"]
    assert haris["medium range"]


def test_fireteam_reactive_attack_requires_reactive_tool_or_weapon() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    base_rows = [
        profile_row("Vanilla PanOceania", "Wardens", "WARDEN Observer", ava=1),
    ]

    hmg_records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            *base_rows,
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER HMG",
                ava=1,
                weapons=["Heavy Machine Gun"],
                aro=8.0,
                long=7.0,
            ),
        ],
        max_results_per_table_type=10,
    )
    feuerbach_records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            *base_rows,
            profile_row(
                "Vanilla PanOceania",
                "Rangers",
                "RANGER Feuerbach",
                ava=1,
                weapons=["Feuerbach"],
                aro=8.0,
                long=7.0,
            ),
        ],
        max_results_per_table_type=10,
    )

    hmg_duo = next(record for record in hmg_records if record["fireteam table name"] == "Any Patrol")
    feuerbach_duo = next(record for record in feuerbach_records if record["fireteam table name"] == "Any Patrol")

    assert not hmg_duo["has_reactive_attack"]
    assert feuerbach_duo["has_reactive_attack"]
    assert feuerbach_duo["long range"]


def test_fireteam_vision_control_requires_explicit_fireteam_tools() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]

    white_noise_records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN White Noise Hacker",
                ava=1,
                skills=["White Noise"],
                has_vision_control=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER", ava=1),
        ],
        max_results_per_table_type=10,
    )
    plus_records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Hacker Plus",
                ava=1,
                equipment=["Hacking Device Plus"],
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER", ava=1),
        ],
        max_results_per_table_type=10,
    )

    white_noise_duo = next(record for record in white_noise_records if record["fireteam table name"] == "Any Patrol")
    plus_duo = next(record for record in plus_records if record["fireteam table name"] == "Any Patrol")

    assert not white_noise_duo["vision control"]
    assert plus_duo["vision control"]
    assert any("vision control" in str(plus_duo[f"FT unit {index}"]) for index in range(1, 3))


def test_fireteam_vision_control_counts_spaced_disco_baller_weapon_json() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Vanilla PanOceania",
                "Wardens",
                "WARDEN Forward Observer",
                ava=1,
                skills=["Forward Observer", "Sensor"],
                weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
                is_specialist=True,
            ),
            profile_row("Vanilla PanOceania", "Rangers", "RANGER", ava=1),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")
    assert duo["vision control"]
    assert any("vision control" in str(duo[f"FT unit {index}"]) for index in range(1, 3))


def test_support_mobility_lieutenant_and_range_advantages_are_scored() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Fennecs",
            "FENNEC Paramedic",
            ava=1,
            points=15,
            skills=["Paramedic", "Super Jump"],
            weapons=["Light Shotgun"],
            is_specialist=True,
            active=6.5,
            short=6.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN Lieutenant",
            ava=2,
            points=38,
            skills=["Lieutenant", "Climbing Plus", "BS Attack [+1SD]"],
            weapons=["Feuerbach"],
            active=7.0,
            aro=6.5,
            medium=6.5,
            long=6.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN",
            ava=2,
            points=38,
            skills=["Climbing Plus"],
            weapons=["Spitfire"],
            active=7.0,
            medium=6.5,
            long=6.5,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    haris = next(
        record
        for record in records
        if record_supports_fireteam_type(record, "haris") and record["LT duplicate"]
    )
    assert haris["mission utility: 1 specialist"]
    assert haris["doctor/paramedic support"]
    assert haris["all SuperJump/Climbing Plus"]
    assert haris["LT duplicate"]
    assert haris["has_active_attack"]
    assert haris["has_reactive_attack"]
    assert haris["short range"]
    assert haris["medium range"]
    assert haris["long range"]
    assert any(" - specialist, doctor/paramedic" in str(haris[f"FT unit {index}"]) for index in range(1, 4))
    assert any("LT duplicate" in str(haris[f"FT unit {index}"]) for index in range(1, 4))


def test_ft_master_regularizes_cheap_irregular_partner_and_scores_command_shell() -> None:
    metadata = {"factions": [{"id": 107, "parent": 101, "name": "Kestrel Colonial Force"}]}
    targets = [Target(id=107, name="Kestrel Colonial Force", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "COLCORP Fireteams",
                    "type": ["DUO"],
                    "units": [
                        {"min": 1, "max": 1, "name": "MAGISTRATE", "slug": "magistrate"},
                        {"min": 1, "max": 1, "name": "JACKAL", "slug": "jackal"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={107: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Kestrel Colonial Force",
                "BCA Magistrates",
                "MAGISTRATE Chain of Command",
                ava=1,
                points=21,
                skills=[
                    "Counterintelligence",
                    "FT Master [Jackals]",
                    "Specialist Operative",
                    "Chain of Command",
                ],
                weapons=["Combi Rifle", "Nanopulser", "Heavy Pistol"],
                is_specialist=True,
            ),
            profile_row(
                "Kestrel Colonial Force",
                "Minescorp JACKALS",
                "JACKAL FTO",
                ava=1,
                points=6,
                skills=["Booty"],
                weapons=["Light Rocket Launcher", "Boarding Pistol"],
                is_irregular=True,
            ),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "COLCORP Fireteams")
    magistrate = next(
        str(duo[f"FT unit {index}"]) for index in range(1, 3) if "MAGISTRATE" in str(duo[f"FT unit {index}"])
    )
    jackal = next(str(duo[f"FT unit {index}"]) for index in range(1, 3) if "JACKAL" in str(duo[f"FT unit {index}"]))

    assert duo["Chain of Command"]
    assert duo["Counterintelligence"]
    assert duo["FT Master regularized order"]
    assert duo["cheap regularized order"]
    assert duo["support specialist"]
    assert not duo["no primary plan"]
    assert duo["FT score"] >= 3.5
    assert "Chain of Command" in magistrate
    assert "Counterintelligence" in magistrate
    assert "FT Master" in magistrate
    assert "regularized order" in jackal
    assert "cheap regularized order" in jackal


def test_ft_master_regularized_order_requires_matching_irregular_partner() -> None:
    metadata = {"factions": [{"id": 107, "parent": 101, "name": "Kestrel Colonial Force"}]}
    targets = [Target(id=107, name="Kestrel Colonial Force", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256},
            "teams": [
                {
                    "name": "COLCORP Fireteams",
                    "type": ["DUO"],
                    "units": [
                        {"min": 1, "max": 1, "name": "MAGISTRATE", "slug": "magistrate"},
                        {"min": 1, "max": 1, "name": "JACKAL", "slug": "jackal"},
                    ],
                }
            ],
        }
    }
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={107: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Kestrel Colonial Force",
                "BCA Magistrates",
                "MAGISTRATE Specialist",
                ava=1,
                points=17,
                skills=["Counterintelligence", "FT Master [Jackals]", "Specialist Operative"],
                weapons=["Combi Rifle", "Nanopulser"],
                is_specialist=True,
            ),
            profile_row(
                "Kestrel Colonial Force",
                "Minescorp JACKALS",
                "JACKAL FTO",
                ava=1,
                points=6,
                skills=["Booty"],
                weapons=["Light Rocket Launcher", "Boarding Pistol"],
                is_irregular=False,
            ),
        ],
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam table name"] == "COLCORP Fireteams")
    assert not duo["FT Master regularized order"]
    assert not duo["cheap regularized order"]


def test_ft_master_non_target_members_reduce_score() -> None:
    metadata = {"factions": [{"id": 107, "parent": 101, "name": "Kestrel Colonial Force"}]}
    targets = [Target(id=107, name="Kestrel Colonial Force", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"DUO": 256, "HARIS": 2},
            "teams": [
                {
                    "name": "COLCORP Fireteams",
                    "type": ["DUO", "HARIS"],
                    "units": [
                        {"min": 1, "max": 1, "name": "MAGISTRATE", "slug": "magistrate"},
                        {"min": 1, "max": 1, "name": "JACKAL", "slug": "jackal"},
                        {"min": 0, "max": 1, "name": "FENNEC", "slug": "fennec"},
                    ],
                }
            ],
        }
    }
    weights = {key: 0.0 for key in DEFAULT_FIRETEAM_SCORE_WEIGHTS}
    weights.update(
        {
            "ft_master_regularized_order": 1.0,
            "cheap_regularized_order": 1.0,
            "ft_master_non_target_member": -1.0,
        }
    )
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={107: chart},
        targets=targets,
        unit_profiles=[
            profile_row(
                "Kestrel Colonial Force",
                "BCA Magistrates",
                "MAGISTRATE Specialist",
                ava=1,
                points=17,
                skills=["FT Master [Jackals]", "Specialist Operative"],
                is_specialist=True,
            ),
            profile_row(
                "Kestrel Colonial Force",
                "Minescorp JACKALS",
                "JACKAL FTO",
                ava=1,
                points=6,
                is_irregular=True,
            ),
            profile_row("Kestrel Colonial Force", "Fennecs", "FENNEC Filler", ava=1, points=13),
        ],
        fireteam_score_weights=weights,
        max_results_per_table_type=10,
    )

    duo = next(record for record in records if record["fireteam type"] == "duo")
    haris = next(record for record in records if record_supports_fireteam_type(record, "haris"))
    assert duo["FT Master regularized order"]
    assert duo["cheap regularized order"]
    assert not duo["FT Master non-target member"]
    assert haris["FT Master non-target member"]
    assert haris["FT score"] < duo["FT score"]


def test_engineer_gizmokit_support_requires_another_str_unit() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row(
            "Vanilla PanOceania",
            "Wardens",
            "WARDEN Engineer",
            ava=1,
            skills=["Engineer"],
            active=6.0,
            weapons=["Chain Rifle"],
        ),
        profile_row(
            "Vanilla PanOceania",
            "Rangers",
            "RANGER TAG",
            ava=1,
            points=70,
            unit_type="TAG",
            wounds=3,
            is_structure=True,
            aro=6.5,
            long=6.5,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )
    duo = next(record for record in records if record["fireteam table name"] == "Any Patrol")

    assert duo["engineer/gizmokit support"]
    assert duo["short range"]
    assert "engineer/gizmokit" in duo["FT unit 1"]


def test_cheap_support_active_attack_and_sensor_advantages_are_scored() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC HMG", ava=1, points=55, active=8.5, long=7.0),
        profile_row(
            "Vanilla PanOceania",
            "Griffins",
            "GRIFFIN Sensor",
            ava=1,
            points=15,
            skills=["Sensor"],
            medium=6.5,
        ),
        profile_row(
            "Vanilla PanOceania",
            "Docs",
            "DOC Paramedic",
            ava=1,
            points=15,
            skills=["Paramedic"],
            is_specialist=True,
            short=6.5,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    haris = next(record for record in records if record_supports_fireteam_type(record, "haris"))
    assert haris["cheap support active attack"]
    assert haris["sensor"]
    assert any("active attack piece" in str(haris[f"FT unit {index}"]) for index in range(1, 4))
    assert any("cheap support" in str(haris[f"FT unit {index}"]) for index in range(1, 4))
    assert any("sensor" in str(haris[f"FT unit {index}"]) for index in range(1, 4))


def test_tacaware_doctor_is_not_labeled_as_cheap_support() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    chart = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "Support Haris",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 2, "max": 2, "name": "FENNEC"},
                        {"min": 1, "max": 1, "name": "BIPANDRA"},
                    ],
                }
            ],
        }
    }
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC HMG", ava=2, points=55, active=8.5),
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC Observer", ava=2, points=13, is_specialist=True),
        profile_row(
            "Vanilla PanOceania",
            "Bipandra",
            "BIPANDRA Doctor",
            ava=1,
            points=25,
            skills=["Doctor", "Tactical Awareness"],
            is_specialist=True,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    haris = next(record for record in records if record["fireteam table name"] == "Support Haris")
    bipandra = next(str(haris[f"FT unit {index}"]) for index in range(1, 4) if "BIPANDRA" in str(haris[f"FT unit {index}"]))

    assert not haris["cheap support active attack"]
    assert "order bonus" in bipandra
    assert "doctor/paramedic" in bipandra
    assert "cheap support" not in bipandra


def test_core_with_four_or_five_members_gets_four_plus_core_penalty() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Fennecs", "FENNEC Combi", ava=3),
        profile_row("Vanilla PanOceania", "Griffins", "GRIFFIN Combi", ava=2),
        profile_row("Vanilla PanOceania", "Docs", "DOC Doctor", ava=1, skills=["Doctor"], is_specialist=True),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        fireteam_score_weights={"four_plus_trooper_core": -99.0},
        max_results_per_table_type=50,
    )
    core_records = [
        record
        for record in records
        if record["fireteam table name"] == "Fennec Fireteams"
        and record_supports_fireteam_type(record, "core")
    ]

    assert any(record["number of units in FT"] == 3 and not record["4+ trooper Core"] for record in core_records)
    large_core_records = [record for record in core_records if record["number of units in FT"] >= 4]
    assert large_core_records
    assert all(record["4+ trooper Core"] for record in large_core_records)
    assert all(record["FT score"] < 0 for record in large_core_records)


def test_optimizer_respects_ava_for_duplicate_loadouts() -> None:
    metadata = {"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]}
    targets = [Target(id=101, name="PanOceania", parent_id=101)]
    unit_profiles = [
        profile_row("Vanilla PanOceania", "Wardens", "WARDEN", ava=1, active=7.0),
        profile_row("Vanilla PanOceania", "Rangers", "RANGER", ava=2, aro=7.0),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={101: chart_payload()},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )
    duo_records = [
        record
        for record in records
        if record["fireteam table name"] == "Any Patrol"
        and record["fireteam type"] == "duo"
    ]

    assert duo_records
    assert all(
        not (str(record["FT unit 1"]).startswith("WARDEN") and str(record["FT unit 2"]).startswith("WARDEN"))
        for record in duo_records
    )


def test_military_orders_required_rows_can_start_but_keyword_only_row_cannot() -> None:
    metadata = {
        "factions": [
            {"id": 101, "parent": 101, "name": "PanOceania"},
            {"id": 104, "parent": 101, "name": "Military Orders"},
        ]
    }
    targets = [Target(id=104, name="Military Orders", parent_id=101)]
    payload = {
        "fireteamChart": {
            "spec": {"HARIS": 2},
            "teams": [
                {
                    "name": "Military Orders Fireteams",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 0, "max": 5, "name": "CROSIER", "required": True},
                        {"min": 0, "max": 5, "name": "TEUTONIC KNIGHT", "required": True},
                        {
                            "min": 0,
                            "max": 5,
                            "name": "KNIGHT OF SANTIAGO",
                            "comment": "FTO",
                            "required": True,
                        },
                        {"min": 0, "max": 2, "name": "ORDER SERGEANT", "comment": "(Crosier)"},
                    ],
                }
            ],
        }
    }
    unit_profiles = [
        profile_row("Military Orders", "Order Sergeants", "ORDER SERGEANT Spitfire", ava=2, active=8.5),
        profile_row("Military Orders", "Crosiers", "CROSIER Paramedic", is_specialist=True, short=6.5),
        profile_row(
            "Military Orders",
            "Knights of Santiago",
            "KNIGHT OF SANTIAGO FTO Killer Hacker",
            skills=["Hacker"],
            is_specialist=True,
            long=7.0,
        ),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={104: payload},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=10,
    )

    assert records
    for record in records:
        units = " ".join(str(record[f"FT unit {index}"]) for index in range(1, 6))
        assert any(anchor in units for anchor in ("CROSIER", "TEUTONIC", "SANTIAGO FTO"))
    assert any(
        "ORDER SERGEANT" in " ".join(str(record[f"FT unit {index}"]) for index in range(1, 6))
        and record["FT Bonus Level 2"]
        for record in records
    )


def test_optimizer_keeps_low_score_table_and_wildcard_coverage() -> None:
    metadata = {
        "factions": [
            {"id": 101, "parent": 101, "name": "PanOceania"},
            {"id": 107, "parent": 101, "name": "Kestrel Colonial Force"},
        ]
    }
    targets = [Target(id=107, name="Kestrel Colonial Force", parent_id=101)]
    payload = {
        "fireteamChart": {
            "spec": {"DUO": 256, "HARIS": 2, "CORE": 1},
            "teams": [
                {
                    "name": "FENNECS Fireteam",
                    "type": ["HARIS"],
                    "units": [
                        {"min": 1, "max": 3, "name": "FENNEC"},
                        {"min": 0, "max": 2, "name": "GRIFFIN", "comment": "(Fennec)"},
                    ],
                },
                {
                    "name": "COLCORP Fireteams",
                    "type": ["DUO", "HARIS"],
                    "units": [
                        {"min": 1, "max": 3, "name": "MAGISTRATE"},
                        {"min": 0, "max": 2, "name": "JACKAL", "comment": "FTO"},
                    ],
                },
                {
                    "name": "ARMORED Fireteams",
                    "type": ["DUO"],
                    "units": [
                        {"min": 0, "max": 1, "name": "TIKBALANG", "required": True},
                        {"min": 0, "max": 1, "name": "FIREFLY"},
                    ],
                },
                {
                    "name": "Wildcards",
                    "type": [],
                    "units": [
                        {"min": 0, "max": 1, "name": "CRUX KNIGHT"},
                    ],
                },
            ],
        }
    }
    unit_profiles = [
        profile_row("Kestrel Colonial Force", "Fennecs", "FENNEC HMG", active=9.0, ava=2),
        profile_row("Kestrel Colonial Force", "Griffins", "GRIFFIN HMG", active=8.5, ava=2),
        profile_row("Kestrel Colonial Force", "Crux Knight", "CRUX KNIGHT Hacker", active=8.0, ava=1),
        profile_row("Kestrel Colonial Force", "Jackals", "JACKAL FTO", active=7.5, ava=1),
        profile_row("Kestrel Colonial Force", "Firefly", "FIREFLY", active=7.0, ava=1),
        profile_row("Kestrel Colonial Force", "Magistrates", "MAGISTRATE", active=0.2, ava=1),
        profile_row("Kestrel Colonial Force", "Tikbalang", "TIKBALANG", active=0.1, ava=1),
    ]

    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads={107: payload},
        targets=targets,
        unit_profiles=unit_profiles,
        max_results_per_table_type=1,
        max_candidate_pool=2,
        max_combinations_per_table_type=30,
    )

    table_names = {record["fireteam table name"] for record in records}
    assert "COLCORP Fireteams" in table_names
    assert "ARMORED Fireteams" in table_names
    assert any(
        "CRUX KNIGHT" in " ".join(str(record[f"FT unit {index}"]) for index in range(1, 6))
        for record in records
    )
