"""M6A generation contract and regression tests."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.army_audit import representative
from backend.army_code import decode_army, encode_army
from backend.collection import CollectionEngine
from backend.edits import new_draft, preview
from backend.generator import GenerationRequest, generate, preserved, purchases, regular
from backend.models import Edit, Trooper
from backend.rules import analyze

PROJECT = Path(__file__).resolve().parents[1]


def collection(snapshot):
    return CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")


def test_generation_pool_covers_registered_armies(snapshot):
    assert len(snapshot.armies) == 45
    for army in snapshot.armies.values():
        pool = purchases(snapshot, army)
        assert pool, army.id
        assert any(any(army.profiles[p].orders.get("LIEUTENANT") for p in x.profiles) for x in pool), army.id
        assert all(not army.profiles[p].unresolved for item in pool for p in item.profiles)
        assert all(item.curated.status == "approved" for item in pool if item.curated)


def test_empty_generation_exact_lieutenant_and_mandatory_profile(snapshot):
    source = new_draft(snapshot, 107, include_defaults=False)
    army = snapshot.armies[107]
    profile = next(p for p in army.profiles.values()
                   if p.unit_id == 1803 and p.orders.get("LIEUTENANT"))
    request = GenerationRequest(expected_revision=source.revision, empty=True,
        lieutenant=profile.id, mandatory_units={profile.unit_id: 1},
        mandatory_profiles={profile.id: 1}, points=profile.points,
        min_points=profile.points, min_orders=0, count=1, attempts=2)
    result = generate(source, request, snapshot, collection(snapshot))
    assert len(result.candidates) == 1, result.messages
    candidate = result.candidates[0]
    assert candidate.analysis.points == profile.points
    assert candidate.analysis.status == "valid-for-supported-rules"
    assert any(t.profile_id == profile.id for t in candidate.draft.troopers)
    assert candidate.strengths
    assert encode_army(decode_army(candidate.army.code, snapshot), snapshot).code == candidate.army.code
    assert not source.troopers


def test_partial_generation_preserves_locked_purchases_and_blocks(snapshot):
    source = representative(snapshot, 107)
    source = source.model_copy(update={
        "troopers": tuple(t.model_copy(update={"locked": True}) for t in source.troopers),
        "blocks": tuple(b.model_copy(update={"locked": True}) if b.member_ids else b for b in source.blocks)})
    original = source.model_dump_json()
    value = analyze(source, snapshot, complete=True)
    result = generate(source, GenerationRequest(expected_revision=source.revision,
        points=value.points, min_points=value.points, min_orders=regular(value),
        count=1, attempts=1), snapshot, collection(snapshot))
    assert result.candidates, result.messages
    candidate = result.candidates[0]
    assert preserved(source, candidate.draft)
    assert candidate.draft.troopers == source.troopers
    assert candidate.draft.teams == source.teams
    assert candidate.draft.blocks == source.blocks
    assert source.model_dump_json() == original


def test_preservation_guard_protects_existing_fireteams(snapshot):
    # Exercise the preservation guard independently of randomized search.
    source = new_draft(snapshot, 107, include_defaults=False)
    army = snapshot.armies[107]
    pool = purchases(snapshot, army)
    from backend.generator import candidate_edit
    for item in pool:
        if not item.formation or not item.formation.choices:
            continue
        try:
            evaluated = preview(source, candidate_edit(source, item, 1, snapshot), snapshot)
        except ValueError:
            continue
        if evaluated.accepted and evaluated.proposed.teams:
            source = evaluated.proposed
            break
    assert source.teams
    assert preserved(source, source)
    assert not preserved(source, source.model_copy(update={"teams": ()}))
    assert not preserved(source, source.model_copy(update={"troopers": source.troopers[1:]}))


def test_generator_owned_only_and_stale_requests(snapshot):
    source = new_draft(snapshot, 107, include_defaults=False)
    engine = collection(snapshot)
    army = snapshot.armies[107]
    lt = next(p for p in army.profiles.values()
              if p.unit_id == 1803 and p.orders.get("LIEUTENANT"))
    request = GenerationRequest(expected_revision=0, points=lt.points, min_points=lt.points,
        lieutenant=lt.id, min_orders=0, collection_mode="owned-only", count=1, attempts=2)
    result = generate(source, request, snapshot, engine)
    assert result.candidates
    assert result.candidates[0].collection.missing == 0
    assert result.candidates[0].collection.proxies == 0
    with pytest.raises(ValueError, match="source list"):
        generate(source, request.model_copy(update={"expected_revision": 1}), snapshot, engine)
    with pytest.raises(ValueError, match="Inventory changed"):
        generate(source, request.model_copy(update={"expected_inventory_revision": "stale"}), snapshot, engine)
    with pytest.raises(ValueError, match="Lieutenant"):
        generate(source, request.model_copy(update={"lieutenant": "missing"}), snapshot, engine)


def test_generation_api_is_read_only_and_save_is_independent(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        source = client.post("/lists", json={"army_id": 107}).json()
        route = "/lists/" + source["id"]
        army = snapshot.armies[107]
        lt = next(p for p in army.profiles.values()
                  if p.unit_id == 1803 and p.orders.get("LIEUTENANT"))
        response = client.post(route + "/generate", json={
            "expected_revision": source["draft"]["revision"],
            "expected_inventory_revision": source["collection"]["inventory_revision"],
            "empty": True, "lieutenant": lt.id, "points": lt.points,
            "min_points": lt.points, "min_orders": 0, "count": 1, "attempts": 2})
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["candidates"], result["messages"]
        assert client.get(route).json() == source
        payload = {"expected_revision": source["draft"]["revision"],
                   "expected_inventory_revision": source["collection"]["inventory_revision"],
                   "empty": True, "draft": result["candidates"][0]["draft"]}
        saved = client.post(route + "/generate/save", json=payload)
        assert saved.status_code == 201, saved.text
        assert saved.json()["id"] != source["id"]
        assert saved.json()["draft"]["revision"] == 0
        assert client.get(route).json() == source
        assert client.post(route + "/generate/save", json={**payload, "expected_revision": 99}).status_code == 409


def test_extend_partial_with_mandatory_purchase_and_order_target(snapshot):
    source = new_draft(snapshot, 107, include_defaults=False)
    army = snapshot.armies[107]
    lt = next(p for p in army.profiles.values()
              if p.unit_id == 1803 and p.orders.get("LIEUTENANT"))
    regular_profile = next(p for p in army.profiles.values() if p.unit_id == 1803
                           and p.slots and p.orders.get("REGULAR") and not p.orders.get("LIEUTENANT"))
    edit = Edit(expected_revision=0, put_troopers=(Trooper(id="locked-lt", profile_id=lt.id, group=1, locked=True),))
    trial = preview(source, edit, snapshot)
    assert trial.accepted
    source = trial.proposed
    target = lt.points + regular_profile.points
    result = generate(source, GenerationRequest(expected_revision=source.revision,
        points=target, min_points=target, min_orders=2, lieutenant=lt.id,
        mandatory_profiles={regular_profile.id: 1}, count=1, attempts=3),
        snapshot, collection(snapshot))
    assert result.candidates, result.messages
    candidate = result.candidates[0]
    assert preserved(source, candidate.draft)
    assert candidate.regular_orders >= 2
    assert candidate.analysis.points == target
    assert any(t.profile_id == regular_profile.id for t in candidate.draft.troopers)
