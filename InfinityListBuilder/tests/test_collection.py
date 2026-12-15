import json
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from backend.api import create_app
from backend.collection import (CollectionEngine, minimum_cost_match, proxy_preference, requirements,
                                style_affinity, suggested_tier)
from backend.edits import new_draft, preview
from backend.inventory import compatible
from backend.models import CollectionPreferences, Edit, ModelAssignment, Trooper

PROJECT = Path(__file__).resolve().parents[1]
INVENTORY = PROJECT / "data/inventory.json"
PROXIES = PROJECT / "data/proxies.json"


def engine(snapshot):
    return CollectionEngine(snapshot, INVENTORY, PROXIES)


def purchase(snapshot, army, unit, *, attachments=None, lieutenant=False):
    return next(p.id for p in snapshot.armies[army].profiles.values()
                if p.unit_id == unit and (p.slots or p.servant)
                and (attachments is None or len(p.attached) == attachments)
                and bool(p.orders.get("LIEUTENANT")) == lieutenant)


def draft_with(snapshot, army, *profiles, mode="unrestricted"):
    draft = new_draft(snapshot, army).model_copy(update={"collection": CollectionPreferences(mode=mode)})
    bought = Edit(expected_revision=0, put_troopers=tuple(Trooper(id=f"t{i}", profile_id=profile, group=1)
                                                          for i, profile in enumerate(profiles)))
    result = preview(draft, bought, snapshot)
    assert result.accepted, result.blockers
    return result.proposed


def test_schema_reconciliation_and_shared_physical_pools(snapshot):
    collection = engine(snapshot)
    for path, schema in [(INVENTORY, "inventory"), (PROXIES, "proxy-catalog")]:
        Draft202012Validator(json.loads((PROJECT / f"schemas/{schema}.schema.json").read_text(encoding="utf-8"))).validate(
            json.loads(path.read_text(encoding="utf-8")))
    # Detailed TAK rows add 41 while the historical roll-up carries 39. One possible duplicate TAG is held unresolved.
    assert len(collection.instances) == 254
    groups = Counter(model.collections[0] for model in collection.instances.values())
    assert groups["tak"] == 41 and groups["kestrel"] + groups["military-orders"] == 79
    assert sum({"military-orders", "kestrel"} <= set(model.collections) and model.collections[0] == "kestrel"
               for model in collection.instances.values()) == 15
    assert groups["other-units"] == 8
    assert collection.pools["possible-second-maximus-tag"].quantity is None
    assert collection.pools["maximus-tag"].available == 1
    assert sum("inventory/purchases-2026-11-30.md" in model.sources for model in collection.instances.values()) == 49
    assert collection.pools["dronbots"].available == 4 and collection.pools["armbots"].available == 2
    assert sum(model.shared_pool == "fennec-fusilier" for model in collection.instances.values()) == 6
    assert collection.pools["joan"].unit_ids == (20, 42)
    assert all(model.ownership == "owned" for model in collection.instances.values())


def test_policy_requires_dimensions_archetype_scope_and_approval(snapshot):
    collection = engine(snapshot)
    kestrel = snapshot.armies[107].profiles
    assert not compatible(collection.pools["caskuda"], kestrel[purchase(snapshot, 107, 1651)])
    assert not compatible(collection.pools["usariadna-devil-dog-on-s5-base"], snapshot.armies[103].profiles[
                              purchase(snapshot, 103, 29)])
    assert not compatible(collection.pools["armbots"], snapshot.armies[103].profiles[purchase(snapshot, 103, 1209)])
    dart = draft_with(snapshot, 107, purchase(snapshot, 107, 1130, attachments=0))
    choices = collection.alternatives(dart, "t0~body")
    assert any(c.pool_id == "naga" and c.approval == "preferred" for c in choices)
    assert all(c.pool_id != "asura" for c in choices)
    assert collection.assess(dart).items[0].status == "unapproved"
    quinn = draft_with(snapshot, 107, purchase(snapshot, 107, 1490))
    assert all(not option.pool_id.startswith("fusilier") for option in collection.alternatives(quinn, "t0~body"))
    fennec = draft_with(snapshot, 107, purchase(snapshot, 107, 1803))
    mappings = [c for c in collection.alternatives(fennec, "t0~body") if c.approval == "approved"]
    assert len(mappings) == 3 and all(c.mapping_id.startswith("107-") for c in mappings)
    emily = draft_with(snapshot, 107, purchase(snapshot, 107, 1072))
    assert any(c.pool_id == "trisha-n33" and not c.eligibility_conflict for c in collection.alternatives(emily, "t0~body"))
    assert any(c.pool_id == "fennec" and c.eligibility_conflict for c in collection.alternatives(emily, "t0~body"))


