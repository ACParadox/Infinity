from __future__ import annotations

import copy
import json
import runpy
from pathlib import Path
from typing import Any

import pytest

pd = pytest.importorskip("pandas")

from infinity_army_tools_python import cli  # noqa: E402
from infinity_army_tools_python.combat_analysis import (  # noqa: E402
    output,  # noqa: E402
    role_attachment,
    role_common,
    simulation_roles,
    support_roles,
)
from infinity_army_tools_python.combat_analysis import profile_attributes as attributes  # noqa: E402
from infinity_army_tools_python.combat_analysis.models import (  # noqa: E402
    AllWeaponAnalysisSummary,
    Combatant,
    ProfileAttributeWeightOutcome,
    SimulationScoreRoleSpec,
    WeaponCategory,
)
from infinity_army_tools_python.combat_analysis.role_specs import default_simulation_score_roles  # noqa: E402
from infinity_army_tools_python.errors import AtomicWriteError  # noqa: E402
from infinity_army_tools_python.firefight import FighterProfile, WeaponProfile  # noqa: E402


def _weapon(
    name: str = "Combi Rifle",
    *,
    damage: int | None = 13,
    saving: str = "ARM",
    properties: tuple[str, ...] = (),
    range_bands: tuple[tuple[int, int], ...] = ((8, 3), (16, 0)),
) -> WeaponProfile:
    return WeaponProfile(
        weapon_id=1,
        name=name,
        burst=3,
        damage=damage,
        saving=saving,
        properties=properties,
        range_bands=range_bands,
    )


def _combatant(unit_type: str, *, wounds: int = 1, arm: int = 0, bts: int = 0) -> Combatant:
    weapon = _weapon()
    return Combatant(
        label=unit_type,
        row={"type": unit_type, "w": wounds, "arm": arm, "bts": bts},
        profile=FighterProfile(unit_type, arm=arm, bts=bts, wounds=wounds),
        default_weapon=weapon,
        traits=frozenset(),
        can_fireteam=False,
    )


def _role_spec(**overrides: Any) -> SimulationScoreRoleSpec:
    values: dict[str, Any] = {
        "key": "test_role",
        "label": "Test Role",
        "turn": "active",
        "category_keys": ("good",),
        "range_bands": ("16",),
        "range_group": "medium",
    }
    values.update(overrides)
    return SimulationScoreRoleSpec(**values)


def _set_config_value(config: dict[str, Any], path: tuple[str, ...], value: Any) -> None:
    target = config
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value


