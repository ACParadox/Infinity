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
from .edits import new_draft, preview
from .generator import GenerationRequest, candidate_edit, generate, purchases, regular
from .missions import Missions
from .optimizer import OptimizationRequest, optimize, preserves_locks, signature
from .persistence import DraftStore
from .personal import Library
from .planning import Planning
from .models import Snapshot
from .rules import analyze, search_valid

PROJECT = Path(__file__).resolve().parents[1]
CASES = ("ordinary", "curated", "collection")
MISSIONS = ("all-comers", "supplies", "domination", "firefight")


class SeedUnavailable(ValueError):
    pass


def services(snapshot):
    store = DraftStore(":memory:")
    missions = Missions(snapshot)
    advisor = Advisor(snapshot, planning=Planning(missions, Library(store, snapshot, missions)))
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    return store, advisor, collection


def configured_source(snapshot, army_id, case, advisor, collection, seed):
    if case == "ordinary":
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
                raise SeedUnavailable("No selectable approved or explicitly enabled tentative/conditional audited Fireteam seed within 120 points.")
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
            raise SeedUnavailable("M6A could not construct a 295–300 point, 10-Order seed under this case's restrictions.")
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
            raise SeedUnavailable("Restricted seed has unresolved physical bodies.")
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
        require(c.quality.total <= previous, "Candidates are not ranked by descending quality.")
        previous = c.quality.total
        require(all(math.isfinite(v) for v in (c.quality.total, c.quality.tactical, c.quality.resilience,
                c.quality.mission, c.quality.collection, c.delta)), "Non-finite score.")
        require(abs(c.delta - (c.quality.total - result.baseline.total)) <= .002, "Incorrect baseline score delta.")
        expected_score = (request.tactical_weight * c.quality.tactical + request.resilience_weight * c.quality.resilience
            + request.mission_weight * c.quality.mission + request.collection_weight * c.quality.collection
            + c.quality.personal + .01 * checked.points)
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
                  for k in ("tactical", "resilience", "mission", "collection", "orders",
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


def run_case(snapshot, army_id, case, advisor, collection, *, profile="full", seed=42):
    row = {"army_id": army_id, "army": snapshot.armies[army_id].name, "case": case,
           "seed": seed, "profile": profile}
    t0 = perf_counter()
    try:
        source = configured_source(snapshot, army_id, case, advisor, collection, seed)
    except SeedUnavailable as exc:
        return {**row, "status": "seed-unavailable", "reason": str(exc), "setup_seconds": round(perf_counter()-t0, 3)}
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
            min_points=min(295, baseline.points) if profile == "smoke" else 295,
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
        return {**row, "status": "passed", "seconds": round(elapsed, 3),
                "request": request.model_dump(mode="json"), "mission": source.mission,
                "roster_verification": snapshot.armies[army_id].verification, "baseline_validation": baseline.status,
                "baseline_points": baseline.points, "baseline_orders": regular(baseline),
                "baseline_fireteams": len(source.teams), "baseline_quality": result.baseline.model_dump(mode="json"),
                "baseline_missing_bodies": result.baseline_collection.missing,
                "evaluated": result.evaluated, "neighborhoods": result.neighborhoods,
                "candidate_count": len(candidates), "best_delta": best["delta"] if best else None,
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
    def rate(key):
        return round(sum(bool(r[key]) for r in passed)/len(passed), 4) if passed else 0.
    deltas = [r["best_delta"] for r in passed if r["best_delta"] is not None]
    return {"cases": len(rows), "passed": len(passed),
            "errors": sum(r["status"] == "error" for r in rows),
            "seed_unavailable": sum(r["status"] == "seed-unavailable" for r in rows),
            "candidate_rate": rate("candidate_count"), "improvement_rate": rate("improved"),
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
    if ordinary:
        stats = summarize(ordinary)
        for key, minimum in (("candidate_rate", candidate_rate), ("tactical_improvement_rate", improvement_rate),
                             ("composition_change_rate", composition_rate)):
            if stats[key] < minimum:
                failures.append(f"Ordinary {key}: {stats[key]:.1%} below {minimum:.1%}")
    return failures


def write_report(rows, output, metadata, failures):
    output.mkdir(parents=True, exist_ok=True)
    stats = {case: summarize([r for r in rows if r["case"] == case])
             for case in CASES if any(r["case"] == case for r in rows)}
    document = {"metadata": metadata, "summary": stats, "gate_failures": failures, "rows": rows}
    (output / "optimizer-benchmark.json").write_text(json.dumps(document, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    lines = ["# M6C optimizer benchmark", "", f"Snapshot: {metadata['snapshot']} · Profile: {metadata['profile']} · Seed: {metadata['seed']}",
             "", "Timed optimizer calls exclude seed setup and independent validation. Scores are heuristic, not match outcomes.",
             "Seed-unavailable cases are not counted as optimizer successes or failures; coverage is reported separately.",
             "Same-budget tactical improvement requires a positive total and tactical/resilience/mission gain with at most five points difference from the source. Group-only changes do not count as purchase composition changes.",
             "", "| Case | Tested / planned | Errors | Seed unavailable | Candidates | Tactical improvement | Same-budget tactical improvement | Composition changed | Fireteams changed | Coordinated replacement | Median / p95 seconds |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for case, s in stats.items():
        runtime = f"{s['median_seconds']:.3f} / {s['p95_seconds']:.3f}" if s["median_seconds"] is not None else "—"
        lines.append(f"| {case} | {s['passed']}/{s['cases']} | {s['errors']} | {s['seed_unavailable']} | "
                     f"{s['candidate_rate']:.1%} | {s['tactical_improvement_rate']:.1%} | {s['same_budget_tactical_improvement_rate']:.1%} | "
                     f"{s['composition_change_rate']:.1%} | {s['fireteam_change_rate']:.1%} | {s['coordinated_replacement_rate']:.1%} | {runtime} |")
    lines += ["", "## Acceptance gates", "", *([f"- {f}" for f in failures] or ["- No configured gates failed."]),
              "", "## Per-army results", "", "| Army | Case | Status | Seconds | Candidates | Best delta | Tactical gain | Replaced composition |",
              "| --- | --- | --- | ---: | ---: | ---: | --- | --- |"]
    for r in rows:
        delta = r.get("best_delta")
        lines.append(f"| {r['army']} ({r['army_id']}) | {r['case']} | {r['status']} | {r.get('seconds', '—')} | "
                     f"{r.get('candidate_count', '—')} | {f'{delta:+.3f}' if delta is not None else '—'} | "
                     f"{r.get('tactical_improved', '—')} | {r.get('composition_changed', '—')} |")
    lines += ["", "## Seed failures and errors", "", *[f"- {r['army']} / {r['case']}: {r['reason']}" for r in rows if r["status"] != "passed"],
              "", "See JSON for individual alternatives, dimension deltas, stress outcomes and Army links."]
    (output / "optimizer-benchmark.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    return document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path(os.environ.get(
        "INFINITY_LIST_BUILDER_SNAPSHOT", PROJECT / ".snapshot/snapshot.json")))
    parser.add_argument("--output", type=Path, default=PROJECT / ".snapshot")
    parser.add_argument("--profile", choices=("smoke", "full"), default="full")
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    parser.add_argument("--armies", nargs="+", type=int)
    parser.add_argument("--seed", type=int, default=42)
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
    store, advisor, collection = services(snapshot)
    rows = []
    try:
        for army_id in ids:
            for case in dict.fromkeys(args.cases):
                row = run_case(snapshot, army_id, case, advisor, collection, profile=args.profile, seed=args.seed)
                rows.append(row)
                print(f"{army_id} {row['army']} / {case}: {row['status']} | "
                      f"{row.get('seconds', '—')}s | delta {row.get('best_delta', '—')}", flush=True)
    finally:
        store.close()
    failures = gates(rows, args.max_seconds, args.candidate_rate, args.improvement_rate, args.composition_rate)
    metadata = {"snapshot": snapshot.revision, "inventory": collection.revision, "profile": args.profile,
                "seed": args.seed, "python": platform.python_version(), "platform": platform.platform(),
                "armies": ids, "cases": list(dict.fromkeys(args.cases)),
                "thresholds": {"max_seconds": args.max_seconds, "candidate_rate": args.candidate_rate,
                               "tactical_improvement_rate": args.improvement_rate, "composition_change_rate": args.composition_rate}}
    document = write_report(rows, args.output, metadata, failures)
    print(json.dumps(document["summary"], indent=2), flush=True)
    print(f"Reports: {args.output / 'optimizer-benchmark.md'}")
    if any(r["status"] == "error" or (r["case"] == "ordinary" and r["status"] != "passed") for r in rows):
        return 1
    return int(args.strict and bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
