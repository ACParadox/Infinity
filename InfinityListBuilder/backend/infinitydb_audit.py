"""Cross-check representative rosters against InfinityDB's read-only reference API.

This does not run Corvus Belli's official I.T.S. Check and never changes official
evidence, the pinned snapshot, or roster data.
"""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from .army_audit import audit
from .models import Snapshot

PROJECT = Path(__file__).resolve().parents[1]
ORIGIN = "https://infinitydb.tsudao.com"
EXPECTED_ARMIES = 45


def signed_swc(raw):
    # Infinity Army source convention: "+" grants SWC; "-" means zero.
    if not isinstance(raw, (str, int, float)) or isinstance(raw, bool):
        raise ValueError("Unknown SWC value")
    value = str(raw).strip()
    try:
        result = Decimal(0 if value == "-" else value)
    except InvalidOperation as exc:
        raise ValueError("Unknown SWC value") from exc
    if not result.is_finite() or result < 0:
        raise ValueError("Unsupported source SWC value")
    return -result if value.startswith("+") else result


class Client:
    def __init__(self, timeout=30, delay=0.3):
        self.timeout = timeout
        self.delay = delay
        self.cache = {}

    def get(self, route, params=None, *, refresh=False):
        url = ORIGIN + route + ("?" + urlencode(params) if params else "")
        if refresh or url not in self.cache:
            time.sleep(self.delay)
            request = Request(url, headers={"Accept": "application/json",
                                           "User-Agent": "InfinityListBuilder-reference-audit/1.0"})
            with urlopen(request, timeout=self.timeout) as response:
                final = urlsplit(response.geturl())
                if final.scheme != "https" or final.netloc != urlsplit(ORIGIN).netloc:
                    raise ValueError("Unexpected API redirect")
                raw = response.read(16_000_001)
                if len(raw) > 16_000_000:
                    raise ValueError("Oversized API response")
                data = json.loads(raw)
            if not isinstance(data, dict) or data.get("error"):
                raise ValueError("Unexpected InfinityDB response")
            self.cache[url] = data
        return self.cache[url]

    def unit(self, army_id, unit_id):
        return self.get(f"/api/units/{unit_id}", {
            "army_id": army_id, "mercs": 1, "specops": 0,
            "teamops": 0, "reinforcement": 0, "history": 0,
        })


class AmbiguousLoadout(ValueError):
    def __init__(self, matches, source_ids):
        super().__init__(f"Expected one army/group/option occurrence; got {len(matches)}")
        self.details = {
            "reference_source_ids": source_ids,
            "reference_candidates": [
                {"army_id": army["id"], "availability_flags": army.get("availability_flags"),
                 "official_army_links": army.get("official_army_links", []),
                 "loadout": option,
                 "base_profiles": [p for p in army["profiles"] if p["group_id"] == option["group_id"]]}
                for army, option in matches
            ],
        }


def has_source_route(army, unit_slug):
    """Use InfinityDB's source-native official route, never a guessed name or cost."""
    if not unit_slug:
        return False
    for link in army.get("official_army_links", []):
        url = urlsplit(link.get("href", ""))
        parts = url.path.split("/")
        if (url.scheme == "https" and url.netloc in
                ("infinityuniverse.com", "infinitytheuniverse.com")
                and len(parts) == 5 and parts[:3] == ["", "army", "infinity"]
                and parts[3] and parts[4] == unit_slug):
            return True
    return False


def matching_occurrence(data, army_id, profile, *, unit_slug=None):
    # InfinityDB intentionally merges raw source IDs into logical units. The
    # requested ID must belong to that logical identity. A unique coordinate
    # can corroborate the logical occurrence, but not exact raw provenance.
    source_ids = data.get("source_ids")
    if not isinstance(source_ids, list) or profile.unit_id not in source_ids:
        raise ValueError("Requested source unit absent from logical identity")
    occurrences = [a for a in data["armies"] if a["id"] == army_id]
    matches = [(a, o) for a in occurrences for o in a["loadouts"]
               if (o["group_id"], o["option_id"]) == (profile.group_id, profile.option_id)]
    resolution = "unique-coordinate"
    if len(matches) > 1:
        # The upstream API groups native and optional memberships under the
        # same logical unit. Its official links are keyed by raw source Army
        # and Unit in the upstream resume. Resolve only a unique exact route.
        routed = [(a, o) for a, o in matches if has_source_route(a, unit_slug)]
        if len(routed) != 1:
            raise AmbiguousLoadout(matches, source_ids)
        matches = routed
        resolution = "source-unit-slug"
    if not matches:
        raise ValueError("Expected one army/group/option occurrence; got 0")
    army, option = matches[0]
    bases = [p for p in army["profiles"] if (p["group_id"], p["profile_id"])
             == (profile.group_id, profile.base_id)]
    if len(bases) != 1:
        raise ValueError("Base profile identity missing or ambiguous")
    return army, option, resolution


def matching_loadout(data, army_id, profile, *, unit_slug=None):
    return matching_occurrence(data, army_id, profile, unit_slug=unit_slug)[1]


def compare_profile(data, army_id, profile, *, unit_slug=None):
    army, option, resolution = matching_occurrence(data, army_id, profile, unit_slug=unit_slug)
    identity = {"identity_scope": "exact-source-unit" if len(set(data["source_ids"])) == 1
                else "logical-unit", "reference_source_ids": data["source_ids"],
                "identity_resolution": resolution}
    if resolution == "source-unit-slug":
        identity.update(reference_unit_slug=unit_slug,
                        reference_availability_flags=army.get("availability_flags"),
                        reference_official_army_links=army.get("official_army_links", []))
    if option.get("disabled") not in (False, 0):
        # Missing and null are not treated as a known disabled/enabled state.
        if option.get("disabled") is True or option.get("disabled") == 1:
            return {"status": "discrepancy", "reason": "Loadout is disabled", **identity}
        raise ValueError("Missing/unknown disabled flag")
    points = option["points"]
    if type(points) is not int or points < 0:
        raise ValueError("Unknown points value")
    swc = signed_swc(option["swc"])
    expected = {"points": profile.points, "signed_swc": str(profile.swc)}
    observed = {"points": points, "signed_swc": str(swc)}
    return {"status": "matched" if points == profile.points and swc == profile.swc
            else "discrepancy", "expected": expected, "observed": observed,
            **identity}