def test_simulation_profile_batches_preserve_order_and_bound_batch_size(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [{"id": value} for value in range(5)]
    monkeypatch.setattr(simulation_roles, "SIMULATION_SCORING_BATCH_SIZE", 2)

    batches = simulation_roles._simulation_profile_batches(rows)

    assert [len(batch) for batch in batches] == [2, 2, 1]
    assert [row for batch in batches for row in batch] == rows


@pytest.mark.parametrize(
    ("path", "value", "message"),
    [
        (("baseline_profile",), [], "baseline_profile must be an object"),
        (("baseline_profile", "bs"), True, "baseline_profile.bs must be an integer"),
        (("baseline_profile", "arm"), -1, "baseline_profile.arm must be non-negative"),
        (("combat_orders",), 0, "combat_orders must be a positive integer"),
        (("exact_combination_budget",), False, "exact_combination_budget must be a positive integer"),
        (("normalization_max",), "ten", "normalization_max must be a number"),
        (("normalization_max",), 0, "normalization_max must be positive"),
        (("partial_cover_probability",), 1.1, "partial_cover_probability must be between 0 and 1"),
        (("combat_rules",), [], "combat_rules must be an object"),
        (("combat_rules",), {"unexpected": 0.5}, "unknown profile_attribute_weight_config.combat_rules"),
        (("combat_rules", "dogged_extra_wound_probability"), True, "must be between 0 and 1"),
        (("combat_rules", "triangulated_fire_use_probability"), -0.1, "must be between 0 and 1"),
        (
            ("combat_rules",),
            {
                **attributes._default_profile_attribute_weight_config()["combat_rules"],
                "aro_albedo_minus6_probability": 0.7,
                "aro_albedo_minus3_probability": 0.4,
            },
            "mutually exclusive probabilities must total at most 1",
        ),
        (("score_component_weights",), [], "score_component_weights must be an object"),
        (("score_component_weights",), {"unexpected": 1.0}, "unknown profile_attribute_weight_config"),
        (("score_component_weights", "fight_win"), True, "score_component_weights.fight_win must be a number"),
        (("feature_score_multipliers",), [], "feature_score_multipliers must be an object"),
        (("feature_score_multipliers",), {"": 0.5}, "keys must be non-empty"),
        (("feature_score_multipliers",), {"triangulated_fire": 1.1}, "must be between 0 and 1"),
        (("reconstitution_scoring",), [], "reconstitution_scoring must be an object"),
        (("reconstitution_scoring",), {"unexpected": 1.0}, "unknown profile_attribute_weight_config"),
        (("reconstitution_scoring", "p_attempt_recovery_default"), True, "must be a number"),
    ],
)
def test_profile_attribute_config_rejects_invalid_values(
    path: tuple[str, ...],
    value: Any,
    message: str,
) -> None:
    config = copy.deepcopy(attributes._default_profile_attribute_weight_config())
    _set_config_value(config, path, value)

    with pytest.raises(ValueError, match=message):
        attributes._validate_profile_attribute_weight_config(config)


def test_profile_attribute_config_backfills_cc_and_rejects_non_object_file(tmp_path: Path) -> None:
    config = copy.deepcopy(attributes._default_profile_attribute_weight_config())
    del config["baseline_profile"]["cc"]

    attributes._validate_profile_attribute_weight_config(config)

    assert config["baseline_profile"]["cc"] == 14
    config_path = tmp_path / "profile_attribute_weight_config.json"
    config_path.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
    with pytest.raises(ValueError, match="must be a JSON object"):
        attributes.load_profile_attribute_weight_config(config_path)


def test_profile_attribute_weight_overrides_validate_and_clamp() -> None:
    with pytest.raises(ValueError, match="unknown profile attribute component weight"):
        attributes._resolve_profile_attribute_component_weights({"unknown": 1.0})
    with pytest.raises(ValueError, match="must be a number"):
        attributes._resolve_profile_attribute_component_weights({"fight_win": True})

    resolved = attributes._resolve_profile_attribute_feature_score_multipliers({"low": -1.0, "high": 2.0, "normal": 0.4})

    assert resolved["low"] == 0.0
    assert resolved["high"] == 1.0
    assert resolved["normal"] == 0.4
    with pytest.raises(ValueError, match="must be a number"):
        attributes._resolve_profile_attribute_feature_score_multipliers({"bad": False})


@pytest.mark.parametrize(
    ("ammo", "saving", "expected_saving", "expected_saves", "expected_name"),
    [
        ("AP", "ARM", "ARM/2", 1, "AP Combi Rifle"),
        ("AP", "BTS", "BTS/2", 1, "AP Combi Rifle"),
        ("DA", "ARM", "ARM", 2, "DA Combi Rifle"),
        ("Exp", "ARM", "ARM", 3, "EXP Combi Rifle"),
        ("Viral", "ARM", "BTS", 2, "Viral Combi Rifle"),
        ("Shock", "ARM", "ARM", 1, "Shock Combi Rifle"),
        ("continuous damage", "ARM", "ARM", 1, "Combi Rifle"),
    ],
)
def test_profile_attribute_bonus_ammunition_changes_weapon_effects(
    ammo: str,
    saving: str,
    expected_saving: str,
    expected_saves: int,
    expected_name: str,
) -> None:
    weapon = _weapon(saving=saving)

    modified = attributes._profile_attribute_weapon_with_bonus_ammo(weapon, ammo)

    assert modified.saving == expected_saving
    assert modified.saving_num == expected_saves
    assert modified.name == expected_name
    assert modified.ammunition[0].casefold() == ammo.casefold()
    if ammo.casefold() == "viral":
        assert "Bioweapon (DA+SHOCK)" in modified.properties
    if ammo.casefold() == "continuous damage":
        assert "Continuous Damage" in modified.properties


def test_profile_attribute_bonus_ammo_none_preserves_weapon_and_scopes_validate() -> None:
    weapon = _weapon()
    cc_weapon = _weapon("DA CC Weapon", properties=("CC",), range_bands=())

    assert attributes._profile_attribute_weapon_with_bonus_ammo(weapon, None) is weapon
    assert attributes._profile_attribute_outcome_applies_to_weapon(ProfileAttributeWeightOutcome(), weapon)
    assert attributes._profile_attribute_outcome_applies_to_weapon(ProfileAttributeWeightOutcome(weapon_scope="cc"), cc_weapon)
    assert not attributes._profile_attribute_outcome_applies_to_weapon(ProfileAttributeWeightOutcome(weapon_scope="cc"), weapon)
    assert attributes._profile_attribute_outcome_applies_to_weapon(ProfileAttributeWeightOutcome(weapon_scope="non_cc"), weapon)
    with pytest.raises(ValueError, match="unknown profile attribute outcome weapon_scope"):
        attributes._profile_attribute_outcome_applies_to_weapon(
            ProfileAttributeWeightOutcome(weapon_scope="unsupported"),
            weapon,
        )


def test_profile_attribute_exposure_and_relevance_cover_unit_roles() -> None:
    assert attributes._profile_attribute_exposure_multiplier(_combatant("TAG"), subject_role="active") == 1.6
    assert attributes._profile_attribute_exposure_multiplier(_combatant("LI"), subject_role="reactive") == 1.35
    assert attributes._profile_attribute_exposure_multiplier(_combatant("HI"), subject_role="all") == 1.4
    assert attributes._profile_attribute_exposure_multiplier(_combatant("LI"), subject_role="active") == 1.2
    assert attributes._profile_attribute_exposure_multiplier(_combatant("MI"), subject_role="all") == 1.15
    assert attributes._profile_attribute_exposure_multiplier(_combatant("WB"), subject_role="all") == 1.0
    assert attributes._profile_attribute_relevance_multiplier(_combatant("TAG")) == 1.5
    assert attributes._profile_attribute_relevance_multiplier(_combatant("HI")) == 1.35
    assert attributes._profile_attribute_relevance_multiplier(_combatant("LI", wounds=2)) == 1.15
    assert attributes._profile_attribute_relevance_multiplier(_combatant("MI")) == 1.0
    assert attributes._profile_attribute_relevance_multiplier(_combatant("LI")) == 0.8


def test_role_common_normalizes_specs_categories_and_turns() -> None:
    spec = _role_spec(
        turn=" ACTIVE ",
        category_keys=(" good ", ""),
        range_bands=(" 16 ", ""),
        match_category_keys=("premium", ""),
        match_ammunition=(" AP ", ""),
    )
    normalized = role_common._normalized_simulation_role_spec(spec)
    categories = (
        WeaponCategory(key="premium", label="Premium", name=("Spitfire", "Red Fury")),
        WeaponCategory(key="other", label="Other", name=("Spitfire",)),
    )
    custom = role_common._simulation_role_custom_weapon_category(normalized, categories)

    assert normalized.turn == "active"
    assert normalized.category_keys == ("good",)
    assert normalized.range_bands == ("16",)
    assert custom.name == ("Spitfire", "Red Fury")
    assert custom.match_ammunition == ("AP",)
    assert role_common._unit_role_turns((" ACTIVE ", "active", "reactive")) == ("active", "reactive")
    with pytest.raises(ValueError, match="at least one turn"):
        role_common._unit_role_turns(())
    with pytest.raises(ValueError, match="active or reactive"):
        role_common._unit_role_turns(("deployment",))


def test_role_common_resolves_categories_and_specialist_text() -> None:
    category = WeaponCategory(key="good", label="Good")

    assert role_common._unit_role_categories((category,), None) == (category,)
    assert role_common._unit_role_categories((), None)[0].key == "uncategorized"
    assert role_common._unit_role_categories((category,), ("unknown",))[0] == WeaponCategory(key="unknown", label="unknown")
    with pytest.raises(ValueError, match="at least one non-empty key"):
        role_common._unit_role_categories((category,), ("",))

    nested = {"a": ["Doctor", {"b": "Engineer\u00a0GizmoKit"}], "c": 3}
    assert role_common._specialist_json_text(None) == ""
    assert role_common._specialist_json_text("not-json") == "not-json"
    assert "doctor" in role_common._specialist_json_text(json.dumps(nested))
    row = {
        "skill_names_json": json.dumps(
            [
                "Doctor",
                "Engineer",
                "Forward Observer",
                "Paramedic",
                "Specialist Operative",
                "Chain of Command",
                "Hacker",
            ]
        ),
        "equipment_names_json": json.dumps(["GizmoKit", "Killer Hacking Device"]),
    }
    assert role_common._specialist_types_from_row(row) == (
        "Doctor",
        "Engineer",
        "GizmoKit",
        "Forward Observer",
        "Paramedic",
        "Specialist Operative",
        "Chain of Command",
        "Hacker",
        "Killer Hacker",
    )
    assert role_common._specialist_types_from_row({"is_specialist": True}) == ("Specialist",)


def test_role_attachment_handles_missing_scores_and_preserves_explicit_combat_zero() -> None:
    profiles = pd.DataFrame(
        [
            {
                "isc": "TEST",
                "profile_name": "TEST",
                "option_id": 1,
                "unit_option_name": "Test option",
                "Cheap Order / Extra Order": 7.0,
            }
        ]
    )
    unchanged = role_attachment.attach_simulation_role_scores_to_profiles(profiles, None)
    assert list(unchanged.columns) == list(profiles.columns)

    missing_join = role_attachment.attach_simulation_role_scores_to_profiles(
        profiles,
        [{"simulation_role_label": "Long Range Gunfighter", "role_score": 4.0}],
    )
    assert "Cheap Order / Extra Order" not in missing_join.columns
    assert pd.isna(missing_join.loc[0, "Long Range Gunfighter"])

    scores = [
        {
            "isc": "TEST",
            "profile_name": "TEST",
            "option_id": 1,
            "unit_option_name": "Test option",
            "simulation_role_label": "Long Range Gunfighter",
            "role_score": 0.0,
            "role_has_candidate": True,
        },
        {
            "isc": "TEST",
            "profile_name": "TEST",
            "option_id": 1,
            "unit_option_name": "Test option",
            "simulation_role_label": "Cheap Order",
            "role_score": 0.0,
            "role_has_candidate": True,
        },
    ]
    enriched = role_attachment.attach_simulation_role_scores_to_profiles(profiles, scores)

    assert enriched.loc[0, "Long Range Gunfighter"] == 0.0
    assert pd.isna(enriched.loc[0, "Cheap Order"])


def test_role_attachment_dedupes_json_and_parses_transformation_identity() -> None:
    base = {
        "unit_id": 1,
        "profile_id": 2,
        "option_id": 3,
        "isc": "TEST",
        "weapon_names_json": ["Rifle", "Pistol"],
    }
    reordered = {**base, "weapon_names_json": ["Pistol", "Rifle"]}

    assert role_attachment._dedupe_simulation_profile_rows((base, reordered)) == [base]
    assert role_attachment._transmutation_value({"skill_names_json": json.dumps(["Courage"])}) is None
    assert role_attachment._transmutation_value({"skill_names_json": json.dumps(["Transmutation [Auto]"])}) is None
    assert role_attachment._transmutation_value({"skill_names_json": json.dumps(["Transmutation [3]"])}) == 3
    assert role_attachment._effective_profile_vita_str({"w": None, "str": "2"}) == 2
    assert role_attachment._transformation_loadout_label({"unit_option_name": "'GORGOS': [HMG]"}) == "gorgos"
    assert role_attachment._transformation_loadout_label({"unit_option_name": "GORGOS: HMG"}) == "gorgos"
    assert role_attachment._transformation_group_key({"option_id": None}) is None


def test_support_role_hacking_program_selection_and_attacker_defaults(monkeypatch) -> None:
    monkeypatch.setattr(
        support_roles,
        "_unit_hacking_program_names",
        lambda _metadata, _row: ("Carbonite", "Trinity", "Trinity"),
    )
    assert support_roles._hacking_role_programs({}, {}, hacking_role="killer_hacker") == ("Trinity", "Trinity")
    assert support_roles._hacking_role_programs({}, {}, hacking_role="hacker") == ("Carbonite",)
    assert support_roles._hacking_role_programs({}, {}, hacking_role="all") == ("Carbonite", "Trinity", "Trinity")

    monkeypatch.setattr(support_roles, "_hacking_role_programs", lambda *_args, **_kwargs: ())
    assert support_roles._hacking_attacker_profile_from_row({}, {}, hacking_role="hacker") is None
    monkeypatch.setattr(support_roles, "_hacking_role_programs", lambda *_args, **_kwargs: ("Trinity",))
    profile = support_roles._hacking_attacker_profile_from_row(
        {},
        {"unit_option_name": "KHD", "wip": None, "bts": None, "w": 2, "is_structure": True, "type": "TAG"},
        hacking_role="killer_hacker",
    )
    assert profile is not None
    assert profile["wip"] == 13
    assert profile["structure"] == 2
    assert profile["is_tag"] is True
    assert profile["is_killer_hacker"] is True


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ({"peripheral_is_specialist": True}, True),
        ({"peripherals_json": None}, False),
        ({"peripherals_json": ["Chain of Command"]}, True),
        ({"peripherals_json": ["Chain of Command (Non Specialist)"]}, False),
        ({"peripherals_json": [{"skills": ["Doctor"]}]}, True),
    ],
)
def test_support_role_detects_peripheral_specialists(row: dict[str, Any], expected: bool) -> None:
    assert support_roles._row_has_peripheral_specialist(row) is expected


