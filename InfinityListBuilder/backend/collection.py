"""Whole-list representation requirements, assignment and edit diagnostics."""

from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path
from typing import Literal

from .edits import Preview
from .inventory import CLASSES, PhysicalPool, compatible, load_inventory, official_identity, target_archetype
from .expansion import EXPANSION_ARMY_IDS


# Collection membership is not necessarily the sculpt's faction: shared mercenaries
# and White Company purchases retain their original visual identity.
NATIVE_COLLECTIONS = {
    1: {"panoceania", "kestrel", "military-orders"},
    3: {"tak", "caledonia"},
    7: {"oss", "steel-phalanx"},
    11: {"shindenbutai"},
}
YU_JING_UNITS = {1246, 134, 1538, 159, 160}
NEUTRAL_POOLS = {"warcor", "beasthunter", "knauf", "wardrivers-mercenary-hackers",
                 "armand-le-muet", "john-hawkwood-k1-marksman-rifle",
                 "senor-massacre-boarding-shotgun", "laxmee-smg-and-pitcher",
                 "hannibal-multi-marksman-rifle", "valkyrie", "liang-kai"}
ALIEN_UNITS = {1222, 1310}  # Helots and Chaksa: require explicit evidence for infantry proxies.


def donor_style(model):
    """Native visual origin, not every collection that can borrow the model."""
    units = set(model.unit_ids)
    if units & ALIEN_UNITS or model.id == "caskuda":
        return 6
    if model.id in NEUTRAL_POOLS:
        return 9
    if units & YU_JING_UNITS:
        return 2
    if model.id == "yamabushi":
        return 11
    if model.id == "maximus-tag":
        return 7
    for family, collections in NATIVE_COLLECTIONS.items():
        if set(model.collections) & collections:
            return family
    return 9 if "white-company" in model.collections else None


# Mixed-army fallback preferences are conservative recommendations, not approval
# or assertions that every sculpt in these collections looks like the target.
MIXED_STYLES = {
    902: {9, 1},       # Druze: mercenaries and modern armored infantry
    904: {11, 2, 9},   # Ikari: JSA, Yu Jing, mercenaries
    905: {9},          # StarCo: mercenaries
    908: {2, 9},       # Dahshat: Yu Jing and mercenaries
    909: {1, 2, 7, 11, 9},  # White Company: existing mixed collection plan
}


def style_affinity(army, model):
    """0 native, 1 plausible mixed or adjacent style, 2 unestablished."""
    family = army.id // 100
    style = donor_style(model)
    if family != 9 and style == family:
        return 0
    if style in MIXED_STYLES.get(army.id, set()) or (family == 10 and style in {1, 7}):
        return 1
    return 2


def suggested_tier(army, model, target, on_roster):
    family = army.id // 100
    archetype = target_archetype(target)
    # Distinct alien infantry needs scoped evidence in either direction.
    if archetype != "remote" and (family in {6, 8} or target.unit_id in ALIEN_UNITS
                                  or donor_style(model) == 6):
        return None
    affinity = style_affinity(army, model)
    # Explicit vanilla Ariadna preference: rugged Ariadna infantry only.
    # Exact identities and scoped exceptions are handled before this fallback.
    if army.id == 301 and archetype != "remote" and affinity != 0:
        return None
    if on_roster or army.id not in EXPANSION_ARMY_IDS:
        return "C"
    if affinity == 0:
        return "B"
    return "C"


def proxy_preference(army, model, target, choice):
    """Soft preference within a tier; never overrides fit or approval."""
    if choice.tier == "exact":
        return 0
    evidence = {"approved": 0, "preferred": 1, "conditional": 2, "suggested": 3}.get(choice.approval, 3)
    if choice.mapping_id and choice.mapping_id.startswith("local/"):
        evidence = 4
    equipment = model.visible_equipment
    matches = equipment and any(equipment.casefold() == (item.name or "").casefold()
                                for item in (*target.base_weapons, *target.option_weapons,
                                             *target.base_equipment, *target.option_equipment))
    return evidence * 6 + style_affinity(army, model) * 2 + int(not matches)


