"""Normalize identifiable catalog entries while retaining source evidence."""

import hashlib
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from .models import Army, BlockMember, BlockRating, BlockTemplate, BlockVariant, CatalogQuote, Diagnostic, Source

BLOCK_ID = r"(?:MO-FT|KES-[A-Z]+|LT)-\d+[A-Z]?"
EXACT = re.compile(r"(?<![\d/])(\d{1,4})/(\d{1,2})(?![\d./])")
HEADING = re.compile(rf"(?m)^### ({BLOCK_ID}) — (.+)$")
FAMILIES = {
    "military orders": "ft-mo-01", "mo": "ft-mo-01", "order sergeants": "ft-mo-02",
    "order sergeant": "ft-mo-02", "os": "ft-mo-02", "crusade": "ft-mo-03", "velox": "ft-mo-04",
    "fennecs": "fennecs", "kestrel": "kestrel", "armored": "armored", "colcorp": "colcorp",
}


def discovery(root: Path, folder: str) -> tuple[Path, ...]:
    faction = root / "notes" / "factions" / folder
    paths = [faction / "list-building" / "list-building-blocks.md"]
    paths.extend(sorted((faction / "list-building").glob("*.md")))
    paths.append(faction / "list-building-blocks.md")
    paths.extend(sorted((faction / "fireteams").glob("*.md")))
    return tuple(path for path in dict.fromkeys(paths) if path.is_file())


def status(text: str, default="unreviewed"):
    if re.search(r"\b(?:tentative|revised proposal|not (?:yet )?(?:user-)?approved)\b", text, re.I):
        return "tentative"
    if re.search(r"\b(?:reinstated|approved)\b", text, re.I):
        return "approved"
    if "conditional" in text.casefold():
        return "conditional"
    return default


def formation(text: str):
    match = re.search(r"\b(" + "|".join(FAMILIES) + r")\s+(Duo|Haris|Core)\b", text, re.I)
    family = FAMILIES[match[1].casefold()] if match else None
    kinds = tuple(dict.fromkeys(kind.lower() for kind in re.findall(r"\b(Duo|Haris|Core)\b", text, re.I)))
    return family, kinds


def quote(text: str, formation_text: str = "") -> CatalogQuote | None:
    cost = re.search(r"(?<![\d/])(\d+)(?: pts )?/\s*([+-]?\d+(?:\.\d+)?)(?: SWC )?(?:/\s*(\d+))?", text)
    if not cost:
        return None
    level = re.search(r"\bFT([1-5])\b", formation_text)
    return CatalogQuote(points=int(cost[1]), net_swc=Decimal(cost[2]),
                        slots=int(cost[3]) if cost[3] else None, level=int(level[1]) if level else None)