def test_support_role_weapon_ranges_and_specialist_profile(monkeypatch) -> None:
    assert support_roles._specialist_weapon_range_band(_weapon("CC Weapon", properties=("CC",))) == "short"
    assert support_roles._specialist_weapon_range_band(_weapon(properties=("Direct Template",))) == "short"
    assert support_roles._specialist_weapon_range_band(_weapon(range_bands=((8, 0),))) == "short"
    assert support_roles._specialist_weapon_range_band(_weapon(range_bands=((24, 0),))) == "medium"
    assert support_roles._specialist_weapon_range_band(_weapon(range_bands=((32, 0),))) == "long"
    assert support_roles._specialist_weapon_range_band(_weapon(range_bands=((32, -3),))) == "medium"
    assert support_roles._specialist_weight_weapon(_weapon(damage=None)) is None
    weighted_weapon = support_roles._specialist_weight_weapon(_weapon(range_bands=((32, 0),)))
    assert weighted_weapon is not None
    assert weighted_weapon["range_band"] == "long"
    assert weighted_weapon["burst_reactive"] == 1

    assert support_roles._specialist_profile_from_row({}, {}, has_specialist_access=False) is None
    monkeypatch.setattr(support_roles, "_specialist_weight_weapons", lambda *_args: [{"name": "Combi Rifle"}])
    row = {
        "isc": "SPECIALIST",
        "unit_option_name": "Specialist REM",
        "type": "REM",
        "w": 2,
        "is_structure": True,
        "skill_names_json": json.dumps(["Engineer", "Stealth"]),
        "equipment_names_json": json.dumps(["TinBot: Firewall [-3]"]),
    }
    profile = support_roles._specialist_profile_from_row(
        {},
        row,
        fireteam_access_by_isc={"SPECIALIST": True},
        unit_profiles=(row,),
        has_specialist_access=True,
    )
    assert profile is not None
    assert profile["wounds"] == 0
    assert profile["structure"] == 2
    assert profile["is_hackable"] is True
    assert profile["has_stealth"] is True
    assert profile["has_firewall"] is True
    assert profile["weapons"] == [{"name": "Combi Rifle"}]


