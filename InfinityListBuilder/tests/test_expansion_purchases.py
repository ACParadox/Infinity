"""Purchase boundaries for the December expansion audit."""

import pytest

from backend.catalog import accepted_formations, materialize
from backend.edits import new_draft
from backend.expansion import EXPANSION_ARMY_IDS
from backend.models import Trooper
from backend.rules import OrderState, analyze


def selection(snapshot, army, block, index=0):
    config = snapshot.catalogs[army][block].configurations[index]
    troops, teams = materialize(config, {t.id: t.formations[0] for t in config.fireteams}, 1, "test")
    return new_draft(snapshot, army, include_defaults=False).model_copy(update={"troopers": troops, "teams": teams})


def issues(snapshot, draft, troops):
    changed = draft.model_copy(update={"troopers": tuple(troops), "teams": ()})
    return {d.code for d in analyze(changed, snapshot).diagnostics if d.severity == "error"}


def test_expansion_catalogs_have_no_unresolved_authored_combinations(snapshot):
    for army in EXPANSION_ARMY_IDS:
        for audit in snapshot.catalog_audit[army].values():
            assert audit.formations and accepted_formations(audit) == audit.formations, audit.configuration_id


@pytest.mark.parametrize("army,block,index", [
    (301, "VAR-AB-01", 0), (306, "KOS-WB-09", 0), (301, "VAR-RC-09", 0),
    (403, "QK-PG-34", 0), (102, "SAA-HK-02", 2),
])
def test_compulsory_pairs_cannot_split(snapshot, army, block, index):
    draft = selection(snapshot, army, block, index)
    first, second = draft.troopers
    assert not issues(snapshot, draft, draft.troopers)
    assert issues(snapshot, draft, [first])
    assert issues(snapshot, draft, [second])
    assert issues(snapshot, draft, [first, second.model_copy(update={"group": 2})])
    cap = 2 if army == 306 else 1
    pairs = list(draft.troopers)
    for copy in range(cap):
        assert not issues(snapshot, draft, pairs)
        pairs.extend(t.model_copy(update={"id": f"{t.id}-copy{copy}"}) for t in draft.troopers)
    assert "ava" in issues(snapshot, draft, pairs)


def test_proxy_slots_orders_and_limits(snapshot):
    draft = selection(snapshot, 703, "OSS-PG-09")
    a, b = draft.troopers
    result = analyze(draft, snapshot, state=OrderState(unavailable={a.id}))
    assert result.slots == result.groups[0].slots == 1
    assert result.groups[0].flexible_regular == result.groups[0].printed_regular == 1
    assert result.points == 43 and result.swc_spent == 1.5
    assert "purchase-dependency" in issues(snapshot, draft, [a])
    assert "purchase-dependency" in issues(snapshot, draft, [a, b.model_copy(update={"group": 2})])
    assert "purchase-dependency" in issues(snapshot, draft, [a, b, a.model_copy(update={"id": "duplicate"})])


def test_monitor_and_racer_limits(snapshot):
    for army, block, maximum in ((201, "VYJ-AW-06", 4), (106, "SWF-NP-01", 2)):
        draft = selection(snapshot, army, block)
        rows = sorted(draft.troopers, key=lambda t: t.profile_id)
        owner, dependent = (rows[-1], rows[0]) if army == 201 else (rows[0], rows[-1])
        assert "purchase-dependency" in issues(snapshot, draft, [dependent])
        children = [dependent.model_copy(update={"id": f"child{i}"}) for i in range(maximum + 1)]
        assert not issues(snapshot, draft, [owner, *children[:-1]])
        assert "purchase-dependency" in issues(snapshot, draft, [owner, *children])
    core = selection(snapshot, 202, "ISS-CH-02")
    assert analyze(core, snapshot).teams[0].level == 3
    assert not analyze(core, snapshot, state=OrderState(unavailable={core.troopers[0].id})).teams


