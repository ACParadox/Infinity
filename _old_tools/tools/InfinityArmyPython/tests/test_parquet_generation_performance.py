from __future__ import annotations

import gc
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")

from infinity_army_tools_python.all_weapon_analysis import (  # noqa: E402
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    _unit_weapon_band_candidate_records,
    attach_simulation_role_scores_to_profiles,
    build_all_weapon_scores_to_output,
    build_simulation_scores_to_output,
    build_unit_weapon_band_scores_to_output,
    clear_all_weapon_analysis_caches,
    default_simulation_score_roles,
)
from infinity_army_tools_python.cost_analysis import build_cost_analysis_to_output  # noqa: E402
from infinity_army_tools_python.face_to_face_random import (  # noqa: E402
    simulate_random_face_to_face_to_output,
)
from infinity_army_tools_python.fireteams import build_optimal_fireteams  # noqa: E402
from infinity_army_tools_python.models import BuildParquetOptions, Target  # noqa: E402
from infinity_army_tools_python.pipeline import build_parquet  # noqa: E402

T = TypeVar("T")
LiveFireteamInputs = tuple[dict, dict[int, dict], list[Target], pd.DataFrame, int]
FIXTURES = Path(__file__).parent / "fixtures"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
UNIT_WEAPON_BAND_MAX_FULL_RUN_SECONDS = 300.0
# A larger sample captures the cross-profile mechanics-cache reuse seen in full runs.
UNIT_WEAPON_BAND_SAMPLE_FRACTION = 0.16
UNIT_WEAPON_BAND_MIN_SAMPLE_ROWS = 1024
FIRETEAM_SYNTHETIC_MAX_SECONDS = 10.0
FIRETEAM_LIVE_SECTORIAL_TARGET_ID = 107
FIRETEAM_LIVE_SECTORIAL_MAX_SECONDS = 30.0
FIRETEAM_LIVE_FULL_RUN_ESTIMATE_MAX_SECONDS = 1800.0
SIMULATION_ROLE_ATTACHMENT_MAX_SECONDS = 0.5


def _timed(label: str, max_seconds: float, function: Callable[[], T]) -> T:
    start = time.perf_counter()
    result = function()
    elapsed = time.perf_counter() - start
    assert elapsed < max_seconds, f"{label} took {elapsed:.2f}s, expected < {max_seconds:.2f}s"
    return result


def _write_fixture(target: Path, fixture_name: str) -> None:
    target.write_text((FIXTURES / fixture_name).read_text(encoding="utf-8"), encoding="utf-8")


def _load_live_unit_band_inputs() -> tuple[dict, pd.DataFrame]:
    metadata_path = PROJECT_ROOT / "_output" / "metadata_n5.json"
    profiles_path = PROJECT_ROOT / "_output" / "_units" / "unit_profiles.parquet"
    if not metadata_path.exists() or not profiles_path.exists():
        pytest.skip("generated _output metadata/unit profile files are not available")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    profiles = pd.read_parquet(profiles_path)
    if profiles.empty:
        pytest.skip("generated unit profile file is empty")
    return metadata, profiles


def _load_live_fireteam_inputs(
    target_id: int = FIRETEAM_LIVE_SECTORIAL_TARGET_ID,
) -> LiveFireteamInputs:
    raw_dir = PROJECT_ROOT / "_output"
    metadata_path = raw_dir / "metadata_n5.json"
    profiles_path = raw_dir / "_units" / "unit_profiles.parquet"
    payload_path = raw_dir / f"{target_id}.json"
    if not metadata_path.exists() or not profiles_path.exists() or not payload_path.exists():
        pytest.skip("generated _output metadata/unit profile/fireteam payload files are not available")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    profile_frame = pd.read_parquet(profiles_path)
    if profile_frame.empty:
        pytest.skip("generated unit profile file is empty")
    target_payload = None
    for faction in metadata.get("factions", []):
        if int(faction.get("id") or 0) == target_id:
            target_payload = faction
            break
    if target_payload is None:
        pytest.skip(f"target {target_id} is not present in generated metadata")
    generated_target_count = sum(
        1
        for faction in metadata.get("factions", [])
        if (raw_dir / f"{faction.get('id')}.json").exists()
    )
    target = Target(
        id=target_id,
        name=str(target_payload.get("name") or target_id),
        parent_id=int(target_payload.get("parent") or target_id),
    )
    unit_payloads = {target_id: json.loads(payload_path.read_text(encoding="utf-8"))}
    return metadata, unit_payloads, [target], profile_frame, generated_target_count


