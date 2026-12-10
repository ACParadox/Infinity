"""Build an offline snapshot from the committed references and immutable Army exports."""

import argparse
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

from .catalog import import_catalog
from .models import (
    Army, Attachment, Diagnostic, Fireteam, FireteamDefinition, Formation, GameFormat, Item,
    MemberRule, MutualLimit, Profile, Snapshot, Source, Statline, Trooper, Unit,
)
from .edits import new_draft
from .rules import analyze

PROJECT = Path(__file__).resolve().parents[1]
BASE_PIN = "6b79f39a3abbf5cd3d837fb9dc65e411fc35244b"
NOVEMBER_PIN = "e2a8532270a039796db45bd07b1d111dc7bc8311"
OLDER_VERSION = "7.26246.158"
NOVEMBER_VERSION = "7.26329.478"
PINS = {
    "mo": ("military-orders", BASE_PIN, OLDER_VERSION),
    "kes-old": ("kestrel-colonial-force", BASE_PIN, OLDER_VERSION),
    "kes": ("kestrel-colonial-force", NOVEMBER_PIN, NOVEMBER_VERSION),
}
METADATA = "_old_tools/tools/Infinity-Army-Tools/resources/metadata_n5.json"
SIZES = {"duo": (2, 2), "haris": (3, 3), "core": (3, 5)}
OPTIONAL = {1912, 1913, 1926, 1927}
PIN_HASHES = {
    "mo": "91a1db33e167678a05cffe2f1e3624510758a28f3d037f9bf37666d80ddf3bac",
    "kes-old": "fd4c2484b2780fe07f93b14da6e805411d7fea0a76d7f6c38a60ef4d45009d2f",
    "kes": "b6b2a44f760c7d7930907bf6130ed7ec58c587a9646c0b13b05fa69d38813f9a",
}


