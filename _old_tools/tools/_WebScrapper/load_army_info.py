#!/usr/bin/env python
# coding: utf-8

# In[ ]:


from __future__ import annotations
import re

from typing import Any, Dict, List, Tuple, Iterable
import pandas as pd
import json


# In[ ]:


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


# In[ ]:


import sys
from pathlib import Path
import importlib

# Ensure current directory is on sys.path
cwd = Path.cwd()
if str(cwd) not in sys.path:
    sys.path.insert(0, str(cwd))

import army_builder_dataclasses as abd # type: ignore # noqa

importlib.reload(abd)


# In[4]:


import gzip
import pickle
from pathlib import Path

def load_armies(path: str | Path):
    path = Path(path)

    try:
        with gzip.open(path, "rb") as f:
            return pickle.load(f)

    except EOFError as e:
        raise RuntimeError(
            f"{path} appears truncated/corrupted (gzip ended early). "
            f"Recreate the file (re-run the build) or restore from backup."
        ) from e

    except OSError as e:
        # gzip CRC / format issues often surface as OSError
        raise RuntimeError(
            f"{path} is not a valid gzip stream or is corrupted. "
            f"Recreate the file (re-run the build) or restore from backup."
        ) from e


# In[5]:


armies: abd.InfinityArmies = load_armies("infinity_armies.pkl.gz")


# In[6]:


def normalize_name(name: str) -> str:
    name = name.lower()
    name = re.sub(r"\s*\[.*?\]\s*", "", name)  # remove [ ... ]
    return name.strip()


# In[7]:


def describe_unit_option(option) -> str:
    lines = []

    # ---- weapons (deduplicated by name, order preserved) ----
    seen = set()
    weapon_names = []
    for w in option.weapons:
        if not w.weapon:
            continue
        name = w.weapon.name
        if name in seen:
            continue
        seen.add(name)
        weapon_names.append(name)

    weapons = ", ".join(weapon_names) or "—"

    # ---- option tags (skills like NCO, Paramedic, Hacker, etc.) ----
    tags = []
    for s in option.skills:
        if s.skill and s.skill.name:
            tags.append(s.skill.name)

    tags_str = f" [{' ,'.join(tags)}]" if tags else ""

    lines.append(
        f"'{option.name}'{tags_str}: weapons = [{weapons}]"
    )
    return "\n".join(lines)


# In[8]:


def build_extras_lookup(sectorial: dict) -> dict[int, str]:
    """
    Build {extra_id: extra_name} from sectorial["filters"]["extras"].
    """
    out: dict[int, str] = {}
    filters = sectorial.get("filters") or {}
    extras = filters.get("extras") or []
    if isinstance(extras, list):
        for e in extras:
            if not isinstance(e, dict):
                continue
            eid = e.get("id")
            name = e.get("name")
            if isinstance(eid, int) and isinstance(name, str):
                out[eid] = name
    return out


def _map_extra_values(extra: Any, extras_lookup: dict[int, str]) -> Any:
    """
    Map extra (int or list[int]) -> name(s) using extras_lookup.
    Falls back to the original value if unknown.
    """
    if extra is None:
        return None

    def map_one(x: Any) -> Any:
        if isinstance(x, int):
            return extras_lookup.get(x, x)
        return x

    if isinstance(extra, (list, tuple)):
        return [map_one(x) for x in extra]
    return map_one(extra)


# In[9]:


# ============================================================
# Helpers
# ============================================================

def _stringify_extra(extra: Any) -> str:
    if extra is None:
        return ""
    if isinstance(extra, (list, tuple)):
        if len(extra) == 0:
            return ""
        if len(extra) == 1:
            return str(extra[0])
        return json.dumps(extra, ensure_ascii=False)
    return str(extra)

def _named(x) -> str:
    return getattr(x, "name", str(x))

def _skill_cell(skill_ref: Any, extras_lookup: dict[int, str]) -> Any:
    raw_extra = getattr(skill_ref, "extra", None)
    mapped = _map_extra_values(raw_extra, extras_lookup)
    s = _stringify_extra(mapped)
    return True if s == "" else s

