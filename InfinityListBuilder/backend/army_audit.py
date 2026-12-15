"""Generate reproducible representative Army-code checks for every registered army.

Run after the pinned snapshot importer. This tool creates candidate official
links and local round-trip evidence; it never claims a live ITS result.
"""
import argparse
import json
import os
from pathlib import Path

from .army_code import decode_army, encode_army, purchased_groups, wire_index
from .edits import new_draft, preview
from .models import Edit, Snapshot, Trooper
from .rules import analyze, search_valid

PROJECT = Path(__file__).resolve().parents[1]


def representative(snapshot, army_id, *, search_supported=False):
    army = snapshot.armies[army_id]
    index, packages = wire_index(army)
    compound = {p for members in packages.values() for p in members}
    # Use ordinary, standalone purchases for broad wire-format smoke tests.
    # Compound records get separate dedicated regression cases.
    from .expansion_purchases import DEPENDENCIES
    ordinary = [army.profiles[ids[0]] for key, ids in index.items()
                if key[1] != 0 and len(ids) == 1 and ids[0] not in compound
                and army.profiles[ids[0]].slots
                and not army.profiles[ids[0]].unresolved
                and army_id not in DEPENDENCIES.get(key[0], ())]
    draft = new_draft(snapshot, army_id, name=f"P4 ITS Audit {army_id}", include_defaults=False)

    def add(profile, group, before):
        troop = Trooper(id=f"audit:{len(draft.troopers)+1}", profile_id=profile.id, group=group)
        return preview(draft, Edit(expected_revision=draft.revision, put_troopers=(troop,)), snapshot, before)

    before = analyze(draft, snapshot)
    lieutenants = sorted((p for p in ordinary if p.orders.get("LIEUTENANT")),
                         key=lambda p: (abs(p.points - 25), p.swc, p.id))
    for profile in lieutenants:
        trial = add(profile, 1, before)
        if trial.accepted and (not search_supported or search_valid(trial.analysis, trial.proposed, snapshot)):
            draft, before = trial.proposed, trial.analysis
            break
    else:
        raise ValueError(f"No supported ordinary Lieutenant found for {army_id}.")
    # Aim at thirteen purchases across two groups, leaving some slot and SWC
    # flexibility. This is a legality sample, not a tactical recommendation.
    for group in (1,) * 7 + (2,) * 5:
        target = (300 - before.points) / max(1, 13 - before.slots)
        choices = sorted((p for p in ordinary if not p.orders.get("LIEUTENANT")
                          and p.points + before.points <= 300),
                         key=lambda p: (not bool(p.orders.get("REGULAR")),
                                        abs(p.points - target), p.swc, p.id))
        for profile in choices:
            trial = add(profile, group, before)
            if trial.accepted and (not search_supported or search_valid(trial.analysis, trial.proposed, snapshot)):
                draft, before = trial.proposed, trial.analysis
                break
    complete = analyze(draft, snapshot, complete=True)
    if any(d.severity == "error" for d in complete.diagnostics):
        raise ValueError("Representative roster invalid: " + "; ".join(d.message for d in complete.diagnostics
                                                                       if d.severity == "error"))
    if complete.slots < 2:
        raise ValueError(f"Representative roster lacks ordinary purchases for {army_id}.")
    return draft


def audit(snapshot):
    records = []
    for army_id, army in sorted(snapshot.armies.items()):
        row = {"army_id": army_id, "army": army.name, "slug": army.slug,
               "snapshot": snapshot.revision, "roster_verification": army.verification,
               "official_its": "pending", "official_evidence": None}
        try:
            draft = representative(snapshot, army_id)
            export = encode_army(draft, snapshot)
            restored = decode_army(export.url, snapshot)
            if encode_army(restored, snapshot).code != export.code:
                raise ValueError("Canonical candidate code changed on round trip.")
            row.update(export.model_dump(mode="json"), local_roundtrip="passed",
                       name=draft.name, groups=purchased_groups(draft, snapshot))
        except ValueError as exc:
            row.update(local_roundtrip="failed", error=str(exc))
        records.append(row)
    return records


