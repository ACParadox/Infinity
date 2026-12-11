"""Pure draft creation and transactional edit previews."""

from decimal import Decimal
from typing import TypeVar

from .models import ArmyList, Diagnostic, Edit, Fireteam, Record, SelectedBlock, Snapshot, Trooper
from .rules import Analysis, analyze


class Delta(Record):
    points: int
    swc_spent: Decimal
    swc_bonus: Decimal
    slots: int
    allowances: dict[str, int]
    capabilities: dict[str, int]
    orders: dict[str, int] = {}
    team_levels: dict[str, int] = {}


class Preview(Record):
    collection: dict | None = None
    accepted: bool
    proposed: ArmyList
    analysis: Analysis
    delta: Delta
    blockers: tuple[Diagnostic, ...]
    contributions: tuple[str, ...] = ()
    tactical: dict | None = None


def new_draft(snapshot: Snapshot, army_id: int, format_id: str = "standard-300", name: str = "",
              *, include_defaults: bool = True) -> ArmyList:
    if army_id not in snapshot.armies or format_id not in snapshot.formats:
        raise ValueError("Army or format is unavailable in this snapshot.")
    draft = ArmyList(snapshot_revision=snapshot.revision, army_id=army_id, format_id=format_id, name=name,
                     ruleset_id=snapshot.rules.id,
                     blocks=(SelectedBlock(id="command", role="Command"),
                             SelectedBlock(id="cheerleaders", role="Cheerleaders")))
    defaults = snapshot.default_configurations.get(army_id, ()) if include_defaults and format_id == "standard-300" else ()
    if defaults:
        from .catalog import materialize
        if len(defaults) != 1:
            raise ValueError("Exactly one default Cheerleaders configuration is supported.")
        ref = defaults[0]
        block = snapshot.catalogs[army_id][ref.block_id]
        config = next(c for c in block.configurations if c.id == ref.configuration_id)
        troops, teams = materialize(config, {}, 1, "cheerleaders")
        selected = draft.blocks[1].model_copy(update={
            "template_id": block.id, "variant_id": config.id, "label": block.title,
            "member_ids": tuple(t.id for t in troops),
        })
        troops = tuple(t.model_copy(update={"owner_block_id": selected.id}) for t in troops)
        draft = draft.model_copy(update={"troopers": troops, "teams": teams, "blocks": (draft.blocks[0], selected)})
    return draft


T = TypeVar("T", Trooper, Fireteam, SelectedBlock)


def merge(before: tuple[T, ...], put: tuple[T, ...], remove: tuple[str, ...]) -> tuple[T, ...]:
    current = {item.id: item for item in before}
    if len(put) != len({item.id for item in put}) or len(remove) != len(set(remove)):
        raise ValueError("Repeated IDs in the same operation.")
    if set(remove) & {item.id for item in put}:
        raise ValueError("An item cannot be written and removed in the same edit.")
    if not set(remove) <= current.keys():
        raise ValueError("The edit removes an unknown item.")
    for key in remove:
        del current[key]
    current.update((item.id, item) for item in put)
    return tuple(current.values())


def assign_owners(troops: tuple[Trooper, ...], blocks: tuple[SelectedBlock, ...]):
    """Resolve new/legacy purchases once. Existing explicitly owned purchases stay put."""
    indexed = {block.id: block for block in blocks}
    refs = {}
    for block in blocks:
        for member in block.member_ids:
            refs.setdefault(member, block.id)
    owners = {}
    for trooper in sorted(troops, key=lambda item: item.parent_id is not None):
        owner = trooper.owner_block_id or owners.get(trooper.parent_id) or refs.get(trooper.id)
        if not owner:
            owner = f"independent:{trooper.id}"
            while owner in indexed:
                owner += ":new"
            indexed[owner] = SelectedBlock(id=owner, role="independent", group=trooper.group)
        owners[trooper.id] = owner
        if owner in indexed and trooper.id not in indexed[owner].member_ids:
            block = indexed[owner]
            indexed[owner] = block.model_copy(update={"member_ids": (*block.member_ids, trooper.id)})
    return (tuple(item.model_copy(update={"owner_block_id": owners[item.id]}) for item in troops),
            tuple(indexed.values()))