def test_all_weapon_output_retries_compression_and_replaces_both_files(tmp_path: Path, monkeypatch) -> None:
    calls: list[str] = []

    class FakeFrame:
        def to_parquet(self, path, *, engine, index, compression) -> None:
            del engine, index
            calls.append(compression)
            if compression == "zstd":
                raise RuntimeError("zstd unavailable")
            Path(path).write_text("parquet", encoding="utf-8")

    monkeypatch.setattr(output, "_rounded_parquet_dataframe", lambda _df: FakeFrame())
    monkeypatch.setattr(
        output,
        "_write_all_weapon_scores_excel",
        lambda path, _df: Path(path).write_text("excel", encoding="utf-8"),
    )
    monkeypatch.setattr(output, "_replace_generated_output", lambda source, destination: Path(source).replace(destination))
    path = tmp_path / "all_weapons_scores.parquet"

    output._write_all_weapon_scores_parquet_and_excel(path, object())

    assert calls == ["zstd", "snappy"]
    assert path.read_text(encoding="utf-8") == "parquet"
    assert path.with_suffix(".xlsx").read_text(encoding="utf-8") == "excel"


def test_all_weapon_output_wraps_write_failures_and_cleans_temaries(tmp_path: Path, monkeypatch) -> None:
    class BrokenFrame:
        def to_parquet(self, *_args, **_kwargs) -> None:
            raise OSError("disk full")

    monkeypatch.setattr(output, "_rounded_parquet_dataframe", lambda _df: BrokenFrame())
    path = tmp_path / "all_weapons_scores.parquet"

    with pytest.raises(AtomicWriteError, match="disk full"):
        output._write_all_weapon_scores_parquet_and_excel(path, object())

    assert not path.with_name(f".{path.name}.tmp").exists()