def record_evidence(snapshot, records, supplied):
    """Record human-observed official ITS outcomes, never infer them from a code."""
    by_id = {r["army_id"]: r for r in records}
    seen = set()
    for evidence in supplied:
        army_id = evidence.get("army_id")
        if army_id not in by_id or army_id in seen:
            raise ValueError("Evidence must identify a unique registered army.")
        seen.add(army_id)
        row = by_id[army_id]
        if (row["local_roundtrip"] != "passed" or evidence.get("candidate_code") != row["code"]
                or evidence.get("snapshot") != row["snapshot"]):
            raise ValueError(f"Evidence for {army_id} does not match this candidate snapshot/code.")
        if evidence.get("result") not in {"passed", "failed"} or not all(
                isinstance(evidence.get(key), str) and evidence[key].strip()
                for key in ("checked_on", "army_version", "notes")):
            raise ValueError("Record the observed result, check date, Army version and notes.")
        returned = evidence.get("returned_code")
        if evidence["result"] == "passed" and not returned:
            raise ValueError("A passing check requires the code regenerated by official Army.")
        discrepancy = None
        if returned:
            try:
                restored = decode_army(returned, snapshot)
                expected = decode_army(row["code"], snapshot)
                from collections import Counter
                if (restored.army_id != army_id or restored.name != expected.name
                        or {g: Counter(p) for g, p in purchased_groups(restored, snapshot).items()}
                        != {g: Counter(p) for g, p in purchased_groups(expected, snapshot).items()}):
                    discrepancy = f"Official returned roster differs for {army_id}."
            except ValueError as exc:
                discrepancy = str(exc)
        row.update(official_its="user-reported-discrepancy" if discrepancy else "user-reported-" + evidence["result"],
                   official_evidence=evidence, official_discrepancy=discrepancy)


def write_report(records, output):
    output.mkdir(parents=True, exist_ok=True)
    (output / "army-its-audit.json").write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Representative official Army I.T.S. check queue", "",
             "Local round-trip results do not establish official I.T.S. acceptance. Open each candidate, "
             "compare purchases and totals, run I.T.S. Check, and regenerate the code in official Army.", "",
             "| Army | Points / SWC spent / slots | Local round trip | Official I.T.S. | Candidate |",
             "| --- | --- | --- | --- | --- |"]
    for row in records:
        totals = f"{row['points']} / {row['swc_spent']} / {row['slots']}" if "points" in row else "—"
        link = f"[Open official Army]({row['url']})" if "url" in row else row.get("error", "Unavailable")
        status = row["official_its"]
        if row.get("official_discrepancy"):
            status += " — returned code differs; see JSON"
        lines.append(f"| {row['army']} ({row['army_id']}) | {totals} | {row['local_roundtrip']} | {status} | {link} |")
    (output / "army-its-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path(os.environ.get(
        "INFINITY_LIST_BUILDER_SNAPSHOT", PROJECT / ".snapshot" / "snapshot.json")))
    parser.add_argument("--output", type=Path, default=PROJECT / ".snapshot")
    parser.add_argument("--evidence", type=Path, help="Optional JSON array of observed official results")
    args = parser.parse_args()
    snapshot = Snapshot.model_validate_json(args.snapshot.read_bytes())
    rows = audit(snapshot)
    if args.evidence:
        record_evidence(snapshot, rows, json.loads(args.evidence.read_text(encoding="utf-8")))
    write_report(rows, args.output)
    local = sum(row["local_roundtrip"] == "passed" for row in rows)
    print(f"{local}/{len(rows)} local Army-code round trips passed. Official results are recorded separately.")
    print(args.output / "army-its-audit.md")
    if local != len(rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
