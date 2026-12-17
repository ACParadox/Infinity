"""Reproducible M6C runtime and quality benchmark on the pinned snapshot.

No live Army or external service calls; uses an isolated in-memory personal
library and the committed inventory. Reports seed failures separately from
optimizer failures. Run as python -m backend.optimizer_benchmark.
"""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import platform
from statistics import median
from time import perf_counter

from .advisor import Advisor
from .army_audit import representative
from .army_code import decode_army, encode_army, purchased_groups
from .collection import CollectionEngine
from .combat import MODEL_VERSION as COMBAT_MODEL_VERSION
from .opponent import MODEL_VERSION as OPPONENT_MODEL_VERSION
from .order_economy import MODEL_VERSION as ORDER_MODEL_VERSION
from .fireteam_tactics import MODEL_VERSION as FIRETEAM_MODEL_VERSION
from .edits import new_draft, preview
from .generator import GenerationRequest, candidate_edit, generate, purchases, regular
from .missions import Missions
from .optimizer import OptimizationRequest, optimize, preserves_locks, signature, meaningful_gain
from .persistence import DraftStore
from .personal import Library
from .planning import Planning
from .models import Snapshot, Edit, Trooper, Fireteam
from .rules import analyze, search_valid

PROJECT = Path(__file__).resolve().parents[1]
CASES = ("ordinary", "curated", "collection", "strong", "reference", "manual")
DEFAULT_CASES = ("ordinary", "curated", "collection", "strong", "reference")
REFERENCE_SEEDS = PROJECT / "data/optimizer-reference-seeds.json"
MISSIONS = ("all-comers", "supplies", "domination", "firefight")


class SeedUnavailable(ValueError):
    def __init__(self, message, *, classification="search-exhausted", evidence=None):
        super().__init__(message)
        self.classification = classification
        self.evidence = evidence or {}


def collection_feasibility(draft, snapshot, collection, min_points=295):
    """Necessary conditions only. Deliberately overestimate feasible points.

    Each purchased profile needs its own physical body. Count each eligible
    instance once, at its most expensive compatible profile, ignoring all
    AVA, SWC, ancillary, group and package restrictions. This is an upper
    bound, not an exact feasibility solver.
    """
    army = snapshot.armies[draft.army_id]
    preferences = draft.collection
    maximum = {}
    lieutenant = set()
    for p in army.profiles.values():
        if p.unresolved:
            continue
        for choice in collection.profile_choices(p.id, any(k.startswith("local/") for k in preferences.local_approvals)):
            if collection.usable(choice, preferences):
                maximum[choice.model_id] = max(maximum.get(choice.model_id, 0), p.points)
                if p.slots and p.orders.get("LIEUTENANT"):
                    lieutenant.add(choice.model_id)
    bound = sum(maximum.values())
    return {"eligible_bodies": len(maximum), "eligible_lieutenant_bodies": len(lieutenant),
            "optimistic_points_upper_bound": bound, "minimum_points": min_points,
            "classification": "inventory-bound" if not lieutenant or bound < min_points else "search-exhausted"}



def services(snapshot):
    store = DraftStore(":memory:")
    missions = Missions(snapshot)
    advisor = Advisor(snapshot, planning=Planning(missions, Library(store, snapshot, missions)))
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    return store, advisor, collection


def reference_rosters():
    return {r["army_id"]: r for r in json.loads(REFERENCE_SEEDS.read_text(encoding="utf-8"))["rosters"]}


def reference_source(snapshot, army_id):
    raw = reference_rosters()[army_id]
    draft = new_draft(snapshot, army_id, name=raw["name"], include_defaults=False)
    troops = tuple(Trooper(id=f"g{group}-{index}", group=group, profile_id=profile)
                   for group, members in enumerate(raw["groups"], 1)
                   for index, profile in enumerate(members, 1))
    trial = preview(draft, Edit(expected_revision=draft.revision, put_troopers=troops,
                    put_teams=tuple(Fireteam.model_validate(t) for t in raw["teams"])), snapshot)
    checked = analyze(trial.proposed, snapshot, complete=True)
    if not trial.accepted or not search_valid(checked, trial.proposed, snapshot, complete=True) or checked.points != raw["points"]:
        raise ValueError("Committed reference roster failed exact validation.")
    return trial.proposed


