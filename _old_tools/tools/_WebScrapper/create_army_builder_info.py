#!/usr/bin/env python
# coding: utf-8

# In[87]:


from __future__ import annotations
import json
from typing import Any
import dataclasses


# In[88]:


from pathlib import Path

def _in_notebook():
    try:
        from IPython import get_ipython
        return get_ipython() is not None
    except Exception:
        return False

if _in_notebook():
    from nbconvert import PythonExporter
    import nbformat

    nb_path = Path.cwd() / "army_builder_dataclasses.ipynb"

    with nb_path.open("r", encoding="utf-8") as f:
        nb_node = nbformat.read(f, as_version=4)

    exporter = PythonExporter()
    body, _ = exporter.from_notebook_node(nb_node)

    nb_path.with_suffix(".py").write_text(body, encoding="utf-8")


# In[89]:


import sys
from pathlib import Path
import importlib

# Ensure current directory is on sys.path
cwd = Path.cwd()
if str(cwd) not in sys.path:
    sys.path.insert(0, str(cwd))

import army_builder_dataclasses as abd # type: ignore # noqa
importlib.reload(abd)


# In[90]:


def load_json(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# In[91]:


def parse_range_mod(value) -> int:
    """
    Converts a range modifier to int.
    Defaults to 0 if invalid.
    """
    if value is None:
        return 0

    if isinstance(value, int):
        return value

    if isinstance(value, str):
        v = value.strip()
        if v in ("", "-", "—"):
            return 0
        try:
            return int(v.replace("+", ""))
        except ValueError:
            return 0

    return 0


# In[92]:


def parse_ranges(data: dict | None) -> abd.WeaponRanges:
    if not data:
        return abd.WeaponRanges()

    def rb(x):
        if not x:
            return None

        return abd.RangeBand(
            max=int(x.get("max", 0)),
            mod=parse_range_mod(x.get("mod")),
        )


    return abd.WeaponRanges(
        short=rb(data.get("short")),
        med=rb(data.get("med")),
        long=rb(data.get("long")),
        max=rb(data.get("max")),
    )


# In[93]:


def parse_int_or_zero(value) -> int:
    """
    Converts a value to int.
    Returns 0 if value is None, '-', or not a valid integer.
    """
    if value is None:
        return 0

    if isinstance(value, int):
        return value

    if isinstance(value, str):
        v = value.strip()
        if v in ("", "-", "—"):
            return 0
        try:
            return int(v)
        except ValueError:
            return 0

    return 0


# In[94]:


AMMO_TYPE_MAP = {
    0: "-",
    2: "N",
    3: "AP",
    5: "N+E/M",
    6: "EXP",
    8: "Shock",
    9: "DA",
    10: "AP+DA",
    13: "AP+EXP",
    14: "E/M",
    18: "T2",
    21: "Smoke",
    22: "Eclipse",
    29: "Stun",
    30: "AP+Shock",
    37: "PARA",
    40: "AP+T2",
}
def parse_ammunition(value) -> str:
    """
    Converts an ammunition code to its string representation.
    Defaults to 'N' if unknown or missing.
    """
    if value is None:
        return "N"

    try:
        code = int(value)
    except (TypeError, ValueError):
        return "N"

    return AMMO_TYPE_MAP.get(code, "N")


# In[95]:


def load_metadata_n5(path: str | Path) -> abd.InfinityMetadata:
    raw = load_json(path)
    meta = abd.InfinityMetadata()

    for f in raw.get("factions", []):
        meta.sectorials[f["id"]] = abd.Sectorial(**f)

    for a in raw.get("ammunitions", []):
        meta.ammunitions[a["id"]] = abd.Ammunition(**a)

    for w in raw.get("weapons", []):
        mode = w.get("mode")
        unique_id=w["id"]
        name=w["name"]
        if mode:
            unique_id = f"{unique_id}_{mode}" 

        meta.weapons[unique_id] = abd.Weapon(
            id=w["id"],
            type=w["type"],
            name=name,
            mode=mode,
            ammunition=parse_ammunition(w.get("ammunition")),
            burst=parse_int_or_zero(w.get("burst")),
            damage=parse_int_or_zero(w.get("damage")),
            saving=w["saving"],
            savingNum=parse_int_or_zero(w.get("savingNum")),
            properties=w.get("properties", []),
            distance=parse_ranges(w["distance"]),
        )

    for s in raw.get("skills", []):
        meta.skills[s["id"]] = abd.NamedEntity(**s)

    for e in raw.get("equips", []):
        meta.equips[e["id"]] = abd.NamedEntity(**e)

    for h in raw.get("hack", []):
        meta.hack.append(abd.HackProgram(**h))

    for m in raw.get("martialArts", []):
        meta.martial_arts.append(abd.MartialArtLevel(**m))

    for t in raw.get("metachemistry", []):
        meta.metachemistry[t["id"]] = abd.MetaChemTableEntry(**t)

    for b in raw.get("booty", []):
        meta.booty[b["id"]] = abd.BootyTableEntry(**b)

    return meta


# In[96]:


def resolve_skills(items, meta) -> list[abd.SkillRef]:
    out = []
    for s in items or []:
        skill = meta.skills.get(s["id"])
        if skill:
            out.append(
                abd.SkillRef(
                    skill=skill,
                    order=s.get("order"),
                    extra=s.get("extra"),
                )
            )
    return out


# In[97]:


def resolve_equip(items, meta) -> list[abd.EquipRef]:
    out = []
    for e in items or []:
        equip = meta.equips.get(e["id"])
        if equip:
            out.append(
                abd.EquipRef(
                    equip=equip,
                    order=e.get("order"),
                )
            )
    return out


# In[98]:


def resolve_weapons(items, meta):
    out = []

    for w in items or []:
        wid = w.get("id")
        if wid is None:
            continue

        lookup_id = str(wid)
        weapons = []

        for key, weapon in meta.weapons.items():
            key_id = str(key)
            if key_id == lookup_id or key_id.startswith(f"{lookup_id}_"):
                weapons.append(weapon)

        if weapons is None:
            continue 

        for weapon in weapons:
            out.append(
                abd.WeaponRef(
                    weapon=weapon,
                    order=w.get("order"),
                )
            )

    return out


# In[99]:


PROFILE_TYPE_MAP = {
    1: "LI",
    2: "MI",
    3: "HI",
    4: "TAG",
    5: "REM",
    6: "SK",
    7: "WB",
    8: "VH"
}


# In[100]:


def parse_profile(p, meta) -> abd.Profile:
    return abd.Profile(
        id=p["id"],
        name=p["name"],
        move=p["move"],
        cc=p["cc"],
        bs=p["bs"],
        ph=p["ph"],
        wip=p["wip"],
        arm=p["arm"],
        bts=p["bts"],
        w=p["w"],
        s=p["s"],
        ava=p["ava"],
        type=PROFILE_TYPE_MAP.get(p["type"], "UNKNOWN"),
        skills=resolve_skills(p.get("skills"), meta),
        equip=resolve_equip(p.get("equip"), meta),
    )


# In[101]:


def parse_swc(raw_swc) -> float:
    if raw_swc is None:
        return 0.0

    s = str(raw_swc).strip()

    if s in {"", "-", "—"}:
        return 0.0
    if s.startswith("+"):
        return -float(s[1:])
    return float(s)


# In[102]:


def parse_option(o, meta) -> abd.Option:
    return abd.Option(
        id=o["id"],
        name=o["name"],
        points=o["points"],
        swc=parse_swc(o["swc"]),
        minis=o["minis"],
        disabled=o["disabled"],
        weapons=resolve_weapons(o.get("weapons"), meta),
        skills=resolve_skills(o.get("skills"), meta),
        equip=resolve_equip(o.get("equip"), meta),

        peripherals=[
            abd.PeripheralRef(unit_id=p["id"])
            for p in o.get("peripheral", [])
            if isinstance(p, dict) and "id" in p
        ],        
    )


# In[103]:


def parse_peripherals_from_filters(filters: dict) -> dict[int, abd.PeripheralCatalogEntry]:
    out: dict[int, abd.PeripheralCatalogEntry] = {}
    for p in filters.get("peripheral", []):
        out[p["id"]] = abd.PeripheralCatalogEntry(
            id=p["id"],
            name=p["name"],
            mercs=bool(p.get("mercs", False)),
        )
    return out     


# In[104]:


def load_all_armies(
    meta: abd.InfinityMetadata,
    army_file: str | Path,
    base_path: str | Path,
) -> abd.InfinityArmies:
    base_path = Path(base_path)
    army_file = Path(army_file)
    full_path = army_file if army_file.is_absolute() else (base_path / army_file)

    result = abd.InfinityArmies(meta=meta)

    if not hasattr(result, "armies_by_sectorial"):
        result.armies_by_sectorial = {}
    if not hasattr(result, "units_by_id"):
        result.units_by_id = {}
    if not hasattr(result, "units_by_canonical"):
        result.units_by_canonical = {}

    with full_path.open("r", encoding="utf-8") as f:
        sectorials: list[dict[str, Any]] = json.load(f)

    if not isinstance(sectorials, list):
        raise TypeError(f"Expected merged JSON to be list[dict], got {type(sectorials)}")

    sectorial_peripherals_accum: dict[str, dict[int, abd.PeripheralCatalogEntry]] = {}

    for sec in sectorials:
        if not isinstance(sec, dict):
            continue
        if "name" not in sec or "parent_name" not in sec:
            continue

        sectorial_name = sec["name"]
        parent_name = sec["parent_name"]

        # --------------------------------------------------
        # Peripherals: MERGE across all occurrences of this sectorial
        # --------------------------------------------------
        filters = sec.get("filters", {}) or {}
        periph = parse_peripherals_from_filters(filters)

        sp = sectorial_peripherals_accum.setdefault(sectorial_name, {})
        for pid, entry in periph.items():
            sp.setdefault(pid, entry)

        for sid, sectorial in meta.sectorials.items():
            if sectorial.name == sectorial_name:
                meta.sectorials[sid] = dataclasses.replace(
                    sectorial,
                    peripherals=sp,
                )
                break

        # --------------------------------------------------
        # Parse units into abd.Unit object model
        # --------------------------------------------------
        units_raw = sec.get("units", []) or []
        if not isinstance(units_raw, list):
            units_raw = []

        units_parsed: dict[int, abd.Unit] = {}

        for u in units_raw:
            if not isinstance(u, dict):
                continue

            # sectorials list (ids live in "factions" in the raw JSON)
            unit_sectorials = [
                meta.sectorials[sid]
                for sid in u.get("factions", [])
                if sid in meta.sectorials
            ]

            pgs: list[abd.ProfileGroup] = []
            for pg in u.get("profileGroups", []) or []:
                if not isinstance(pg, dict):
                    continue

                pgs.append(
                    abd.ProfileGroup(
                        id=pg["id"],
                        isc=pg["isc"],
                        category=pg["category"],
                        profiles=[parse_profile(p, meta) for p in (pg.get("profiles", []) or [])],
                        options=[parse_option(o, meta) for o in (pg.get("options", []) or [])],
                    )
                )

            unit = abd.Unit(
                id=u["id"],
                canonical=u["canonical"],
                name=u["name"],
                isc=u["isc"],
                slug=u["slug"],
                sectorials=unit_sectorials,
                profile_groups=pgs,
            )

            units_parsed[unit.id] = unit

            # Global indexes (now Unit objects)
            result.units_by_id[unit.id] = unit
            result.units_by_canonical.setdefault(unit.canonical, []).append(unit)

        # Store a “sectorial entry” with parsed units
        sec_parsed = dict(sec)
        sec_parsed["units"] = units_parsed
        # optional compatibility key (your iter_sectorials accepts parent or parent_name) :contentReference[oaicite:4]{index=4}
        sec_parsed.setdefault("parent", parent_name)

        # IMPORTANT: armies_by_sectorial is list-of-sectorial-dicts
        result.armies_by_sectorial.setdefault(sectorial_name, []).append(sec_parsed)

    return result


# In[ ]:


import pickle
import gzip
from pathlib import Path
import time
import os

def save_armies_atomic(obj, path: str | Path, retries: int = 5) -> None:
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")

    with gzip.open(tmp, "wb") as f:
        pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)

    for i in range(retries):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.2)

    raise PermissionError(f"Could not replace {path}; file may still be in use.")   


# In[ ]:


def main() -> None:
    BASE_PATH = "../info/_Army Building"
    meta = load_metadata_n5(f"{BASE_PATH}/metadata_n5.json")

    input_file = Path("merged_army_builder.json")
    armies = load_all_armies(
        meta=meta,
        army_file=input_file,
        base_path=BASE_PATH,
    )
    save_armies_atomic(armies, "infinity_armies.pkl.gz")


if __name__ == "__main__":
    main()


# In[108]:


import sys
from pathlib import Path

def _in_notebook():
    try:
        from IPython import get_ipython
        return get_ipython() is not None
    except Exception:
        return False

if _in_notebook():
    from nbconvert import PythonExporter
    import nbformat

    nb_path = Path.cwd() / "create_army_builder_info.ipynb"

    with nb_path.open("r", encoding="utf-8") as f:
        nb_node = nbformat.read(f, as_version=4)

    exporter = PythonExporter()
    body, _ = exporter.from_notebook_node(nb_node)

    nb_path.with_suffix(".py").write_text(body, encoding="utf-8")


# In[ ]:




