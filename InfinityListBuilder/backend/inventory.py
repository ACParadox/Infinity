"""Versioned physical inventory and faction-scoped proxy evidence."""

from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import model_validator

from .models import Count, Profile, Record, Snapshot

SIZES = {0: (25, 3), 1: (25, 25), 2: (25, 40), 3: (40, 32), 4: (55, 32),
         5: (40, 45), 6: (40, 55), 7: (55, 67), 8: (70, 70)}
CLASSES = {1: "LI", 2: "MI", 3: "HI", 4: "TAG", 5: "REM", 6: "SK", 7: "WB", 8: "VH"}
ARCHETYPES = {"LI": "infantry", "MI": "armored-infantry", "HI": "heavy-infantry", "SK": "infantry",
              "WB": "infantry", "TAG": "tag", "REM": "remote", "VH": "vehicle"}


class PhysicalPool(Record):
    id: str
    name: str
    original_unit: str
    quantity: Count | None
    ownership: Literal["owned", "ordered", "planned", "unconfirmed", "not-owned"]
    conversion: Literal["none", "proposed", "completed"]
    collections: tuple[str, ...]
    shared_pool: str | None = None
    unit_ids: tuple[int, ...] = ()
    profile_ids: tuple[str, ...] = ()
    secondary_pool_ids: tuple[str, ...] = ()
    silhouette: Count | None
    base_mm: Count | None
    height_mm: Count | None
    unit_class: str | None
    archetype: str | None
    visible_equipment: str | None
    sources: tuple[str, ...]
    verification: Literal["reported", "verified", "ambiguous"]
    notes: str = ""

    @model_validator(mode="after")
    def check_evidence(self):
        dimensions = (self.base_mm, self.height_mm)
        if ((self.silhouette is None and dimensions != (None, None))
                or (self.silhouette is not None and SIZES.get(self.silhouette) != dimensions)):
            raise ValueError("Base and height must match the recorded silhouette.")
        if self.ownership == "owned" and not self.quantity:
            raise ValueError("An owned pool must have a confirmed positive quantity.")
        if self.ownership == "not-owned" and self.quantity != 0:
            raise ValueError("An explicitly unowned pool must have zero quantity.")
        if not self.id or ":" in self.id or not self.sources or not self.collections:
            raise ValueError("A pool requires a stable ID, source and collection.")
        return self

    @property
    def available(self):
        return self.quantity if self.ownership == "owned" and self.verification != "ambiguous" else 0

    def fingerprint(self):
        identity = self.model_dump_json(exclude={"quantity", "ownership", "notes", "sources", "collections",
                                                 "verification", "secondary_pool_ids"})
        return sha256(identity.encode()).hexdigest()[:16]


class Inventory(Record):
    version: Literal[1]
    source_date: str
    models: tuple[PhysicalPool, ...]


class ProxyMapping(Record):
    id: str
    army_id: int
    donor_id: str
    target_unit: int
    target_profile: str | None = None
    approval: Literal["approved", "preferred", "conditional", "suggested", "rejected", "superseded"]
    tier: Literal["A", "B", "C", "rejected"]
    silhouette: Count
    visual: str
    troop_class: str
    caveat: str
    source: str

    @model_validator(mode="after")
    def check_status(self):
        if (self.approval in {"rejected", "superseded"}) != (self.tier == "rejected"):
            raise ValueError("Rejected or superseded evidence must use the rejected tier.")
        return self


class ProxyCatalog(Record):
    version: Literal[1]
    mappings: tuple[ProxyMapping, ...]


def target_archetype(profile: Profile):
    # These named physical representations differ from their rules troop class.
    # Netrods are equipment-shaped; K2 are dedicated bot sculpts; Andromeda's
    # combined sculpt is a single S4 representation, not generic infantry.
    if profile.unit_id == 595:
        return "equipment"
    if profile.unit_id == 1856:
        return "remote"
    if profile.unit_id == 788:
        return "andromeda-team"
    if profile.unit_id in {1209, 224, 1565} or (profile.unit_id == 1153 and profile.group_id == 1) or any(item.name == "Motorcycle"
                                      for item in (*profile.base_equipment, *profile.option_equipment)):
        return "motorcycle"
    if profile.name.startswith("SHARVARA") or (profile.statline.silhouette in {5, 6}
            and profile.unit_id in {241, 242, 254, 258, 283, 726, 1126, 1153, 1522, 1940}):
        return "canine"
    return ARCHETYPES.get(CLASSES.get(profile.troop_type))


def compatible(model: PhysicalPool, target: Profile, mapping: ProxyMapping | None = None) -> bool:
    silhouette = target.statline.silhouette
    if (model.silhouette != silhouette or (model.base_mm, model.height_mm) != SIZES.get(silhouette)
            or not model.archetype or mapping and mapping.silhouette != silhouette):
        return False
    wanted = target_archetype(target)
    if model.archetype == wanted:
        return True
    # The two recorded infantry class exceptions preserve silhouette and an infantry form.
    # Distinctive platforms, alien bodies and animals never inherit those exceptions.
    if (mapping and mapping.approval == "approved" and mapping.tier == "C"
            and mapping.visual == "User-selected heavy-infantry exception"):
        return model.archetype == "heavy-infantry" and wanted in {"infantry", "armored-infantry"}
    return bool(mapping and mapping.visual in {"Documented armor difference", "Documented lighter-role exception"}
                and {model.archetype, wanted} <= {"infantry", "armored-infantry"})


def official_identity(model: PhysicalPool, target: Profile):
    return target.id in model.profile_ids or ((target.slots or target.servant or target.puppet or target.cyberplug) and target.unit_id in model.unit_ids)


def load_inventory(path: Path, proxy_path: Path, snapshot: Snapshot):
    raw, proxies = path.read_bytes(), proxy_path.read_bytes()
    inventory, catalog = Inventory.model_validate_json(raw), ProxyCatalog.model_validate_json(proxies)
    by_id = {model.id: model for model in inventory.models}
    if len(by_id) != len(inventory.models) or len({row.id for row in catalog.mappings}) != len(catalog.mappings):
        raise ValueError("Duplicate stable inventory or proxy ID.")
    if any(set(pool.secondary_pool_ids) - by_id.keys() or pool.id in pool.secondary_pool_ids
           for pool in inventory.models):
        raise ValueError("A secondary model reference must point to a separate recorded pool.")
    # A historical snapshot can still be opened after inventory gains another faction.
    catalog = catalog.model_copy(update={"mappings": tuple(row for row in catalog.mappings
                                                          if row.army_id in snapshot.armies)})
    for row in catalog.mappings:
        army = snapshot.armies[row.army_id]
        targets = [p for p in army.profiles.values() if p.unit_id == row.target_unit
                   and (p.id == row.target_profile if row.target_profile else p.slots)]
        if row.donor_id not in by_id or not targets:
            raise ValueError(f"Unrecognized proxy evidence {row.id}.")
        if (row.approval == "approved" and (row.tier == "rejected"
                or not any(compatible(by_id[row.donor_id], p, row) for p in targets))):
            raise ValueError(f"Approved proxy {row.id} fails the physical policy.")
    return inventory, catalog, sha256(raw + b"\0" + proxies).hexdigest()