def configured_source(snapshot, army_id, case, advisor, collection, seed, manual=None):
    if case == "strong":
        # Optimize a curated source once, then use the result as a second-pass
        # challenge. This is a strong heuristic seed, not expert endorsement.
        initial = configured_source(snapshot, army_id, "curated", advisor, collection, seed)
        result = optimize(initial, OptimizationRequest(expected_revision=initial.revision,
            expected_inventory_revision=collection.revision, allow_tentative=True,
            min_gain=0, count=1, neighborhoods=12, refill_attempts=3, seed=(seed + 104729) % 2147483648),
            snapshot, collection, advisor)
        return result.candidates[0].draft if result.candidates else initial
    if case == "manual":
        if not manual or army_id not in manual:
            raise SeedUnavailable("No user-supplied manually curated seed for this army.", classification="not-supplied")
        draft = manual[army_id]
        checked = analyze(draft, snapshot, complete=True)
        if not search_valid(checked, draft, snapshot, complete=True) or not 295 <= checked.points <= 300 or regular(checked) < 10:
            raise ValueError("Manual seed fails supported local rules or the 295–300 point / 10-Order floor.")
        return draft

    if case == "reference":
        draft = reference_source(snapshot, army_id)
    elif case == "ordinary":
        draft = representative(snapshot, army_id, search_supported=True)
    else:
        draft = new_draft(snapshot, army_id, name=f"Optimizer benchmark {army_id} {case}", include_defaults=False)
        if case == "curated":
            # Seed a real approved, audited Fireteam rather than letting a
            # roster of independent troopers stand in for a linked-list test.
            pool = [p for p in purchases(snapshot, snapshot.armies[army_id], allow_tentative=True)
                    if p.curated and p.formation.choices and p.points <= 120]
            pool.sort(key=lambda p: (any(snapshot.armies[army_id].profiles[k].orders.get("LIEUTENANT")
                                        for k in p.profiles), -sum(p.formation.levels.values()), p.points))
            for purchase in pool:
                try:
                    trial = preview(draft, candidate_edit(draft, purchase, 1, snapshot), snapshot)
                except ValueError:
                    continue
                if trial.accepted and search_valid(trial.analysis, trial.proposed, snapshot) and trial.proposed.teams:
                    draft = trial.proposed
                    break
            else:
                raise SeedUnavailable("No selectable approved or explicitly enabled tentative/conditional audited Fireteam seed within 120 points.", classification="catalog-seed-unavailable")
        elif case == "collection":
            draft = draft.model_copy(update={"collection": draft.collection.model_copy(
                update={"mode": "approved-proxy", "inventory_revision": collection.revision})})
        else:
            raise ValueError(f"Unknown benchmark case {case}.")
        request = GenerationRequest(expected_revision=draft.revision,
            expected_inventory_revision=collection.revision, points=300, min_points=295,
            min_orders=10, count=1, attempts=4, seed=seed, allow_tentative=True)
        generated = generate(draft, request, snapshot, collection)
        if not generated.candidates:
            evidence = collection_feasibility(draft, snapshot, collection) if case == "collection" else {}
            classification = evidence.get("classification", "search-exhausted")
            reason = ("Inventory upper bound rules out the requested seed." if classification == "inventory-bound" else
                      "Bounded generation did not find a 295–300 point, 10-Order seed; feasibility is unknown.")
            raise SeedUnavailable(reason, classification=classification, evidence=evidence)
        draft = generated.candidates[0].draft
    mission_id = MISSIONS[army_id % len(MISSIONS)]
    mission = advisor.planning.missions.missions[mission_id]
    draft = draft.model_copy(update={"mission": mission.id, "mission_revision": mission.revision})
    # Preserve one actual source purchase in addition to the default LT lock.
    # For linked seeds, prefer an independent trooper so the attack team
    # remains eligible for coordinated replacement.
    linked = {k for t in draft.teams for k in t.member_ids}
    army = snapshot.armies[army_id]
    eligible = sorted((t for t in draft.troopers if t.id not in linked and not t.parent_id
                       and not army.profiles[t.profile_id].orders.get("LIEUTENANT")),
                      key=lambda t: (army.profiles[t.profile_id].points, t.id))
    if eligible:
        chosen = eligible[0].id
        draft = draft.model_copy(update={"troopers": tuple(
            t.model_copy(update={"locked": True}) if t.id == chosen else t for t in draft.troopers)})
    report = collection.assess(draft)
    draft = collection.persist(draft, report)
    if case == "collection":
        if report.summary.missing:
            raise ValueError("Restricted generated seed has unresolved physical bodies.")
        body = next((i.body.id for i in report.items if i.choice and i.body.trooper_id not in linked), None)
        if body:
            assignments = dict(draft.collection.assignments)
            assignments[body] = assignments[body].model_copy(update={"locked": True})
            draft = draft.model_copy(update={"collection": draft.collection.model_copy(
                update={"assignments": assignments})})
    return draft


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def validate_result(source, result, request, snapshot, collection, before_json):
    require(source.model_dump_json() == before_json, "Optimizer mutated the source list.")
    original = analyze(source, snapshot, complete=True)
    require(result.baseline_analysis == original, "Baseline analysis does not match independent rules validation.")
    require(result.baseline_collection == collection.assess(source).summary, "Baseline collection does not match.")
    require(len(result.candidates) <= request.count, "Returned too many candidates.")
    require(result.neighborhoods <= request.neighborhoods, "Exceeded neighborhood limit.")
    seen = {signature(source)}
    previous = math.inf
    for c in result.candidates:
        d = c.draft
        checked = analyze(d, snapshot, complete=True)
        require(search_valid(checked, d, snapshot, complete=True) and checked == c.analysis, "Candidate is not locally legal or reported analysis differs.")
        require(request.min_points <= checked.points <= request.points, "Points constraint violated.")
        require(checked.swc_spent - checked.swc_bonus <= request.swc, "SWC constraint violated.")
        require(regular(checked) >= request.min_orders, "Order target violated.")
        require(d.army_id == source.army_id and d.snapshot_revision == source.snapshot_revision, "Army/snapshot changed.")
        require(d.mission == source.mission and d.mission_revision == source.mission_revision, "Mission changed.")
        require(d.collection.mode == source.collection.mode and d.collection.local_approvals == source.collection.local_approvals,
                "Collection mode or approvals changed.")
        require(preserves_locks(source, d, snapshot, request.keep_lieutenant), "Protected component changed.")
        require(not c.impact.protected_losses, "Protected tactical capability lost.")
        actual = collection.assess(d)
        require(actual.summary.missing == c.collection.missing and actual.summary.exact == c.collection.exact
                and actual.summary.proxies == c.collection.proxies and actual.summary.conditional == c.collection.conditional,
                "Physical model totals do not reproduce.")
        assigned = [i.choice.model_id for i in actual.items if i.choice]
        require(len(assigned) == len(set(assigned)), "Physical miniature assigned twice.")
        require(d.collection.mode == "unrestricted" or actual.summary.missing == 0, "Restricted collection has missing bodies.")
        require(not any(i.locked and not i.choice for i in actual.items), "Locked physical assignment invalid.")
        require(signature(d) not in seen, "Duplicate or unchanged alternative.")
        seen.add(signature(d))
        require(request.include_tradeoffs or meaningful_gain(c.delta, request.min_gain), "Below-threshold candidate returned without opt-in.")
        require(c.quality.total <= previous, "Candidates are not ranked by descending quality.")
        previous = c.quality.total
        require(all(math.isfinite(v) for v in (c.quality.total, c.quality.tactical, c.quality.resilience,
                c.quality.mission, c.quality.collection, c.delta)), "Non-finite score.")
        require(abs(c.delta - (c.quality.total - result.baseline.total)) <= .002, "Incorrect baseline score delta.")
        expected_score = (request.tactical_weight * c.quality.tactical + request.resilience_weight * c.quality.resilience
            + request.mission_weight * c.quality.mission + request.collection_weight * c.quality.collection
            + request.opponent_weight * c.quality.opponent_quality + c.quality.personal + .01 * checked.points)
        require(abs(c.quality.total - expected_score) <= .02, "Weighted score does not reconcile.")
        require(c.quality.orders == regular(checked), "Reported regular Orders differ from rules engine.")
        restored = decode_army(c.army.code, snapshot)
        require(restored.army_id == d.army_id, "Army-code round trip changed army.")
        require({g: Counter(p) for g, p in purchased_groups(restored, snapshot).items()} ==
                {g: Counter(p) for g, p in purchased_groups(d, snapshot).items()}, "Army-code round trip changed purchases.")
        require(encode_army(restored, snapshot).code == c.army.code, "Army-code round trip is not canonical.")
        require(bool(c.changes), "Missing coordinated-change explanation.")


