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
    return new_draft(snapshot, army).model_copy(update={"troopers": troops, "teams": teams})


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
    assert all(row.unit_id != 1942 for team in army.teams.values() for row in team.wildcards)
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
