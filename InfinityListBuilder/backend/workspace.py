"""Build explicit, previewable workspace edits from player actions."""

from collections import Counter
from typing import Literal

from .catalog import accepted_formations, effective_status, materialize
from .edits import Preview, preview
from .expansion_purchases import mandatory_partners
from .models import ArmyList, Edit, Fireteam, Record, SelectedBlock, Snapshot, Trooper


SPH_SCYLLA = "702/721/1/1/7"
SPH_CHARYBDIS = "702/721/3/1/1"
WC_SCARFACE = {"909/380/1/1/1", "909/380/1/1/2", "909/380/1/1/3"}
WC_CORDELIA = "909/380/3/1/1"


class WorkspaceAction(Record):
    expected_revision: int
    kind: Literal["add", "placeholder", "remove_member", "detach", "transfer", "profile", "lock_member",
                  "remove_block", "duplicate", "move_block", "lock_block", "reorder", "formation", "label",
                  "create_team"]
    id: str
    group: int | None = None
    destination: str | None = None
    profile_id: str | None = None
    role: str | None = None
    label: str | None = None
    order: tuple[str, ...] | None = None
    family: str | None = None
    formation: str | None = None
    parent_id: str | None = None
    member_ids: tuple[str, ...] = ()


class EditOption(Record):
    label: str
    edit: Edit
    preview: Preview


def linked(block: SelectedBlock, remove: set[str]) -> dict:
    return {"team_id": None, "team_ids": tuple(key for key in block.linked_team_ids if key not in remove)}


def transfer_destinations(draft: ArmyList, source: SelectedBlock, group: int) -> list[SelectedBlock]:
    return [item for item in draft.blocks if item.id != source.id and item.role == source.role
            and item.group == group and not item.linked_team_ids and not item.locked
            and item.role.casefold() != "command"]