def profile_counts(draft):
    return Counter(t.profile_id for t in draft.troopers)


def candidate_metrics(source, result, candidate):
    before, after = result.baseline, candidate.quality
    left, right = profile_counts(source), profile_counts(candidate.draft)
    removed, added = sum((left-right).values()), sum((right-left).values())
    dimensions = {k: round(getattr(after, k)-getattr(before, k), 3)
                  for k in ("tactical", "combat", "order_economy", "fireteam_quality", "opponent_quality", "resilience", "mission", "collection", "orders",
                            "attack_routes", "scoring_routes", "specialists", "objectives_covered")}
    # A points-only increase, or a proxy-only increase, is not evidence
    # that the optimizer actually improved tactical play.
    tactical_gain = any(dimensions[k] > 0 for k in ("tactical", "resilience", "mission"))
    point_delta = candidate.analysis.points - result.baseline_analysis.points
    def formations(draft):
        profiles = {t.id: t.profile_id for t in draft.troopers}
        return Counter((t.family_id, t.formation, tuple(sorted(profiles[k] for k in t.member_ids)))
                       for t in draft.teams)
    return {"name": candidate.draft.name, "neighborhood": candidate.neighborhood,
            "score": after.total, "delta": candidate.delta, "dimension_deltas": dimensions,
            "tactical_gain": tactical_gain, "points": candidate.analysis.points, "point_delta": point_delta,
            "same_budget_tactical_gain": tactical_gain and abs(point_delta) <= 5,
            "fireteam_changed": formations(source) != formations(candidate.draft),
            "net_swc": str(candidate.analysis.swc_spent-candidate.analysis.swc_bonus),
            "removed_profiles": removed, "added_profiles": added, "composition_changed": bool(removed or added),
            "coordinated_replacement": removed >= 2 and added >= 2,
            "fireteam_count": len(candidate.draft.teams),
            "missing_bodies": candidate.collection.missing, "exact_bodies": candidate.collection.exact,
            "validation_status": candidate.analysis.status,
            "validation_diagnostics": [d.model_dump(mode="json") for d in candidate.analysis.diagnostics],
            "quality": after.model_dump(mode="json"), "changes": list(candidate.changes),
            "army_code": candidate.army.code, "army_url": candidate.army.url}