def test_puppets_and_motorcycle(snapshot):
    draft = selection(snapshot, 504, "TUN-SP-07")
    result = analyze(draft, snapshot)
    assert (result.points, result.slots, result.groups[0].printed_regular) == (34, 1, 1)
    master, bot, other = draft.troopers
    assert "attachment-controller" in issues(snapshot, draft, [bot])
    extra = [bot.model_copy(update={"id": str(i)}) for i in range(2)]
    assert "purchase-dependency" in issues(snapshot, draft, [master, bot, other, *extra])
    bike = selection(snapshot, 504, "TUN-AW-05")
    profiles = snapshot.armies[504].profiles
    mounted = profiles[bike.troopers[0].profile_id]
    dismounted = profiles[mounted.attached[0].profile_id]
    assert mounted.slots == 1 and not dismounted.slots
    assert dismounted.attached[0].kind == "peripheral"
    assert issues(snapshot, bike, [Trooper(id="x", profile_id=dismounted.id, group=1)])


def test_shadowcrow_supplement_and_frrm_warning(snapshot):
    army = snapshot.armies[301]
    assert "7.26329.479" in army.profiles["301/1942/1/1/4"].source.path
    assert set(army.teams) == {"ft-01", "ft-02"}
    for team in army.teams.values():
        row, = [row for row in team.wildcards if row.unit_id == 1942]
        assert row.fto_only and row.maximum == 1
        assert "7.26329.479" in team.source.path
    assert not army.profiles["301/1942/1/1/4"].fto
    assert any(i.code == "shadowcrow-fto-unavailable" for i in snapshot.issues)
    assert any(i.code == "grouped-roster-relation" and "Merovingienne" in i.message for i in snapshot.issues)


def test_coyote_requirement_and_ancillary_state(snapshot):
    draft = new_draft(snapshot, 502)
    droid = Trooper(id="d", profile_id="502/1896/3/1/1", group=1)
    coyote = Trooper(id="c", profile_id="502/1896/1/1/7", group=1)
    assert not issues(snapshot, draft, [coyote, droid])
    assert "purchase-dependency" in issues(snapshot, draft, [droid])
    assert "purchase-dependency" in issues(snapshot, draft, [droid, coyote.model_copy(update={"group": 2})])
    assert "purchase-dependency" in issues(snapshot, draft, [droid, coyote, droid.model_copy(update={"id": "d2"})])
    linked = selection(snapshot, 502, "CJC-PG-09")
    tag = linked.troopers[0]
    attachment = snapshot.armies[502].profiles[tag.profile_id].attached[0]
    bot = Trooper(id="bot", profile_id=attachment.profile_id, group=1, parent_id=tag.id)
    active = linked.model_copy(update={"troopers": (*linked.troopers, bot)})
    assert "active-ancillary" in {d.code for d in analyze(active, snapshot).diagnostics}
    assert analyze(active, snapshot, state=OrderState(unavailable={"bot"})).teams


def test_identity_does_not_replace_native_members(snapshot):
    from backend.models import Fireteam
    from backend.rules import determine_team

    army = snapshot.armies[202]
    profile = army.profiles["202/146/1/1/1"]
    members = {str(n): profile for n in range(3)}
    team = Fireteam(id="core", family_id="ft-02", member_ids=tuple(members), formation="core")
    errors = []
    determine_team(team, army, members, dict.fromkeys(members, 1), set(), lambda code, *_: errors.append(code))
    assert "team-native-minimum" in errors



@pytest.mark.parametrize("army,profile,partner", [
    (301, "301/258/1/1/1", "301/258/2/1/1"),
    (306, "306/1522/2/1/2", "306/1522/1/1/1"),
    (501, "501/1551/1/1/1", "501/1551/2/1/1"),
    (502, "502/1551/2/1/1", "502/1551/1/1/1"),
    (503, "503/413/2/1/1", "503/413/1/1/2"),
    (102, "102/721/1/1/7", "102/721/3/1/1"),
    (403, "403/380/1/1/1", "403/380/3/1/1"),
])
def test_manual_pairs_are_atomic(snapshot, army, profile, partner):
    from backend.workspace import WorkspaceAction, plan

    draft = new_draft(snapshot, army, include_defaults=False)
    additions = plan(draft, WorkspaceAction(expected_revision=draft.revision, kind="add",
                                             id="purchase", profile_id=profile), snapshot)
    selected = next(option for option in additions if option.preview.accepted
                    and {t.profile_id for t in option.preview.proposed.troopers} == {profile, partner})
    bought = selected.preview.proposed
    removal = plan(bought, WorkspaceAction(expected_revision=bought.revision,
                                           kind="remove_member", id="purchase"), snapshot)
    assert any(option.preview.accepted and not option.preview.proposed.troopers for option in removal)
    transfer = plan(bought, WorkspaceAction(expected_revision=bought.revision,
                                            kind="transfer", id="purchase", group=2), snapshot)
    assert any(option.preview.accepted and {t.group for t in option.preview.proposed.troopers} == {2}
               for option in transfer)


