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
    accepted: bool
    proposed: ArmyList
    analysis: Analysis
    delta: Delta
    blockers: tuple[Diagnostic, ...]


def new_draft(snapshot: Snapshot, army_id: int, format_id: str = "standard-300", name: str = "") -> ArmyList:
    if army_id not in snapshot.armies or format_id not in snapshot.formats:
        raise ValueError("Army or format is unavailable in this snapshot.")
    return ArmyList(snapshot_revision=snapshot.revision, army_id=army_id, format_id=format_id, name=name,
                    blocks=(SelectedBlock(id="command", role="Command"),
                            SelectedBlock(id="cheerleaders", role="Cheerleaders")))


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
        if trooper.locked and trooper != next_troops.get(trooper.id):
            raise ValueError(f"Trooper {trooper.id} is locked.")
    for block in draft.blocks:
        if block.locked and (block != next_blocks.get(block.id)
                             or any(old_troops.get(key) != next_troops.get(key) for key in block.member_ids)
                             or any(old_teams.get(team) != next_teams.get(team) for team in block.linked_team_ids)):
            raise ValueError(f"Block {block.id} is locked.")
    command = [block for block in blocks if block.role.casefold() == "command"]
    army = snapshot.armies.get(draft.army_id)
    if len(command) == 1 and not command[0].member_ids and not command[0].locked and army:
        lt = [item.id for item in troops
              if item.profile_id in army.profiles and army.profiles[item.profile_id].orders.get("LIEUTENANT")]
        if len(lt) == 1:
            # The Command slot references the existing purchase, wherever it was discovered.
            blocks = tuple(block.model_copy(update={"member_ids": tuple(lt)}) if block.id == command[0].id
                           else block for block in blocks)
    return draft.model_copy(update={"troopers": troops, "blocks": blocks, "teams": teams,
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


def preview(draft: ArmyList, edit: Edit, snapshot: Snapshot) -> Preview:
    before = analyze(draft, snapshot)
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