def run_case(snapshot, army_id, case, advisor, collection, *, profile="full", seed=42, min_gain=5, manual=None):
    row = {"army_id": army_id, "army": snapshot.armies[army_id].name, "case": case,
           "seed": seed, "profile": profile}
    t0 = perf_counter()
    try:
        source = configured_source(snapshot, army_id, case, advisor, collection, seed, manual)
    except SeedUnavailable as exc:
        return {**row, "status": "seed-unavailable", "reason": str(exc), "seed_classification": exc.classification, "feasibility": exc.evidence, "setup_seconds": round(perf_counter()-t0, 3)}
    except Exception as exc:
        return {**row, "status": "error", "reason": f"Seed: {type(exc).__name__}: {exc}",
                "setup_seconds": round(perf_counter()-t0, 3)}
    row["setup_seconds"] = round(perf_counter()-t0, 3)
    start = perf_counter()
    try:
        baseline = analyze(source, snapshot, complete=True)
        # Smoke deliberately preserves the input's achieved floor, so an
        # underfilled audit roster can still exercise Group moves. Full
        # measures the normal production targets without silently relaxing.
        request = OptimizationRequest(expected_revision=source.revision,
            expected_inventory_revision=collection.revision, seed=seed, allow_tentative=True,
            min_gain=min_gain, include_tradeoffs=True,
            min_points=min(295, baseline.points) if profile == "smoke" or case == "reference" else 295,
            min_orders=min(10, regular(baseline)) if profile == "smoke" else 10,
            neighborhoods=2 if profile == "smoke" else 8,
            refill_attempts=1 if profile == "smoke" else 2,
            count=3 if profile == "smoke" else 4)
        original = source.model_dump_json()
        start = perf_counter()
        result = optimize(source, request, snapshot, collection, advisor)
        elapsed = perf_counter()-start
        validate_result(source, result, request, snapshot, collection, original)
        candidates = [candidate_metrics(source, result, c) for c in result.candidates]
        best = candidates[0] if candidates else None
        recommended = [c for c in candidates if meaningful_gain(c["delta"], min_gain)]
        return {**row, "status": "passed", "seconds": round(elapsed, 3),
                "request": request.model_dump(mode="json"), "mission": source.mission,
                "roster_verification": snapshot.armies[army_id].verification, "baseline_validation": baseline.status,
                "baseline_points": baseline.points, "baseline_orders": regular(baseline),
                "baseline_fireteams": len(source.teams),
                "seed_source": reference_rosters()[army_id]["source"] if case == "reference" else source.name, "baseline_quality": result.baseline.model_dump(mode="json"),
                "baseline_missing_bodies": result.baseline_collection.missing,
                "evaluated": result.evaluated, "neighborhoods": result.neighborhoods,
                "candidate_count": len(candidates), "best_delta": result.best_observed_delta,
                "meaningful_count": len(recommended), "eligible_count": result.eligible_count,
                "below_threshold_count": result.below_threshold_count,
                "meaningfully_improved": bool(recommended),
                "meaningful_tactical_improved": any(c["tactical_gain"] for c in recommended),
                "combat_improved": any(c["delta"] > .01 and c["dimension_deltas"]["combat"] > .001 for c in candidates),
                "economy_improved": any(c["delta"] > .01 and c["dimension_deltas"]["order_economy"] > .001 for c in candidates),
                "fireteam_improved": any(c["delta"] > .01 and c["dimension_deltas"]["fireteam_quality"] > .001 for c in candidates),
                "meaningful_same_budget_tactical_improved": any(c["same_budget_tactical_gain"] for c in recommended),
                "improved": any(c["delta"] > .01 for c in candidates),
                "tactical_improved": any(c["delta"] > .01 and c["tactical_gain"] for c in candidates),
                "same_budget_tactical_improved": any(c["delta"] > .01 and c["same_budget_tactical_gain"] for c in candidates),
                "fireteam_changed": any(c["fireteam_changed"] for c in candidates),
                "composition_changed": any(c["composition_changed"] for c in candidates),
                "coordinated_replacement": any(c["coordinated_replacement"] for c in candidates),
                "candidates": candidates, "messages": list(result.messages)}
    except Exception as exc:
        return {**row, "status": "error", "seconds": round(perf_counter()-start, 3),
                "reason": f"{type(exc).__name__}: {exc}"}