def _equip_cell(equip_ref) -> Any:
    s = _stringify_extra(getattr(equip_ref, "extra", None))
    return True if s == "" else s

def _weapon_cell(weapon_ref) -> Any:
    """
    One column per weapon name. Cell is:
      - True if no metadata worth preserving
      - else "mode=...;ammo=...;props=..."
    """
    w = weapon_ref.weapon
    parts: List[str] = []

    mode = getattr(w, "mode", None)
    if mode:
        parts.append(f"mode={mode}")

    ammo = getattr(w, "ammunition", None)
    if ammo and ammo != "N":
        parts.append(f"ammo={ammo}")

    props = getattr(w, "properties", None) or []
    if props:
        parts.append("props=" + ",".join(map(str, props)))

    return True if not parts else ";".join(parts)

def _bool_any(x) -> bool:
    try:
        return bool(x) and len(x) > 0
    except Exception:
        return bool(x)


# In[ ]:


# ============================================================
# Iterators (split loops)
# ============================================================

def iter_sectorials(sectorials: list[dict]) -> Iterable[dict]:
    for sectorial in sectorials:
        if not isinstance(sectorial, dict):
            continue
        if "name" not in sectorial:
            continue
        # accept either parsed ("parent") or raw ("parent_name")
        if "parent" not in sectorial and "parent_name" not in sectorial:
            continue
        yield sectorial


def iter_units(sectorial: dict) -> Iterable[Any]:
    """
    Supports:
      - sectorial["units"] as dict[int, Unit]   (parsed/object model)
      - sectorial["units"] as list[dict]        (raw JSON)
    """
    units = sectorial.get("units", None)

    if units is None:
        return

    # Parsed/object model: {unit_id: Unit}
    if isinstance(units, dict):
        for unit in units.values():
            yield unit
        return

    # Raw JSON: [{"id":..., "profileGroups":...}, ...]
    if isinstance(units, list):
        for unit in units:
            yield unit
        return

    # Unknown shape: skip
    return

def iter_profile_groups(unit: Any) -> Iterable[Any]:
    for pg in getattr(unit, "profile_groups", []) or []:
        yield pg

def iter_profiles(profile_group: Any) -> Iterable[Any]:
    for profile in getattr(profile_group, "profiles", []) or []:
        yield profile

def iter_options(profile_group: Any) -> Iterable[Any]:
    for opt in getattr(profile_group, "options", []) or []:
        yield opt


# In[11]:


# ============================================================
# Per-object extraction
# ============================================================

def extract_profile_fields(profile: Any) -> Dict[str, Any]:
    return {
        "profile_name": getattr(profile, "name", None),
        "unit_type": getattr(profile, "type", None),  # LI/HI/MI/WB/TAG/etc
        "move": getattr(profile, "move", None),
        "cc": getattr(profile, "cc", None),
        "bs": getattr(profile, "bs", None),
        "ph": getattr(profile, "ph", None),
        "wip": getattr(profile, "wip", None),
        "arm": getattr(profile, "arm", None),
        "bts": getattr(profile, "bts", None),
        "w": getattr(profile, "w", None),
        "s": getattr(profile, "s", None),
        "ava": getattr(profile, "ava", None),
        "profile_has_peripheral": _bool_any(getattr(profile, "peripherals", None)),
    }