def check_row(snapshot, row, client, army_ids):
    result = {"army_id": row["army_id"], "army": row["army"], "snapshot": snapshot.revision,
              "candidate_code": row.get("code"), "official_its": "not_checked",
              "local_roundtrip": row["local_roundtrip"], "profiles": []}
    if row["local_roundtrip"] != "passed":
        return dict(result, status="local-failure", reason=row.get("error"))
    army_id = row["army_id"]
    if army_id not in army_ids:
        return dict(result, status="unresolved", reason="Army missing from reference catalog")
    army = snapshot.armies[army_id]
    counts = Counter(p for group in row["groups"].values() for p in group)
    if not counts:
        return dict(result, status="unresolved", reason="No purchases")
    for profile_id, quantity in sorted(counts.items()):
        profile = army.profiles[profile_id]
        entry = {"profile_id": profile_id, "quantity": quantity, "name": profile.name}
        try:
            entry.update(compare_profile(client.unit(army_id, profile.unit_id), army_id, profile,
                                         unit_slug=army.units[profile.unit_id].slug))
        except AmbiguousLoadout as exc:
            entry.update(status="unresolved", reason=str(exc), **exc.details,
                         local_profile=profile.model_dump(mode="json"))
        except (HTTPError, URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
            entry.update(status="unresolved", reason=str(exc))
        result["profiles"].append(entry)
    result["identity_counts"] = dict(Counter(p.get("identity_scope", "unresolved")
                                             for p in result["profiles"]))
    statuses = {p["status"] for p in result["profiles"]}
    result["status"] = ("discrepancy" if "discrepancy" in statuses else
                        "unresolved" if "unresolved" in statuses else "matched")
    if result["status"] == "matched":
        points = sum(p["observed"]["points"] * p["quantity"] for p in result["profiles"])
        costs = [(Decimal(p["observed"]["signed_swc"]), p["quantity"]) for p in result["profiles"]]
        spent = sum((max(Decimal(0), swc) * n for swc, n in costs), Decimal(0))
        bonus = sum((max(Decimal(0), -swc) * n for swc, n in costs), Decimal(0))
        result["reference_totals"] = {"points": points, "swc_spent": str(spent), "swc_bonus": str(bonus)}
        if (points, spent, bonus) != (row["points"], Decimal(row["swc_spent"]), Decimal(row["swc_bonus"])):
            result.update(status="discrepancy", reason="Recomputed purchase totals differ")
    return result


def version_identity(data):
    keys = ("version", "static_revision", "snapshot_revision")
    if any(not isinstance(data.get(k), str) or not data[k] for k in keys):
        raise ValueError("Missing InfinityDB version/snapshot identity")
    return {k: data[k] for k in keys}


def write_report(output, report):
    output.mkdir(parents=True, exist_ok=True)
    (output / "infinitydb-audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# InfinityDB representative roster reference audit", "",
             "Independent reference comparison only; official I.T.S. Check was not performed.",
             "Logical-unit matches corroborate Army/group/base/option coordinates and costs, using exact source routes when needed; they do not establish individual raw loadout provenance.",
             f"Local snapshot: {report['local_snapshot']}",
             f"Reference version: {report.get('reference_start')}",
             f"Reference end: {report.get('reference_end')}",
             f"Run status: {report['status']}", "",
             "| Army | Reference result | Matched / distinct purchases | Exact / logical identity |",
             "| --- | --- | --- | --- |"]
    for row in report["armies"]:
        profiles = row["profiles"]
        lines.append(f"| {row['army']} ({row['army_id']}) | {row['status']} | "
                     f"{sum(p['status'] == 'matched' for p in profiles)}/{len(profiles)} | "
                     f"{sum(p.get('identity_scope') == 'exact-source-unit' for p in profiles)} / "
                     f"{sum(p.get('identity_scope') == 'logical-unit' for p in profiles)} |")
    issues = Counter(p.get("reason", "Cost discrepancy") for row in report["armies"]
                     for p in row["profiles"] if p["status"] != "matched")
    issues.update(row["reason"] for row in report["armies"] if row.get("reason"))
    if issues:
        lines.extend(["", "## Unresolved and discrepancy reasons", ""])
        lines.extend(f"- {count}: {reason}" for reason, count in issues.most_common())
    ambiguous = [(row, p) for row in report["armies"] for p in row["profiles"]
                 if p.get("reference_candidates")]
    if ambiguous:
        lines.extend(["", "## Ambiguous reference candidates", "",
                      "| Army | Profile ID | Unit | Reference candidates (name, points, SWC, disabled) |",
                      "| --- | --- | --- | --- |"])
        for row, profile in ambiguous:
            values = "; ".join(str(tuple(candidate["loadout"].get(k) for k in
                                         ("name", "points", "swc", "disabled")))
                               for candidate in profile["reference_candidates"])
            lines.append(f"| {row['army_id']} | {profile['profile_id']} | {profile['name']} | "
                         f"{values.replace('|', '/')} |")
    if report.get("error"):
        lines.extend(["", f"Run error: {report['error']}"])
    (output / "infinitydb-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=Path(os.environ.get(
        "INFINITY_LIST_BUILDER_SNAPSHOT", PROJECT / ".snapshot" / "snapshot.json")))
    parser.add_argument("--output", type=Path, default=PROJECT / ".snapshot" / "infinitydb")
    parser.add_argument("--army", type=int, action="append")
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("Timeout must be positive")
    snapshot = Snapshot.model_validate_json(args.snapshot.read_bytes())
    if args.army and set(args.army) - snapshot.armies.keys():
        parser.error("Unknown army ID")
    if not args.army and len(snapshot.armies) != EXPECTED_ARMIES:
        parser.error(f"Expected {EXPECTED_ARMIES} armies; rebuild the pinned snapshot")
    rows = [r for r in audit(snapshot) if not args.army or r["army_id"] in args.army]
    client = Client(timeout=args.timeout)
    report = {"source": ORIGIN, "scope": "representative-loadout-and-cost-comparison",
              "official_its": "not_checked", "local_snapshot": snapshot.revision,
              "status": "incomplete", "armies": []}
    try:
        report["reference_start"] = version_identity(client.get("/api/version", refresh=True))
        army_ids = {a["id"] for a in client.get("/api/armies")["items"]}
        for row in rows:
            checked = check_row(snapshot, row, client, army_ids)
            report["armies"].append(checked)
            issues = Counter(p.get("reason", "Cost discrepancy") for p in checked["profiles"]
                             if p["status"] != "matched")
            if checked.get("reason"):
                issues[checked["reason"]] += 1
            suffix = (" | " + "; ".join(f"{count}x {reason}" for reason, count in issues.most_common())
                      if issues else "")
            print(f"{checked['army_id']} {checked['army']}: {checked['status']}{suffix}", flush=True)
            write_report(args.output, report)
        report["reference_end"] = version_identity(client.get("/api/version", refresh=True))
        if report["reference_start"] != report["reference_end"]:
            report["status"] = "reference-changed"
        else:
            report["status"] = ("matched" if all(r["status"] == "matched" for r in report["armies"])
                                else "issues")
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
        report["error"] = str(exc)
    finally:
        write_report(args.output, report)
    print(args.output / "infinitydb-audit.md")
    print("Official I.T.S. checks not performed.")
    if report["status"] != "matched":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