def test_build_all_weapon_scores_reports_optional_raw_output(tmp_path: Path, monkeypatch) -> None:
    details = [{"weapon_name": "Combi Rifle", "raw_score": 1.0}]
    scores = [{"weapon_name": "Combi Rifle", "active_overall_score": 2.0}]
    monkeypatch.setattr(output, "build_all_weapon_analysis_records", lambda *_args, **_kwargs: details)
    monkeypatch.setattr(output, "build_all_weapon_score_records", lambda records: scores if records == details else [])

    def write_raw(output_dir: Path, records) -> AllWeaponAnalysisSummary:
        assert records == details
        return AllWeaponAnalysisSummary(True, output_dir, 1, parquet_path=output_dir / "raw.parquet")

    def write_scores(output_dir: Path, records) -> AllWeaponAnalysisSummary:
        assert records == scores
        return AllWeaponAnalysisSummary(True, output_dir, 1, parquet_path=output_dir / "scores.parquet")

    monkeypatch.setattr(output, "write_all_weapon_analysis_output", write_raw)
    monkeypatch.setattr(output, "write_all_weapon_scores_output", write_scores)

    summary = output.build_all_weapon_scores_to_output({}, [], tmp_path, write_raw_analysis=True)

    assert summary.parquet_path == tmp_path / "scores.parquet"
    assert summary.raw_parquet_path == tmp_path / "raw_simulations" / "raw.parquet"
    assert summary.raw_row_count == 1