def percentile95(values):
    return sorted(values)[max(0, math.ceil(.95 * len(values))-1)] if values else None


def summarize(rows):
    passed = [r for r in rows if r["status"] == "passed"]
    elapsed = [r["seconds"] for r in passed]
    def rate(key, planned=False):
        denominator = len(rows) if planned else len(passed)
        return round(sum(bool(r.get(key)) for r in passed)/denominator, 4) if denominator else 0.
    deltas = [r["best_delta"] for r in passed if r["best_delta"] is not None]
    return {"cases": len(rows), "passed": len(passed),
            "errors": sum(r["status"] == "error" for r in rows),
            "seed_unavailable": sum(r["status"] == "seed-unavailable" for r in rows),
            "candidate_rate": rate("candidate_count"), "improvement_rate": rate("improved"),
            "coverage_rate": round(len(passed)/len(rows), 4) if rows else 0.,
            "all_planned_candidate_rate": rate("candidate_count", True),
            "all_planned_tactical_improvement_rate": rate("tactical_improved", True),
            "meaningful_improvement_rate": rate("meaningfully_improved"),
            "combat_improvement_rate": rate("combat_improved"),
            "economy_improvement_rate": rate("economy_improved"),
            "fireteam_improvement_rate": rate("fireteam_improved"),
            "all_planned_fireteam_improvement_rate": rate("fireteam_improved", True),
            "all_planned_economy_improvement_rate": rate("economy_improved", True),
            "all_planned_combat_improvement_rate": rate("combat_improved", True),
            "meaningful_tactical_improvement_rate": rate("meaningful_tactical_improved"),
            "all_planned_meaningful_tactical_improvement_rate": rate("meaningful_tactical_improved", True),
            "meaningful_same_budget_tactical_improvement_rate": rate("meaningful_same_budget_tactical_improved"),
            "seed_classifications": dict(Counter(r.get("seed_classification", "unspecified") for r in rows if r["status"] == "seed-unavailable")),
            "tactical_improvement_rate": rate("tactical_improved"),
            "same_budget_tactical_improvement_rate": rate("same_budget_tactical_improved"),
            "fireteam_change_rate": rate("fireteam_changed"), "composition_change_rate": rate("composition_changed"),
            "coordinated_replacement_rate": rate("coordinated_replacement"),
            "median_best_delta": median(deltas) if deltas else None,
            "median_seconds": median(elapsed) if elapsed else None, "p95_seconds": percentile95(elapsed),
            "max_seconds": max(elapsed) if elapsed else None}