def digest(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def repository_source(root: Path, path: str) -> tuple[str, Source]:
    content = (root / path).read_text(encoding="utf-8")
    sha = digest(content)
    return content, Source(path=path, revision=f"sha256:{sha}", digest=sha)


def read_pin(cache: Path, pin: str, download: bool) -> tuple[dict, Source]:
    slug, commit, version = PINS[pin]
    url = f"https://raw.githubusercontent.com/massayoshi/infinity-army-backup/{commit}/n5/{slug}/{version}.json"
    path = cache / f"{pin}.json"
    if not path.exists() and download:
        with urlopen(url, timeout=30) as response:
            data = response.read()
        if digest(data) != PIN_HASHES[pin]:
            raise ValueError(f"Unexpected content downloaded from {url}")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    data = path.read_bytes()
    if digest(data) != PIN_HASHES[pin]:
        raise ValueError(f"{path} does not match the pinned Army export")
    payload = json.loads(data)
    if payload["version"] != version:
        raise ValueError(f"{path} does not contain revision {version}")
    return payload, Source(path=url, revision=commit, digest=digest(data))


def profile_key(army: int, unit: int, group: int, base: int, option: int) -> str:
    return f"{army}/{unit}/{group}/{base}/{option}"


def decode_items(record: dict, field: str, names: dict) -> tuple[Item, ...]:
    return tuple(
        Item(id=row["id"], name=names[field].get(row["id"]),
             parameters=tuple(row.get("extra") or ()), quantity=row.get("q", 1))
        for row in record.get(field, ())
    )


def fireteam_chart(raw: dict, document: str, source: Source, unit_ids: dict, issues: list):
    canonical = re.search(r"(?ms)^## Fireteams\s*$(.*?)(?=^## |\Z)", document)[1]
    sections = list(re.finditer(r"(?ms)^### (.+?)\s*$\n(.*?)(?=^### |\Z)", canonical))
    tables = [section for section in sections if section[1] != "Chart limits"]
    if len(tables) != len(raw["teams"]):
        raise ValueError(f"Different Fireteam family counts in {source.path} and pinned Army")
    allowances = {
        key.lower(): value if value != 256 else None for key, value in raw["spec"].items()
    }
    for display, cap in re.findall(r"(?m)^\|\s*(Core|Duo|Haris)\s*\|\s*(\d+)\s*\|", canonical):
        allowances[display.lower()] = None if int(cap) == 256 else int(cap)
    definitions = {}
    restrictions = ()
    for section, official in zip(tables, raw["teams"], strict=True):
        heading, body = section.groups()
        has_ids = "| Unit ID |" in body
        wildcard = heading == "Wildcards"
        family_id = heading.split(" — ")[0].lower() if heading.startswith("FT-") else heading.split()[0].lower()
        rows = [line.strip("| ").split("|") for line in body.splitlines() if line.startswith("|")]
        if len(rows[2:]) != len(official["units"]):
            raise ValueError(f"Different member counts for {heading} in {source.path} and pinned Army")
        rules = []
        for cells, original in zip(rows[2:], official["units"], strict=True):
            label, *data = (cell.strip() for cell in cells)
            pinned_id = unit_ids[original["slug"]]
            unit_id = int(data.pop(0)) if has_ids else pinned_id
            if wildcard:
                maximum, counts_as, restriction = data
                minimum, required = "0", "No"
            else:
                minimum, maximum, required, counts_as, restriction = data
            if "Optional" in restriction or unit_id in OPTIONAL:
                continue
            # Compare the canonical fields with the pin and apply the local rule.
            labels = (tuple(value.strip().casefold() for value in counts_as.split(","))
                      if counts_as != "—" else (re.sub(r" FTO$", "", original["name"]).casefold(),))
            if (unit_id != pinned_id or int(minimum) != original["min"]
                    or int(maximum) != original["max"] or (required == "Yes") != original["required"]):
                issues.append(Diagnostic(code="chart-source-difference", severity="unverified",
                                         message=f"{heading}: canonical chart overrides pinned row for {label}.",
                                         source=source))
            rules.append(MemberRule(unit_id=unit_id, minimum=int(minimum), maximum=int(maximum),
                                    required_choice=required == "Yes", counts_as=labels,
                                    fto_only=restriction == "FTO"))
        if wildcard:
            restrictions = tuple(rules)
            continue
        kinds = re.search(r"\*\*Types?:\*\* ([^\n]+)", body)[1].lower().split(", ")
        formations = {
            kind: Formation(id=kind, minimum=SIZES[kind][0], maximum=SIZES[kind][1], allowances=(kind,))
            for kind in kinds
        }
        definitions[family_id] = FireteamDefinition(
            id=family_id, name=official["name"], formations=formations, members=tuple(rules),
            source=source, conditional=official["obs"],
        )
    return {key: value.model_copy(update={"wildcards": restrictions}) for key, value in definitions.items()}, allowances


def import_army(army_id: int, pin: str, root: Path, cache: Path, names: dict, download: bool, issues: list):
    payload, pinned = read_pin(cache, pin, download)
    slug = PINS[pin][0]
    document, reference = repository_source(root, f"sectorials/panoceania/{slug}.md")
    coverage = re.search(r"(?m)^status: (\w+)$", document)[1]
    name = re.search(r"(?m)^sectorial_name: (.+)$", document)[1]
    all_units = payload["units"]
    chart_payload = payload
    sources = [reference, pinned]
    if pin == "kes":
        chart_payload, baseline = read_pin(cache, "kes-old", download)
        sources.append(baseline)
        if payload["fireteamChart"] != chart_payload["fireteamChart"]:
            issues.append(Diagnostic(code="chart-revision-difference", severity="unverified",
                                     message="Kestrel chart pins differ. The canonical local chart takes precedence.",
                                     source=reference))
    cross_check = re.search(r'(?m)^infinitydb_commit: "([^"]+)"$', document)[1]
    sources.append(Source(path="https://github.com/frankysan/InfinityDB", revision=cross_check))
    if coverage != "current":
        issues.append(Diagnostic(code="partial-roster", severity="unverified",
                                 message=f"{name} is marked {coverage} in the local reference.", source=reference))
    units, profiles = {}, {}
    undecoded = set()
    for unit in all_units:
        unit_id = unit["id"]
        if army_id not in unit["factions"] or unit_id in OPTIONAL:
            continue
        parent_ava = set()
        included = {(entry["group"], entry["option"])
                    for group in unit["profileGroups"] for option in group["options"]
                    if not option["disabled"] for entry in option["includes"]}
        servant = unit["slug"] == "palbots"
        for group in unit["profileGroups"]:
            if len(group["profiles"]) != 1:
                issues.append(Diagnostic(code="ambiguous-base", severity="unverified",
                                         message=f"Unit {unit_id} group {group['id']} has multiple base statlines.",
                                         source=pinned))
                continue
            base = group["profiles"][0]
            statline = Statline(mov=base["move"], cc=base["cc"], bs=base["bs"], ph=base["ph"],
                                wip=base["wip"], arm=base["arm"], bts=base["bts"], wounds=base["w"],
                                structure=base["str"], silhouette=base["s"])
            group_id = group["id"]
            for option in group["options"]:
                bundled = (group_id, option["id"]) in included
                if option["disabled"] and not bundled:
                    continue
                ancillary = bundled or option["swc"] == "-" or base["ava"] < 0
                if not ancillary:
                    parent_ava.add(base["ava"])
                swc = option["swc"]
                swc = -Decimal(swc[1:]) if swc.startswith("+") else Decimal(0 if swc == "-" else swc)
                key = profile_key(army_id, unit_id, group_id, base["id"], option["id"])
                items = {
                    f"{prefix}_{label}": decode_items(record, field, names)
                    for prefix, record in (("base", base), ("option", option))
                    for field, label in (("skills", "skills"), ("equip", "equipment"), ("weapons", "weapons"))
                }
                undecoded.update((field, item.id) for field, values in items.items() for item in values if not item.name)
                attached = []
                for include in [*base["includes"], *option["includes"]]:
                    included_group = next(value for value in unit["profileGroups"] if value["id"] == include["group"])
                    included_base = included_group["profiles"][0]
                    included_option = next(value for value in included_group["options"] if value["id"] == include["option"])
                    peripheral = [item for record in (included_base, included_option)
                                  for item in decode_items(record, "skills", names) if item.name == "Peripheral"]
                    kind = ("ancillary" if any(322 in item.parameters for item in peripheral)
                            else "peripheral" if peripheral else "alternate-form")
                    attached.append(Attachment(
                        profile_id=profile_key(army_id, unit_id, include["group"], included_base["id"], include["option"]),
                        quantity=include["q"], kind=kind,
                    ))
                # The pinned exports encode the December 10 screenshot-verified profiles.
                screenshot_verified = (army_id == 107 and unit_id in {1651, 1130, 1862, 1811, 1815}) or (army_id == 103 and unit_id == 1815)
                profiles[key] = Profile(
                    id=key, unit_id=unit_id, group_id=group_id, base_id=base["id"], option_id=option["id"],
                    name=option["name"], statline=statline, points=option["points"], swc=swc,
                    slots=0 if ancillary or servant else 1, servant=servant,
                    orders={order["type"]: order["total"] for order in option["orders"]},
                    fto=bool(re.search(r"\bFTO\b", option["name"])), attached=tuple(attached),
                    source=pinned, overrides=(reference,) if screenshot_verified else (),
                    unresolved=(),
                    **items,
                )
        if unit["options"]:
            issues.append(Diagnostic(code="unit-options-unmapped", severity="unverified",
                                     message=f"Unit-level options require mapping for {unit_id}.", source=pinned))
        if parent_ava:
            if len(parent_ava) != 1:
                raise ValueError(f"Unmapped AVA scope for {name} unit {unit_id}: {parent_ava}")
            ava = parent_ava.pop()
            units[unit_id] = Unit(id=unit_id, name=unit["name"], slug=unit["slug"],
                                  ava=None if ava == 255 else ava, notes=unit.get("notes"))
    for profile in profiles.values():
        for note in profile.unresolved:
            issues.append(Diagnostic(code="profile-correction", severity="unverified", message=note,
                                     entities=(profile.id,), source=reference))
    if undecoded:
        issues.append(Diagnostic(code="item-labels", severity="unverified",
                                 message=f"{name}: unmapped item labels {sorted(undecoded)}; IDs retained.",
                                 source=pinned))
    unit_ids = {unit["slug"]: unit["id"] for unit in all_units}
    teams, allowances = fireteam_chart(chart_payload["fireteamChart"], document, reference, unit_ids, issues)
    if army_id == 103:
        issues.append(Diagnostic(code="crusade-konstantinos", severity="unverified",
                                 message="Local Crusade/Konstantinos Army validation conflicts with the pinned Wildcard row.",
                                 source=reference))
    mutual = tuple(
        MutualLimit(unit_ids=tuple(row["unit"] for row in relation["units"]), maximum=relation["max"])
        for relation in payload["relations"]
        if not relation["group"] and all(row["unit"] in units for row in relation["units"])
    )
    return Army(id=army_id, faction="PanOceania", slug=slug, name=name, verification=coverage,
                units=units, profiles=profiles, teams=teams, allowances=allowances,
                mutual_limits=mutual, sources=tuple(sources))


def audit_catalog(snapshot: Snapshot) -> tuple[Diagnostic, ...]:
    diagnostics = []
    for army_id, blocks in snapshot.catalogs.items():
        draft = new_draft(snapshot, army_id)
        for block in blocks.values():
            if block.status in {"rejected", "superseded"}:
                continue
            configurations = [(block.id, block.base, block.family_id, block.formations, block.quote, block.source)]
            configurations.extend(
                (variant.id, variant.members if variant.change == "configuration" else (*block.base, *variant.members),
                 variant.family_id, variant.formations, variant.quote, variant.source)
                for variant in block.variants if variant.change in {"configuration", "addition"}
            )
            for id_, members, family, kinds, stated, source in configurations:
                if not members or any(member.profile_id is None for member in members):
                    continue
                troops = tuple(Trooper(id=f"{row}-{index}", profile_id=member.profile_id, group=1)
                               for row, member in enumerate(members) for index in range(member.quantity))
                for kind in kinds or (None,):
                    teams = (Fireteam(id="catalog", family_id=family, formation=kind,
                                      member_ids=tuple(trooper.id for trooper in troops)),) if family and kind else ()
                    result = analyze(draft.model_copy(update={"troopers": troops, "teams": teams}), snapshot)
                    actual = (result.points, result.swc_spent - result.swc_bonus)
                    level = result.teams[0].level if result.teams else None
                    mismatches = []
                    if stated:
                        if (stated.points, stated.net_swc) != actual:
                            mismatches.append(f"quoted {stated.points}/{stated.net_swc}, calculated {actual[0]}/{actual[1]}")
                        if stated.slots is not None and stated.slots != result.slots:
                            mismatches.append(f"quoted {stated.slots} slots, calculated {result.slots}")
                        if level is not None and stated.level is not None and stated.level != level:
                            mismatches.append(f"quoted FT{stated.level}, calculated FT{level}")
                    mismatches.extend(issue.code for issue in result.diagnostics if issue.severity == "error")
                    if mismatches:
                        diagnostics.append(Diagnostic(code="catalog-rule-discrepancy", severity="unverified",
                                                      message=f"{id_} ({kind or 'solo'}): {', '.join(mismatches)}.",
                                                      entities=(id_,), source=source))
    return tuple(diagnostics)


def build_snapshot(root: Path, cache: Path, download: bool = False) -> Snapshot:
    issues: list[Diagnostic] = []
    text, metadata_source = repository_source(root, METADATA)
    metadata = json.loads(text)
    names = {field: {row["id"]: row["name"] for row in metadata[key]}
             for field, key in (("skills", "skills"), ("equip", "equips"), ("weapons", "weapons"))}
    # Missing archived metadata labels reconciled against the local roster and screenshot evidence.
    names["skills"].setdefault(260, "Commlink")
    names["weapons"].setdefault(209, "Armed Turret (Combi Rifle)")
    names["weapons"].setdefault(215, "Armed Turret (Marksman Rifle)")
    names["weapons"].setdefault(230, "AP Thunderbolt")
    names["equip"].setdefault(248, "TinBot (Repeater)")
    armies = {key: import_army(key, pin, root, cache, names, download, issues)
              for key, pin in ((103, "mo"), (107, "kes"))}
    learning, learning_source = repository_source(root, "notes/FT-listbuilding-learning.md")
    _, rules_source = repository_source(root, "rules/README.md")
    catalogs = {}
    for key, folder in ((103, "MO"), (107, "Kestrel")):
        army = armies[key]
        catalogs[key], sources = import_catalog(root, folder, army, learning, learning_source, issues)
        armies[key] = army.model_copy(update={"sources": (*army.sources, metadata_source, rules_source,
                                                           learning_source, *sources)})
    snapshot = Snapshot(revision="", formats={"standard-300": GameFormat()}, armies=armies,
                        catalogs=catalogs, issues=tuple(issues))
    snapshot = snapshot.model_copy(update={"issues": (*snapshot.issues, *audit_catalog(snapshot))})
    return snapshot.model_copy(update={"revision": digest(snapshot.model_dump_json())})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=PROJECT.parent)
    parser.add_argument("--cache", type=Path, default=PROJECT / ".source-cache")
    parser.add_argument("--output", type=Path, default=PROJECT / ".snapshot")
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned exports")
    args = parser.parse_args()
    snapshot = build_snapshot(args.root, args.cache, args.download)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "snapshot.json").write_text(snapshot.model_dump_json(indent=2) + "\n", encoding="utf-8")
    report = {"revision": snapshot.revision, "armies": {
        army.id: {"status": army.verification, "units": len(army.units), "profiles": len(army.profiles),
                  "blocks": len(snapshot.catalogs[army.id])} for army in snapshot.armies.values()
    }, "issues": [issue.model_dump(mode="json") for issue in snapshot.issues]}
    (args.output / "import-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["armies"], indent=2))
    print(f"{len(snapshot.issues)} diagnostics in {args.output / 'import-report.json'}")


if __name__ == "__main__":
    main()
