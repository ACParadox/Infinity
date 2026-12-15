"""Build an offline snapshot from the committed references and immutable Army exports."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

from .catalog import CATALOG_SCHEMA, accepted_formations, audit_catalog, effective_status, load_catalog, signature
from .expansion import EXPANSIONS, EXPANSION_BY_PIN
from .expansion_purchases import CHART_GROUPS, DEPENDENCIES, PACKAGES, package_components
from .models import (
    Army, Attachment, ConfigurationRef, Diagnostic, FireteamDefinition, Formation, GameFormat, Item,
    MemberRule, MutualLimit, Profile, Snapshot, Source, Statline, TacticalRule, Unit,
)

PROJECT = Path(__file__).resolve().parents[1]
BASE_PIN = "6b79f39a3abbf5cd3d837fb9dc65e411fc35244b"
NOVEMBER_PIN = "e2a8532270a039796db45bd07b1d111dc7bc8311"
OLDER_VERSION = "7.26246.158"
NOVEMBER_VERSION = "7.26329.478"
PINS = {
    "mo": ("military-orders", BASE_PIN, OLDER_VERSION),
    "kes-old": ("kestrel-colonial-force", BASE_PIN, OLDER_VERSION),
    "kes": ("kestrel-colonial-force", NOVEMBER_PIN, NOVEMBER_VERSION),
    "nca": ("neoterran-capitaline-army", NOVEMBER_PIN, NOVEMBER_VERSION),
    "tak": ("tartary", NOVEMBER_PIN, "7.26329.479"),
    "nca-old": ("neoterran-capitaline-army", BASE_PIN, OLDER_VERSION),
    "tak-old": ("tartary", "d4329bb596ffea5d568eb2435f74366c305a7630", OLDER_VERSION),
    "cha": ("caledonian-highlander-army", "d4329bb596ffea5d568eb2435f74366c305a7630", OLDER_VERSION),
    "sph": ("steel-phalanx", BASE_PIN, "7.26246.159"),
    "wc": ("white-company", NOVEMBER_PIN, "7.26329.480"),
}
BASE_SECTORIALS = ((103, "mo", "MO"), (107, "kes", "Kestrel"), (104, "nca", "NCA"), (305, "tak", "TAK"),
                   (302, "cha", "Caledonia"), (702, "sph", "SteelPhalanx"), (909, "wc", "WhiteCo"))
SECTORIALS = BASE_SECTORIALS + tuple((entry.army_id, entry.pin, entry.folder) for entry in EXPANSIONS)
PINS.update({entry.pin: (entry.source_slug or entry.slug, entry.commit, entry.version)
             for entry in EXPANSIONS})
NCA_REFERENCE = "sectorials/panoceania/neoterran-capitaline-army.md"
TAK_REFERENCE = "sectorials/ariadna/tartary-army-corps.md"
CHA_REFERENCE = "sectorials/ariadna/caledonian-highlander-army.md"
SPH_REFERENCE = "sectorials/aleph/steel-phalanx.md"
WC_REFERENCE = "sectorials/na2/white-company.md"
SPH_SCYLLA = "702/721/1/1/7"
SPH_CHARYBDIS = "702/721/3/1/1"
TAK_GROUPED_RELATION = {
    "units": [{"unit": 257, "profile": 2}, {"unit": 256, "profile": 1}, {"unit": 1524, "profile": 2}],
    "min": 1, "max": 2, "group": True,
}
TAK_ARMY_CHECK = Source(path="https://infinityuniverse.com/army/infinity/tartary/",
                        revision="Army web v7.3.0, checked 2026-12-11")
METADATA = "_old_tools/tools/Infinity-Army-Tools/resources/metadata_n5.json"
SIZES = {"duo": (2, 2), "haris": (3, 3), "core": (3, 5)}
OPTIONAL = {1912, 1913, 1915, 1922, 1925, 1926, 1927, 1929, 1936, 1939}
PINS["ari-shadowcrow"] = ("ariadna", NOVEMBER_PIN, "7.26329.479")
PIN_HASHES = {
    "ari-shadowcrow": "c8e49c8ff467457389b6df757a89e87a14dc46c71edb0d70840b9932dcef0ed9",
    "wc": "b01ed39485252a9f82752320fbf5d7ec9690181fe3a10fd82526834f20422bbf",
    "sph": "7acd9ecc1d6e06d14472edc754cfae454998b27ee87a518ba1d1767ef6f87c8d",
    "mo": "91a1db33e167678a05cffe2f1e3624510758a28f3d037f9bf37666d80ddf3bac",
    "kes-old": "fd4c2484b2780fe07f93b14da6e805411d7fea0a76d7f6c38a60ef4d45009d2f",
    "kes": "b6b2a44f760c7d7930907bf6130ed7ec58c587a9646c0b13b05fa69d38813f9a",
    "nca": "11e8e5bf417718396be05ccd59fa835cd8271483e3e73bba8d476eb6752cce15",
    "nca-old": "78dbe30f241ca611ae1e022f996564c6999082076ddd756515fb2d24a8e871b6",
    "tak": "3351d39f503970538156e2d15bda17c0f270f285358824f630329917118d2400",
    "tak-old": "19553c3e98a6f03579b42873ffdcee052b64aed5c13693be57ed9c4cdc4442a4",
    "cha": "025de29bd6a8b781504a52d3184335efc40c3cfcb88a7240aed5946881fd3169",
}


def digest(data: str | bytes) -> str:
    return hashlib.sha256(data.encode("utf-8") if isinstance(data, str) else data).hexdigest()


def repository_source(root: Path, path: str) -> tuple[str, Source]:
    content = (root / path).read_text(encoding="utf-8")
    sha = digest(content)
    return content, Source(path=path, revision=f"sha256:{sha}", digest=sha)


def matches_pin(data: bytes, pin: str) -> bool:
    expansion = EXPANSION_BY_PIN.get(pin)
    if expansion:
        # GitHub's blob identity hashes the exact file bytes, including the
        # Git object header. Existing SHA-256 pins remain unchanged.
        blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        return blob == expansion.blob
    return digest(data) == PIN_HASHES[pin]


def read_pin(cache: Path, pin: str, download: bool) -> tuple[dict, Source]:
    slug, commit, version = PINS[pin]
    url = f"https://raw.githubusercontent.com/massayoshi/infinity-army-backup/{commit}/n5/{slug}/{version}.json"
    path = cache / f"{pin}.json"
    if not path.exists() and download:
        with urlopen(url, timeout=30) as response:
            data = response.read()
        if not matches_pin(data, pin):
            raise ValueError(f"Unexpected content downloaded from {url}")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    data = path.read_bytes()
    if not matches_pin(data, pin):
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


def decode_statline(base):
    return Statline(mov=base["move"], cc=base["cc"], bs=base["bs"], ph=base["ph"], wip=base["wip"], arm=base["arm"],
                    bts=base["bts"], wounds=base["w"], structure=base["str"], silhouette=base["s"])


def counts_as_labels(value: str) -> tuple[str, ...]:
    aliases = {"line kazaks": "line kazak", "fusiliers": "fusilier", "bolts": "bolt", "orc troops": "orc", "orcs": "orc",
               "caledonian mormaer": "mormaer", "mormaers": "mormaer"}
    labels = (label.strip().casefold() for label in value.split(","))
    return tuple(aliases.get(label, label) for label in labels)


def steel_phalanx_chart(raw: dict, source: Source, unit_ids: dict):
    """Pinned chart has two profile-specific Scylla rows and four-member Cores."""
    definitions = {}
    wildcards = ()
    for official in raw["teams"]:
        family = official["name"].split()[0].lower()
        members = []
        for row in official["units"]:
            unit_id = unit_ids[row["slug"]]
            if unit_id in OPTIONAL:
                continue
            label = re.search(r"\(([^)]+)\)", row["comment"])
            identity = label[1] if label else row["name"].removesuffix(" FTO")
            allowed = ()
            if unit_id == 721:
                allowed = (SPH_CHARYBDIS,) if row["name"] == "CHARYBDIS FTO" else (SPH_SCYLLA,)
            members.append(MemberRule(
                unit_id=unit_id, minimum=row["min"], maximum=row["max"],
                required_choice=row["required"], counts_as=counts_as_labels(identity),
                fto_only=row["name"].endswith(" FTO") or row["comment"].startswith("FTO"),
                allowed_profiles=allowed,
            ))
        if family == "wildcards":
            wildcards = tuple(members)
            continue
        formations = {kind.lower(): Formation(
            id=kind.lower(), minimum=SIZES[kind.lower()][0],
            maximum=4 if kind == "CORE" else SIZES[kind.lower()][1],
            allowances=(kind.lower(),),
        ) for kind in official["type"]}
        definitions[family] = FireteamDefinition(
            id=family, name=official["name"], formations=formations,
            members=tuple(members), source=source, conditional=official["obs"],
        )
    allowances = {key.lower(): None if value == 256 else value for key, value in raw["spec"].items()}
    return {key: value.model_copy(update={"wildcards": wildcards}) for key, value in definitions.items()}, allowances


def white_company_chart(raw: dict, source: Source, unit_ids: dict):
    """November pin matches the six reviewed WhiteCo families and Wildcard rows."""
    expected = ("Fusiliers Fireteams", "K2 Fireteams", "White Company Fireteams",
                "Chaksa Longarms Fireteams", "Varangian Guards Fireteams", "Anaconda Fireteams", "Wildcards")
    if tuple(team["name"] for team in raw["teams"]) != expected or raw["spec"] != {"CORE": 1, "HARIS": 1, "DUO": 256}:
        raise ValueError("White Company Fireteam chart differs from the reviewed November pin.")
    teams = {}
    wildcards = ()
    for index, official in enumerate(raw["teams"], 1):
        members = []
        for row in official["units"]:
            unit_id = unit_ids[row["slug"]]
            if unit_id in OPTIONAL:
                continue
            label = re.search(r"\(([^)]+)\)", row["comment"])
            identity = label[1] if label else row["name"].removesuffix(" FTO")
            allowed = ()
            if unit_id == 1751:
                allowed = ("909/1751/1/1/1", "909/1751/1/1/2")
            elif unit_id == 1570:
                allowed = ("909/1570/1/1/1",)
            members.append(MemberRule(unit_id=unit_id, minimum=row["min"], maximum=row["max"],
                                      required_choice=row["required"], counts_as=counts_as_labels(identity),
                                      fto_only=row["name"].endswith(" FTO"), allowed_profiles=allowed))
        if official["name"] == "Wildcards":
            wildcards = tuple(members)
            continue
        family_id = f"ft-{index:02}"
        formations = {kind.lower(): Formation(id=kind.lower(), minimum=SIZES[kind.lower()][0],
                         maximum=SIZES[kind.lower()][1], allowances=(kind.lower(),))
                      for kind in official["type"]}
        teams[family_id] = FireteamDefinition(id=family_id, name=official["name"], formations=formations,
                                             members=tuple(members), source=source, conditional=official["obs"])
    return {key: value.model_copy(update={"wildcards": wildcards}) for key, value in teams.items()}, {
        "core": 1, "haris": 1, "duo": None}


# Existing catalog, saved-list and browser IDs must survive Markdown layout changes.
NOVEMBER_FAMILY_IDS = {
    "Military Orders Fireteams": "ft-mo-01",
    "Order Sergeants Fireteams": "ft-mo-02",
    "Crusade Fireteams": "ft-mo-03",
    "Velox Fireteams": "ft-mo-04",
    "Fusiliers Fireteams": "ft-nca-01",
    "Neoterra Fireteams": "ft-nca-02",
    "Ultima Ratio Fireteams": "ft-nca-03",
    "CSU Fireteams": "ft-nca-04",
}


def november_fireteam_chart(raw: dict, canonical: str, source: Source, unit_ids: dict):
    """Verify the new verbatim Army-chart tables against the existing immutable pin.

    The Markdown headings carry formation types and rows carry raw comments and slugs.
    Reject any actual rules disagreement rather than guessing a new roster or family ID.
    """
    header = "| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |"
    limits = re.search(
        r"(?m)^\| Core \| Haris \| Duo \|\s*\n\|[^\n]+\|\s*\n\|([^\n]+)\|", canonical
    )
    if not limits:
        raise ValueError(f"Missing November Fireteam limits in {source.path}")
    cells = [cell.strip() for cell in limits[1].split("|")]
    expected_limits = [str(raw["spec"][kind]) if raw["spec"][kind] != 256 else "Unlimited (`256`)"
                       for kind in ("CORE", "HARIS", "DUO")]
    if cells != expected_limits:
        raise ValueError(f"November Fireteam limits disagree with the pin in {source.path}")
    sections = list(re.finditer(r"(?ms)^### (.+?)\s*$\n(.*?)(?=^### |\Z)", canonical))
    if len(sections) != len(raw["teams"]):
        raise ValueError(f"Different Fireteam family counts in {source.path} and pinned Army")
    definitions, wildcards = {}, ()
    for section, official in zip(sections, raw["teams"], strict=True):
        heading, body = section.groups()
        wildcard = official["name"] == "Wildcards"
        expected_heading = official["name"] if wildcard else official["name"] + " — " + " / ".join(official["type"])
        if heading != expected_heading:
            raise ValueError(f"November Fireteam heading disagrees with the pin in {source.path}: {heading}")
        rows = [line for line in body.splitlines() if line.startswith("|")]
        if not rows or rows[0] != header or len(rows[2:]) != len(official["units"]):
            raise ValueError(f"November Fireteam table disagrees with the pin for {heading} in {source.path}")
        members = []
        for line, row in zip(rows[2:], official["units"], strict=True):
            cells = [cell.strip() for cell in line.strip("| ").split("|")]
            expected = [row["name"].strip(), str(row["min"]), str(row["max"]),
                        "*" if row["required"] else "—", row["comment"].strip() or "—",
                        f"`{row['slug']}`"]
            if cells != expected:
                raise ValueError(f"November Fireteam row disagrees with the pin for {heading} in {source.path}: {line}")
            unit_id = unit_ids[row["slug"]]
            if unit_id in OPTIONAL:
                continue
            comment = row["comment"].strip()
            identity = re.search(r"\(([^)]+)\)", comment)
            original_name = row["name"].removesuffix(" FTO")
            members.append(MemberRule(
                unit_id=unit_id, minimum=row["min"], maximum=row["max"],
                required_choice=row["required"],
                counts_as=counts_as_labels(identity[1] if identity else original_name),
                fto_only=row["name"].endswith(" FTO") or comment.startswith("FTO"),
            ))
        if wildcard:
            wildcards = tuple(members)
            continue
        family_id = NOVEMBER_FAMILY_IDS.get(official["name"], official["name"].split()[0].lower())
        if family_id in definitions:
            raise ValueError(f"Duplicate Fireteam family ID {family_id} in {source.path}")
        # Retain the previous deterministic preference order for mixed formations.
        if source.path in {TAK_REFERENCE, CHA_REFERENCE}:
            order = ("core", "haris", "duo")
        elif source.path.endswith("kestrel-colonial-force.md"):
            order = ("core", "duo", "haris")
        else:
            order = ("core", "haris", "duo")
        kinds = {kind.lower() for kind in official["type"]}
        if not kinds <= SIZES.keys():
            raise ValueError(f"Unsupported Fireteam type in {source.path}: {heading}")
        formations = {kind: Formation(id=kind, minimum=SIZES[kind][0], maximum=SIZES[kind][1],
                                      allowances=(kind,)) for kind in order if kind in kinds}
        definitions[family_id] = FireteamDefinition(
            id=family_id, name=official["name"], formations=formations,
            members=tuple(members), source=source, conditional=official["obs"],
        )
    allowances = {key.lower(): None if value == 256 else value for key, value in raw["spec"].items()}
    return {key: value.model_copy(update={"wildcards": wildcards}) for key, value in definitions.items()}, allowances


def fireteam_chart(raw: dict, document: str, source: Source, unit_ids: dict, issues: list):
    if source.path == SPH_REFERENCE:
        return steel_phalanx_chart(raw, source, unit_ids)
    if source.path == WC_REFERENCE:
        return white_company_chart(raw, source, unit_ids)
    canonical_match = re.search(r"(?ms)^## (?:Fireteams|Canonical Fireteam chart)\s*$(.*?)(?=^## |\Z)", document)
    if not canonical_match:
        raise ValueError(f"Missing canonical Fireteam chart in {source.path}")
    canonical = canonical_match[1]
    if "| Army chart member |" in canonical:
        return november_fireteam_chart(raw, canonical, source, unit_ids)
    compact = source.path in {TAK_REFERENCE, CHA_REFERENCE}
    verify_canonical = compact or source.path == NCA_REFERENCE
    sections = list(re.finditer(r"(?ms)^### (.+?)\s*$\n(.*?)(?=^### |\Z)", canonical))
    tables = [section for section in sections if section[1] != "Chart limits"]
    if len(tables) != len(raw["teams"]):
        raise ValueError(f"Different Fireteam family counts in {source.path} and pinned Army")
    allowances = {
        key.lower(): value if value != 256 else None for key, value in raw["spec"].items()
    }
    for display, cap in re.findall(r"(?m)^\|\s*(Core|Duo|Haris)\s*\|\s*(\d+)\s*\|", canonical):
        kind, limit = display.lower(), None if int(cap) == 256 else int(cap)
        if verify_canonical and allowances[kind] != limit:
            raise ValueError(f"{display} allowances disagree in {source.path}")
        allowances[kind] = limit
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
            if compact and wildcard:
                maximum, note = data
                restriction, _, counts_as = note.partition("; ")
                if not counts_as:
                    counts_as, restriction = restriction, ""
                minimum, required = "0", "No"
            elif compact:
                minimum, maximum, *choice, note = data
                required = choice[0] if choice else "No"
                is_note = note.startswith(("FTO", "Spec-Ops", "Current unit slug"))
                counts_as, restriction = ("—", note) if is_note else (note, "")
            elif wildcard:
                maximum, counts_as, restriction = data
                minimum, required = "0", "No"
            else:
                minimum, maximum, required, counts_as, restriction = data
            if "Optional" in restriction or unit_id in OPTIONAL:
                continue
            # Compare the canonical fields with the pin and apply the local rule.
            original_name = original["name"].removesuffix(" FTO")
            labels = (tuple(value.strip().casefold() for value in counts_as.split(","))
                      if counts_as != "—" else (original_name.casefold(),))
            if compact:
                labels = counts_as_labels(", ".join(labels))
            fto_only = (restriction.startswith("FTO") or compact and original["name"].endswith(" FTO")
                        if verify_canonical else restriction == "FTO")
            required_choice = required.casefold() == "yes"
            numeric_difference = (unit_id, int(minimum), int(maximum), required_choice) != (
                pinned_id, original["min"], original["max"], original["required"])
            if verify_canonical:
                pinned_labels = re.search(r"\(([^)]+)\)", original["comment"])
                pinned_fto = original["name"].endswith(" FTO") or original["comment"].startswith("FTO")
                if (numeric_difference or labels != counts_as_labels(pinned_labels[1] if pinned_labels else original_name)
                        or fto_only != pinned_fto):
                    raise ValueError(f"Canonical Fireteam row disagrees with the pin for {heading}: {label}")
            elif numeric_difference:
                issues.append(Diagnostic(code="chart-source-difference", severity="unverified",
                                         message=f"{heading}: canonical chart overrides pinned row for {label}.",
                                         source=source))
            rules.append(MemberRule(unit_id=unit_id, minimum=int(minimum), maximum=int(maximum),
                                    required_choice=required_choice, counts_as=labels, fto_only=fto_only))
        if wildcard:
            restrictions = tuple(rules)
            continue
        type_match = re.search(r"\*\*Types?:\*\* ([^\n]+)", body)
        if not type_match:
            raise ValueError(f"Missing formation types for {heading} in {source.path}")
        kinds = type_match[1].lower().split(", ")
        if verify_canonical and set(kinds) != {kind.lower() for kind in official["type"]}:
            raise ValueError(f"Formation types disagree for {heading} in {source.path}")
        formations = {
            kind: Formation(id=kind, minimum=SIZES[kind][0], maximum=SIZES[kind][1], allowances=(kind,))
            for kind in kinds
        }
        definitions[family_id] = FireteamDefinition(
            id=family_id, name=official["name"], formations=formations, members=tuple(rules),
            source=source, conditional=official["obs"],
        )
    return {key: value.model_copy(update={"wildcards": restrictions}) for key, value in definitions.items()}, allowances


def expansion_optional(unit):
    return (unit["id"] in OPTIONAL or unit["id"] in {1914, 1916, 1917}
            or re.search(r"(?:spec|team)[- ]ops", unit["slug"], re.I) is not None)


def reviewed_cyberplug(army_id, unit, group):
    """Recognize the exact two-mode SARTROIDS shape in the reviewed November pins."""
    if army_id not in {601, 605} or unit["id"] not in {1885, 1886}:
        return False
    bases = {p["id"]: p for p in group["profiles"]}
    option_ids = {1885: {1, 2, 3}, 1886: {1, 2}}[unit["id"]]
    ava = 1 if army_id == 601 else 2
    if (group["id"] != 1 or len(unit["profileGroups"]) != 1 or unit["options"]
            or len(group["profiles"]) != 2 or set(bases) != {1, 2}
            or len(group["options"]) != len(option_ids)
            or {o["id"] for o in group["options"]} != option_ids):
        return False
    return (
        bases[1]["name"].endswith(" - CONNECTED PROFILE")
        and bases[2]["name"].endswith(" - AUTONOMOUS PROFILE")
        and all(p["ava"] == ava and p["s"] == 5 and not p["includes"]
                and any(skill.get("id") == 243 and skill.get("extra") == [374]
                        for skill in p["skills"] if isinstance(skill, dict))
                for p in bases.values())
        and all(not o["disabled"] and o["minis"] == 0 and o["swc"] != "-"
                and not o["orders"] and not o["includes"] for o in group["options"])
    )


def expansion_withheld(payload, army_id):
    """Fail closed on unimplemented compound, profile-scoped and grouped AVA."""
    roster = {unit["id"]: unit for unit in payload["units"]
              if army_id in unit["factions"] and not expansion_optional(unit)}
    blocked = {}
    for unit_id, unit in roster.items():
        if unit["options"] and army_id not in PACKAGES.get(unit_id, ()):
            blocked[unit_id] = "unit-level compound purchase requires an explicit mapping"
        avas = {base["ava"] for group in unit["profileGroups"] for base in group["profiles"]
                if base["ava"] >= 0 and any(not option["disabled"] and option["swc"] != "-"
                                            for option in group["options"])}
        if len(avas) > 1 and army_id not in DEPENDENCIES.get(unit_id, ()):
            blocked[unit_id] = "profile-specific AVA requires an explicit mapping"
        if any(len(group["profiles"]) > 1 and not reviewed_cyberplug(army_id, unit, group) and (
                len([base for base in group["profiles"] if base["ava"] >= 0]) != 1
                or any(base["includes"] for base in group["profiles"] if base["ava"] < 0))
               for group in unit["profileGroups"]):
            blocked[unit_id] = "ambiguous base/alternate-form relationship"
        if any(not isinstance(item, dict) or "id" not in item
               for group in unit["profileGroups"] for record in (*group["profiles"], *group["options"])
               for field in ("skills", "equip", "weapons") for item in record.get(field, ())):
            blocked[unit_id] = "malformed item record needs source reconciliation"
    for relation in payload["relations"]:
        if not relation["group"] and "max" in relation:
            continue
        ids = {row["unit"] for row in relation["units"]}
        ids.update(dependency["unit"] for row in relation["units"]
                   for dependency in row.get("depends", ()))
        if len(ids) == 1 and army_id in DEPENDENCIES.get(next(iter(ids)), ()):
            continue
        if army_id == 303 and relation == TAK_GROUPED_RELATION:
            continue  # FRRM keeps independent AVA and a visible unverified relation.
        if ids <= roster.keys():
            for unit_id in ids:
                blocked[unit_id] = "grouped or dependent roster relation requires an explicit rule"
    return blocked


CHART_ALIASES = {
    105: {"helot militiaman": "helot"}, 106: {"nisses": "nisse"},
    202: {"wu míng": "wú míng"}, 205: {"ye mao": "yě māo"},
    303: {"métros": "métro"}, 306: {"rokots": "rokot"},
    403: {"qapu khlaqi": "qapu khalqi"}, 503: {"moderators": "moderator"},
    703: {"optimates": "optimate", "yadu troops": "yadu"},
    905: {"brawlers": "brawler"}, 1002: {"lawkeepers": "lawkeeper"},
    1003: {"silverstar & mobility": "silverstar, mobility"},
}


def expansion_chart(raw, expansion, source, unit_ids, profiles, units, issues):
    """Use exact immutable chart rows and authored stable family IDs.

    Keep Corregidor Wildcards scoped and disambiguate repeated rows by profile group.
    """
    native = [team for team in raw["teams"] if team["type"]]
    if len(native) != len(expansion.families):
        raise ValueError(f"Fireteam family count differs from registry: {expansion.folder}")
    wildcards = {}

    def rows(official):
        result = []
        for row in official["units"]:
            comment = row["comment"].strip()
            if "Spec-Ops" in comment:
                continue
            slug = row["slug"]
            if expansion.army_id == 502 and slug == "coyotes-recon-and-maneuver-team":
                slug = "coyotes"  # Raw chart's alternate slug for the Coyote/Bambadroid unit.
            if expansion.army_id == 902 and slug == "denma-connolly-caledonian-zellenkrieger":
                slug = "denma-connolly"  # Same pinned Denma identity as in Caledonia.
            unit_id = unit_ids.get(slug)
            if unit_id not in units:
                # An unavailable optional row cannot grant membership. Never
                # drop a mandatory anchor and thereby broaden a formation.
                if row["min"] or row["required"]:
                    raise ValueError(f"Unresolved required chart row {row['name']} in {expansion.folder}")
                issues.append(Diagnostic(code="expansion-chart-row", severity="unverified",
                                         message=f"{expansion.folder}: unavailable chart row {row['name']}.",
                                         source=source))
                continue
            identity = re.search(r"\(([^)]+)\)", comment)
            label = identity[1] if identity else row["name"].strip().removesuffix(" FTO")
            if expansion.army_id == 801 and comment.strip() == "Triad":
                label = "Triad"  # Ioann Bann uses the unparenthesized native identity.
            aliases = CHART_ALIASES.get(expansion.army_id, {})
            label = ", ".join(aliases.get(k.strip().casefold(), k.strip()) for k in label.split(","))
            if (expansion.army_id, unit_id) in {(105, 48), (205, 1494)}:
                label += ", " + row["name"].strip()
            allowed = ()
            if unit_id in CHART_GROUPS:
                group_id = CHART_GROUPS[unit_id][row["name"].strip()]
                allowed = tuple(p.id for p in profiles.values() if p.unit_id == unit_id
                                and p.group_id == group_id and p.slots)
                if not allowed:
                    raise ValueError(f"No matching profiles for {row['name']}")
            if expansion.army_id == 1103 and label == "Keisotsus":
                label = "Keisotsu"  # Wildcard identity only. Keep the real Keisotsu minimum.
            if expansion.army_id == 605 and label == "HARBINGER":
                label = "Harbingers"  # Wraith-1 and Nexus use the plural identity.
            if expansion.army_id == 605 and unit_id == 1516:
                # Ko Dali FTO-2 is exclusive to Team Achilles.
                option = {"FTO-2": 5, "FTO": 4}[comment]
                allowed = (f"605/1516/1/1/{option}",)
            if expansion.army_id == 1102 and comment == "(Strategic Deployment)":
                allowed = ("1102/1822/1/1/3",)
                label = "Shizoku"
            if expansion.army_id == 1102 and label == "Sayó":
                label = "Sayō"
            if expansion.army_id == 603 and unit_id in {537, 1299}:
                # Use the December audit's conservative floor for Hasht and
                # Messer until the disputed Shock/Nox bonuses are confirmed.
                label = row["name"]
            if any(key not in profiles or profiles[key].unit_id != unit_id for key in allowed):
                raise ValueError(f"Missing restricted chart profile for {row['name']}")
            if expansion.army_id == 105 and unit_id == 15 and comment.startswith("Varuna Div"):
                allowed = tuple(p.id for p in profiles.values() if p.unit_id == 15
                                and p.name == "MACHINIST Varuna Div")
                if not allowed:
                    raise ValueError("Varuna Machinist chart restriction has no matching exact profile")
            result.append(MemberRule(unit_id=unit_id, minimum=row["min"], maximum=row["max"],
                                     required_choice=row["required"], counts_as=counts_as_labels(label),
                                     fto_only=row["name"].strip().endswith(" FTO") or comment.startswith("FTO"),
                                     allowed_profiles=allowed))
        return tuple(result)

    for team in raw["teams"]:
        if not team["type"]:
            wildcards[team["name"]] = rows(team)
    definitions = {}
    for family_id, official in zip(expansion.families, native, strict=True):
        condition = official["obs"]
        benefits = ()
        # This grant applies while linked. Any changed or additional rule
        # must still go through the special-condition review.
        if (expansion.army_id == 602 and family_id == "tarlok"
                and condition.strip() == "It is considered that all members of a Tarlok Fireteam possess the Terrain (Jungle) Skill."):
            benefits = (condition.strip(),)
            condition = ""
        if (expansion.army_id == 202 and family_id == "ft-02"
                and condition.strip() == "The Fireteam is automatically Cancelled if the Celestial Guard Monitor leaves the Fireteam."):
            # The Monitor row has min=max=1. Removal invalidates the formation.
            benefits = (condition.strip(),)
            condition = ""
        if expansion.army_id == 502:
            scope = ("Wildcards Surface" if family_id.endswith("surface") or family_id == "surface-armored"
                     else "Wildcards Deepspace" if family_id.endswith("deepspace") or family_id == "deepspace-armored"
                     else None)
            eligible_wildcards = wildcards.get(scope, ())
        elif len(wildcards) <= 1:
            eligible_wildcards = next(iter(wildcards.values()), ())
        else:
            raise ValueError(f"Unmapped wildcard scope in {expansion.folder}")
        if condition in {"No Wildcards Special Fireteam", "No Wildcards"}:
            eligible_wildcards, condition = (), ""
        if expansion.army_id == 603:
            scopes = {537: {"nox", "shock"}, 1299: {"shock"}, 1160: {"nox"}}
            eligible_wildcards = tuple(row for row in eligible_wildcards
                                       if row.unit_id not in scopes or family_id in scopes[row.unit_id])
        if expansion.army_id == 604:
            scopes = {783: {"unidrons"}, 992: {"unidrons"},
                      1513: {"unidrons", "onyx", "xeodrons"}}
            eligible_wildcards = tuple(row for row in eligible_wildcards
                                       if family_id in scopes.get(row.unit_id, ()))
        members = rows(official)
        # A duplicate raw unit row requires exact profile-group rules; never
        # accept an ambiguous first matching row in a new faction.
        counts = {member.unit_id for member in members
                  if sum(other.unit_id == member.unit_id for other in members) > 1}
        if any(sum(row.unit_id == p.unit_id and (not row.allowed_profiles or p.id in row.allowed_profiles)
                   for row in members) > 1 for p in profiles.values() if p.slots and p.unit_id in counts):
            condition = (condition + "; " if condition else "") + "Profile-specific duplicate chart rows need review."
        formations = {kind.lower(): Formation(id=kind.lower(), minimum=SIZES[kind.lower()][0],
                         maximum=SIZES[kind.lower()][1], allowances=(kind.lower(),))
                      for kind in official["type"]}
        definitions[family_id] = FireteamDefinition(id=family_id, name=official["name"].strip(),
            formations=formations, members=members, wildcards=eligible_wildcards,
            source=source, conditional=condition, automatic_benefits=benefits)
    return definitions, {key.lower(): None if value == 256 else value for key, value in raw["spec"].items()}


def import_army(army_id: int, pin: str, root: Path, cache: Path, names: dict, download: bool, issues: list):
    payload, pinned = read_pin(cache, pin, download)
    expansion = EXPANSION_BY_PIN.get(pin)
    slug = expansion.slug if expansion else PINS[pin][0]
    reference_path = expansion.reference if expansion else {"tak": TAK_REFERENCE, "cha": CHA_REFERENCE, "sph": SPH_REFERENCE, "wc": WC_REFERENCE}.get(pin, f"sectorials/panoceania/{slug}.md")
    document, reference = repository_source(root, reference_path)
    coverage = re.search(r"(?m)^status: (\w+)$", document)[1]
    name = re.search(r"(?m)^(?:sectorial_name|faction_name): (.+)$", document)[1]
    # Resolve these missing archived labels only inside their pinned rosters.
    missing_labels = []
    if army_id in {601, 604, 801, 1103}:
        missing_labels.append(("skills", 259))  # Exrah
    if army_id == 801:
        missing_labels.append(("weapons", 144))  # SymbioBomb
    if army_id == 1102:
        missing_labels.append(("weapons", 219))
    missing_labels.extend({
        102: [("weapons", 228)], 403: [("skills", 259)], 404: [("weapons", 219)],
        501: [("weapons", 229)], 502: [("weapons", 229), ("skills", 280)],
        701: [("skills", 259)], 902: [("weapons", 219)], 908: [("weapons", 219)],
        1001: [("weapons", 219)],
    }.get(army_id, ()))
    for field, item_id in missing_labels:
        label = next((item["name"] for item in payload["filters"][field] if item["id"] == item_id), None)
        if not label:
            raise ValueError(f"Missing pinned {field} label {item_id} for army {army_id}")
        names = {**names, field: {**names[field], item_id: label}}
    all_units = payload["units"]
    chart_payload = payload
    sources = [reference, pinned]
    if army_id == 301:
        # Keep the older catalog roster, with the already verified November
        # Shadowcrow supplement and chart. Native families and limits must agree.
        supplement, shadow_source = read_pin(cache, "ari-shadowcrow", download)
        shadow, = (u for u in supplement["units"] if u["id"] == 1942)
        old_chart, new_chart = payload["fireteamChart"], supplement["fireteamChart"]
        if (old_chart["spec"] != new_chart["spec"] or old_chart["desc"] != new_chart["desc"]
                or old_chart["teams"] != [t for t in new_chart["teams"] if t["type"]]
                or [t for t in new_chart["teams"] if not t["type"]] != [
                    {"name": "Wildcard", "obs": "", "type": [], "units": [
                        {"min": 0, "max": 1, "name": "SHADOWCROW", "comment": "FTO",
                         "required": False, "slug": "shadowcrow-operator"}]}]):
            raise ValueError("Unexpected change in reviewed November Ariadna chart supplement.")
        chart_payload = supplement
        all_units = [*all_units, shadow]
        sources.append(shadow_source)
    # Empty placeholders in these immutable exports precede the actual weapon IDs.
    for uid, opt, blanks in {105: [(1216, 3, 2), (1216, 6, 3)], 701: [(1556, 7, 2)]}.get(army_id, ()):
        unit, = (u for u in all_units if u["id"] == uid)
        option, = (o for o in unit["profileGroups"][0]["options"] if o["id"] == opt)
        if option["weapons"][:blanks] != [{}] * blanks or len(option["weapons"]) != blanks + 4:
            raise ValueError("Unexpected weapon placeholders")
        option["weapons"] = option["weapons"][blanks:]
    if pin in {"nca", "tak"}:
        old, baseline = read_pin(cache, f"{pin}-old", download)
        sources.append(baseline)
        if old["fireteamChart"] != payload["fireteamChart"]:
            raise ValueError(f"Reconcile the {name} reference chart with the newer pin before importing.")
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
    withheld = expansion_withheld(payload, army_id) if expansion else {}
    undecoded = set()
    army_code_packages = {}
    for unit in all_units:
        unit_id = unit["id"]
        if army_id not in unit["factions"] or unit_id in OPTIONAL or (expansion and expansion_optional(unit)):
            continue
        if unit_id in withheld:
            units[unit_id] = Unit(id=unit_id, name=unit["name"], slug=unit["slug"], ava=0,
                                  notes=f"Unavailable in provisional integration: {withheld[unit_id]}")
            issues.append(Diagnostic(code="expansion-withheld-unit", severity="unverified",
                                     message=f"{name}: {unit['name']} withheld; {withheld[unit_id]}.",
                                     entities=(str(unit_id),), source=pinned))
            continue
        components = package_components(unit) if army_id in PACKAGES.get(unit_id, ()) else set()
        parent_ava = set()
        included = {(entry["group"], entry["option"])
                    for group in unit["profileGroups"] for option in group["options"]
                    if not option["disabled"] or (group["id"], option["id"]) in components or (pin == "wc" and unit_id == 380 and group["id"] == 1)
                    for entry in option["includes"]}
        servant = unit["slug"] in {"palbots", "remontnikbot-v-5-elektronik", "yudbots", "yaozao", "nasmat-remotes", "zondbots",
                                   "chaksa-servants"}
        for group in unit["profileGroups"]:
            cyberplug = reviewed_cyberplug(army_id, unit, group)
            bases = [base for base in group["profiles"] if base["ava"] >= 0]
            if cyberplug:
                bases = [base for base in bases if base["id"] == 1]
            if len(group["profiles"]) > 1 and not cyberplug and (len(bases) != 1 or any(
                    base["includes"] for base in group["profiles"] if base["ava"] < 0)):
                issues.append(Diagnostic(code="ambiguous-base", severity="unverified",
                                         message=f"Unit {unit_id} group {group['id']} has multiple base statlines.",
                                         source=pinned))
                continue
            base = bases[0] if bases else group["profiles"][0]
            alternates = [other for other in group["profiles"] if other["id"] != base["id"]]
            statline = decode_statline(base)
            group_id = group["id"]
            for option in group["options"]:
                bundled = (group_id, option["id"]) in included
                paired_charybdis = pin == "sph" and unit_id == 721 and group_id == 3 and option["id"] == 1
                # Scarface and Cordelia are two paid members of one mandatory package.
                paired_scarface = pin == "wc" and unit_id == 380 and group_id in {1, 3}
                if (option["disabled"] and not bundled and not paired_charybdis and not paired_scarface
                        and (group_id, option["id"]) not in components):
                    continue
                ancillary = bundled or option["swc"] == "-" or base["ava"] < 0
                if unit_id == 1091 and group_id == 2:
                    ancillary = True
                if not ancillary and (army_id not in DEPENDENCIES.get(unit_id, ())
                                      or group_id == (2 if unit_id == 146 else 1)):
                    parent_ava.add(base["ava"])
                # The November Hawkwood CoC row contains two empty weapon placeholders.
                # The December 4 screenshot and remaining raw rows identify all four actual weapons.
                if pin == "wc" and unit_id == 1556 and option["id"] == 7:
                    if sum(not weapon for weapon in option["weapons"]) != 2:
                        raise ValueError("Unexpected Hawkwood CoC weapon record.")
                    option = {**option, "weapons": [weapon for weapon in option["weapons"] if weapon]}
                swc = option["swc"]
                swc = -Decimal(swc[1:]) if swc.startswith("+") else Decimal(0 if swc == "-" else swc)
                key = profile_key(army_id, unit_id, group_id, base["id"], option["id"])
                if components and unit_id == 258 and group_id == 1:
                    swc += 2  # Account for Mirage-5 package SWC exactly once.
                puppet = unit_id == 1098 and group_id == 2 and not ancillary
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
                if components and unit_id == 1091 and group_id == 1:
                    attached.append(Attachment(profile_id=profile_key(army_id, unit_id, 2, 1, option["id"]),
                                               quantity=1, kind="alternate-form"))
                # The pinned exports encode the December 10 screenshot-verified profiles.
                screenshot_verified = (army_id == 909 and unit_id == 1556 and option["id"] == 7) or (army_id == 107 and unit_id in {1651, 1130, 1862, 1811, 1815}) or (army_id == 103 and unit_id == 1815)
                profiles[key] = Profile(
                    id=key, unit_id=unit_id, group_id=group_id, base_id=base["id"], option_id=option["id"],
                    name=option["name"], statline=statline, points=option["points"], swc=swc,
                    slots=0 if ancillary or servant or puppet or cyberplug else 1,
                    servant=servant, puppet=puppet, cyberplug=cyberplug,
                    troop_type=base["type"], category_id=group["category"],
                    orders={order["type"]: order["total"] for order in option["orders"]},
                    fto=bool(re.search(r"\bFTO\b", option["name"])), attached=(*attached, *(
                        Attachment(profile_id=profile_key(army_id, unit_id, group_id, other["id"], option["id"]),
                                   quantity=1, kind="alternate-form") for other in alternates if other["s"] != base["s"])),
                    alternate_profiles=tuple(profile_key(army_id, unit_id, group_id, other["id"], option["id"])
                                             for other in alternates),
                    source=shadow_source if army_id == 301 and unit_id == 1942 else pinned, overrides=(reference,) if screenshot_verified else (),
                    unresolved=("Unmapped item label in provisional roster.",) if expansion and any(
                        not item.name for values in items.values() for item in values) else (),
                    **items,
                )
                for other in alternates:
                    alt = profile_key(army_id, unit_id, group_id, other["id"], option["id"])
                    alternate_items = {f"base_{label}": decode_items(other, field, names)
                                       for field, label in (("skills", "skills"), ("equip", "equipment"), ("weapons", "weapons"))}
                    undecoded.update((field, item.id) for field, values in alternate_items.items() for item in values if not item.name)
                    profiles[alt] = profiles[key].model_copy(update={"id": alt, "base_id": other["id"], "name": other["name"],
                        "statline": decode_statline(other), "troop_type": other["type"],
                        "slots": 0, "points": 0, "swc": Decimal(0), "orders": {},
                        "alternate_profiles": (), "attached": (), "puppet": False,
                        "cyberplug": False, **alternate_items})
        if pin == "sph" and unit_id == 721:
            package, = unit["options"]
            if (package["disabled"] or package["points"] != 37 or package["swc"] != "0.5"
                    or {(entry["group"], entry["option"], entry["q"]) for entry in package["includes"]}
                    != {(1, 7, 1), (3, 1, 1)}):
                raise ValueError("Steel Phalanx Scylla FTO package differs from the reviewed pin.")
        elif pin == "wc" and unit_id == 380:
            # Validate the package totals against the two paid component rows, not the TAG chassis alone.
            if len(unit["options"]) != 3:
                raise ValueError("Unexpected White Company Scarface package count.")
            for package in unit["options"]:
                option_id = package["id"]
                tag = profiles[profile_key(army_id, unit_id, 1, 1, option_id)]
                engineer = profiles[profile_key(army_id, unit_id, 3, 1, 1)]
                if (package["disabled"] or package["points"] != tag.points + engineer.points
                        or Decimal(package["swc"]) != tag.swc + engineer.swc
                        or {(entry["group"], entry["option"], entry["q"]) for entry in package["includes"]}
                        != {(1, option_id, 1), (3, 1, 1)}
                        or {order["type"]: order["total"] for order in package["orders"]}
                        != {"REGULAR": 2, "TACTICAL": 1}
                        or tag.orders.get("REGULAR") != 1 or engineer.orders.get("REGULAR") != 1
                        or tag.orders.get("TACTICAL") != 1):
                    raise ValueError("White Company Scarface/Cordelia package differs from the reviewed pin.")
        elif unit["options"] and not components:
            issues.append(Diagnostic(code="unit-options-unmapped", severity="unverified",
                                     message=f"Unit-level options require mapping for {unit_id}.", source=pinned))
        if components or (pin == "sph" and unit_id == 721) or (pin == "wc" and unit_id == 380):
            for package in unit["options"]:
                if package["disabled"]:
                    continue
                members = []
                for entry in package["includes"]:
                    group_id, option_id = entry["group"], entry["option"]
                    if unit_id == 1091 and group_id == 2:
                        continue  # Alternate form, represented by the mounted purchase.
                    matches = [p.id for p in profiles.values() if p.unit_id == unit_id
                               and p.group_id == group_id and p.option_id == option_id and p.slots]
                    if len(matches) != 1:
                        raise ValueError(f"Ambiguous Army code package {unit_id}/{package['id']}")
                    members.extend(matches * entry["q"])
                if not members:
                    raise ValueError(f"Empty Army code package {unit_id}/{package['id']}")
                army_code_packages[f"{unit_id}/0/{package['id']}"] = tuple(members)
        if parent_ava:
            if len(parent_ava) != 1:
                raise ValueError(f"Unmapped AVA scope for {name} unit {unit_id}: {parent_ava}")
            ava = parent_ava.pop()
            units[unit_id] = Unit(id=unit_id, name=unit["name"], slug=unit["slug"],
                                  ava=None if ava == 255 else ava, notes=unit.get("notes"))
    for profile in profiles.values():
        for note in profile.unresolved:
            issues.append(Diagnostic(code="expansion-profile-coverage" if expansion else "profile-correction", severity="unverified", message=note,
                                     entities=(profile.id,), source=reference))
    if undecoded:
        issues.append(Diagnostic(code="expansion-item-labels" if expansion else "item-labels", severity="unverified",
                                 message=f"{name}: unmapped item labels {sorted(undecoded)}; IDs retained.",
                                 source=pinned))
    unit_ids = {unit["slug"]: unit["id"] for unit in all_units}
    if pin == "cha":
        unit_ids["denma-connolly-caledonian-zellenkrieger"] = unit_ids["denma-connolly"]
    if expansion:
        chart_source = shadow_source if army_id == 301 else pinned
        teams, allowances = expansion_chart(chart_payload["fireteamChart"], expansion, chart_source, unit_ids, profiles, units, issues)
        if army_id == 301 and not any(p.unit_id == 1942 and p.fto and p.slots for p in profiles.values()):
            issues.append(Diagnostic(code="shadowcrow-fto-unavailable", severity="unverified",
                message="November Ariadna chart includes Shadowcrow FTO, but the same pinned roster contains only the non-FTO option 4. No selectable Shadowcrow Fireteam member.",
                entities=("1942",), source=chart_source))
        issues.append(Diagnostic(code="expansion-provisional", severity="unverified",
                                 message=f"{name}: provisional pinned subset; full faction acceptance pending.",
                                 source=pinned))
    else:
        teams, allowances = fireteam_chart(chart_payload["fireteamChart"], document, reference, unit_ids, issues)
    for team in teams.values():
        for rule in (*team.members, *team.wildcards):
            if rule.unit_id not in units:
                raise ValueError(f"Fireteam row references an unavailable unit {rule.unit_id} in {name}")
    mutual = []
    for relation in payload["relations"]:
        relation_units = tuple(row["unit"] for row in relation["units"])
        if not all(unit_id in units for unit_id in relation_units):
            continue
        if expansion and len(relation_units) == 1 and army_id in DEPENDENCIES.get(relation_units[0], ()):
            continue  # Explicit profile dependencies are checked in list validation.
        if expansion and "max" not in relation:
            continue
        if not relation["group"]:
            # Keep source profile-group selectors instead of treating every
            # loadout of a related unit as consuming the same shared cap.
            scopes = defaultdict(set)
            unscoped = set()
            for row in relation["units"]:
                if "profile" in row:
                    scopes[row["unit"]].add(row["profile"])
                else:
                    unscoped.add(row["unit"])
            mutual.append(MutualLimit(
                unit_ids=tuple(dict.fromkeys(relation_units)), maximum=relation["max"],
                profile_groups={uid: tuple(sorted(groups)) for uid, groups in scopes.items()
                                if uid not in unscoped},
            ))
        elif pin == "tak" and payload["version"] == "7.26329.479" and relation == TAK_GROUPED_RELATION:
            # The live Army validator accepted these profiles together and both REMs without a Dozer.
            issues.append(Diagnostic(
                code="tak-independent-artillery-ava", severity="info",
                message="Official Army accepted Traktor Muls and Kuryers without a Dozer and accepted two of each alongside two Dozers. Each unit uses its own AVA 2.",
                entities=tuple(map(str, relation_units)), source=TAK_ARMY_CHECK,
            ))
        else:
            issues.append(Diagnostic(
                code="grouped-roster-relation", severity="unverified",
                message=f"{name} has an unverified grouped roster relation for unit IDs {relation_units}.",
                entities=tuple(map(str, relation_units)), source=pinned,
            ))
    if army_id == 103:
        issues.append(Diagnostic(code="crusade-konstantinos", severity="unverified",
                                 message="Local Crusade/Konstantinos Army validation conflicts with the pinned Wildcard row.",
                                 source=reference))
    return Army(id=army_id, faction=expansion.faction if expansion else "ALEPH" if pin == "sph" else "Ariadna" if pin in {"tak", "cha"} else "NA2" if pin == "wc" else "PanOceania", slug=slug, name=name,
                verification="partial" if expansion else "current" if pin in {"nca", "tak", "wc"} else coverage, reference_verification=coverage,
                units=units, profiles=profiles, teams=teams, allowances=allowances,
                mutual_limits=tuple(mutual), army_code_packages=army_code_packages, sources=tuple(sources))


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
    names["weapons"].setdefault(222, "Armed Turret (Rifle)")
    names["weapons"].setdefault(230, "AP Thunderbolt")
    names["equip"].setdefault(248, "TinBot (Repeater)")
    armies = {key: import_army(key, pin, root, cache, names, download, issues)
              for key, pin, _ in BASE_SECTORIALS}
    _, learning_source = repository_source(root, "notes/FT-listbuilding-learning.md")
    _, rules_source = repository_source(root, "rules/README.md")
    schema_text, schema_source = repository_source(root, CATALOG_SCHEMA)
    schema = json.loads(schema_text)
    tactics_text, tactics_source = repository_source(root, "InfinityListBuilder/data/tactical-rules.json")
    tactics = json.loads(tactics_text)
    if tactics["schema_version"] != 1:
        raise ValueError("Unsupported tactical rules version")
    tactical_rules = tuple(TacticalRule.model_validate(rule) for rule in tactics["rules"])
    catalogs = {}
    default_configurations = {}
    for key, pin, folder in SECTORIALS:
        if pin in EXPANSION_BY_PIN:
            expansion = EXPANSION_BY_PIN[pin]
            faction_issues = []
            # A broken newly authored catalog must not prevent an accepted
            # faction from loading. The regression gate reports missing IDs.
            from jsonschema import ValidationError as SchemaValidationError
            try:
                army = import_army(key, pin, root, cache, names, download, faction_issues)
                catalog, source = load_catalog(root, folder, army, schema)
                if len({block.id for block in catalog.blocks}) != len(catalog.blocks):
                    raise ValueError("Duplicate block IDs")
                all_configs = [config.id for block in catalog.blocks for config in block.configurations]
                if len(set(all_configs)) != len(all_configs):
                    raise ValueError("Duplicate configuration IDs")
                armies[key] = army
                issues.extend(faction_issues)
            except (OSError, ValueError, KeyError, TypeError, IndexError, SchemaValidationError) as exc:
                issues.append(Diagnostic(code="expansion-import-failed", severity="unverified",
                    message=f"{folder} ({key}) was not loaded: {exc}",
                    source=Source(path=expansion.reference, revision=expansion.commit)))
                continue
        else:
            army = armies[key]
            catalog, source = load_catalog(root, folder, army, schema)
        catalogs[key] = {block.id: block for block in catalog.blocks}
        defaults = catalog.migration.get("default_selections", [])
        # Provisional catalogs require an explicit P3 default decision.
        if defaults and (pin not in EXPANSION_BY_PIN or key in {101, 102, 105, 106, 701, 703}):
            default_configurations[key] = tuple(ConfigurationRef(block_id=item["block_id"], configuration_id=item["configuration_id"])
                                                for item in defaults if item["apply_on"] == "new_standard_draft")
        if len(catalogs[key]) != len(catalog.blocks):
            raise ValueError(f"Duplicate block IDs in {source.path}")
        issues.extend(Diagnostic(code="unmapped-catalog-source", severity="unverified",
                                 message=entry["reason"], entities=(entry["block_id"],), source=source)
                      for entry in catalog.unresolved)
        armies[key] = army.model_copy(update={"sources": (*army.sources, metadata_source, rules_source,
                                                           learning_source, schema_source, tactics_source, source)})
    snapshot = Snapshot(revision="", formats={"standard-300": GameFormat()}, armies=armies,
                        catalogs=catalogs, issues=tuple(issues), tactical_rules=tactical_rules,
                        default_configurations=default_configurations)
    snapshot = snapshot.model_copy(update={"catalog_audit": audit_catalog(snapshot)})
    for army_id, defaults in default_configurations.items():
        for default in defaults:
            block = snapshot.catalogs[army_id][default.block_id]
            config = next(c for c in block.configurations if c.id == default.configuration_id)
            if (block.primary_category != "cheerleaders" or config.fireteams
                    or not accepted_formations(snapshot.catalog_audit[army_id][config.id])):
                raise ValueError(f"Invalid default Cheerleaders configuration: {config.id}")
    return snapshot.model_copy(update={"revision": digest(snapshot.model_dump_json())})


def audit_report(snapshot: Snapshot) -> dict:
    report = {"revision": snapshot.revision, "armies": {}, "exact_equivalences": [],
              "issues": [issue.model_dump(mode="json") for issue in snapshot.issues], "configurations": []}
    for army_id, army in snapshot.armies.items():
        equivalents = defaultdict(list)
        summary = {"status": army.verification, "reference_status": army.reference_verification, "units": len(army.units),
                   "selectable": sum(bool(profile.slots or profile.servant or profile.puppet or profile.cyberplug) for profile in army.profiles.values()),
                   "bundled": sum(not profile.slots and not profile.servant and not profile.puppet and not profile.cyberplug for profile in army.profiles.values()),
                   "blocks": len(snapshot.catalogs[army_id]), "configurations": 0, "formation_checks": 0,
                   "valid": 0, "approved": 0, "conditional": 0, "tentative": 0, "unreviewed": 0,
                   "quarantined": 0, "rejected": 0, "superseded": 0}
        for block in snapshot.catalogs[army_id].values():
            for config in block.configurations:
                audit = snapshot.catalog_audit[army_id][config.id]
                status = effective_status(block, config)
                eligible = accepted_formations(audit)
                valid = bool(eligible)
                summary["configurations"] += 1
                summary["formation_checks"] += len(audit.formations)
                if valid:
                    summary["valid"] += 1
                disposition = (status if valid or status in {"rejected", "superseded"} else "quarantined")
                summary[disposition] += 1
                report["configurations"].append({**audit.model_dump(mode="json"), "army_id": army_id,
                                                  "status": status, "disposition": disposition})
                for formation in eligible:
                    equivalents[signature(config, formation.choices, formation.families)].append(
                        {"block_id": block.id, "configuration_id": config.id,
                         "choices": formation.choices, "families": formation.families})
        report["exact_equivalences"].extend({"army_id": army_id, "options": options}
                                            for options in equivalents.values() if len(options) > 1)
        report["armies"][army_id] = summary
    return report


def write_audit_markdown(report: dict, path: Path) -> None:
    lines = ["# Catalog audit", "", f"Snapshot {report['revision']}", "", "## Source issues", ""]
    lines.extend(f"- `{issue['code']}` · {issue['message']}" for issue in report["issues"]
                 if issue["severity"] != "info")
    lines.extend(("", "## Verified roster observations", ""))
    for issue in report["issues"]:
        if issue["severity"] == "info":
            lines.append(f"- {issue['message']} [{issue['source']['revision']}]({issue['source']['path']})")
    lines.extend(("", "## Equivalent configurations", ""))
    for equivalent in report["exact_equivalences"]:
        options = ", ".join(f"{item['configuration_id']} {item['choices']}" for item in equivalent["options"])
        lines.append(f"- Army {equivalent['army_id']}: {options}")
    lines.extend(("", "## Configuration checks", ""))
    for config in report["configurations"]:
        lines.extend((f"### {config['block_id']} / {config['configuration_id']}", "",
                      f"Status {config['status']}. Disposition {config['disposition']}.", ""))
        lines.extend(f"- {issue['code']}: {issue['message']}" for issue in config["diagnostics"])
        for choice in config["formations"]:
            selections = ", ".join(f"{key} {choice['families'].get(key, '')} {value}".replace("  ", " ")
                                   for key, value in choice["choices"].items()) or "Independent"
            diagnostics = "; ".join(f"{i['code']}: {i['message']}" for i in choice["diagnostics"])
            levels = ", ".join(f"{team} FT{level}" for team, level in choice["levels"].items())
            origin = "authored" if choice["authored"] else "derived"
            lines.append(f"- {selections} ({origin}) · {choice['points']} pts · {choice['swc_spent']} SWC spent"
                         f" · {choice['swc_bonus']} SWC bonus · {choice['slots']} slots"
                         f"{f' · {levels}' if levels else ''} · {diagnostics or 'valid for supported rules'}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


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
    report = audit_report(snapshot)
    (args.output / "import-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    write_audit_markdown(report, args.output / "catalog-audit.md")
    print(json.dumps(report["armies"], indent=2))
    print(f"{len(snapshot.issues)} diagnostics in {args.output / 'import-report.json'}")
    failures = [issue.message for issue in snapshot.issues if issue.code == "expansion-import-failed"]
    print(f"Imported {len(snapshot.armies)} of {len(SECTORIALS)} registered armies.")
    for failure in failures:
        print(f"PROVISIONAL IMPORT FAILED: {failure}")


if __name__ == "__main__":
    main()