def proposed_edit(draft: ArmyList, edit: Edit, snapshot: Snapshot) -> ArmyList:
    if edit.expected_revision != draft.revision:
        raise ValueError("The draft has changed. Use the current revision.")
    troops = merge(draft.troopers, edit.put_troopers, edit.remove_troopers)
    teams = merge(draft.teams, edit.put_teams, edit.remove_teams)
    blocks = merge(draft.blocks, edit.put_blocks, edit.remove_blocks)
    next_troops = {item.id: item for item in troops}
    next_teams = {item.id: item for item in teams}
    next_blocks = {item.id: item for item in blocks}
    old_troops = {item.id: item for item in draft.troopers}
    old_teams = {item.id: item for item in draft.teams}
    for trooper in draft.troopers:
        if trooper.locked and next_troops.get(trooper.id) not in (trooper, trooper.model_copy(update={"locked": False})):
            raise ValueError(f"Trooper {trooper.id} is locked.")
    for block in draft.blocks:
        if block.locked and (next_blocks.get(block.id) not in (block, block.model_copy(update={"locked": False}))
                             or any(old_troops.get(key) != next_troops.get(key) for key in block.member_ids)
                             or any(old_teams.get(team) != next_teams.get(team) for team in block.linked_team_ids)):
            raise ValueError(f"Block {block.id} is locked.")
    if not any(block.role.casefold() == "command" for block in blocks):
        command_id = "command" if "command" not in next_blocks else "command-placeholder"
        blocks = (SelectedBlock(id=command_id, role="Command"), *blocks)
    command = [block for block in blocks if block.role.casefold() == "command"]
    army = snapshot.armies.get(draft.army_id)
    if len(command) == 1 and not command[0].member_ids and not command[0].locked and army:
        lt = [item.id for item in troops
              if item.profile_id in army.profiles and army.profiles[item.profile_id].orders.get("LIEUTENANT")]
        if len(lt) == 1:
            # The Command slot references the existing purchase, wherever it was discovered.
            blocks = tuple(block.model_copy(update={"member_ids": tuple(lt), "group": next_troops[lt[0]].group})
                           if block.id == command[0].id
                           else block for block in blocks)
    troops, blocks = assign_owners(troops, blocks)
    next_troops = {item.id: item for item in troops}
    old_blocks = {item.id: item for item in draft.blocks}
    for block in blocks:
        old = old_blocks.get(block.id)
        if old and old.locked and old.member_ids != block.member_ids:
            raise ValueError(f"Block {block.id} is locked.")
    for trooper in troops:
        owner = next((block for block in blocks if block.id == trooper.owner_block_id), None)
        if owner is None or trooper.id not in owner.member_ids:
            raise ValueError(f"Trooper {trooper.id} must belong to an existing owning block.")
        if trooper.parent_id in next_troops and trooper.owner_block_id != next_troops[trooper.parent_id].owner_block_id:
            raise ValueError("An attachment must share its controller's owning block.")
    updated = []
    for block in blocks:
        old = old_blocks.get(block.id)
        if old and old.variant_id and (old.variant_id == block.variant_id or block.variant_id is None):
            changed = (old.member_ids != block.member_ids
                       or any(old_troops.get(key) and next_troops.get(key) and
                              old_troops[key].profile_id != next_troops[key].profile_id for key in old.member_ids)
                       or old.linked_team_ids != block.linked_team_ids
                       or any(old_teams.get(team) != next_teams.get(team) for team in old.linked_team_ids))
            if changed:
                block = block.model_copy(update={"modified": True,
                                                 "original_variant_id": old.original_variant_id or old.variant_id})
        updated.append(block)
    if edit.block_order is not None:
        by_id = {block.id: block for block in updated}
        if len(edit.block_order) != len(by_id) or set(edit.block_order) != by_id.keys():
            raise ValueError("Block order must contain every block exactly once.")
        updated = [by_id[key] for key in edit.block_order]
    exposed = draft.exposed_lieutenant if draft.exposed_lieutenant in next_troops else None
    primary = draft.expensive_primary if draft.expensive_primary in next_troops else None
    return draft.model_copy(update={"troopers": troops, "teams": teams,
                                    "blocks": tuple(updated), "exposed_lieutenant": exposed, "expensive_primary": primary,
                                    "revision": draft.revision + 1})


def difference(old: dict[str, int], new: dict[str, int]) -> dict[str, int]:
    return {key: new.get(key, 0) - old.get(key, 0) for key in sorted(old.keys() | new.keys())
            if old.get(key, 0) != new.get(key, 0)}


def order_totals(analysis: Analysis) -> dict[str, int]:
    totals = {}
    for group in analysis.groups:
        prefix = str(group.id)
        totals[f"{prefix}:regular"] = group.flexible_regular
        for order in group.restricted:
            key = f"{prefix}:{order.kind}"
            totals[key] = totals.get(key, 0) + order.quantity
    return totals


def preview(draft: ArmyList, edit: Edit, snapshot: Snapshot, before: Analysis | None = None) -> Preview:
    before = before or analyze(draft, snapshot)
    try:
        proposed = proposed_edit(draft, edit, snapshot)
    except ValueError as exc:
        return Preview(accepted=False, proposed=draft, analysis=before,
                       delta=Delta(points=0, swc_spent=Decimal(0), swc_bonus=Decimal(0), slots=0,
                                   allowances={}, capabilities={}),
                       blockers=(Diagnostic(code="edit-conflict", severity="error", message=str(exc)),))
    after = analyze(proposed, snapshot)
    unresolved_inputs = {"snapshot-or-format", "unknown-profile", "unknown-family", "unknown-allowance", "block-catalog"}
    blockers = tuple(diagnostic for diagnostic in after.diagnostics
                     if diagnostic.severity == "error" or diagnostic.code in unresolved_inputs)
    return Preview(
        accepted=not blockers, proposed=proposed, analysis=after, blockers=blockers,
        delta=Delta(points=after.points - before.points, swc_spent=after.swc_spent - before.swc_spent,
                    swc_bonus=after.swc_bonus - before.swc_bonus, slots=after.slots - before.slots,
                    allowances=difference(before.allowances_used, after.allowances_used),
                    capabilities=difference(before.capability_counts, after.capability_counts),
                    orders=difference(order_totals(before), order_totals(after)),
                    team_levels=difference({t.id: t.level for t in before.teams},
                                           {t.id: t.level for t in after.teams})),
    )
