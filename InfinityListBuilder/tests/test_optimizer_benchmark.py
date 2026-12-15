"""All 45 registered armies: optimizer smoke regression and benchmark reporting."""
from pathlib import Path

from backend.optimizer_benchmark import gates, run_case, services, summarize, write_report

PROJECT = Path(__file__).resolve().parents[1]


def test_optimizer_smoke_all_45_armies(snapshot):
    assert len(snapshot.armies) == 45, "Rebuild the complete pinned snapshot."
    store, advisor, collection = services(snapshot)
    rows = []
    try:
        for army_id in sorted(snapshot.armies):
            row = run_case(snapshot, army_id, "ordinary", advisor, collection, profile="smoke")
            rows.append(row)
            print(f"{army_id} {row['army']}: {row['status']} / {row.get('seconds', '—')}s / "
                  f"{row.get('candidate_count', '—')} candidates / delta {row.get('best_delta', '—')}", flush=True)
    finally:
        store.close()
    failures = gates(rows)
    output = PROJECT / ".snapshot" / "optimizer-smoke"
    write_report(rows, output, {"snapshot": snapshot.revision, "profile": "smoke", "seed": 42,
                                "inventory": collection.revision}, failures)
    assert {r["army_id"] for r in rows} == set(snapshot.armies)
    errors = [f'{r["army_id"]} {r["army"]}: {r.get("reason")}' for r in rows if r["status"] != "passed"]
    assert not errors, "\n".join(errors) + f"\nSee {output / 'optimizer-benchmark.md'}"
    # Detect a vacuous implementation that returns no alternatives or never
    # changes purchases. Provisional percentage and wall-clock acceptance
    # gates belong to the explicit full benchmark, not hardware-dependent CI.
    stats = summarize(rows)
    assert stats["candidate_rate"] > 0, "Optimizer returned no alternatives across all 45 armies."
    assert stats["composition_change_rate"] > 0, "Optimizer only redistributed Combat Groups."
    assert stats["tactical_improvement_rate"] > 0, "No measurable tactical gain across all 45 armies."


def example(army_id, **overrides):
    row = {"army_id": army_id, "army": str(army_id), "case": "ordinary", "status": "passed",
           "seconds": 1.5, "candidate_count": 2, "improved": True, "tactical_improved": True,
           "same_budget_tactical_improved": True, "fireteam_changed": False, "composition_changed": True,
           "coordinated_replacement": True, "best_delta": 5.0}
    return {**row, **overrides}


def test_benchmark_gates_distinguish_no_candidates_and_slow_armies():
    rows = [example(101), example(102, seconds=45, candidate_count=0, improved=False,
                                  tactical_improved=False, same_budget_tactical_improved=False,
                                  composition_changed=False, coordinated_replacement=False, best_delta=None)]
    stats = summarize(rows)
    assert stats["candidate_rate"] == .5
    assert stats["tactical_improvement_rate"] == .5
    assert stats["p95_seconds"] == 45
    failures = gates(rows, max_seconds=30, candidate_rate=.9, improvement_rate=.75, composition_rate=.75)
    assert any("102/ordinary" in f for f in failures)
    assert any("candidate_rate" in f for f in failures)
    assert any("tactical_improvement_rate" in f for f in failures)
    assert any("composition_change_rate" in f for f in failures)


def test_unavailable_seed_not_reported_as_optimizer_success(tmp_path):
    rows = [example(101), {"army_id": 102, "army": "102", "case": "collection",
                          "status": "seed-unavailable", "reason": "No approved physical seed."},
            {"army_id": 103, "army": "103", "case": "curated", "status": "error", "reason": "Test exception"}]
    stats = summarize(rows)
    assert stats["passed"] == 1
    assert stats["seed_unavailable"] == 1
    assert stats["errors"] == 1
    failures = gates(rows)
    assert any("103/curated" in f for f in failures)
    report = write_report(rows, tmp_path, {"snapshot": "test", "profile": "smoke", "seed": 42}, failures)
    assert report["summary"]["collection"]["passed"] == 0
    assert report["summary"]["collection"]["seed_unavailable"] == 1
    assert "No approved physical seed" in (tmp_path / "optimizer-benchmark.md").read_text(encoding="utf-8")
    assert (tmp_path / "optimizer-benchmark.json").is_file()


def test_planned_denominator_and_seed_gates():
    rows = [
        example(101, seed=42, meaningful_tactical_improved=True, meaningfully_improved=True),
        example(101, seed=43, meaningful_tactical_improved=False, meaningfully_improved=False),
        {"army_id": 102, "army": "102", "case": "collection", "seed": 42,
         "status": "seed-unavailable", "seed_classification": "inventory-bound"},
    ]
    stats = summarize(rows)
    assert stats["coverage_rate"] == .6667
    assert stats["all_planned_candidate_rate"] == .6667
    assert stats["meaningful_tactical_improvement_rate"] == .5
    assert stats["all_planned_meaningful_tactical_improvement_rate"] == .3333
    assert stats["seed_classifications"] == {"inventory-bound": 1}
    assert any("seed 43 meaningful_tactical_improvement_rate" in f for f in gates(rows))


def test_inventory_feasibility_bound_is_conservative(snapshot):
    from types import SimpleNamespace
    from backend.edits import new_draft
    from backend.optimizer_benchmark import collection_feasibility

    draft = new_draft(snapshot, 103, include_defaults=False)
    empty = SimpleNamespace(profile_choices=lambda *args: (), usable=lambda *args: True)
    evidence = collection_feasibility(draft, snapshot, empty)
    assert evidence["classification"] == "inventory-bound"
    assert evidence["optimistic_points_upper_bound"] == 0
    # An abundant hypothetical inventory only removes a necessary-condition
    # obstruction; it must never be labelled proven feasible.
    army = snapshot.armies[103]
    choices = tuple(SimpleNamespace(model_id=str(i)) for i in range(100))
    abundant = SimpleNamespace(profile_choices=lambda *args: choices, usable=lambda *args: True)
    evidence = collection_feasibility(draft, snapshot, abundant)
    assert evidence["eligible_bodies"] == 100
    assert evidence["classification"] == "search-exhausted"
    assert evidence["optimistic_points_upper_bound"] >= 295


def test_reference_rosters_reproduce_authored_fixtures(snapshot):
    from backend.optimizer_benchmark import reference_source, reference_rosters
    from backend.rules import analyze
    from test_caledonia_army_roundtrip import GROUPS
    from test_steel_phalanx_army_roundtrip import prepare
    assert set(reference_rosters()) == {302, 702}
    cha = reference_source(snapshot, 302)
    assert analyze(cha, snapshot, complete=True).points == 300
    assert tuple(tuple(t.profile_id for t in cha.troopers if t.group == g) for g in (1, 2)) == GROUPS
    assert len(cha.teams) == 1
    sph = reference_source(snapshot, 702)
    authored = prepare(snapshot, "pair")
    assert [(t.group, t.profile_id) for t in sph.troopers] == [(t.group, t.profile_id) for t in authored.troopers]
    assert sph.teams == authored.teams
    assert analyze(sph, snapshot, complete=True).points == 293