def extract_profile_skills(profile: Any, extras_lookup: dict[int, str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for sr in getattr(profile, "skills", []) or []:
        out[f"skill::{_named(sr.skill)}"] = _skill_cell(sr, extras_lookup)
    return out


def extract_option_skills(option: Any, extras_lookup: dict[int, str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for sr in getattr(option, "skills", []) or []:
        out[f"skill::{_named(sr.skill)}"] = _skill_cell(sr, extras_lookup)
    return out

def extract_profile_equip(profile: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for er in getattr(profile, "equip", []) or []:
        out[f"equip::{_named(er.equip)}"] = _equip_cell(er)
    return out

def extract_option_fields(option: Any) -> Dict[str, Any]:
    return {
        "option_raw_name": getattr(option, "name", None),
        "option_name": describe_unit_option(option),   # requested
        "points": getattr(option, "points", None),
        "swc": getattr(option, "swc", None),
        "option_has_peripheral": _bool_any(getattr(option, "peripherals", None)),
    }

def extract_option_equip(option: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for er in getattr(option, "equip", []) or []:
        out[f"equip::{_named(er.equip)}"] = _equip_cell(er)
    return out

def extract_option_weapons(option: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for wr in getattr(option, "weapons", []) or []:
        # One column per weapon name (note: multiple refs with different modes will overwrite;
        # if you need aggregation, see comment below.)
        out[f"weapon::{_named(wr.weapon)}"] = _weapon_cell(wr)
    return out


# In[12]:


def build_option_row(
    faction_name: str,
    sectorial_name: str,
    unit_name: str,
    classification_id: Any,
    extras_lookup: dict[int, str],   # <-- ADD

    profile: Any,
    option: Any,
) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """
    Returns:
      base_row (scalar columns),
      skill_map (dynamic),
      equip_map (dynamic),
      weapon_map (dynamic)
    """
    prof_fields = extract_profile_fields(profile)
    opt_fields = extract_option_fields(option)

    base = {
        "faction_name": faction_name,
        "sectorial_name": sectorial_name,
        "unit_name": unit_name,
        "classification_id": classification_id,  # <-- ADD THIS
        **prof_fields,
        **opt_fields,
    }
    base["has_peripheral"] = bool(base["profile_has_peripheral"] or base["option_has_peripheral"])

    # Merge profile + option skills/equip. Option overrides if same key.
    skill_map = extract_profile_skills(profile, extras_lookup)
    skill_map.update(extract_option_skills(option, extras_lookup))

    equip_map = extract_profile_equip(profile)
    equip_map.update(extract_option_equip(option))

    weapon_map = extract_option_weapons(option)

    return base, skill_map, equip_map, weapon_map


# In[13]:


def extract_profile_skill_map(profile: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for sr in getattr(profile, "skills", []) or []:
        out[f"skill::{_named(sr.skill)}"] = _skill_cell(sr)
    return out

def extract_profile_equip_map(profile: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for er in getattr(profile, "equip", []) or []:
        out[f"equip::{_named(er.equip)}"] = _equip_cell(er)
    return out

def extract_option_skill_map(option: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for sr in getattr(option, "skills", []) or []:
        out[f"skill::{_named(sr.skill)}"] = _skill_cell(sr)
    return out

def extract_option_equip_map(option: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for er in getattr(option, "equip", []) or []:
        out[f"equip::{_named(er.equip)}"] = _equip_cell(er)
    return out

def extract_option_weapon_map(option: Any) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for wr in getattr(option, "weapons", []) or []:
        out[f"weapon::{_named(wr.weapon)}"] = _weapon_cell(wr)
    return out

def build_option_row_fields(option: Any, profile: Any) -> Dict[str, Any]:
    """
    Fields that vary per option / loadout.
    """
    profile_has_peripheral = _bool_any(getattr(profile, "peripherals", None))
    option_has_peripheral = _bool_any(getattr(option, "peripherals", None))

    return {
        "option_name": getattr(option, "name", None),
        "points": getattr(option, "points", None),
        "swc": getattr(option, "swc", None),
        "has_peripheral": bool(profile_has_peripheral or option_has_peripheral),
    }



# In[14]:


# ============================================================
# Dataset traversal yielding option-rows
# ============================================================

def iter_option_rows_from_sectorials(sectorials: List[dict]) -> Iterable[Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]]:
    """
    Traverses sectorials and yields ONE ROW PER OPTION.
    Assumption (based on your structure): options live on ProfileGroup and apply to the group's profile.
    We therefore emit each (profile, option) as a distinct row.

    If in your model options are actually tied 1:1 to a specific profile already, adjust here.
    """
    for sectorial in iter_sectorials(sectorials):
        faction_name = sectorial.get("parent_name") or sectorial.get("parent")
        sectorial_name = sectorial.get("name")

        extras_lookup = build_extras_lookup(sectorial)  

        for unit in iter_units(sectorial):
            unit_name = getattr(unit, "name", None)

            for pg in iter_profile_groups(unit):
                classification_id = getattr(pg, "category", None)

                profiles = list(iter_profiles(pg))
                options = list(iter_options(pg))

                # Common case: one "main" profile and several options
                # If multiple profiles exist, we cross product (profile x option) to keep "one row per option"
                # while still keeping profile stats in-row.
                for profile in profiles:
                    for opt in options:
                        yield build_option_row(
                            faction_name=faction_name,
                            sectorial_name=sectorial_name,
                            unit_name=unit_name,
                            classification_id=classification_id,
                            extras_lookup=extras_lookup,  
                            profile=profile,
                            option=opt,
                        )


# In[15]:


# ============================================================
# DataFrame builder
# ============================================================

def build_options_df_from_sectorials(sectorials: List[dict]) -> pd.DataFrame:
    base_rows: List[dict] = []
    skill_maps: List[Dict[str, Any]] = []
    equip_maps: List[Dict[str, Any]] = []
    weapon_maps: List[Dict[str, Any]] = []

    skill_cols: set = set()
    equip_cols: set = set()
    weapon_cols: set = set()

    for base, s_map, e_map, w_map in iter_option_rows_from_sectorials(sectorials):
        base_rows.append(base)
        skill_maps.append(s_map)
        equip_maps.append(e_map)
        weapon_maps.append(w_map)
        skill_cols.update(s_map.keys())
        equip_cols.update(e_map.keys())
        weapon_cols.update(w_map.keys())

    df = pd.DataFrame(base_rows)

    # Ensure dynamic columns exist
    for col in sorted(skill_cols | equip_cols | weapon_cols):
        if col not in df.columns:
            df[col] = pd.NA

    # Populate dynamic columns
    for i, (s_map, e_map, w_map) in enumerate(zip(skill_maps, equip_maps, weapon_maps)):
        for k, v in s_map.items():
            df.at[i, k] = v
        for k, v in e_map.items():
            df.at[i, k] = v
        for k, v in w_map.items():
            df.at[i, k] = v

    # Order columns
    base_order = [
        "faction_name", "sectorial_name",
        "unit_name", "profile_name", 
        "unit_type", "classification_id",
        "option_raw_name", "option_name",
        "points", "swc",
        "has_peripheral",
        "move", "cc", "bs", "ph", "wip", "arm", "bts", "w", "s", "ava",
    ]
    dyn_order = (
        sorted([c for c in df.columns if c.startswith("skill::")]) +
        sorted([c for c in df.columns if c.startswith("equip::")]) +
        sorted([c for c in df.columns if c.startswith("weapon::")])
    )
    remaining = [c for c in df.columns if c not in base_order and c not in dyn_order]
    df = df[[c for c in base_order if c in df.columns] + dyn_order + remaining]

    return df


# In[ ]:


def build_options_df_all_sectorials(armies) -> pd.DataFrame:
    parts = []

    abs_ = armies.armies_by_sectorial

    if isinstance(abs_, dict):
        values = abs_.values()         # each value is a sectorial dict OR list[dict]
    else:
        values = abs_                  # allow list too

    for v in values:
        sectorials = v if isinstance(v, list) else [v]
        df_part = build_options_df_from_sectorials(sectorials)
        if not df_part.empty:
            parts.append(df_part)

    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


# In[17]:


df_all = build_options_df_all_sectorials(armies)


# In[18]:


df_all.to_csv("infinity_profiles_all.csv", index=False, encoding="utf-8-sig")


# In[19]:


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

    nb_path = Path.cwd() / "load_army_info.ipynb"

    with nb_path.open("r", encoding="utf-8") as f:
        nb_node = nbformat.read(f, as_version=4)

    exporter = PythonExporter()
    body, _ = exporter.from_notebook_node(nb_node)

    nb_path.with_suffix(".py").write_text(body, encoding="utf-8")