def test_global_min_cost_matching_uses_alternative_instead_of_greedy_allocation():
    graph = {"a": {"x": 0, "y": 4}, "b": {"x": 1}, "c": {"y": 3, "z": 0}}
    assert minimum_cost_match(graph) == {"a": "y", "b": "x", "c": "z"}
    assert minimum_cost_match({"a": {"x": 0, "y": 4}, "b": {"x": 1, "y": 0}}) == {"a": "x", "b": "y"}
    assert len(minimum_cost_match({"a": {"x": 5}, "b": {"x": 6}})) == 1


def test_physical_bodies_from_exact_loadout_fireteams_and_alternate_states(snapshot):
    collection = engine(snapshot)
    kestrel = draft_with(snapshot, 107, purchase(snapshot, 107, 1806, attachments=2),
                         purchase(snapshot, 107, 1720, attachments=1))
    bodies = requirements(kestrel, snapshot)
    assert len(bodies) == 5 and sum(item.kind == "peripheral" for item in bodies) == 2
    assert sum(item.kind == "alternate-form" for item in bodies) == 1
    assert sum(item.choice is None for item in collection.assess(kestrel).items) == 3
    dart = draft_with(snapshot, 103, purchase(snapshot, 103, 1130, attachments=1))
    assert any("SHARVARA" in item.body.name and item.status == "missing" for item in collection.assess(dart).items)
    mo = draft_with(snapshot, 103, purchase(snapshot, 103, 33), purchase(snapshot, 103, 34))
    report = collection.assess(mo)
    crabbots = [item for item in report.items if item.body.name == "CRABBOT"]
    assert len(crabbots) == 2 and sum(item.choice is not None for item in crabbots) == 1
    assert any(item.status == "conflict" for item in crabbots)


def test_rem_exhaustion_and_joan_loadout_keeps_same_model(snapshot):
    collection = engine(snapshot)
    rems = [purchase(snapshot, 107, unit) for unit in (16, 16, 17, 17, 18)]
    report = collection.assess(draft_with(snapshot, 107, *rems))
    assert report.summary.exact == 4 and report.summary.conflicts == 1
    joan = draft_with(snapshot, 103, purchase(snapshot, 103, 20, lieutenant=True))
    report = collection.assess(joan)
    joan = collection.persist(joan, report)
    changed = joan.troopers[0].model_copy(update={"profile_id": purchase(snapshot, 103, 42, lieutenant=True)})
    edit = Edit(expected_revision=joan.revision, put_troopers=(changed,))
    swapped = collection.decorate(joan, preview(joan, edit, snapshot))
    assert swapped.accepted and not swapped.collection["changes"]
    assert swapped.proposed.collection.assignments["t0~body"].model_id == "joan:1"


def test_shared_proxy_donor_collision_can_be_resolved_by_global_assignment(snapshot):
    collection = engine(snapshot)
    draft = draft_with(snapshot, 107, purchase(snapshot, 107, 1072), purchase(snapshot, 107, 1490), mode="approved-proxy")
    approvals = tuple(c.mapping_id for id_ in ("t0~body", "t1~body")
                      for c in collection.alternatives(draft, id_) if c.pool_id == "trisha-n33")
    with_approval = draft.model_copy(update={"collection": draft.collection.model_copy(update={"local_approvals": approvals})})
    assert collection.assess(with_approval).summary.conflicts == 1
    crosier = next(c.mapping_id for c in collection.alternatives(draft, "t1~body") if c.pool_id == "crosier")
    with_alternative = with_approval.model_copy(update={"collection": with_approval.collection.model_copy(update={
        "local_approvals": (*approvals, crosier)})})
    report = collection.assess(with_alternative)
    assert report.summary.proxies == 2
    assert [item.choice.pool_id for item in report.items] == ["trisha-n33", "crosier"]
    pool = collection.pools["trisha-n33"]
    collision = with_alternative.model_copy(update={"collection": with_alternative.collection.model_copy(update={
        "assignments": {id_: ModelAssignment(model_id="trisha-n33:1", fingerprint=pool.fingerprint(), locked=True)
                        for id_ in ("t0~body", "t1~body")}})})
    assert collection.assess(collision).summary.conflicts == 2


