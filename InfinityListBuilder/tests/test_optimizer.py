"""M6C whole-list optimizer: atomic components, locks, scoring and save contract."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.advisor import Advisor
from backend.api import create_app
from backend.army_audit import representative
from backend.collection import CollectionEngine, requirements
from backend.edits import new_draft, preview
from backend.generator import candidate_edit, purchases
from backend.models import ModelAssignment
from backend.optimizer import (OptimizationRequest, components, destroy, optimize,
                               preserves_locks, redistribute, signature)
from backend.rules import analyze

PROJECT = Path(__file__).resolve().parents[1]


def engine(snapshot):
    return CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")


def limits(source, collection, **extra):
    return OptimizationRequest(expected_revision=source.revision,
        expected_inventory_revision=collection.revision, min_points=0, min_orders=0,
        neighborhoods=1, refill_attempts=1, count=2, **extra)


def linked_source(snapshot):
    source = new_draft(snapshot, 107, include_defaults=False)
    for purchase in purchases(snapshot, snapshot.armies[107]):
        if not purchase.formation or not purchase.formation.choices:
            continue
        try:
            trial = preview(source, candidate_edit(source, purchase, 1, snapshot), snapshot)
        except ValueError:
            continue
        if trial.accepted and trial.proposed.teams:
            return trial.proposed
    pytest.fail("No audited Kestrel Fireteam available")


def test_components_keep_fireteam_and_locked_trooper_atomic(snapshot):
    source = linked_source(snapshot)
    team = source.teams[0]
    group = next(c for c in components(source, snapshot, False) if team.id in c.teams)
    assert set(team.member_ids) <= set(group.troops)
    assert not group.locked
    locked = source.model_copy(update={"troopers": tuple(
        t.model_copy(update={"locked": True}) if t.id == team.member_ids[0] else t
        for t in source.troopers)})
    component = next(c for c in components(locked, snapshot, False) if team.id in c.teams)
    assert component.locked
    assert destroy(locked, (component,), snapshot) is None
    assert redistribute(locked, (component,), snapshot) is None
    assert not preserves_locks(locked, locked.model_copy(update={"teams": ()}), snapshot, False)


def test_locked_miniature_protects_entire_component(snapshot):
    source = linked_source(snapshot)
    team = source.teams[0]
    body = next(b for b in requirements(source, snapshot) if b.trooper_id == team.member_ids[0])
    assignment = ModelAssignment(model_id="fixture-model", fingerprint="fixture", locked=True)
    source = source.model_copy(update={"collection": source.collection.model_copy(
        update={"assignments": {body.id: assignment}})})
    group = next(c for c in components(source, snapshot, False) if team.id in c.teams)
    assert group.locked
    assert preserves_locks(source, source, snapshot, False)
    assert not preserves_locks(source, source.model_copy(update={"collection":
        source.collection.model_copy(update={"assignments": {}})}), snapshot, False)


def test_destroy_two_components_preserves_lieutenant_and_ownership(snapshot):
    source = representative(snapshot, 107)
    choices = [c for c in components(source, snapshot) if not c.locked]
    assert len(choices) >= 2
    selected = choices[:2]
    target = destroy(source, selected, snapshot)
    assert target is not None
    removed = {k for c in selected for k in c.troops}
    assert {t.id for t in target.troopers} == {t.id for t in source.troopers} - removed
    assert preserves_locks(source, target, snapshot)
    assert analyze(target, snapshot, complete=True).status == "valid-for-supported-rules"
    assert analyze(target, snapshot).points < analyze(source, snapshot).points


def test_redistribution_is_atomic_and_preserves_purchases(snapshot):
    source = representative(snapshot, 107)
    choices = [c for c in components(source, snapshot) if not c.locked]
    target = next((result for c in choices if (result := redistribute(source, (c,), snapshot)) is not None), None)
    assert target is not None
    assert {t.id: t.profile_id for t in target.troopers} == {t.id: t.profile_id for t in source.troopers}
    assert signature(target) != signature(source)
    assert preserves_locks(source, target, snapshot)
    assert analyze(target, snapshot, complete=True).status == "valid-for-supported-rules"


def test_all_locked_list_returns_baseline_without_mutating(snapshot):
    source = representative(snapshot, 107)
    source = source.model_copy(update={"troopers": tuple(t.model_copy(update={"locked": True})
                                                         for t in source.troopers)})
    collection = engine(snapshot)
    before = source.model_dump_json()
    result = optimize(source, limits(source, collection), snapshot, collection, Advisor(snapshot))
    assert result.candidates == ()
    assert result.evaluated == 0
    assert result.baseline.orders >= 0
    assert result.baseline.scenarios
    assert source.model_dump_json() == before


def test_optimization_api_comparison_and_independent_save(snapshot):
    source = representative(snapshot, 107)
    with TestClient(create_app(snapshot, ":memory:")) as client:
        initial = client.post("/lists/import", json={"format": "infinity-list-builder", "version": 1,
            "draft": source.model_dump(mode="json")})
        assert initial.status_code == 201, initial.text
        initial = initial.json()
        route = "/lists/" + initial["id"]
        body = {"expected_revision": initial["draft"]["revision"],
                "expected_inventory_revision": initial["collection"]["inventory_revision"],
                "min_points": 0, "min_orders": 0, "include_tradeoffs": True, "neighborhoods": 1, "refill_attempts": 1, "count": 2}
        response = client.post(route + "/optimize", json=body)
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["baseline"]["mission_name"]
        assert result["baseline"]["scenarios"]
        assert result["candidates"], result["messages"]
        assert client.get(route).json() == initial
        candidate = result["candidates"][0]
        assert candidate["analysis"]["status"] == "valid-for-supported-rules"
        assert candidate["quality"]["scenarios"]
        assert candidate["army"]["url"]
        assert candidate["changes"]
        saved = client.post(route + "/optimize/save", json={"request": body, "draft": candidate["draft"]})
        assert saved.status_code == 201, saved.text
        assert saved.json()["id"] != initial["id"]
        assert saved.json()["draft"]["revision"] == 0
        assert client.get(route).json() == initial
        stale = {**body, "expected_revision": initial["draft"]["revision"] + 1}
        assert client.post(route + "/optimize/save", json={"request": stale, "draft": candidate["draft"]}).status_code == 409
        invalid = {**candidate["draft"], "collection": {**candidate["draft"]["collection"], "mode": "owned-only"}}
        assert client.post(route + "/optimize/save", json={"request": body, "draft": invalid}).status_code == 409


def test_meaningful_gain_and_specialist_saturation():
    from backend.optimizer import meaningful_gain, specialist_value
    assert not meaningful_gain(-1)
    assert not meaningful_gain(0, 0)
    assert not meaningful_gain(4.999)
    assert meaningful_gain(5)
    assert meaningful_gain(2, 1)
    assert specialist_value(2) == 2
    assert specialist_value(4) == 3.25
    assert specialist_value(5) == specialist_value(12) == 3.5


def test_optimizer_hides_below_threshold_unless_opted_in(snapshot):
    source = representative(snapshot, 107)
    collection = engine(snapshot)
    advisor = Advisor(snapshot)
    request = limits(source, collection, min_gain=1000, neighborhoods=1, refill_attempts=1)
    hidden = optimize(source, request, snapshot, collection, advisor)
    assert hidden.candidates == ()
    assert hidden.eligible_count == 0
    assert hidden.below_threshold_count > 0
    compared = optimize(source, request.model_copy(update={"include_tradeoffs": True}), snapshot, collection, advisor)
    assert compared.candidates
    assert compared.best_observed_delta == hidden.best_observed_delta
    assert compared.below_threshold_count == hidden.below_threshold_count
    assert all(c.delta < 1000 for c in compared.candidates)