def _even_fraction_sample(frame: pd.DataFrame, fraction: float, minimum_rows: int) -> pd.DataFrame:
    total_rows = len(frame)
    sample_rows = min(total_rows, max(minimum_rows, int(total_rows * fraction)))
    step = max(1, total_rows // sample_rows)
    return frame.iloc[::step].head(sample_rows).copy()


def _metadata_payload() -> dict:
    return {
        "factions": [{"id": 101, "parent": 101, "name": "PanOceania"}],
        "ammunitions": [
            {"id": 2, "name": "N"},
            {"id": 3, "name": "AP"},
            {"id": 9, "name": "DA"},
            {"id": 21, "name": "Smoke"},
        ],
        "weapons": [
            {
                "id": 33,
                "type": "WEAPON",
                "name": "Combi Rifle",
                "ammunition": 2,
                "burst": "3",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {
                    "short": {"max": 40, "mod": "+3"},
                    "med": {"max": 80, "mod": "-3"},
                },
            },
            {
                "id": 2,
                "type": "WEAPON",
                "name": "Heavy Machine Gun",
                "ammunition": 2,
                "burst": "4",
                "damage": "5",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {"med": {"max": 80, "mod": "+3"}},
            },
            {
                "id": 44,
                "type": "WEAPON",
                "name": "MULTI Rifle",
                "mode": "Anti-Materiel Mode",
                "ammunition": 9,
                "burst": "1",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "2",
                "properties": ["Impact Template (Circular)", "State: Stunned"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 99,
                "type": "WEAPON",
                "name": "Smoke Grenade",
                "ammunition": 21,
                "burst": "1",
                "damage": "-",
                "saving": "-",
                "savingNum": "-",
                "properties": ["Targetless"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
        ],
        "skills": [],
        "equips": [],
    }


def _row(
    *,
    unit_id: int,
    isc: str,
    option: str,
    unit_option: str,
    weapons: list[str],
    bs: int,
    arm: int,
    bts: int,
    wounds: int,
    points: int,
    swc: float,
    type_: str = "LI",
    skills: list[str] | None = None,
    equipment: list[str] | None = None,
    fireteams: list[dict] | None = None,
) -> dict:
    return {
        "sectorial_id": 101,
        "sectorial": "Vanilla PanOceania",
        "faction_id": 101,
        "faction": "PanOceania",
        "unit_id": unit_id,
        "profile_id": unit_id * 10,
        "option_id": unit_id * 100,
        "isc": isc,
        "option_name": option,
        "unit_option_name": unit_option,
        "type": type_,
        "category": "Line Troops",
        "move_first": 4,
        "move_second": 4,
        "cc": 14,
        "bs": bs,
        "ph": 11,
        "wip": 12,
        "arm": arm,
        "bts": bts,
        "w": wounds,
        "s": 2,
        "ava": 1,
        "points": points,
        "swc": swc,
        "is_structure": type_ == "TAG",
        "is_irregular": False,
        "is_impetuous": False,
        "has_cube": type_ != "TAG",
        "is_hackable": type_ in {"HI", "TAG", "REM", "VH"},
        "is_specialist": False,
        "has_vision_control": json.dumps([]),
        "skill_names_json": json.dumps(skills or []),
        "equipment_names_json": json.dumps(equipment or []),
        "weapon_names_json": json.dumps(weapons),
        "fireteams_json": json.dumps(fireteams or []),
    }


def _unit_profiles_df():
    return pd.DataFrame(
        [
            _row(
                unit_id=1,
                isc="Orc Troops",
                option="ORC",
                unit_option="'ORC': [MULTI Rifle]",
                weapons=["MULTI Rifle"],
                bs=14,
                arm=4,
                bts=3,
                wounds=2,
                points=36,
                swc=0.0,
                type_="HI",
                skills=["Marksmanship"],
                fireteams=[{"fireteam_name": "Core"}],
            ),
            _row(
                unit_id=2,
                isc="Fennec Fusiliers",
                option="FENNEC",
                unit_option="'FENNEC': [Combi Rifle]",
                weapons=["Combi Rifle"],
                bs=12,
                arm=0,
                bts=3,
                wounds=1,
                points=10,
                swc=0.0,
                fireteams=[{"fireteam_name": "Core"}],
            ),
            _row(
                unit_id=3,
                isc="Fireflies Clandestine Demo Squad",
                option="FIREFLY",
                unit_option="'FIREFLY': [Combi Rifle]",
                weapons=["Combi Rifle"],
                bs=12,
                arm=2,
                bts=3,
                wounds=1,
                points=19,
                swc=0.0,
                skills=["Mimetism"],
            ),
            _row(
                unit_id=4,
                isc="Squalos Mk-II",
                option="SQUALO",
                unit_option="'SQUALO': [Heavy Machine Gun]",
                weapons=["Heavy Machine Gun"],
                bs=15,
                arm=6,
                bts=6,
                wounds=3,
                points=78,
                swc=2.0,
                type_="TAG",
            ),
        ]
    )


def _fireteam_stress_chart_payload() -> dict:
    return {
        "fireteamChart": {
            "spec": {"CORE": 1, "HARIS": 2, "DUO": 256},
            "teams": [
                {
                    "name": "Stress Fireteams",
                    "type": ["CORE", "HARIS", "DUO"],
                    "units": [
                        {"min": 0, "max": 3, "name": "FENNEC"},
                        {"min": 0, "max": 2, "name": "GRIFFIN"},
                        {"min": 0, "max": 2, "name": "WARDEN"},
                        {"min": 0, "max": 1, "name": "SQUALO"},
                    ],
                },
                {
                    "name": "Wildcards",
                    "type": [],
                    "units": [
                        {"min": 0, "max": 1, "name": "DOC"},
                        {"min": 0, "max": 1, "name": "RANGER"},
                    ],
                },
            ],
        }
    }


def _fireteam_stress_profiles() -> pd.DataFrame:
    rows = [
        _row(
            unit_id=101,
            isc="FENNEC",
            option="FENNEC Heavy Machine Gun",
            unit_option="'FENNEC': [Heavy Machine Gun]",
            weapons=["Heavy Machine Gun"],
            bs=13,
            arm=1,
            bts=3,
            wounds=1,
            points=31,
            swc=1.5,
            skills=["Marksmanship"],
        ),
        _row(
            unit_id=102,
            isc="FENNEC",
            option="FENNEC Forward Observer",
            unit_option="'FENNEC': [Combi Rifle, Flash Pulse, Disco Baller]",
            weapons=["Combi Rifle", "Flash Pulse", "Disco Baller"],
            bs=12,
            arm=1,
            bts=3,
            wounds=1,
            points=13,
            swc=0.0,
            skills=["Forward Observer", "Sensor"],
        ),
        _row(
            unit_id=103,
            isc="FENNEC",
            option="FENNEC Minelayer",
            unit_option="'FENNEC': [Combi Rifle, Mine]",
            weapons=["Combi Rifle", "Mine"],
            bs=12,
            arm=1,
            bts=3,
            wounds=1,
            points=12,
            swc=0.0,
            skills=["Minelayer"],
        ),
        _row(
            unit_id=201,
            isc="GRIFFIN",
            option="GRIFFIN Feuerbach",
            unit_option="'GRIFFIN': [Feuerbach, Pulzar]",
            weapons=["Feuerbach", "Pulzar"],
            bs=13,
            arm=3,
            bts=3,
            wounds=1,
            points=31,
            swc=1.5,
            skills=["Courage"],
        ),
        _row(
            unit_id=202,
            isc="GRIFFIN",
            option="GRIFFIN Spitfire",
            unit_option="'GRIFFIN': [Spitfire, Pulzar]",
            weapons=["Spitfire", "Pulzar"],
            bs=13,
            arm=3,
            bts=3,
            wounds=1,
            points=32,
            swc=1.5,
            skills=["Multispectral Visor L1"],
        ),
        _row(
            unit_id=301,
            isc="WARDEN",
            option="WARDEN TinBot",
            unit_option="'WARDEN': [Combi Rifle, TinBot]",
            weapons=["Combi Rifle"],
            bs=12,
            arm=3,
            bts=6,
            wounds=2,
            points=28,
            swc=0.0,
            type_="HI",
            equipment=["TinBot: Firewall [-3]"],
        ),
        _row(
            unit_id=302,
            isc="WARDEN",
            option="WARDEN Missile Launcher",
            unit_option="'WARDEN': [Missile Launcher]",
            weapons=["Missile Launcher"],
            bs=13,
            arm=3,
            bts=6,
            wounds=2,
            points=34,
            swc=1.5,
            type_="HI",
            skills=["BS Attack [+1SD]"],
        ),
        _row(
            unit_id=401,
            isc="SQUALO",
            option="SQUALO Heavy Machine Gun",
            unit_option="'SQUALO': [Heavy Machine Gun]",
            weapons=["Heavy Machine Gun"],
            bs=15,
            arm=6,
            bts=6,
            wounds=3,
            points=78,
            swc=2.0,
            type_="TAG",
            skills=["Tactical Awareness"],
        ),
        _row(
            unit_id=501,
            isc="DOC",
            option="DOC Doctor",
            unit_option="'DOC': [Combi Rifle, MediKit]",
            weapons=["Combi Rifle", "MediKit"],
            bs=11,
            arm=1,
            bts=3,
            wounds=1,
            points=15,
            swc=0.0,
            skills=["Doctor"],
        ),
        _row(
            unit_id=601,
            isc="RANGER",
            option="RANGER Engineer",
            unit_option="'RANGER': [Submachine Gun, GizmoKit]",
            weapons=["Submachine Gun", "GizmoKit"],
            bs=11,
            arm=1,
            bts=3,
            wounds=1,
            points=18,
            swc=0.0,
            skills=["Engineer"],
        ),
    ]
    for row in rows:
        row["sectorial"] = "Vanilla PanOceania"
        row["ava"] = 2
        skill_text = row["skill_names_json"]
        if "Forward Observer" in skill_text or "Doctor" in skill_text or "Engineer" in skill_text:
            row["is_specialist"] = True
    return pd.DataFrame(rows)


@pytest.mark.performance
def test_parquet_generation_paths_stay_fast_on_small_inputs(tmp_path) -> None:
    metadata = _metadata_payload()
    profiles = _unit_profiles_df()

    _write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    _write_fixture(tmp_path / "101.json", "units_101_minimal.json")
    _write_fixture(tmp_path / "102.json", "units_101_minimal.json")
    build_summary = _timed(
        "build_parquet",
        4.0,
        lambda: build_parquet(
            BuildParquetOptions(
                raw_dir=tmp_path,
                parquet_dir=tmp_path / "parquet",
                merge_fallback=False,
            )
        ),
    )
    assert build_summary.ok

    all_scores_summary = _timed(
        "build_all_weapon_scores_to_output",
        6.0,
        lambda: build_all_weapon_scores_to_output(
            metadata,
            profiles,
            tmp_path / "weapon_analysis",
            exact_combination_budget=20**2,
            write_raw_analysis=True,
        ),
    )
    assert all_scores_summary.ok
    assert all_scores_summary.raw_parquet_path is not None

    band_summary = _timed(
        "build_unit_weapon_band_scores_to_output",
        6.0,
        lambda: build_unit_weapon_band_scores_to_output(
            metadata,
            profiles,
            tmp_path / "weapon_analysis",
            exact_combination_budget=20**2,
        ),
    )
    assert band_summary.ok

    simulation_summary = _timed(
        "build_simulation_scores_to_output",
        6.0,
        lambda: build_simulation_scores_to_output(
            metadata,
            profiles,
            tmp_path / "weapon_analysis",
            exact_combination_budget=20**2,
        ),
    )
    assert simulation_summary.ok

    random_summary = _timed(
        "simulate_random_face_to_face_to_output",
        4.0,
        lambda: simulate_random_face_to_face_to_output(
            metadata,
            profiles,
            tmp_path / "weapon_analysis" / "raw_simulations",
            trials=5,
            seed=42,
        ),
    )
    assert random_summary.ok

    cost_summary = _timed(
        "build_cost_analysis_to_output",
        4.0,
        lambda: build_cost_analysis_to_output(profiles, tmp_path / "cost_analysis"),
    )
    assert cost_summary.ok


@pytest.mark.performance
def test_fireteam_generation_stays_fast_on_synthetic_stress_input() -> None:
    records = _timed(
        "build_optimal_fireteams synthetic stress",
        FIRETEAM_SYNTHETIC_MAX_SECONDS,
        lambda: build_optimal_fireteams(
            metadata={"factions": [{"id": 101, "parent": 101, "name": "PanOceania"}]},
            unit_payloads={101: _fireteam_stress_chart_payload()},
            targets=[Target(id=101, name="PanOceania", parent_id=101)],
            unit_profiles=_fireteam_stress_profiles(),
            max_results_per_table_type=3,
            max_candidates_per_rule=4,
            max_candidate_pool=8,
            max_combinations_per_table_type=500,
        ),
    )

    assert records
    assert any(record["FT Plan"] for record in records)
    assert any(record["score_debug"] for record in records)


@pytest.mark.performance
def test_simulation_role_attachment_stays_fast_on_wide_outputs() -> None:
    labels = [role.label for role in default_simulation_score_roles()]
    profile_rows = []
    score_rows = []
    unit_count = 600
    sectorial_count = 4
    long_range_label = "Long Range Gunfighter"

    for unit_index in range(unit_count):
        join_values = {
            "isc": f"Unit {unit_index}",
            "profile_name": f"UNIT {unit_index}",
            "option_id": unit_index % 9,
            "unit_option_name": f"Unit {unit_index} Option {unit_index % 9}",
        }
        for sectorial_index in range(sectorial_count):
            profile_rows.append(
                {
                    "sectorial": f"Sectorial {sectorial_index}",
                    **join_values,
                }
            )
        for label_index, label in enumerate(labels):
            score_rows.append(
                {
                    **join_values,
                    "simulation_role_label": label,
                    "role_score": float((unit_index + label_index) % 10 + 0.5),
                }
            )

    score_rows.extend(
        [
            {
                "isc": "Unit 0",
                "profile_name": "UNIT 0",
                "option_id": 0,
                "unit_option_name": "Unit 0 Option 0",
                "simulation_role_label": long_range_label,
                "role_score": 9.9,
            },
            {
                "isc": "Unit 1",
                "profile_name": "UNIT 1",
                "option_id": 1,
                "unit_option_name": "Unit 1 Option 1",
                "simulation_role_label": "Cheap Order",
                "role_score": 0.0,
            },
        ]
    )
    profiles = pd.DataFrame(profile_rows)
    scores = pd.DataFrame(score_rows)

    enriched = _timed(
        "attach_simulation_role_scores_to_profiles",
        SIMULATION_ROLE_ATTACHMENT_MAX_SECONDS,
        lambda: attach_simulation_role_scores_to_profiles(profiles, scores),
    )

    assert len(enriched) == len(profiles)
    role_columns = list(enriched.columns[-len(labels) :])
    assert set(role_columns) == set(labels)
    assert role_columns[0] == long_range_label
    unit_zero = enriched[enriched["isc"] == "Unit 0"]
    assert unit_zero[long_range_label].tolist() == [pytest.approx(9.9)] * sectorial_count
    assert enriched[long_range_label].notna().all()
    assert enriched.loc[enriched["isc"] == "Unit 1", "Cheap Order"].notna().all()


@pytest.mark.performance
def test_live_fireteam_generation_single_sectorial_estimate_stays_bounded() -> None:
    metadata, unit_payloads, targets, profiles, generated_target_count = _load_live_fireteam_inputs()

    start = time.perf_counter()
    records = build_optimal_fireteams(
        metadata=metadata,
        unit_payloads=unit_payloads,
        targets=targets,
        unit_profiles=profiles,
    )
    elapsed = time.perf_counter() - start
    estimated_full_run_seconds = elapsed * generated_target_count

    assert records
    assert elapsed < FIRETEAM_LIVE_SECTORIAL_MAX_SECONDS, (
        f"fireteam scoring for {targets[0].name} took {elapsed:.2f}s, "
        f"expected < {FIRETEAM_LIVE_SECTORIAL_MAX_SECONDS:.2f}s"
    )
    assert estimated_full_run_seconds < FIRETEAM_LIVE_FULL_RUN_ESTIMATE_MAX_SECONDS, (
        f"fireteam scoring estimated {estimated_full_run_seconds:.2f}s from "
        f"target {targets[0].id}/{generated_target_count} generated targets, "
        f"expected < {FIRETEAM_LIVE_FULL_RUN_ESTIMATE_MAX_SECONDS:.2f}s"
    )


@pytest.mark.performance
def test_unit_weapon_band_full_run_estimate_stays_under_five_minutes() -> None:
    metadata, profiles = _load_live_unit_band_inputs()
    sample = _even_fraction_sample(
        profiles,
        UNIT_WEAPON_BAND_SAMPLE_FRACTION,
        UNIT_WEAPON_BAND_MIN_SAMPLE_ROWS,
    )

    clear_all_weapon_analysis_caches()
    gc.collect()
    start = time.perf_counter()
    candidate_records = _unit_weapon_band_candidate_records(
        metadata,
        profiles,
        unit_profile_rows=sample.to_dict("records"),
        exact_combination_budget=DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    )
    elapsed = time.perf_counter() - start
    estimated_full_run_seconds = elapsed * (len(profiles) / len(sample))

    assert candidate_records
    assert estimated_full_run_seconds < UNIT_WEAPON_BAND_MAX_FULL_RUN_SECONDS, (
        "unit weapon-band scoring estimated "
        f"{estimated_full_run_seconds:.2f}s from {len(sample)}/{len(profiles)} sampled rows, "
        f"expected < {UNIT_WEAPON_BAND_MAX_FULL_RUN_SECONDS:.2f}s"
    )