def plan(draft: ArmyList, action: WorkspaceAction, snapshot: Snapshot) -> tuple[EditOption, ...]:
    if action.expected_revision != draft.revision:
        raise ValueError("The draft has changed. Reload it and preview again.")
    army = snapshot.armies[draft.army_id]
    troops = {item.id: item for item in draft.troopers}
    blocks = {item.id: item for item in draft.blocks}
    teams = {item.id: item for item in draft.teams}
    original = troops.get(action.id)
    block = blocks.get(action.id)
    group = action.group or 1
    variants = []

    def offer(label, **changes):
        edit = Edit(expected_revision=draft.revision, **changes)
        variants.append(EditOption(label=label, edit=edit, preview=preview(draft, edit, snapshot)))

    def owner_members(owner):
        return tuple(item for item in draft.troopers if item.owner_block_id == owner.id)

    if action.kind in {"add", "placeholder"}:
        if action.id in blocks or action.id in troops:
            raise ValueError("This purchase or block ID already exists.")
        owner = blocks.get(action.destination)
        if action.parent_id and action.parent_id in troops:
            owner = blocks[troops[action.parent_id].owner_block_id]
            group = troops[action.parent_id].group
        if owner and owner.locked:
            raise ValueError("The destination block is locked.")
        if owner and owner.group != group:
            raise ValueError("Manual purchases use the owning block's Combat Group.")
        if action.kind == "placeholder":
            offer("Create empty block", put_blocks=(SelectedBlock(id=action.id, group=group,
                                                                 role=action.role or "cheerleaders"),))
        elif action.profile_id in army.profiles:
            owner = owner or SelectedBlock(id=f"manual:{action.id}", group=group, role=action.role or "independent")
            member = Trooper(id=action.id, profile_id=action.profile_id, group=group, parent_id=action.parent_id,
                             owner_block_id=owner.id)
            if army.id == 909 and member.profile_id in WC_SCARFACE | {WC_CORDELIA}:
                other_profiles = (sorted(WC_SCARFACE) if member.profile_id == WC_CORDELIA else [WC_CORDELIA])
                for other_profile in other_profiles:
                    partner = Trooper(id=f"{member.id}:partner", profile_id=other_profile, group=group,
                                      owner_block_id=owner.id)
                    if partner.id in troops or partner.id in blocks:
                        raise ValueError("Choose a fresh purchase ID.")
                    tag_profile = other_profile if member.profile_id == WC_CORDELIA else member.profile_id
                    cost = army.profiles[tag_profile].points + army.profiles[WC_CORDELIA].points
                    offer(f"Buy Scarface loadout {tag_profile[-1]} + Cordelia ({cost} points / 1.5 SWC)",
                          put_troopers=(member, partner), put_blocks=(owner.model_copy(update={
                              "member_ids": (*owner.member_ids, member.id, partner.id)}),))
            elif army.id == 702 and member.profile_id == SPH_CHARYBDIS:
                controller = next((item for item in draft.troopers
                                   if item.profile_id == SPH_SCYLLA and item.group == group), None)
                if controller:
                    offer("Add Charybdis FTO to existing Scylla FTO purchase",
                          put_troopers=(member,),
                          put_blocks=(owner.model_copy(update={"member_ids": (*owner.member_ids, member.id)}),))
                elif any(item.profile_id == SPH_SCYLLA for item in draft.troopers):
                    raise ValueError("Choose Scylla FTO's Combat Group to add Charybdis FTO.")
                else:
                    partner = Trooper(id=f"{member.id}:scylla", profile_id=SPH_SCYLLA,
                                      group=group, owner_block_id=owner.id)
                    if partner.id in troops or partner.id in blocks:
                        raise ValueError("Choose a fresh purchase ID.")
                    offer("Buy Scylla FTO + Charybdis FTO (37 points / 0.5 SWC)",
                          put_troopers=(partner, member),
                          put_blocks=(owner.model_copy(update={
                              "member_ids": (*owner.member_ids, partner.id, member.id)}),))
            elif partners := mandatory_partners(army, member.profile_id):
                for profile_id in partners:
                    partner = Trooper(id=f"{member.id}:partner", profile_id=profile_id, group=group,
                                      owner_block_id=owner.id)
                    if partner.id in troops or partner.id in blocks:
                        raise ValueError("Choose a fresh purchase ID.")
                    offer(f"Buy {army.profiles[member.profile_id].name} + {army.profiles[profile_id].name}",
                          put_troopers=(member, partner), put_blocks=(owner.model_copy(update={
                              "member_ids": (*owner.member_ids, member.id, partner.id)}),))
            elif (army.profiles[member.profile_id].unit_id == 597 and
                  not any(army.profiles.get(item.profile_id) and army.profiles[item.profile_id].unit_id == 597
                          for item in draft.troopers)):
                # First Posthuman purchase must contain at least two distinct
                # Proxy groups. Offer all exact eligible second loadouts.
                selected = army.profiles[member.profile_id]
                for other in sorted(army.profiles.values(), key=lambda p: p.id):
                    if other.unit_id != 597 or not other.slots or other.group_id == selected.group_id:
                        continue
                    partner = Trooper(id=f"{member.id}:partner", profile_id=other.id, group=group,
                                      owner_block_id=owner.id)
                    if partner.id in troops or partner.id in blocks:
                        raise ValueError("Choose a fresh purchase ID.")
                    offer(f"Buy Posthuman {selected.name} + {other.name}",
                          put_troopers=(member, partner), put_blocks=(owner.model_copy(update={
                              "member_ids": (*owner.member_ids, member.id, partner.id)}),))
            else:
                offer("Add exact profile", put_troopers=(member,),
                      put_blocks=(owner.model_copy(update={"member_ids": (*owner.member_ids, member.id)}),))
        else:
            raise ValueError("Choose an exact profile from this roster.")
    elif action.kind == "reorder":
        offer("Reorder blocks", block_order=action.order)
    elif action.kind == "formation":
        team = teams.get(action.id)
        if not team or not action.family or not action.formation:
            raise ValueError("Choose a Fireteam, family and formation.")
        offer("Change Fireteam formation", put_teams=(team.model_copy(
            update={"family_id": action.family, "formation": action.formation}),))
    elif action.kind == "create_team":
        if not block or not action.family or not action.formation or not action.destination or action.destination in teams:
            raise ValueError("Choose a block, new Fireteam ID, family and formation.")
        if not set(action.member_ids) <= set(block.member_ids):
            raise ValueError("Choose members referenced by the selected block.")
        team = Fireteam(id=action.destination, family_id=action.family, formation=action.formation,
                        member_ids=action.member_ids)
        offer("Assemble Fireteam", put_teams=(team,), put_blocks=(
            block.model_copy(update={"team_ids": (*block.team_ids, team.id)}),))
    elif block and action.kind in {"lock_block", "move_block", "remove_block", "duplicate", "label"}:
        owned = owner_members(block)
        owned_ids = {item.id for item in owned}
        if action.kind == "lock_block":
            offer("Unlock block" if block.locked else "Lock block",
                  put_blocks=(block.model_copy(update={"locked": not block.locked}),))
        elif action.kind == "label":
            offer("Rename block", put_blocks=(block.model_copy(update={"label": action.label or ""}),))
        elif action.kind == "move_block":
            dependent = {item.id for item in draft.troopers if item.parent_id in owned_ids}
            moving = owned_ids | dependent
            offer(f"Move block to Group {group}",
                  put_troopers=tuple(item.model_copy(update={"group": group}) for item in draft.troopers
                                     if item.id in moving),
                  put_blocks=(block.model_copy(update={"group": group}),))
        elif action.kind == "remove_block":
            removed_teams = {team.id for team in teams.values() if owned_ids.intersection(team.member_ids)}
            external = [team for team in teams.values() if team.id in removed_teams
                        and set(team.member_ids) - owned_ids]
            if external:
                raise ValueError("A Fireteam contains purchases from other blocks. Edit its members explicitly first.")
            other = tuple(item.model_copy(update={
                "member_ids": tuple(key for key in item.member_ids if key not in owned_ids),
                **linked(item, removed_teams),
            }) for item in draft.blocks if item.id != block.id
                and (owned_ids.intersection(item.member_ids) or removed_teams.intersection(item.linked_team_ids)))
            offer("Remove block and its owned purchases", put_blocks=other, remove_blocks=(block.id,),
                  remove_troopers=tuple(item.id for item in owned), remove_teams=tuple(sorted(removed_teams)))
        elif action.kind == "duplicate":
            if block.role.casefold() == "command":
                raise ValueError("The list has a single Command arrangement.")
            new_id = action.destination
            if not new_id or new_id in blocks:
                raise ValueError("Choose a fresh block ID.")
            ids = {item.id: f"{new_id}:member:{index}" for index, item in enumerate(owned)}
            if any(not set(teams[key].member_ids) <= ids.keys() for key in block.linked_team_ids):
                raise ValueError("Duplicate the Fireteam's owning block first.")
            copied = tuple(item.model_copy(update={"id": ids[item.id], "parent_id": ids.get(item.parent_id),
                                                    "owner_block_id": new_id, "group": group, "locked": False})
                           for item in owned)
            new_teams = tuple(teams[key].model_copy(update={
                "id": f"{new_id}:team:{index}", "member_ids": tuple(ids[member] for member in teams[key].member_ids),
            }) for index, key in enumerate(block.linked_team_ids))
            offer("Duplicate block", put_troopers=copied, put_teams=new_teams, put_blocks=(block.model_copy(update={
                "id": new_id, "group": group, "locked": False, "team_id": None,
                "team_ids": tuple(item.id for item in new_teams),
                "member_ids": tuple(ids.get(key, key) for key in block.member_ids),
            }),))
    elif original and action.kind in {"lock_member", "profile", "remove_member", "detach", "transfer"}:
        if action.kind == "lock_member":
            offer("Unlock member" if original.locked else "Lock member",
                  put_troopers=(original.model_copy(update={"locked": not original.locked}),))
            return tuple(variants)
        source = blocks[original.owner_block_id]
        # The source enables standalone Scylla FTO, but Charybdis FTO requires
        # her in the same group. Offer an explicit atomic pair edit as well as
        # the ordinary single-member previews (which remain rules-validated).
        sph_pair = army.id == 702 and original.profile_id in {SPH_SCYLLA, SPH_CHARYBDIS}
        wc_pair = army.id == 909 and original.profile_id in WC_SCARFACE | {WC_CORDELIA}
        other_paid = mandatory_partners(army, original.profile_id)
        proxy_peers = tuple(item for item in draft.troopers
                            if item.id != original.id and item.group == original.group
                            and army.profiles.get(item.profile_id) and army.profiles[item.profile_id].unit_id == 597)
        proxy_pair = (army.profiles[original.profile_id].unit_id == 597 and
                      (len(proxy_peers) == 1 or action.kind == "transfer" and len(proxy_peers) == 2))
        if ((sph_pair or wc_pair or other_paid or proxy_pair)
                and (action.kind == "remove_member" or action.kind == "transfer" and group != original.group)):
            if wc_pair:
                other_profiles = WC_SCARFACE if original.profile_id == WC_CORDELIA else {WC_CORDELIA}
                pair_name = "Scarface + Cordelia"
            elif sph_pair:
                other_profiles = {SPH_CHARYBDIS if original.profile_id == SPH_SCYLLA else SPH_SCYLLA}
                pair_name = "Scylla FTO + Charybdis FTO"
            elif proxy_pair:
                other_profiles = {item.profile_id for item in proxy_peers}
                pair_name = "Posthuman Proxies"
            else:
                other_profiles = set(other_paid)
                pair_name = army.units[army.profiles[original.profile_id].unit_id].name
            # Prefer the partner in the same owning block when several
            # identical packages (e.g. Polaris) share a Combat Group.
            partners = [item for item in draft.troopers if item.id != original.id
                        and item.profile_id in other_profiles and item.group == original.group]
            partner = next((item for item in partners if item.owner_block_id == original.owner_block_id),
                           partners[0] if partners else None)
            if partner:
                pair_ids = {original.id, partner.id}
                if proxy_pair and action.kind == "transfer":
                    pair_ids.update(item.id for item in proxy_peers)
                # Independently bought Servants must follow their controllers.
                pair_ids.update(item.id for item in draft.troopers if item.parent_id in pair_ids)
                affected = {team.id for team in draft.teams if pair_ids.intersection(team.member_ids)}
                revised = {item.id: item.model_copy(update={
                    "member_ids": tuple(key for key in item.member_ids if key not in pair_ids),
                    **linked(item, affected),
                }) for item in draft.blocks
                    if pair_ids.intersection(item.member_ids) or affected.intersection(item.linked_team_ids)}
                suffix = " and dissolve affected Fireteams (keep other purchases)" if affected else ""
                if action.kind == "remove_member":
                    offer(f"Remove {pair_name} purchase" + suffix,
                          remove_troopers=tuple(sorted(pair_ids)), put_blocks=tuple(revised.values()),
                          remove_teams=tuple(sorted(affected)))
                else:
                    destination = blocks.get(action.destination) if action.destination else None
                    if destination is None and not action.destination:
                        destination = SelectedBlock(id=f"pair:{original.id}:{draft.revision}",
                                                    role="independent", group=group)
                    if (destination and destination.group == group and not destination.locked
                            and destination.role.casefold() != "command"):
                        dest = revised.get(destination.id, destination)
                        moving = tuple(item.model_copy(update={
                            "group": group, "owner_block_id": destination.id,
                        }) for item in draft.troopers if item.id in pair_ids)
                        revised[dest.id] = dest.model_copy(update={
                            "member_ids": tuple(dict.fromkeys((*dest.member_ids, *(item.id for item in moving))))})
                        offer(f"Move {pair_name} to Group {group}" + suffix,
                              put_troopers=moving, put_blocks=tuple(revised.values()),
                              remove_teams=tuple(sorted(affected)))
                    if variants:
                        return tuple(variants)
        children = tuple(item for item in draft.troopers if item.parent_id == original.id)
        bundle = (original, *children)
        bundle_ids = {item.id for item in bundle}
        team = next((team for team in draft.teams if original.id in team.member_ids), None)
        puts, removes, updates = (), (), {}
        if action.kind == "profile":
            target = army.profiles.get(action.profile_id)
            if target is None:
                raise ValueError("Choose an exact replacement profile.")
            puts = (original.model_copy(update={"profile_id": target.id}),)
            offer("Replace profile with current formation", put_troopers=puts)
            if not team:
                return tuple(variants)
        elif action.kind == "remove_member":
            removes = tuple(item.id for item in bundle)
        else:
            if original.parent_id:
                raise ValueError("Move this attachment with its controller.")
            if action.kind == "detach":
                group = original.group
            compatible = transfer_destinations(draft, source, group)
            destination = blocks.get(action.destination)
            if action.destination and (destination is None or destination.group != group
                                       or destination.role.casefold() == "command"):
                raise ValueError("Choose an existing destination block in that group.")
            if not destination and action.kind == "transfer" and len(compatible) > 1:
                raise ValueError("Choose one of the compatible destination blocks.")
            if not destination and action.kind == "transfer" and compatible:
                destination = compatible[0]
            if not destination:
                id_ = f"detached:{original.id}:{draft.revision}"
                role = source.role if source.role.casefold() != "command" else "independent"
                destination = SelectedBlock(id=id_, role=action.role or role, group=group)
            if destination.id == source.id or destination.locked:
                raise ValueError("Choose a different unlocked destination block.")
            puts = tuple(item.model_copy(update={"group": group, "owner_block_id": destination.id}) for item in bundle)
            updates[destination.id] = destination.model_copy(update={
                "member_ids": tuple(dict.fromkeys((*destination.member_ids, *(item.id for item in bundle)))),
            })
        if action.kind != "profile":
            for item in draft.blocks:
                if item.id not in updates and bundle_ids.intersection(item.member_ids):
                    # Keep Command's cross-reference when the Lieutenant still exists.
                    retained = tuple(key for key in item.member_ids if key not in bundle_ids or
                                     (key == original.id and not removes and item.role.casefold() == "command"))
                    updates[item.id] = item.model_copy(update={"member_ids": retained})
        def propose(label, replacement=None, dissolve=False, additional=()):
            revised = dict(updates)
            if dissolve and team:
                for item in draft.blocks:
                    if team.id in item.linked_team_ids:
                        current = revised.get(item.id, item)
                        revised[item.id] = current.model_copy(update=linked(current, {team.id}))
            if replacement and additional:
                current = revised.get(source.id, source)
                revised[source.id] = current.model_copy(update={"member_ids":
                    (*current.member_ids, *(item.id for item in additional))})
            offer(label, put_troopers=(*puts, *additional), remove_troopers=removes,
                  put_blocks=tuple(revised.values()), put_teams=(replacement,) if replacement else (),
                  remove_teams=(team.id,) if team and dissolve else ())

        if not team:
            propose("Remove Charybdis FTO; keep standalone Scylla FTO" if removes and original.profile_id == SPH_CHARYBDIS
                    else "Remove purchased member" if removes else "Transfer purchased member")
        else:
            kept = team.member_ids if action.kind == "profile" else tuple(key for key in team.member_ids if key not in bundle_ids)
            for family in army.teams.values():
                for formation in family.formations.values():
                    if formation.minimum <= len(kept) <= formation.maximum:
                        change = team.model_copy(update={"member_ids": kept, "family_id": family.id,
                                                         "formation": formation.id})
                        propose(f"{family.name} · {formation.id.title()}", replacement=change)
            if action.kind != "profile" and source.template_id:
                template = snapshot.catalogs[draft.army_id].get(source.template_id)
                remaining = Counter(troops[key].profile_id for key in kept)
                seen = set()
                for config in template.configurations if template else ():
                    if config.status not in {"approved", "conditional"}:
                        continue
                    audit = snapshot.catalog_audit[draft.army_id][config.id]
                    roster = {member.id: member for member in config.members}
                    for authored_team in config.fireteams:
                        if not any(choice.choices.get(authored_team.id) == team.formation
                                   and choice.families.get(authored_team.id, authored_team.family_id) == team.family_id
                                   for choice in accepted_formations(audit)):
                            continue
                        profiles = Counter(roster[key].profile_id for key in authored_team.member_ids
                                           for _ in range(roster[key].quantity))
                        added = profiles - remaining
                        if remaining - profiles or added.total() != 1:
                            continue
                        key = next(iter(added))
                        if key in seen:
                            continue
                        seen.add(key)
                        extra = Trooper(id=f"{team.id}:repair:{draft.revision}", profile_id=key,
                                       owner_block_id=source.id, group=original.group)
                        change = team.model_copy(update={"member_ids": (*kept, extra.id)})
                        propose(f"Curated replacement · {army.profiles[key].name}", replacement=change, additional=(extra,))
            propose("Dissolve Fireteam and keep remaining purchases", dissolve=True)
    else:
        raise ValueError("Choose an existing member or block for this action.")
    return tuple(variants)