def test_conditional_local_proxy_and_candidate_filters(snapshot):
    collection = engine(snapshot)
    draft = draft_with(snapshot, 107, purchase(snapshot, 107, 1072), mode="approved-proxy")
    donor = next(c for c in collection.alternatives(draft, "t0~body") if c.pool_id == "fennec")
    assert donor.tier == "C" and donor.eligibility_conflict
    approved = draft.collection.model_copy(update={"local_approvals": (donor.mapping_id,)})
    assert collection.assess(draft.model_copy(update={"collection": approved})).summary.missing == 1
    allowed = approved.model_copy(update={"allow_conditional": True})
    assert collection.assess(draft.model_copy(update={"collection": allowed})).summary.conditional == 1
    only_owned = allowed.model_copy(update={"mode": "owned-only"})
    assert collection.assess(draft.model_copy(update={"collection": only_owned})).summary.missing == 1

    app = create_app(snapshot)
    client = TestClient(app)
    created = client.post("/lists", json={"army_id": 107}).json()
    route = f"/lists/{created['id']}/candidates"
    filters = {"category": "primary_gunfighter", "group": 2, "sort": "contextual"}
    contextual = client.get(route, params=filters).json()
    filtered = client.get(route, params={**filters, "exact_owned": True, "max_missing": 0}).json()
    approved_only = client.get(route, params={**filters, "approved_available": True}).json()
    assert contextual and filtered and approved_only
    assert any(entry["collection"]["missing"] for item in contextual for entry in item["availability"]
               if entry["collection"])
    assert all(entry["collection"]["status"] == "exact" for item in filtered for entry in item["availability"])
    assert all(entry["collection"]["missing"] == 0 for item in approved_only for entry in item["availability"])
    originals = {item["configuration"]["id"]: item for item in contextual}
    for item in filtered:
        source = originals[item["configuration"]["id"]]
        assert item["rating"] == source["rating"]
        assert all(entry["tactical"] in [original["tactical"] for original in source["availability"]]
                   for entry in item["availability"])
    app.state.store.close()


def test_modes_collection_filter_lock_history_restart_and_native_round_trip(snapshot, tmp_path):
    path = tmp_path / "collection.sqlite3"
    app = create_app(snapshot, path)
    client = TestClient(app)
    created = client.post("/lists", json={"army_id": 107, "collection_mode": "owned-only"}).json()
    route = f"/lists/{created['id']}"
    rev = created["collection"]["inventory_revision"]
    regular, lt = (purchase(snapshot, 107, 1803, lieutenant=value) for value in (False, True))
    edit = {"expected_revision": 0, "expected_inventory_revision": rev, "put_troopers": [
        {"id": "lt" if i == 0 else f"f{i}", "profile_id": lt if i == 0 else regular, "group": 1} for i in range(4)
    ]}
    unavailable = client.post(route + "/preview", json=edit).json()
    assert unavailable["analysis"]["status"] == "valid-for-supported-rules"
    assert unavailable["collection"]["blocked"] and not unavailable["blockers"]
    assert client.post(route + "/edits", json=edit).status_code == 409
    assert client.get(route).json() == created

    def change(revision, action, **data):
        reply = client.put(route + "/collection", json={"expected_revision": revision, "expected_inventory_revision": rev,
                                                         "action": action, **data})
        assert reply.status_code == 200, reply.text
        return reply.json()

    assert change(0, "mode", mode="approved-proxy")["draft"]["troopers"] == []
    edit["expected_revision"] = 1
    accepted = client.post(route + "/edits", json=edit).json()
    assert accepted["accepted"] and accepted["collection"]["summary"]["proxies"] == 1
    blocked = client.post(route + "/edits", json={"expected_revision": 2, "put_troopers": [
        {"id": "lt2", "profile_id": lt, "group": 1}]}).json()
    assert blocked["detail"]["analysis"]["status"] == "illegal"
    locked = change(2, "assign", body_id="f3~body", model_id="fusilier-sniper:1")
    locks = locked["draft"]["collection"]["assignments"]
    assert locks["f3~body"]["locked"]
    transfer = client.post(route + "/workspace-preview", json={"kind": "transfer", "id": "f3", "group": 2,
                                                               "expected_revision": 3}).json()[0]
    assert transfer["preview"]["accepted"] and not transfer["preview"]["collection"]["changes"]
    assert transfer["edit"]["expected_inventory_revision"] == rev
    assert client.post(route + "/edits", json=transfer["edit"]).status_code == 200
    undone = client.post(route + "/undo", json={"expected_revision": 4}).json()
    assert undone["draft"]["collection"]["assignments"] == locks
    state = client.post(route + "/redo", json={"expected_revision": 5}).json()
    app.state.store.close()
    app = create_app(snapshot, path)
    client = TestClient(app)
    assert client.get(route).json() == state
    export = client.get(route + "/export").json()
    assert client.post("/lists/import", json=export).json()["draft"] == export["draft"]
    export["draft"].pop("collection")
    assert client.post("/lists/import", json=export).json()["draft"]["collection"]["mode"] == "unrestricted"
    assert "fusilier-sniper:1" in client.get(route + "/collection/checklist").text
    app.state.store.close()


