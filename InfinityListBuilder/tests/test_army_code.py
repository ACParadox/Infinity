"""Production codec tests use captured official fixtures and every pinned army."""
from base64 import b64decode, b64encode
from collections import Counter
from urllib.parse import unquote

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.army_audit import audit, record_evidence
from backend.army_code import decode_army, encode_army, integer, purchased_groups, string
from backend.edits import new_draft, preview
from backend.models import Edit, Trooper
from test_caledonia_army_roundtrip import OFFICIAL_CODE, NAME, GROUPS
from test_steel_phalanx_army_roundtrip import OFFICIAL_CODES, PAIR_CODE, prepare


def signature(draft, snapshot):
    return {g: Counter(ids) for g, ids in purchased_groups(draft, snapshot).items()}


@pytest.mark.parametrize("code", [OFFICIAL_CODE, *OFFICIAL_CODES.values(), PAIR_CODE])
def test_production_captured_codes(snapshot, code):
    restored = decode_army(code, snapshot)
    assert encode_army(restored, snapshot).code == unquote(code)
    assert not restored.teams
    assert all(t.owner_block_id for t in restored.troopers)
    assert restored.revision == 0


@pytest.mark.parametrize("case", ["solo", "sync", "pair"])
def test_export_linked_steel_phalanx_roster(snapshot, case):
    original = prepare(snapshot, case)
    exported = encode_army(original, snapshot)
    restored = decode_army(exported.url, snapshot)
    assert signature(original, snapshot) == signature(restored, snapshot)
    assert original.teams and not restored.teams
    assert any("Fireteams" in warning for warning in exported.warnings)


def test_caledonia_production_api_exchange_and_failed_import_atomic(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        response = client.post("/lists/import/army", json={"code": OFFICIAL_CODE})
        assert response.status_code == 201, response.text
        saved = response.json()
        assert saved["draft"]["name"] == NAME
        assert saved["draft"]["army_id"] == 302
        assert len(saved["draft"]["troopers"]) == 15
        assert saved["analysis"]["points"] == 300
        assert signature(decode_army(OFFICIAL_CODE, snapshot), snapshot) == {
            g: Counter(members) for g, members in enumerate(GROUPS, 1)}
        exported = client.get(f"/lists/{saved['id']}/export/army")
        assert exported.status_code == 200, exported.text
        assert exported.json()["code"] == unquote(OFFICIAL_CODE)
        before = client.get("/lists").json()
        assert client.post("/lists/import/army", json={"code": "not-a-code"}).status_code == 422
        assert client.get("/lists").json() == before
        native = client.get(f"/lists/{saved['id']}/export").json()
        assert client.post("/lists/import", json=native).status_code == 201


def test_army_code_no_defaults_and_unicode(snapshot):
    draft = new_draft(snapshot, 701, name="Équipe 東京 + %", include_defaults=False)
    code = encode_army(draft, snapshot)
    restored = decode_army(code.url, snapshot)
    assert not restored.troopers and restored.name == draft.name


def test_reject_malformed_unsupported_and_unknown_codes(snapshot):
    raw = b64decode(unquote(OFFICIAL_CODE))
    for data in (raw[:-1], raw + b"\0"):
        with pytest.raises(ValueError):
            decode_army(b64encode(data).decode(), snapshot)
    with pytest.raises(ValueError):
        decode_army("https://example.com/army/list/" + OFFICIAL_CODE, snapshot)
    army = snapshot.armies[302]
    head = integer(302) + string(army.slug) + string("test") + integer(300)
    for tail in (bytes((1, 1, 1, 1, 0)),  # reinforcement
                 bytes((1, 1, 1, 0, 1, 0)) + integer(32000) + bytes((1, 1, 0, 0)),
                 bytes((1, 1, 1, 0, 1, 0)) + integer(245) + bytes((1, 2, 1, 0))):
        with pytest.raises(ValueError):
            decode_army(b64encode(head + tail).decode(), snapshot)


def test_every_reviewed_package_round_trips(snapshot):
    checked = 0
    for army_id, army in snapshot.armies.items():
        for key, members in army.army_code_packages.items():
            draft = new_draft(snapshot, army_id, include_defaults=False)
            troops = tuple(Trooper(id=f"p{i}", profile_id=p, group=1) for i, p in enumerate(members))
            result = preview(draft, Edit(expected_revision=0, put_troopers=troops), snapshot)
            assert result.accepted, (army_id, key, result.blockers)
            code = encode_army(result.proposed, snapshot)
            restored = decode_army(code.code, snapshot)
            assert signature(restored, snapshot)[1] == Counter(members)
            assert encode_army(restored, snapshot).code == code.code
            checked += 1
    assert checked > 10


def test_representative_round_trip_every_registered_army(snapshot):
    rows = audit(snapshot)
    assert {row["army_id"] for row in rows} == set(snapshot.armies)
    assert len(rows) == 45
    assert all(row["local_roundtrip"] == "passed" for row in rows), [
        (row["army_id"], row.get("error")) for row in rows if row["local_roundtrip"] != "passed"]
    assert all(row["official_its"] == "pending" for row in rows)
    with pytest.raises(ValueError, match="does not match"):
        record_evidence(snapshot, rows, [{"army_id": rows[0]["army_id"], "candidate_code": "wrong"}])
    # Synthetic evidence exercises bookkeeping only, not a claim of a live pass.
    row = rows[0]
    supplied = {"army_id": row["army_id"], "candidate_code": row["code"], "snapshot": snapshot.revision,
                "result": "passed", "checked_on": "test date", "army_version": "test version",
                "notes": "Synthetic unit-test evidence", "returned_code": row["code"]}
    record_evidence(snapshot, rows, [supplied])
    assert row["official_its"] == "user-reported-passed"
    record_evidence(snapshot, rows, [{**supplied, "returned_code": "invalid"}])
    assert row["official_its"] == "user-reported-discrepancy"
    assert row["official_discrepancy"]



def test_paid_servant_roundtrip_requires_unambiguous_controller(snapshot):
    army = snapshot.armies[103]
    doctor = next(p for p in army.profiles.values() if p.unit_id == 1487 and p.slots and p.has("Doctor"))
    servant = next(p for p in army.profiles.values() if p.unit_id == 37 and p.servant)
    draft = new_draft(snapshot, 103, include_defaults=False)
    result = preview(draft, Edit(expected_revision=0, put_troopers=(
        Trooper(id="doc", profile_id=doctor.id, group=1),
        Trooper(id="servant", profile_id=servant.id, group=1, parent_id="doc"))), snapshot)
    assert result.accepted, result.blockers
    restored = decode_army(encode_army(result.proposed, snapshot).code, snapshot)
    parent = next(t for t in restored.troopers if t.profile_id == doctor.id)
    child = next(t for t in restored.troopers if t.profile_id == servant.id)
    assert child.parent_id == parent.id
    # Military Orders uses the Curator (1587), not the Machinist (15).
    engineer = next(p for p in army.profiles.values() if p.unit_id == 1587 and p.slots and p.has("Engineer"))
    ambiguous = preview(result.proposed, Edit(expected_revision=result.proposed.revision, put_troopers=(
        Trooper(id="eng", profile_id=engineer.id, group=1),)), snapshot)
    assert ambiguous.accepted, ambiguous.blockers
    with pytest.raises(ValueError, match="unambiguous"):
        encode_army(ambiguous.proposed, snapshot)