def test_manual_posthumans_start_with_distinct_proxies(snapshot):
    from backend.workspace import WorkspaceAction, plan

    draft = new_draft(snapshot, 703, include_defaults=False)
    options = plan(draft, WorkspaceAction(expected_revision=draft.revision, kind="add",
                                          id="proxy", profile_id="703/597/1/1/1"), snapshot)
    assert options and any(option.preview.accepted for option in options)
    for option in options:
        if option.preview.accepted:
            result = option.preview
            assert len(result.proposed.troopers) == 2
            assert result.analysis.slots == 1
            assert result.analysis.groups[0].printed_regular == 1


def test_standalone_package_options_remain_selectable(snapshot):
    from backend.expansion_purchases import mandatory_partners

    for army, profile in ((501, "501/1551/1/1/2"), (503, "503/413/1/1/3"),
                          (702, "702/721/1/1/7"), (504, "504/1091/1/1/1")):
        draft = new_draft(snapshot, army, include_defaults=False)
        assert not mandatory_partners(snapshot.armies[army], profile)
        assert not issues(snapshot, draft, [Trooper(id="solo", profile_id=profile, group=1)])


def test_vanilla_coyote_dependency(snapshot):
    draft = new_draft(snapshot, 501, include_defaults=False)
    droid = Trooper(id="d", profile_id="501/1896/3/1/1", group=1)
    coyote = Trooper(id="c", profile_id="501/1896/1/1/7", group=1)
    assert not issues(snapshot, draft, [coyote, droid])
    assert "purchase-dependency" in issues(snapshot, draft, [droid])
    assert "purchase-dependency" in issues(snapshot, draft, [droid, coyote.model_copy(update={"group": 2})])
    assert "purchase-dependency" in issues(snapshot, draft, [coyote, droid, droid.model_copy(update={"id": "d2"})])


def test_profile_scoped_mutual_limit_uses_only_selected_groups(snapshot):
    from backend.models import MutualLimit

    army = snapshot.armies[501]
    # A synthetic profile-scoped cap isolates the counting rule from the
    # pinned army's otherwise unrelated roster limits.
    limit = MutualLimit(unit_ids=(1896, 1551), maximum=1, profile_groups={1896: (3,)})
    army = army.model_copy(update={"mutual_limits": (limit,)})
    scoped = snapshot.model_copy(update={"armies": {**snapshot.armies, 501: army}})
    draft = new_draft(scoped, 501, include_defaults=False)
    coyote = Trooper(id="c", profile_id="501/1896/1/1/7", group=1)
    droid = Trooper(id="d", profile_id="501/1896/3/1/1", group=1)
    jazz = Trooper(id="j", profile_id="501/1551/1/1/2", group=2)
    assert not issues(scoped, draft, [coyote, jazz])
    assert not issues(scoped, draft, [coyote, droid])
    assert "unique-conflict" in issues(scoped, draft, [coyote, droid, jazz])


def test_three_proxy_transfer_moves_entire_purchase(snapshot):
    from backend.workspace import WorkspaceAction, plan

    draft = new_draft(snapshot, 703, include_defaults=False)
    first = plan(draft, WorkspaceAction(expected_revision=0, kind="add", id="proxy",
                                        profile_id="703/597/1/1/1"), snapshot)
    bought = next(option.preview.proposed for option in first if option.preview.accepted)
    used = {snapshot.armies[703].profiles[t.profile_id].group_id for t in bought.troopers}
    third = next(p for p in snapshot.armies[703].profiles.values()
                 if p.unit_id == 597 and p.slots and p.group_id not in used)
    added = plan(bought, WorkspaceAction(expected_revision=bought.revision, kind="add",
                                         id="third", profile_id=third.id), snapshot)
    three = next(option.preview.proposed for option in added if option.preview.accepted)
    moves = plan(three, WorkspaceAction(expected_revision=three.revision, kind="transfer",
                                        id="proxy", group=2), snapshot)
    assert any(option.preview.accepted and len(option.preview.proposed.troopers) == 3
               and {t.group for t in option.preview.proposed.troopers} == {2}
               and option.preview.analysis.slots == 1 for option in moves)