def import_catalog(root: Path, folder: str, army: Army, learning: str,
                   learning_source: Source, issues: list[Diagnostic]):
    records: dict[str, BlockTemplate] = {}
    sources = []
    profiles = defaultdict(list)
    for profile in army.profiles.values():
        if profile.slots:
            profiles[profile.unit_id, profile.option_id].append(profile)

    def issue(code, message, block_id, source):
        issues.append(Diagnostic(code=code, severity="unverified", message=message,
                                 entities=(block_id,), source=source))

    def member(unit, option, block_id, source, quantity=1, tags=()):
        matches = profiles[int(unit), int(option)]
        if len(matches) != 1:
            issue("catalog-profile", f"Cannot resolve {unit}/{option} to one exact purchase profile.", block_id, source)
        return BlockMember(unit_id=int(unit), option_id=int(option),
                           profile_id=matches[0].id if len(matches) == 1 else None,
                           quantity=quantity, tags=tags)

    for path in discovery(root, folder):
        text = path.read_text(encoding="utf-8")
        sha = hashlib.sha256(text.encode()).hexdigest()
        source = Source(path=path.relative_to(root).as_posix(), revision=f"sha256:{sha}", digest=sha)
        sources.append(source)
        for heading in HEADING.finditer(text):
            block_id, title = heading.groups()
            after = text[heading.end():]
            boundary = re.search(r"(?m)^#{2,3} ", after)
            body = (after[:boundary.start()] if boundary else after).strip()
            location = source.model_copy(update={"line": text.count("\n", 0, heading.start()) + 1})
            if block_id in records:
                # Split catalogs can repeat a navigational or legacy copy.
                if records[block_id].rationale != body:
                    issue("duplicate-catalog-id", "A second catalog definition differs; first source retained.",
                          block_id, location)
                continue
            category = re.search(r"(?m)^- Category:\s*([^;\n]+)", body)
            ranking = re.search(r"(?m)^- Rating:\s*([A-F][+−-]?)", body)
            formation_line = re.search(r"(?m)^- (?:Formation: )?([^\n]*(?:FT[1-5]|Formation: Solo)[^\n]*)", body)
            family, kinds = formation(formation_line[1].split("FT", 1)[0] if formation_line else "")
            cost_line = re.search(r"(?m)^- Base cost:\s*(.+)$", body)
            formation_text = formation_line[1] if formation_line else ""
            base_quote = quote(cost_line[1] if cost_line else formation_text, formation_text)
            base = []
            variants = []
            table = None
            for line in body.splitlines():
                cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
                if line.startswith("| Member |"):
                    table = "base"
                elif line.startswith("| Alternate configuration"):
                    table = "alternates"
                elif not line.startswith("|"):
                    table = None
                if table == "base" and len(cells) > 3 and (exact := EXACT.fullmatch(cells[1])):
                    qty = int(cells[2]) if len(cells) == 7 and cells[2].isdigit() else 1
                    tags = tuple(tag.strip() for tag in cells[-1].split(";") if tag.strip())
                    row = member(*exact.groups(), block_id, location, qty, tags)
                    base.append(row)
                    offset = 1 if len(cells) == 7 else 0
                    if row.profile_id:
                        profile = army.profiles[row.profile_id]
                        if cells[2 + offset].isdigit() and int(cells[2 + offset]) != profile.points:
                            issue("catalog-cost", f"{cells[1]} catalog points differ from pinned points.", block_id, location)
                elif line.startswith("- Members:"):
                    base.extend(member(*match.groups(), block_id, location)
                                for match in re.finditer(r"\((\d+)/(\d+),", line))
                elif table == "alternates" and (matches := list(EXACT.finditer(cells[0]))):
                    variant_family, variant_kinds = formation(cells[1])
                    variant_members = tuple(member(*match.groups(), block_id, location) for match in matches)
                    if "×" in cells[0] or re.search(r"\b(?:x|X)\s*\d", cells[0]):
                        change = "unresolved"
                        issue("catalog-quantity", "Alternate quantity requires manual reconciliation.", block_id, location)
                    else:
                        change = "configuration"
                    identity = ",".join(f"{row.unit_id}/{row.option_id}" for row in variant_members)
                    variants.append(BlockVariant(
                        id=f"{block_id}:{variant_family}:{'/'.join(variant_kinds)}:{identity}",
                        description=line, members=variant_members, change=change, source=location,
                        formations=variant_kinds, family_id=variant_family, status=status(line),
                        quote=quote(cells[2], cells[1]),
                    ))
                elif line.startswith(("- Optional", "- Conditional, deprioritized substitution")):
                    change = "addition" if line.startswith("- Optional additions") else "substitution"
                    matches = list(EXACT.finditer(line.split("),", 1)[0]))
                    variant_members = ()
                    if block_id == "MO-FT-01" and change == "addition":
                        for quantity in (1, 2):
                            variants.append(BlockVariant(
                                id=f"{block_id}:add-combi:{quantity}", description=line,
                                members=(member(1560, 1, block_id, location, quantity),), change=change,
                                source=location, family_id=family, formations=kinds, status="conditional",
                            ))
                        continue
                    if matches and (int(matches[0][1]), int(matches[0][2])) in profiles:
                        variant_members = (member(*matches[0].groups(), block_id, location),)
                    if not variant_members:
                        issue("catalog-prose-variant", "Prose variant requires exact member mapping.", block_id, location)
                    variants.append(BlockVariant(
                        id=f"{block_id}:{change}:{len(variants) + 1}", description=line,
                        members=variant_members, change=change if variant_members else "unresolved",
                        source=location, family_id=family, formations=kinds, status="conditional",
                    ))
            if not base and block_id in {"LT-02", "LT-05", "LT-08"}:
                first = body.splitlines()[0] if block_id != "LT-02" else body.splitlines()[1]
                if block_id == "LT-02":
                    first = next(line for line in body.splitlines() if line.startswith("- Military Orders Core"))
                    matches = re.findall(r"(\d+)/(\d+)\s+\d+/[\d.]+", first)
                else:
                    matches = re.findall(r"\((\d+)/(\d+)\)", first.split(" = ", 1)[0])
                base.extend(member(*pair, block_id, location) for pair in matches)
                if not family:
                    family, kinds = formation(title)
            if not base:
                issue("catalog-prose-base", "Base composition needs a structured mapping.", block_id, location)
            if kinds and family is None:
                issue("catalog-family", "The formation is mentioned without a recognized family.", block_id, location)
            tags = re.search(r"(?m)^- Tags(?:/providers)?: (.+)$", body)
            record_status = status(title, "approved" if block_id.startswith(("MO-FT", "KES")) else "tentative")
            records[block_id] = BlockTemplate(
                id=block_id, title=title, category=category[1].strip() if category else None,
                family_id=family, formations=kinds, base=tuple(base), variants=tuple(variants),
                rating=ranking[1] if ranking else None, status=record_status,
                tags=tuple(tag.strip() for tag in tags[1].split(",") if tag.strip()) if tags else (),
                rationale=body, source=location,
                quote=base_quote,
            )
        scope = ""
        family_scope = ""
        section_lines = []
        headers = []
        for index, line in enumerate(text.splitlines(), start=1):
            location = source.model_copy(update={"line": index})
            if line.startswith("## "):
                family_scope = line[3:]
                section_lines = []
            if line.startswith(("## ", "### ")):
                scope = line.split(" ", 1)[1]
            if line and not line.startswith(("#", "|")):
                section_lines.append(line)
            if not line.startswith("|"):
                headers = []
            if line.startswith("| Rank") or line.startswith("| Priority"):
                headers = [cell.strip().casefold() for cell in line.strip("|").split("|")]
            if line.startswith("|") and (match := re.search(rf"\b({BLOCK_ID})\s+—\s+([^|\n]+)", line)):
                block_id, title = match.groups()
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                rating = re.search(r"(?<!\w)([A-F][+−-]?)(?!\w)", cells[0])
                rank = re.match(r"\d+", cells[0])
                ranked = (BlockRating(grade=rating[1], rank=int(rank[0]) if rank else None,
                                      scope=scope, source=location),) if rating else ()
                if block_id in records:
                    old = records[block_id]
                    records[block_id] = old.model_copy(update={"rankings": (*old.rankings, *ranked)})
                    continue
                tags = ()
                base_quote = None
                if block_id in {"MO-FT-149", "MO-FT-150", "MO-FT-151"}:
                    escort = EXACT.search(cells[2])
                    base = (member(1561, 3, block_id, location), member(*escort.groups(), block_id, location))
                    variants = tuple(BlockVariant(
                        id=f"{block_id}:commander:{option}", description=line, source=location,
                        members=(member(1561, option, block_id, location), base[1]),
                        formations=("duo",), family_id="ft-mo-01", status="conditional",
                    ) for option in (1, 2))
                    family, kinds, record_status = "ft-mo-01", ("duo",), "approved"
                else:
                    columns = dict(zip(headers, cells))
                    composition = next((value for label, value in columns.items()
                                        if "members" in label or "escort" in label), "")
                    formation_cell = next((value for label, value in columns.items()
                                           if label.startswith(("formation", "family"))), "")
                    family, kinds = formation(formation_cell.split("FT", 1)[0])
                    pairs = re.findall(r"(?<![\d/])(\d+)/(\d+)\s+\d+/[+\d.]+", composition)
                    if any(label.startswith("exact escort") for label in columns):
                        shared = next((section for section in reversed(section_lines)
                                       if section.startswith(("Shared anchor:", "Every alternative includes",
                                                              "All alternatives use", "Every row includes"))), "")
                        anchor = EXACT.search(shared)
                        if anchor:
                            pairs.insert(0, anchor.groups())
                        else:
                            pairs = []
                    base = tuple(member(*pair, block_id, location) for pair in pairs)
                    variants = ()
                    tag_cell = next((value for label, value in columns.items() if label.startswith("capability")), "")
                    tags = tuple(tag.strip() for tag in tag_cell.split(";") if tag.strip())
                    total = next((value for label, value in columns.items() if label.startswith("total")), "")
                    base_quote = quote(total, formation_cell)
                    listed = any(re.search(r"\b(?:user approved|added to (?:the )?selectable catalog)\b", context, re.I)
                                 for context in section_lines)
                    record_status = status(line, status(scope, "approved" if listed else "unreviewed"))
                    limits = {"duo": 2, "haris": 3, "core": 3}
                    if not base or not family or not kinds or len(base) < min(limits[kind] for kind in kinds):
                        issue("catalog-ranked-row", "Ranked row needs additional member or formation mapping.",
                              block_id, location)
                        base = ()
                    elif family_scope.startswith("De Fersen") and "conditional" in scope.casefold():
                        record_status = "conditional"
                records[block_id] = BlockTemplate(
                    id=block_id, title=title.strip(), family_id=family, formations=kinds,
                    rating=rating[1] if rating else None, base=base, variants=variants,
                    status=record_status, rationale=line, source=location, tags=tags, rankings=ranked, quote=base_quote,
                )
    # Current learning decisions take precedence over older recommendation text.
    history = {"MO-FT-02": "superseded", "MO-FT-03": "rejected", "MO-FT-09": "rejected",
               "MO-FT-18": "superseded", "KES-CH-01": "rejected", "KES-CM-02": "rejected",
               "KES-SG-01": "conditional", "MO-FT-05": "approved"}
    prefix = "MO-" if folder == "MO" else "KES-"
    for block_id, decision in history.items():
        if not block_id.startswith(prefix):
            continue
        evidence = [line for line in learning.splitlines() if block_id in line]
        evidence.extend(line for path in discovery(root, folder)
                        for line in path.read_text(encoding="utf-8").splitlines()
                        if block_id in line and line.startswith("- "))
        if not evidence:
            continue
        if block_id in records:
            records[block_id] = records[block_id].model_copy(update={"status": decision})
        else:
            records[block_id] = BlockTemplate(id=block_id, title=block_id, status=decision,
                                              rationale="\n".join(evidence), source=learning_source)
    return records, tuple(sources)
