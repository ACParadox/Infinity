"""Steel Phalanx native roster and Army-code audit fixtures.

The ordinary record layout is borrowed from the independently verified
Caledonia audit. Solo and synchronized links were opened in official Army
by the user on 2026-12-11; both I.T.S. checks passed.
Never guess a wire record for unit-level option 721/1.
"""

from base64 import b64encode
from collections import Counter
from decimal import Decimal
from urllib.parse import unquote

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.edits import new_draft, preview
from backend.models import Edit, Fireteam, Trooper
from backend.rules import analyze
from test_caledonia_army_roundtrip import decode_standard_list, encode_integer, encode_text

ARMY_ID = 702
SLUG = "steel-phalanx"
SCYLLA = "702/721/1/1/7"
CHARYBDIS = "702/721/3/1/1"
SYNCED = "702/721/1/1/1"
G1 = (
    "702/595/1/1/1", "702/595/1/1/1", "702/593/1/1/1", "702/593/1/1/1",
    "702/596/1/1/1", "702/754/1/1/3", "702/600/1/1/1", "702/600/1/1/6",
    "702/590/1/1/2",
)
G2_SUPPORT = ("702/601/1/1/2", "702/608/1/1/1", "702/588/1/1/4")
GROUPS = {
    "solo": (G1, ("702/1591/1/1/3", SCYLLA, *G2_SUPPORT)),
    "sync": (G1, ("702/1591/1/1/3", SYNCED, *G2_SUPPORT)),
    "pair": (G1, ("702/1591/1/1/3", SCYLLA, CHARYBDIS, *G2_SUPPORT)),
}
NAMES = {"solo": "SPH Solo FTO Audit", "sync": "SPH Sync Audit", "pair": "SPH Pair Audit"}
EXPECTED = {"solo": (281, 14), "sync": (288, 14), "pair": (293, 15)}

# User-supplied official Army list links, corroborated by roster screenshots
# and successful I.T.S. checks on 2026-12-11. The links are identical to the
# candidate imports; independent generation-dialog capture is not established.
OFFICIAL_CODES = {
    "solo": (
        "gr4Nc3RlZWwtcGhhbGFueBJTUEggU29sbyBGVE8gQXVkaXSBLAIBAQAJAIJTAQEAAACCUwEBAAAA"
        "glEBAQAAAIJRAQEAAACCVAEBAAAAgvIBAwAAAIJYAQEAAACCWAEGAAAAgk4BAgAAAgEABQCGNwED"
        "AAAAgtEBBwAAAIJZAQIAAACCYAEBAAAAgkwBBAAA"
    ),
    "sync": (
        "gr4Nc3RlZWwtcGhhbGFueA5TUEggU3luYyBBdWRpdIEsAgEBAAkAglMBAQAAAIJTAQEAAACCUQEB"
        "AAAAglEBAQAAAIJUAQEAAACC8gEDAAAAglgBAQAAAIJYAQYAAACCTgECAAACAQAFAIY3AQMAAACC"
        "0QEBAAAAglkBAgAAAIJgAQEAAACCTAEEAAA%3D"
    ),
}


def encode_ordinary_roster(draft):
    """Audit-only main-section layout; fail closed on compound or attached purchases."""
    assert draft.army_id == ARMY_ID and draft.format_id == "standard-300"
    groups = {group.id: [] for group in draft.groups}
    for troop in draft.troopers:
        if troop.profile_id == CHARYBDIS or troop.parent_id:
            raise ValueError("Compound/attached Army wire layout requires captured official evidence.")
        army, unit, group, base, option = map(int, troop.profile_id.split("/"))
        assert army == ARMY_ID and base == 1
        groups[troop.group].append((unit, group, option))
    data = bytearray(encode_integer(ARMY_ID) + encode_text(SLUG) + encode_text(draft.name))
    data += encode_integer(300) + encode_integer(len(groups))
    for group, members in sorted(groups.items()):
        data += bytes((group, 1, 0, len(members)))
        for member in members:
            data += b"\0" + b"".join(map(encode_integer, member)) + b"\0\0"
    return b64encode(data).decode("ascii")