def test_refresh_detects_removed_identity_and_rejects_stale_preview(snapshot, tmp_path, monkeypatch):
    raw = json.loads(INVENTORY.read_text(encoding="utf-8"))
    path = tmp_path / "inventory.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    monkeypatch.setenv("INFINITY_LIST_BUILDER_INVENTORY", str(path))
    app = create_app(snapshot)
    client = TestClient(app)
    data = client.post("/lists", json={"army_id": 103}).json()
    route = f"/lists/{data['id']}"
    revision = data["collection"]["inventory_revision"]
    profile = purchase(snapshot, 103, 1560)
    edit = {"expected_revision": 0, "put_troopers": [{"id": "c", "profile_id": profile, "group": 1}]}
    assert client.post(route + "/edits", json=edit).status_code == 200
    assert client.put(route + "/collection", json={"expected_revision": 1, "expected_inventory_revision": revision,
                      "action": "assign", "body_id": "c~body", "model_id": "crosier:3"}).status_code == 200
    recorded = next(model for model in raw["models"] if model["id"] == "crosier")
    recorded["quantity"] = 2
    path.write_text(json.dumps(raw), encoding="utf-8")
    refreshed = client.post("/collection/inventory/refresh").json()
    assert refreshed["revision"] != revision and refreshed["confirmed"] == 253
    report = client.get(route + "/collection").json()
    assert report["notices"] and report["items"][0]["status"] == "conflict"
    assert client.post(route + "/edits", json={"expected_revision": 2,
                                             "expected_inventory_revision": revision}).status_code == 409
    assert client.get(route).json()["draft"]["revision"] == 2
    app.state.store.close()



def test_expansion_collection_identity_and_proxy_groups(snapshot):
    collection = engine(snapshot)
    assert len(collection.instances) == 254
    for army, unit, pool in ((1102, 1817, "senku-troops"), (1101, 1822, "shizoku-kogeki-tai"),
                             (1103, 159, "yaoxie-chassis"), (201, 159, "yaoxie-chassis"),
                             (701, 584, "asura"), (703, 59, "naga"),
                             (304, 725, "marauder-5307"), (601, 1624, "caskuda"),
                             (105, 12, "cutter")):
        key = purchase(snapshot, army, unit)
        assert any(c.pool_id == pool and c.tier == "exact" for c in collection.profile_choices(key))
    for army in (701, 703):
        choices = collection.profile_choices(f"{army}/597/4/1/1")
        assert {c.pool_id for c in choices if c.tier == "exact"} == {"posthuman-mk-4"}
        choices = collection.profile_choices(f"{army}/597/5/5/1")
        assert {c.pool_id for c in choices if c.tier == "exact"} == {"posthuman-mk-5"}
        assert not any(c.tier == "exact" for c in collection.profile_choices(f"{army}/597/1/1/1"))
        choices = collection.profile_choices(f"{army}/596/1/1/1")
        assert any(c.pool_id == "mulebots" and c.approval == "preferred" for c in choices)


def test_expansion_coverage_counts_and_endpoint(snapshot):
    collection = engine(snapshot)
    for army in (301, 701, 703, 1102, 801):
        report = collection.coverage(army)
        assert report["physical_collection"] == 254
        assert report["eligible_pool_bodies"] <= 254
        assert report["selectable"] == sum(report[k] for k in ("exact", "approved_proxy",
            "approval_or_condition_required", "suggestion_only", "no_confirmed_candidate"))
    with TestClient(create_app(snapshot, ":memory:")) as client:
        result = client.get("/collection/coverage/1102")
        assert result.status_code == 200 and result.json()["exact"] > 0
        assert client.get("/collection/coverage/9999").status_code == 404