def test_package_main_module_invokes_cli_main(monkeypatch) -> None:
    called: list[bool] = []
    monkeypatch.setattr(cli, "main", lambda: called.append(True))

    runpy.run_module("infinity_army_tools_python.__main__", run_name="__main__")

    assert called == [True]


def test_simulation_combat_roles_group_shared_weights_and_split_overrides(monkeypatch) -> None:
    rows = pd.DataFrame([{"isc": "TEST", "unit_option_name": "Test profile"}])
    specs = tuple(
        spec
        for spec in default_simulation_score_roles()
        if spec.key in {"long_range_gunfighter", "medium_range_gunfighter"}
    )
    calls: list[tuple[dict[str, float], bool]] = []

    def candidate_records(*_args, **kwargs):
        calls.append(
            (
                dict(kwargs["weapon_scoring_weights"]),
                bool(kwargs.get("apply_feature_interactions", False)),
            )
        )
        return []

    monkeypatch.setattr(simulation_roles, "_unit_weapon_band_candidate_records", candidate_records)

    simulation_roles.build_simulation_score_records(
        {},
        rows,
        role_specs=specs,
        include_zero_scores=False,
        weapon_scoring_weights={"direct_template": 0.9},
    )

    assert len(calls) == 1
    assert calls[0][0]["direct_template"] == 0.9
    assert calls[0][1] is True

    calls.clear()
    simulation_roles.build_simulation_score_records(
        {},
        rows,
        role_specs=specs,
        include_zero_scores=False,
        weapon_scoring_weights={"direct_template": 0.9},
        simulation_role_weights={
            "long_range_gunfighter": {
                "wounds_per_order": 7.0,
            }
        },
    )

    assert len(calls) == 2
    assert {weights["wounds_per_order"] for weights, _ in calls} == {2.0, 7.0}
    assert all(weights["direct_template"] == 0.9 for weights, _ in calls)
    assert all(apply_interactions for _, apply_interactions in calls)


def test_simulation_combat_roles_enable_interactions_only_for_range_roles(monkeypatch) -> None:
    rows = pd.DataFrame([{"isc": "TEST", "unit_option_name": "Test profile"}])
    specs = tuple(
        spec
        for spec in default_simulation_score_roles()
        if spec.key in {"long_range_gunfighter", "close_combattant"}
    )
    calls: list[bool] = []

    def candidate_records(*_args, **kwargs):
        calls.append(bool(kwargs.get("apply_feature_interactions", False)))
        return []

    monkeypatch.setattr(simulation_roles, "_unit_weapon_band_candidate_records", candidate_records)

    simulation_roles.build_simulation_score_records(
        {},
        rows,
        role_specs=specs,
        include_zero_scores=False,
    )

    assert sorted(calls) == [False, True]