def curated_options(draft: ArmyList, id_: str, snapshot: Snapshot, opt_in: bool, *,
                    catalog_id: str | None = None, config_id: str | None = None,
                    choices: dict | None = None, families: dict | None = None,
                    include_current: bool = False) -> tuple[EditOption, ...]:
    block = next((item for item in draft.blocks if item.id == id_), None)
    if not block or not (catalog_id or block.template_id) or block.locked:
        return ()
    template = snapshot.catalogs[draft.army_id][catalog_id or block.template_id]
    army = snapshot.armies[draft.army_id]
    troops = {item.id: item for item in draft.troopers}
    owned = {key for key, item in troops.items() if item.owner_block_id == block.id}
    elsewhere_linked = {key for team in draft.teams if team.id not in block.linked_team_ids for key in team.member_ids}
    options = []
    for config in template.configurations:
        if config_id is not None and config.id != config_id:
            continue
        status = effective_status(template, config)
        if status != "approved" and not (opt_in and status in {"conditional", "tentative"}):
            continue
        for choice in accepted_formations(snapshot.catalog_audit[draft.army_id][config.id]):
            if choices is not None and (choice.choices != choices or choice.families != (families or {})):
                continue
            provisional, scoped_teams = materialize(config, choice.choices, block.group,
                                                    f"{block.id}:variant:{draft.revision}", families=choice.families)
            support = {entry.member_id for entry in config.required_support}
            reusable = {item.id for item in provisional
                        if any(item.id == f"{block.id}:variant:{draft.revision}:{member}:1" for member in support)}
            ids = {}
            retained = set()
            changed = []
            for desired in sorted(provisional, key=lambda item: item.parent_id is not None):
                parent = ids.get(desired.parent_id)
                matches = [troop for troop in troops.values() if troop.id not in retained and
                           troop.profile_id == desired.profile_id and troop.parent_id == parent and (
                               troop.id in owned
                               or (desired.id in reusable and troop.id not in elsewhere_linked)
                               or (bool(army.profiles[troop.profile_id].orders.get("LIEUTENANT"))
                                   and troop.id in block.member_ids and troop.id not in elsewhere_linked
                                   and troop.group == block.group))]
                if matches:
                    original = matches[0]
                    ids[desired.id] = original.id
                    retained.add(original.id)
                else:
                    ids[desired.id] = desired.id
                    changed.append(desired.model_copy(update={"owner_block_id": block.id, "parent_id": parent}))
            removed = tuple(key for key in troops if key in owned - retained)
            if any(item.id in troops for item in changed):
                continue
            new_teams = tuple(team.model_copy(update={"member_ids": tuple(ids[key] for key in team.member_ids)})
                              for team in scoped_teams)
            unchanged = (not removed and not changed and config.id == block.variant_id and not block.modified
                    and {(team.formation, team.family_id, tuple(team.member_ids)) for team in new_teams}
                    == {(team.formation, team.family_id, tuple(team.member_ids)) for team in draft.teams
                        if team.id in block.linked_team_ids})
            if unchanged:
                if include_current:
                    noop = Edit(expected_revision=draft.revision)
                    options.append(EditOption(label="Current configuration", edit=noop, preview=preview(draft, noop, snapshot)))
                continue
            role = block.role
            eligible_roles = config.categories or template.categories
            if role.casefold() not in eligible_roles:
                role = next(iter(eligible_roles), role)
            updates = [block.model_copy(update={
                "member_ids": tuple(ids[item.id] for item in provisional), "team_id": None,
                "team_ids": tuple(team.id for team in new_teams), "template_id": template.id,
                "variant_id": config.id, "modified": False,
                "role": role, "original_variant_id": block.original_variant_id or block.variant_id,
            })]
            for other in draft.blocks:
                if other.id != block.id and set(other.member_ids).intersection(removed):
                    updates.append(other.model_copy(update={
                        "member_ids": tuple(key for key in other.member_ids if key not in removed),
                    }))
            empty_command = tuple(item.id for item in draft.blocks if item.id != block.id
                                  and item.role.casefold() == "command" and not item.member_ids
                                  and not item.locked and role.casefold() == "command")
            edit = Edit(expected_revision=draft.revision, put_troopers=tuple(changed), remove_troopers=removed,
                        put_blocks=tuple(updates), remove_blocks=empty_command,
                        put_teams=new_teams, remove_teams=block.linked_team_ids)
            result = preview(draft, edit, snapshot)
            formation = " / ".join(f"{army.teams[team.family_id].name} {team.formation.title()}" for team in new_teams)
            options.append(EditOption(label=" · ".join(filter(None, (config.label, formation, status))),
                                      edit=edit, preview=result))
    return tuple(options)