def test_explicit_ancillary_not_counted_twice_and_nested_forms(snapshot):
    bike = new_draft(snapshot, 504, include_defaults=False)
    bike = bike.model_copy(update={"troopers": (
        Trooper(id="bike", profile_id="504/1091/1/1/1", group=1),)})
    bodies = requirements(bike, snapshot)
    assert {body.profile_id for body in bodies} == {"504/1091/1/1/1", "504/1091/2/1/1", "504/1091/3/1/1"}
    tag = new_draft(snapshot, 103, include_defaults=False)
    # Resolve the purchased profile and its actual ancillary from the roster.
    tag_profile = purchase(snapshot, 103, 33, attachments=1)
    ancillary = snapshot.armies[103].profiles[tag_profile].attached[0].profile_id
    controller = Trooper(id="tag", profile_id=tag_profile, group=1)
    implicit = tag.model_copy(update={"troopers": (controller,)})
    explicit = tag.model_copy(update={"troopers": (
        controller, Trooper(id="bot", profile_id=ancillary, group=1, parent_id="tag"),)})
    for draft in (implicit, explicit):
        assert Counter(body.profile_id for body in requirements(draft, snapshot)) == Counter(
            {tag_profile: 1, ancillary: 1})


def test_faction_proxy_fallback_uses_sculpt_origin_and_keeps_scoped_approvals(snapshot):
    collection = engine(snapshot)
    armies = snapshot.armies
    pools = collection.pools
    # Sharing a mercenary or REM across inventory files does not change sculpt origin.
    assert style_affinity(armies[301], pools["line-kazaks"]) == 0
    assert style_affinity(armies[301], pools["beasthunter"]) == 2
    assert style_affinity(armies[301], pools["fusilier-combi"]) == 2
    assert style_affinity(armies[201], pools["haidao-hacker"]) == 0
    assert style_affinity(armies[201], pools["yaoxie-chassis"]) == 0
    assert style_affinity(armies[1101], pools["yamabushi"]) == 0
    assert style_affinity(armies[904], pools["senku-troops"]) == 1
    assert style_affinity(armies[908], pools["haidao-hacker"]) == 1
    assert style_affinity(armies[1001], pools["fusilier-combi"]) == 1
    assert style_affinity(armies[909], pools["naga"]) == 1
    chasseur = armies[301].profiles[purchase(snapshot, 301, 252)]
    assert suggested_tier(armies[301], pools["scouts"], chasseur, True) == "C"
    assert suggested_tier(armies[301], pools["fusilier-combi"], chasseur, False) is None
    assert suggested_tier(armies[301], pools["beasthunter"], chasseur, False) is None
    choices = collection.profile_choices(chasseur.id, True)
    assert any(c.pool_id == "caledonian-volunteers-corps" and c.approval == "approved" for c in choices)
    assert not any(c.pool_id == "fusilier-combi" for c in choices)

    bruant = purchase(snapshot, 301, 262)
    assert any(c.pool_id == "hannibal-multi-marksman-rifle" and c.approval == "approved"
               for c in collection.profile_choices(bruant, True))
    emily = armies[107].profiles[purchase(snapshot, 107, 1072)]
    assert suggested_tier(armies[107], pools["crosier"], emily, False) == "C"
    assert suggested_tier(armies[107], pools["helot-militia"], emily, False) is None
    assert suggested_tier(armies[801], pools["fusilier-combi"], emily, False) is None
    assert suggested_tier(armies[601], pools["fusilier-combi"], emily, False) is None


def test_proxy_preference_preserves_evidence_before_generic_style(snapshot):
    collection = engine(snapshot)
    army = snapshot.armies[107]
    target = army.profiles[purchase(snapshot, 107, 1072)]
    choices = collection.profile_choices(target.id, True)
    documented = next(c for c in choices if c.pool_id == "trisha-n33")
    generic = documented.model_copy(update={"approval": "suggested",
                                             "mapping_id": "local/crosier/test"})
    assert proxy_preference(army, collection.pools["trisha-n33"], target, documented) < (
        proxy_preference(army, collection.pools["crosier"], target, generic))
    native = generic.model_copy(update={"mapping_id": "local/crosier/test"})
    foreign = generic.model_copy(update={"mapping_id": "local/trisha-n33/test"})
    assert proxy_preference(army, collection.pools["crosier"], target, native) < (
        proxy_preference(army, collection.pools["trisha-n33"], target, foreign))