from .models import ArmyList, CollectionMode, CollectionPreferences, ModelAssignment, Record, Snapshot


class Body(Record):
    id: str
    trooper_id: str
    profile_id: str
    name: str
    kind: str
    group: int
    block_id: str | None
    silhouette: int


class Choice(Record):
    model_id: str
    pool_id: str
    name: str
    tier: Literal["exact", "A", "B", "C"]
    approval: str
    mapping_id: str | None = None
    caveat: str = ""
    source: str
    eligibility_conflict: bool = False
    assigned_to: str | None = None


class Item(Record):
    body: Body
    choice: Choice | None = None
    status: Literal["exact", "proxy", "conditional", "conflict", "missing", "unapproved", "unknown"]
    reason: str = ""
    locked: bool = False


class Summary(Record):
    mode: CollectionMode
    inventory_revision: str
    status: Literal["exact", "proxy", "conditional", "conflict", "missing", "unapproved", "unknown"]
    required: int
    exact: int
    proxies: int
    conditional: int
    missing: int
    conflicts: int
    unknown: int
    remaining_compatible: int


class CollectionReport(Record):
    summary: Summary
    items: tuple[Item, ...]
    unused: dict[str, int]
    notices: tuple[str, ...] = ()


def requirements(draft: ArmyList, snapshot: Snapshot) -> tuple[Body, ...]:
    army = snapshot.armies.get(draft.army_id)
    if not army or draft.snapshot_revision != snapshot.revision:
        return ()
    bodies = []
    explicit = defaultdict(Counter)
    for troop in draft.troopers:
        if troop.parent_id:
            explicit[troop.parent_id][troop.profile_id] += 1

    def attachments(profile, parent_key, data, represented, ancestors):
        occurrences = Counter()
        for attachment in profile.attached:
            child = army.profiles[attachment.profile_id]
            family = child.name.split("_", 1)[0]
            for _ in range(attachment.quantity):
                occurrences[family] += 1
                if represented[child.id]:
                    # An explicit ancillary instance already supplies this body.
                    represented[child.id] -= 1
                    continue
                key = f"{parent_key}~{family}:{occurrences[family]}"
                bodies.append(Body(id=key, profile_id=child.id, name=child.name,
                                   kind=attachment.kind, silhouette=child.statline.silhouette, **data))
                # Dismounted Zondnautica, for example, has its own Zondmate.
                if child.id not in ancestors:
                    attachments(child, key, data, Counter(), ancestors | {child.id})

    for t in draft.troopers:
        p = army.profiles.get(t.profile_id)
        if not p:
            continue
        data = dict(trooper_id=t.id, group=t.group, block_id=t.owner_block_id)
        bodies.append(Body(id=f"{t.id}~body", profile_id=p.id, name=p.name, kind="servant" if p.servant else "primary",
                           silhouette=p.statline.silhouette, **data))
        attachments(p, t.id, data, explicit[t.id].copy(), {p.id})
    return tuple(bodies)


def minimum_cost_match(edges: dict[str, dict[str, int]]) -> dict[str, str]:
    """Find a maximum matching using shortest augmenting paths in the residual graph."""
    assigned, occupants = {}, {}
    while True:
        roots = [(0, body) for body in edges if body not in assigned]
        distance = dict.fromkeys(roots, 0)
        previous = {}
        queue = deque(roots)
        in_queue = set(roots)
        while queue:
            node = queue.popleft()
            in_queue.remove(node)
            side, key = node
            if side == 0:
                links = (((1, model), cost) for model, cost in edges[key].items() if assigned.get(key) != model)
            elif key in occupants:
                body = occupants[key]
                links = (((0, body), -edges[body][key]),)
            else:
                continue
            for target, cost in links:
                new = distance[node] + cost
                if target not in distance or new < distance[target]:
                    distance[target], previous[target] = new, node
                    if target not in in_queue:
                        queue.append(target)
                        in_queue.add(target)
        ends = [node for node in distance if node[0] == 1 and node[1] not in occupants]
        if not ends:
            return assigned
        end = min(ends, key=lambda node: (distance[node], node[1]))
        while end in previous:
            body = previous[end]
            assigned[body[1]] = end[1]
            occupants[end[1]] = body[1]
            end = previous.get(body)
            if end is None:
                break