def gates(rows, max_seconds=30., candidate_rate=.90, improvement_rate=.50, composition_rate=.50):
    """Provisional acceptance targets, measured against ordinary all-army cases."""
    ordinary = [r for r in rows if r["case"] == "ordinary"]
    failures = [f'{r["army_id"]}/{r["case"]}: {r.get("reason", "error")}' for r in rows if r["status"] == "error"]
    if any(r["status"] != "passed" for r in ordinary):
        failures.append("Every ordinary seed must be constructed and tested.")
    for r in rows:
        if r["status"] == "passed" and r["seconds"] > max_seconds:
            failures.append(f'{r["army_id"]}/{r["case"]}: {r["seconds"]:.3f}s exceeds {max_seconds}s')
    # Every seed must meet ordinary quality floors independently, not merely
    # on average. A strong seed need not have any further improvement.
    for seed in sorted({r.get("seed", 42) for r in ordinary}):
        stats = summarize([r for r in ordinary if r.get("seed", 42) == seed])
        for key, minimum in (("candidate_rate", candidate_rate), ("tactical_improvement_rate", improvement_rate),
                             ("composition_change_rate", composition_rate)):
            if stats[key] < minimum:
                failures.append(f"Ordinary seed {seed} {key}: {stats[key]:.1%} below {minimum:.1%}")
        if any("meaningful_tactical_improved" in r for r in ordinary):
            if stats["meaningful_tactical_improvement_rate"] < improvement_rate:
                failures.append(f"Ordinary seed {seed} meaningful_tactical_improvement_rate: "
                                f"{stats['meaningful_tactical_improvement_rate']:.1%} below {improvement_rate:.1%}")
    for case in ("curated", "strong", "reference"):
        if any(r["case"] == case and r["status"] != "passed" for r in rows):
            failures.append(f"Every {case} seed must be constructed and tested.")
    return failures