def prepare(snapshot, case, *, groups=None, name=None, linked=True):
    # Do not inject Cheerleaders into the reconstructed list: the roster already
    # contains them, and official Army does not record native block defaults.
    draft = new_draft(snapshot, ARMY_ID, name=name or NAMES[case], include_defaults=False)
    groups = groups or GROUPS[case]
    troops = tuple(
        Trooper(id=f"g{group}-{index}", group=group, profile_id=profile)
        for group, members in enumerate(groups, 1)
        for index, profile in enumerate(members, 1)
    )
    teams = ()
    if linked:
        teams = (
            Fireteam(id="thorakitai", family_id="thorakitai", formation="core",
                     member_ids=("g1-6", "g1-7", "g1-8")),
            Fireteam(id="myrmidons", family_id="myrmidons", formation="core",
                     member_ids=tuple(f"g2-{i}" for i in range(len(groups[1]) - 2, len(groups[1]) + 1))),
        )
        if case == "pair":
            teams += (Fireteam(id="steel", family_id="steel", formation="haris",
                               member_ids=("g2-1", "g2-2", "g2-3")),)
        elif case == "solo":
            teams += (Fireteam(id="steel", family_id="steel", formation="duo",
                               member_ids=("g2-1", "g2-2")),)
    result = preview(draft, Edit(expected_revision=draft.revision,
                                 put_troopers=troops, put_teams=teams), snapshot)
    assert result.accepted, result.blockers
    return result.proposed


def assert_totals(snapshot, draft, case):
    value = analyze(draft, snapshot, complete=True)
    assert value.status == "valid-for-supported-rules", value.diagnostics
    points, slots = EXPECTED[case]
    assert (value.points, value.swc_spent, value.slots) == (points, Decimal("2.5"), slots)
    assert [g.printed_regular for g in value.groups] == [9, slots - 9]
    assert [g.flexible_regular for g in value.groups] == [11, slots - 9]
    assert value.groups[0].strategos_regular == 2
    assert sum(p.orders.get("LIEUTENANT", 0) for t in draft.troopers
               for p in (snapshot.armies[ARMY_ID].profiles[t.profile_id],)) == 2
    return value


def roster_signature(draft):
    return Counter((t.group, t.profile_id) for t in draft.troopers)


@pytest.mark.parametrize("case", ["solo", "sync", "pair"])
def test_steel_phalanx_native_audit_fixture(snapshot, case):
    original = prepare(snapshot, case)
    value = assert_totals(snapshot, original, case)
    assert sorted(t.level for t in value.teams) == ([2, 3] if case == "sync" else
                                                    [2, 2, 3] if case == "solo" else [2, 3, 3])
    portable = {"format": "infinity-list-builder", "version": 1,
                "draft": original.model_dump(mode="json")}
    with TestClient(create_app(snapshot, ":memory:")) as client:
        imported = client.post("/lists/import", json=portable)
        assert imported.status_code == 201, imported.text
        exported = client.get(f"/lists/{imported.json()['id']}/export").json()
        assert exported["draft"] == portable["draft"]
    if case == "pair":
        with pytest.raises(ValueError, match="captured official evidence"):
            encode_ordinary_roster(original)


@pytest.mark.parametrize("case", ["solo", "sync"])
def test_steel_phalanx_candidate_ordinary_code_round_trip(snapshot, case):
    original = prepare(snapshot, case)
    code = encode_ordinary_roster(original)
    name, groups = decode_standard_list(code, snapshot.armies[ARMY_ID])
    assert (name, groups) == (NAMES[case], GROUPS[case])
    returned = prepare(snapshot, case, groups=groups, name=name, linked=False)
    assert_totals(snapshot, returned, case)
    assert roster_signature(returned) == roster_signature(original)
    assert not returned.teams and original.teams
    assert encode_ordinary_roster(returned) == code


@pytest.mark.parametrize("case", ["solo", "sync"])
def test_steel_phalanx_captured_official_code(snapshot, case):
    code = OFFICIAL_CODES[case]
    assert encode_ordinary_roster(prepare(snapshot, case)) == unquote(code)
    name, groups = decode_standard_list(code, snapshot.armies[ARMY_ID])
    assert (name, groups) == (NAMES[case], GROUPS[case])
    returned = prepare(snapshot, case, groups=groups, name=name, linked=False)
    assert roster_signature(returned) == roster_signature(prepare(snapshot, case))
    assert_totals(snapshot, returned, case)
    portable = {"format": "infinity-list-builder", "version": 1,
                "draft": returned.model_dump(mode="json")}
    with TestClient(create_app(snapshot, ":memory:")) as client:
        imported = client.post("/lists/import", json=portable)
        assert imported.status_code == 201, imported.text
        assert client.get(f"/lists/{imported.json()['id']}/export").json()["draft"] == portable["draft"]