class CollectionEngine:
    def __init__(self, snapshot: Snapshot, path: Path, proxy_path: Path):
        self.snapshot = snapshot
        self.inventory, self.catalog, self.revision = load_inventory(path, proxy_path, snapshot)
        self.pools = {model.id: model for model in self.inventory.models}
        self.instances = {f"{pool.id}:{n}": pool for pool in self.pools.values() for n in range(1, pool.available + 1)}
        self.selectable_units = {army.id: {p.unit_id for p in army.profiles.values()
                                            if p.slots or p.servant or p.puppet or p.cyberplug}
                                 for army in snapshot.armies.values()}
        self.profile_choices = lru_cache(maxsize=512)(self._profile_choices)
        self.assignment = lru_cache(maxsize=256)(self._assignment)

    def _profile_choices(self, profile_id: str, suggest: bool = False):
        army = self.snapshot.armies[int(profile_id.split("/")[0])]
        target = army.profiles[profile_id]
        scoped = {m.donor_id: m for m in self.catalog.mappings if m.army_id == army.id
                  and m.target_unit == target.unit_id
                  and (m.target_profile == profile_id or m.target_profile is None and target.slots)}
        result = []
        for model_id, model in self.instances.items():
            mapping = scoped.get(model.id)
            exact = official_identity(model, target)
            if mapping and mapping.approval in {"rejected", "superseded"} and not exact:
                continue
            if not compatible(model, target, mapping if not exact else None):
                continue
            if not exact and not mapping and not (suggest and model.unit_class == CLASSES.get(target.troop_type)
                    and target_archetype(target) in {"infantry", "armored-infantry", "heavy-infantry", "remote"}):
                continue
            # A locally evaluated suggestion is scoped to this exact profile.
            mapping_id = None if exact else mapping.id if mapping else f"local/{model.id}/{target.id}"
            on_roster = not exact and (any(key in self.selectable_units[army.id] for key in model.unit_ids)
                                       or any(key in army.profiles for key in model.profile_ids))
            tier = "exact" if exact else mapping.tier if mapping else suggested_tier(army, model, target, on_roster)
            if tier is None:
                continue
            caveat = [mapping.caveat] if mapping and mapping.caveat else []
            if not exact and not mapping:
                affinity = style_affinity(army, model)
                if affinity == 0:
                    caveat.append("Native faction style and compatible physical role; inspect the sculpt and approve locally.")
                elif affinity == 1:
                    caveat.append("Plausible mixed or adjacent faction style; conditional test stand-in only.")
                else:
                    caveat.append("No documented faction-specific donor; conditional test stand-in only.")
            if on_roster:
                caveat.append("Donor is itself selectable in this sectorial. Keep identities distinguishable.")
            if model.visible_equipment:
                matches = any(model.visible_equipment.casefold() == (item.name or "").casefold()
                              for item in (*target.base_weapons, *target.option_weapons, *target.base_equipment,
                                           *target.option_equipment))
                caveat.append(f"Visible equipment: {model.visible_equipment}." + (
                    " Compare it with the selected loadout." if not matches else " Matches the selected loadout."))
            result.append(Choice(model_id=model_id, pool_id=model.id, name=model.name,
                                 tier=tier,
                                 approval="exact" if exact else mapping.approval if mapping else "suggested",
                                 mapping_id=mapping_id, caveat=" ".join(caveat), eligibility_conflict=on_roster,
                                 source=mapping.source if mapping else model.sources[0]))
        return tuple(sorted(result, key=lambda c: (c.tier != "exact", c.tier, c.eligibility_conflict,
            proxy_preference(army, self.pools[c.pool_id], target, c), c.model_id)))

    def coverage(self, army_id: int):
        """Profile-level coverage, not a claim that all profiles can be fielded together."""
        army = self.snapshot.armies[army_id]
        counts = Counter()
        pools = set()
        for profile in army.profiles.values():
            if not (profile.slots or profile.servant or profile.puppet or profile.cyberplug):
                continue
            choices = self.profile_choices(profile.id)
            exact = [c for c in choices if c.tier == "exact"]
            approved = [c for c in choices if c.approval == "approved" and c.tier != "C"]
            counts["selectable"] += 1
            if exact:
                counts["exact"] += 1
            elif approved:
                counts["approved_proxy"] += 1
            elif choices:
                counts["approval_or_condition_required"] += 1
            elif self.profile_choices(profile.id, True):
                counts["suggestion_only"] += 1
            else:
                counts["no_confirmed_candidate"] += 1
            pools.update(c.pool_id for c in (*exact, *approved))
        return {"army_id": army_id, "inventory_revision": self.revision,
                "physical_collection": len(self.instances),
                "eligible_pool_bodies": sum(self.pools[key].available for key in pools),
                **{key: counts[key] for key in ("selectable", "exact", "approved_proxy",
                    "approval_or_condition_required", "suggestion_only", "no_confirmed_candidate")}}

    def usable(self, option: Choice, preferences: CollectionPreferences):
        return (option.tier == "exact" or preferences.mode != "owned-only"
                and (option.approval == "approved" or option.mapping_id in preferences.local_approvals)
                and (option.tier != "C" or preferences.allow_conditional))

    def _assignment(self, entries, preferences_json):
        preferences = CollectionPreferences.model_validate_json(preferences_json)
        saved = preferences.assignments
        chosen = {}
        reasons = {}
        reserved = set()
        options = {}
        all_options = {}
        locked_counts = Counter(assignment.model_id for key, _ in entries
                                if (assignment := saved.get(key)) and assignment.locked)
        for key, profile_id in entries:
            suggestion = any(id_.startswith("local/") for id_ in preferences.local_approvals)
            all_options[key] = self.profile_choices(profile_id, suggestion)
            options[key] = {c.model_id: c for c in all_options[key] if self.usable(c, preferences)}
            assignment = saved.get(key)
            if not assignment or not assignment.locked:
                continue
            model_id = assignment.model_id
            pool = self.instances.get(model_id)
            if pool:
                reserved.add(model_id)
            if not pool or pool.fingerprint() != assignment.fingerprint:
                reasons[key] = ("conflict", f"Locked miniature {model_id} was removed, renumbered or changed in the inventory.")
            elif locked_counts[model_id] > 1:
                reasons[key] = ("conflict", "The same physical miniature is locked to multiple bodies.")
            elif model_id not in options[key]:
                reasons[key] = ("conflict", "Locked miniature is incompatible with this profile, mode or proxy approval.")
            else:
                chosen[key] = options[key][model_id]
        radix = len(entries) + 1
        rank = {"exact": 0, "A": radix**3, "B": radix**3 + radix**2, "C": radix**3 + radix**2 + radix}
        # Clarity and preservation tiebreakers must not outweigh one change at a higher tier.
        costs = {}
        # Lower-order preferences cannot outweigh any prior assignment cost.
        preference_scale = 30 * len(entries) + 1
        for key, profile_id in entries:
            if key in chosen or key in reasons:
                continue
            old = saved.get(key)
            army = self.snapshot.armies[int(profile_id.split("/")[0])]
            target = army.profiles[profile_id]
            costs[key] = {model_id: (rank[c.tier] * (radix + 1) + c.eligibility_conflict * radix
                          + int(old is None or old.model_id != model_id)) * preference_scale
                          + proxy_preference(army, self.pools[c.pool_id], target, c)
                          for model_id, c in sorted(options[key].items()) if model_id not in reserved}
        matched = minimum_cost_match(costs)
        chosen.update({key: options[key][model_id] for key, model_id in matched.items()})
        taken = {c.model_id for c in chosen.values()} | reserved
        for key, profile_id in entries:
            if key in chosen or key in reasons:
                continue
            target = self.snapshot.armies[int(profile_id.split("/")[0])].profiles[profile_id]
            if options[key]:
                reasons[key] = ("conflict", "Eligible physical bodies are already assigned or locked elsewhere.")
            elif any(c.tier != "exact" for c in all_options[key]):
                reason = "A documented donor requires approval in this list."
                if preferences.mode == "owned-only":
                    reason = "No dedicated body. This mode excludes cross-unit proxies."
                elif any(c.approval == "approved" or c.mapping_id in preferences.local_approvals for c in all_options[key]):
                    reason = "Conditional proxy use is disabled in this list."
                reasons[key] = ("unapproved", reason)
            elif any(official_identity(pool, target) and (pool.ownership == "unconfirmed" or pool.silhouette is None)
                     for pool in self.pools.values()):
                reasons[key] = ("unknown", "Ownership, quantity or exact physical compatibility is unconfirmed.")
            else:
                reasons[key] = ("missing", "No confirmed compatible model or approved donor was found for this body.")
        unused = Counter(self.instances[key].id for key in {model for choices in options.values() for model in choices} - taken)
        return chosen, reasons, unused

    def assess(self, draft: ArmyList, mode: CollectionMode | None = None):
        bodies = requirements(draft, self.snapshot)
        preferences = draft.collection if mode is None else draft.collection.model_copy(update={"mode": mode})
        entries = tuple(sorted((item.id, item.profile_id) for item in bodies))
        chosen, reasons, unused = self.assignment(entries, preferences.model_dump_json())
        items = []
        notices = []
        if preferences.mode != "unrestricted" and reasons:
            notices.append("Resolve missing or conflicting bodies in Collection: approve a compatible donor "
                           "in approved-proxy mode, change collection mode, or explicitly remove/replace "
                           "the affected purchases. Existing purchases are retained.")
        if preferences.inventory_revision and preferences.inventory_revision != self.revision:
            notices.append("Inventory changed since this list's last collection-aware save. Verify the checklist and any changed assignments.")
        if draft.snapshot_revision != self.snapshot.revision:
            notices.append("Checklist requires the roster snapshot used by the saved list.")
        for body in bodies:
            choice = chosen.get(body.id)
            lock = preferences.assignments.get(body.id)
            if lock and lock.model_id not in self.instances and not lock.locked:
                notices.append(f"{body.name}: previously assigned miniature {lock.model_id} is no longer available.")
            elif lock and self.instances.get(lock.model_id) and self.instances[lock.model_id].fingerprint() != lock.fingerprint:
                notices.append(f"{body.name}: recorded physical identity changed for {lock.model_id}.")
            if choice:
                status, reason = ("exact" if choice.tier == "exact" else "conditional" if choice.tier == "C" else "proxy"), choice.caveat
            else:
                status, reason = reasons[body.id]
                if body.kind != "primary":
                    reason = f"{body.kind.title()} representation. {reason}"
            items.append(Item(body=body, choice=choice, status=status, reason=reason, locked=bool(lock and lock.locked)))
        stats = Counter(item.status for item in items)
        status = next((key for key in ("conflict", "missing", "unknown", "unapproved", "conditional", "proxy") if stats[key]), "exact")
        if draft.snapshot_revision != self.snapshot.revision:
            status = "unknown"
        return CollectionReport(items=tuple(items), unused=dict(sorted(unused.items())), notices=tuple(dict.fromkeys(notices)),
                                summary=Summary(mode=preferences.mode, inventory_revision=self.revision, status=status,
                                                required=len(bodies), exact=stats["exact"], proxies=stats["proxy"],
                                                conditional=stats["conditional"], missing=sum(not item.choice for item in items),
                                                unknown=stats["unknown"], conflicts=stats["conflict"],
                                                remaining_compatible=sum(unused.values())))

    def alternatives(self, draft: ArmyList, id_: str):
        report = self.assess(draft)
        found = next((item for item in report.items if item.body.id == id_), None)
        if not found:
            raise ValueError("Choose a required body in the current list.")
        assigned = {item.choice.model_id: item.body.id for item in report.items if item.choice}
        return tuple(option.model_copy(update={"assigned_to": assigned.get(option.model_id)})
                     for option in self.profile_choices(found.body.profile_id, True))

    def persist(self, draft: ArmyList, report: CollectionReport):
        source = draft.collection
        assignments = {}
        for item in report.items:
            prior = source.assignments.get(item.body.id)
            if prior and prior.locked:
                assignments[item.body.id] = prior
            elif item.choice:
                model = self.instances[item.choice.model_id]
                assignments[item.body.id] = ModelAssignment(model_id=item.choice.model_id, fingerprint=model.fingerprint())
        preferences = source.model_copy(update={"assignments": assignments, "inventory_revision": self.revision})
        return draft.model_copy(update={"collection": preferences})

    def decorate(self, draft: ArmyList, result: Preview):
        if not result.accepted:
            return result
        before, after = self.assess(draft), self.assess(result.proposed)
        old, new = ({item.body.id: item for item in report.items} for report in (before, after))
        changes = []
        for id_ in sorted(old.keys() | new.keys()):
            left, right = old.get(id_), new.get(id_)
            old_model = left.choice.model_id if left and left.choice else None
            new_model = right.choice.model_id if right and right.choice else None
            if left is None or right is None or old_model != new_model or left.status != right.status:
                changes.append(dict(id=id_, name=(right or left).body.name,
                                    before=old_model, after=new_model, state=right.status if right else "released",
                                    reason=right.reason if right else "Physical requirement removed."))
        blocked = after.summary.mode != "unrestricted" and after.summary.missing > 0
        collection = dict(summary=after.summary.model_dump(mode="json"), changes=changes, notices=after.notices,
                          blocked=blocked, message="This edit leaves unresolved bodies in the selected collection mode." if blocked else None,
                          unresolved=[item.model_dump(mode="json") for item in after.items if item.choice is None])
        proposed = self.persist(result.proposed, after) if not blocked else result.proposed
        return result.model_copy(update={"accepted": not blocked, "collection": collection, "proposed": proposed})

    def checklist(self, draft: ArmyList, labels: dict[str, str]):
        report = self.assess(draft)
        lines = [draft.name or "Miniature checklist", f"{report.summary.required} physical bodies, {report.summary.missing} unresolved"]
        group_block = None
        for item in sorted(report.items, key=lambda item: (item.body.group, item.body.block_id or "", item.body.trooper_id,
                                                           item.body.kind != "primary", item.body.id)):
            body = item.body
            if (body.group, body.block_id) != group_block:
                group_block = (body.group, body.block_id)
                lines.append(f"\nGroup {body.group} · {labels.get(body.block_id, 'Independent')}")
            choice = f"{item.choice.name} [{item.choice.model_id}]" if item.choice else "Unresolved"
            lines.append(f"[ ] 1× {body.name} ({body.profile_id}, {body.kind}) · {choice} · {item.status}"
                         + (f" · {item.reason}" if item.reason else ""))
        lines.extend(report.notices)
        return "\n".join(lines) + "\n"