def write_report(rows, output, metadata, failures):
    output.mkdir(parents=True, exist_ok=True)
    stats = {case: summarize([r for r in rows if r["case"] == case])
             for case in CASES if any(r["case"] == case for r in rows)}
    by_seed = {str(seed): {case: summarize([r for r in rows if r["case"] == case and r.get("seed", 42) == seed])
                            for case in stats if any(r["case"] == case and r.get("seed", 42) == seed for r in rows)}
               for seed in sorted({r.get("seed", 42) for r in rows})}
    document = {"metadata": metadata, "summary": stats, "by_seed": by_seed, "gate_failures": failures, "rows": rows}
    (output / "optimizer-benchmark.json").write_text(json.dumps(document, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    lines = ["# M6C optimizer benchmark", "", f"Snapshot: {metadata['snapshot']} · Profile: {metadata['profile']} · Seeds: {metadata.get('seeds', [metadata.get('seed', 42)])}",
             "", "Timed optimizer calls exclude seed setup and independent validation. Scores are heuristic, not match outcomes.",
             "Seed-unavailable cases are excluded from tested-case rates and included in all-planned denominators. Inventory-bound means a necessary condition failed; search-exhausted does not establish infeasibility.",
             f"Combat model: {metadata.get('combat_model', COMBAT_MODEL_VERSION)}.",
             f"Meaningful gain threshold: {metadata.get('min_gain', 5):g} weighted score points (strictly positive). Comparison-only candidates are intentionally enabled for benchmarking.",
             "Same-budget tactical improvement requires a positive total and tactical/resilience/mission gain with at most five points difference from the source. Group-only changes do not count as purchase composition changes.",
             "", "| Case | Tested / planned | Errors | Seed unavailable | Candidates | Tactical improvement | Same-budget tactical improvement | Composition changed | Fireteams changed | Coordinated replacement | Median / p95 seconds |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for case, s in stats.items():
        runtime = f"{s['median_seconds']:.3f} / {s['p95_seconds']:.3f}" if s["median_seconds"] is not None else "—"
        lines.append(f"| {case} | {s['passed']}/{s['cases']} | {s['errors']} | {s['seed_unavailable']} | "
                     f"{s['candidate_rate']:.1%} | {s['tactical_improvement_rate']:.1%} | {s['same_budget_tactical_improvement_rate']:.1%} | "
                     f"{s['composition_change_rate']:.1%} | {s['fireteam_change_rate']:.1%} | {s['coordinated_replacement_rate']:.1%} | {runtime} |")
    lines += ["", "## Meaningful gains and coverage", "",
              "| Case | Coverage | Candidate rate (all planned) | Tactical gain (all planned) | Meaningful tactical gain (tested) | Meaningful tactical gain (all planned) | Meaningful same-budget gain (tested) |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for case, s in stats.items():
        lines.append(f"| {case} | {s['coverage_rate']:.1%} | {s['all_planned_candidate_rate']:.1%} | "
                     f"{s['all_planned_tactical_improvement_rate']:.1%} | {s['meaningful_tactical_improvement_rate']:.1%} | "
                     f"{s['all_planned_meaningful_tactical_improvement_rate']:.1%} | {s['meaningful_same_budget_tactical_improvement_rate']:.1%} |")
    lines += ["", "## M7A combat contribution", "", "| Case | Combat score gain (tested) | Combat score gain (all planned) |", "| --- | ---: | ---: |"]
    for case, s in stats.items():
        lines.append(f"| {case} | {s['combat_improvement_rate']:.1%} | {s['all_planned_combat_improvement_rate']:.1%} |")
    lines += ["", "## M7B Order economy", "", "| Case | Economy gain (tested) | Economy gain (all planned) |", "| --- | ---: | ---: |"]
    for case, s in stats.items():
        lines.append(f"| {case} | {s['economy_improvement_rate']:.1%} | {s['all_planned_economy_improvement_rate']:.1%} |")
    lines += ["", "## M7C Fireteam structural quality", "", "| Case | Structural gain (tested) | Structural gain (all planned) |", "| --- | ---: | ---: |"]
    for case, s in stats.items():
        lines.append(f"| {case} | {s['fireteam_improvement_rate']:.1%} | {s['all_planned_fireteam_improvement_rate']:.1%} |")
    lines += ["", "## Per-seed stability", "", "| Seed | Case | Tested / planned | Meaningful tactical gain (tested) | Median best delta |",
              "| ---: | --- | ---: | ---: | ---: |"]
    for seed, cases in by_seed.items():
        for case, s in cases.items():
            lines.append(f"| {seed} | {case} | {s['passed']}/{s['cases']} | {s['meaningful_tactical_improvement_rate']:.1%} | {s['median_best_delta']} |")
    lines += ["", "## Acceptance gates", "", *([f"- {f}" for f in failures] or ["- No configured gates failed."]),
              "", "## Per-army results", "", "| Army | Case | Seed | Status | Seconds | Candidates | Best delta | Meaningful | Tactical gain | Replaced composition |",
              "| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |"]
    for r in rows:
        delta = r.get("best_delta")
        lines.append(f"| {r['army']} ({r['army_id']}) | {r['case']} | {r.get('seed', 42)} | {r['status']} | {r.get('seconds', '—')} | "
                     f"{r.get('candidate_count', '—')} | {f'{delta:+.3f}' if delta is not None else '—'} | "
                     f"{r.get('meaningful_count', '—')} | {r.get('tactical_improved', '—')} | {r.get('composition_changed', '—')} |")
    lines += ["", "## Seed failures and errors", "", *[f"- {r['army']} / {r['case']} / seed {r.get('seed', 42)}: {r['reason']} ({r.get('seed_classification', r['status'])}; {r.get('feasibility', {})})" for r in rows if r["status"] != "passed"],
              "", "See JSON for individual alternatives, dimension deltas, stress outcomes and Army links."]
    (output / "optimizer-benchmark.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    return document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path(os.environ.get(
        "INFINITY_LIST_BUILDER_SNAPSHOT", PROJECT / ".snapshot/snapshot.json")))
    parser.add_argument("--output", type=Path, default=PROJECT / ".snapshot")
    parser.add_argument("--profile", choices=("smoke", "full"), default="full")
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(DEFAULT_CASES))
    parser.add_argument("--armies", nargs="+", type=int)
    seed_options = parser.add_mutually_exclusive_group()
    seed_options.add_argument("--seed", type=int)
    seed_options.add_argument("--seeds", nargs="+", type=int)
    parser.add_argument("--min-gain", type=float, default=5.)
    parser.add_argument("--manual-seeds", type=Path, help="JSON array of native ArmyList or portable list exports, at most one per army; preserves Fireteams.")
    parser.add_argument("--max-seconds", type=float, default=30.)
    parser.add_argument("--candidate-rate", type=float, default=.90)
    parser.add_argument("--improvement-rate", type=float, default=.50)
    parser.add_argument("--composition-rate", type=float, default=.50)
    parser.add_argument("--strict", action="store_true", help="Exit nonzero for provisional performance/quality gates too.")
    args = parser.parse_args()
    snapshot = Snapshot.model_validate_json(args.snapshot.read_bytes())
    ids = sorted(set(args.armies or snapshot.armies))
    if set(ids) - snapshot.armies.keys():
        parser.error("Unknown army ID.")
    if not args.armies and len(ids) != 45:
        parser.error(f"Expected 45 registered armies, found {len(ids)}; rebuild the pinned snapshot.")
    if args.max_seconds <= 0 or any(not 0 <= n <= 1 for n in (args.candidate_rate, args.improvement_rate, args.composition_rate)):
        parser.error("Timing threshold must be positive and rates must be between 0 and 1.")
    seeds = list(dict.fromkeys(args.seeds or ([args.seed] if args.seed is not None else ([42] if args.profile == "smoke" else [42, 43, 44]))))
    if any(not 0 <= seed <= 2147483647 for seed in seeds) or not math.isfinite(args.min_gain) or not 0 <= args.min_gain <= 1000:
        parser.error("Invalid seed or minimum gain.")
    manual = {}
    if args.manual_seeds:
        from .models import ArmyList
        for raw in json.loads(args.manual_seeds.read_text(encoding="utf-8")):
            draft = ArmyList.model_validate(raw.get("draft", raw))
            if draft.army_id in manual:
                parser.error("Only one manual seed per army is supported.")
            manual[draft.army_id] = draft
        if "manual" not in args.cases:
            args.cases.append("manual")
    if "manual" in args.cases and not manual:
        parser.error("Manual case requires --manual-seeds.")
    store, advisor, collection = services(snapshot)
    rows = []
    references = reference_rosters() if "reference" in args.cases else {}
    try:
        for seed in seeds:
            for army_id in ids:
                for case in dict.fromkeys(args.cases):
                    if case == "reference" and army_id not in references:
                        continue
                    if case == "manual" and army_id not in manual:
                        continue
                    row = run_case(snapshot, army_id, case, advisor, collection, profile=args.profile, seed=seed,
                                   min_gain=args.min_gain, manual=manual)
                    rows.append(row)
                    print(f"{army_id} {row['army']} / {case} / seed {seed}: {row['status']} | "
                          f"{row.get('seconds', '—')}s | delta {row.get('best_delta', '—')}", flush=True)
    finally:
        store.close()
    failures = gates(rows, args.max_seconds, args.candidate_rate, args.improvement_rate, args.composition_rate)
    metadata = {"snapshot": snapshot.revision, "inventory": collection.revision, "profile": args.profile,
                "seed": seeds[0], "seeds": seeds, "min_gain": args.min_gain, "combat_model": COMBAT_MODEL_VERSION, "order_model": ORDER_MODEL_VERSION, "fireteam_model": FIRETEAM_MODEL_VERSION, "opponent_model": OPPONENT_MODEL_VERSION, "python": platform.python_version(), "platform": platform.platform(),
                "armies": ids, "cases": list(dict.fromkeys(args.cases)),
                "thresholds": {"max_seconds": args.max_seconds, "candidate_rate": args.candidate_rate,
                               "tactical_improvement_rate": args.improvement_rate, "composition_change_rate": args.composition_rate}}
    document = write_report(rows, args.output, metadata, failures)
    print(json.dumps(document["summary"], indent=2), flush=True)
    print(f"Reports: {args.output / 'optimizer-benchmark.md'}")
    if any(r["status"] == "error" or (r["case"] in {"ordinary", "curated", "strong", "reference"} and r["status"] != "passed") for r in rows):
        return 1
    return int(args.strict and bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
