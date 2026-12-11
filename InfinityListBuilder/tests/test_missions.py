import json
from hashlib import sha256
from pathlib import Path

from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator

from backend.advisor import Advisor
from backend.api import create_app
from backend.edits import new_draft, preview
from backend.missions import Missions, profile_facts, qualification
from backend.models import ArmyList, Edit, TacticalPreferences
from backend.personal import LibraryState, effective_preferences
from test_workspace import choose

PROJECT = Path(__file__).resolve().parents[1]


def set_mission(draft, missions, id_):
    return draft.model_copy(update={"mission": id_, "mission_revision": missions.missions[id_].revision})


def test_source_versions_schema_and_missing_revision(snapshot):
    missions = Missions(snapshot)
    raw = json.loads((PROJECT / "data/missions.json").read_text(encoding="utf-8"))
    schema = json.loads((PROJECT / "schemas/missions.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(raw)
    for path, digest in missions.data.sources.items():
        content = (PROJECT.parent / path).read_bytes()
        assert sha256(content if path.endswith(".pdf") else content.replace(b"\r\n", b"\n")).hexdigest() == digest
    assert all(missions.missions[key].category == "introductory" for key in ("firefight", "supplies", "domination", "annihilation"))
    assert len(missions.decks["archive-2023"].objectives) == len(missions.decks["worksheet-20"].objectives) == 20
    draft = new_draft(snapshot, 107)
    assert missions.resolve(draft)[0].id == "all-comers"
    assert missions.resolve(draft.model_copy(update={"mission": "supplies", "mission_revision": "obsolete"}))[0] is None
    assert missions.resolve(draft, "unknown")[0] is None


def test_classified_or_and_unknown_program_evidence(snapshot):
    missions = Missions(snapshot)
    designation = next(item for item in missions.decks["archive-2023"].objectives if item.id == "designation")
    profiles = snapshot.armies[103].profiles
    standard = profiles["103/24/1/1/5"]
    khd = profiles["103/27/1/1/2"]
    assert qualification(designation.any_of, *profile_facts(standard, False)) is True
    assert qualification(designation.any_of, *profile_facts(khd, False)) is False
    assert qualification(designation.any_of, {"forward observer"}, set()) is True
    assert qualification(designation.any_of, {"hacker"}, {"spotlight"}) is None
    assert qualification(designation.any_of, {"spotlight"}, set()) is False
    assert qualification(designation.any_of, {"hacker", "spotlight"}, set()) is True
    bare = standard.model_copy(update={"base_equipment": (), "option_equipment": (), "option_skills":
                                      tuple(s for s in standard.option_skills if s.name == "Hacker")})
    assert qualification(designation.any_of, *profile_facts(bare, False)) is None


def test_mission_eligibility_distinguishes_shared_domains_and_specialist_scope(snapshot):
    missions, advisor = Missions(snapshot), Advisor(snapshot)
    mo = choose(new_draft(snapshot, 103), snapshot, "MO-FT-105", "haris").proposed
    supplies = missions.report(mo, advisor.baseline(mo)[1], "supplies")
    domination = missions.report(mo, advisor.baseline(mo)[1], "domination")
    assert len(supplies.objectives[0].providers) == 2 and supplies.specialist_routes == 1
    assert supplies.objectives[0].objective.condition.startswith("One box per Specialist Model")
    assert domination.objectives[1].domains == 1
    assert domination.objectives[0].domains == 1 and len(domination.objectives[0].providers) == len(mo.troopers)
    unlinked = preview(mo, Edit(expected_revision=mo.revision, remove_teams=(mo.teams[0].id,),
                                put_blocks=tuple(b.model_copy(update={"team_ids": (), "team_id": None, "variant_id": None})
                                                 for b in mo.blocks if b.linked_team_ids)), snapshot).proposed
    assert missions.report(unlinked, advisor.baseline(unlinked)[1], "domination").objectives[1].domains == 2
    firefight = missions.report(mo, advisor.baseline(mo)[1], "firefight")
    assert any("identity" in rule and "open" in rule for rule in firefight.mission.special_rules)
    assert any("new on-table Lieutenant" in rule for rule in firefight.mission.special_rules)
    assert len(firefight.objectives) == 4


def test_layers_keep_original_all_comers_score_and_official_result(snapshot):
    with TestClient(create_app(snapshot)) as client:
        detail = client.post("/lists", json={"army_id": 103}).json()
        route = f"/lists/{detail['id']}"
        profiles = snapshot.armies[103].profiles
        scoring = next(p for p in profiles.values() if p.slots and p.has("Forward Observer")
                       and (p.has("Forward Deployment") or p.has("Infiltration")))
        edit = {"expected_revision": 0, "put_troopers": [{"id": "mob", "profile_id": scoring.id, "group": 1}]}
        common = client.post(route + "/preview", json=edit).json()
        assert common["tactical"]["base_score"] == common["tactical"]["score"]
        for i, mission in enumerate(("supplies", "domination", "annihilation", "firefight"), 1):
            selected = client.put(route + "/mission", json={"expected_revision": i - 1, "mission": mission}).json()
            edit["expected_revision"] = i
            assert selected["draft"]["mission_revision"]
            value = client.post(route + "/preview", json=edit).json()
            assert value["analysis"] == common["analysis"]
            assert value["tactical"]["base_score"] == common["tactical"]["score"]
            if mission in {"supplies", "domination"}:
                assert value["tactical"]["mission_score"] > 0
            assert value["collection"]["summary"] == common["collection"]["summary"]
        before = client.get(route).json()
        compare = client.post(route + "/mission/compare", json={"left_mission": "supplies", "right_mission": "domination"}).json()
        assert compare["left"]["mission"]["id"] == "supplies" and compare["right"]["mission"]["id"] == "domination"
        assert client.get(route).json() == before


def test_preference_scope_precedence():
    state = LibraryState(scopes={
        "global": TacticalPreferences(weights={"em": 1, "orders": 2}, favored_categories=("aro",)),
        "army:103": TacticalPreferences(weights={"em": 2}, favored_categories=("command",)),
        "mission:supplies": TacticalPreferences(weights={"em": 3}, favored_categories=()),
        "army:103:mission:supplies": TacticalPreferences(weights={"orders": 4}, organization="linked"),
    })
    draft = ArmyList(army_id=103, snapshot_revision="test", mission="supplies",
                    tactical_preferences=TacticalPreferences(weights={"em": 5}))
    effective = effective_preferences(state, draft)
    assert effective.weights == {"em": 5, "orders": 4}
    assert effective.favored_categories == () and effective.organization == "linked"


def test_favorites_hiding_and_personal_rating_survive_restart(snapshot, tmp_path):
    path = tmp_path / "library.sqlite"
    app = create_app(snapshot, path)
    client = TestClient(app)
    created = client.post("/lists", json={"army_id": 107}).json()
    candidates = f"/lists/{created['id']}/candidates"
    rows = client.get(candidates, params={"category": "primary_gunfighter"}).json()
    found = next(item for item in rows if item["rating"] is not None)
    key = found["configuration"]["id"]
    mark = {"army": 107, "kind": "configuration", "key": key, "favorite": True, "hidden": True,
            "rating": "4", "note": "Keep the exact profile."}
    assert client.put("/library/marks?expected_revision=0", json=mark).status_code == 200
    app.state.store.close()
    app = create_app(snapshot, path)
    client = TestClient(app)
    assert client.get(candidates, params={"favorites_only": True}).json() == []
    (restored,) = client.get(candidates, params={"favorites_only": True, "show_hidden": True}).json()
    assert restored["rating"] == found["rating"] and restored["personal_rating"] == "4"
    assert client.put("/library/marks?expected_revision=1", json={**mark, "hidden": False}).status_code == 200
    assert client.get(candidates, params={"favorites_only": True}).json()[0]["configuration"]["id"] == key
    app.state.store.close()


def test_personal_joan_round_trip_reuses_independent_support(snapshot, tmp_path):
    source = choose(new_draft(snapshot, 103), snapshot, "MO-FT-11", "haris").proposed
    app = create_app(snapshot, tmp_path / "personal.sqlite")
    client = TestClient(app)
    saved = client.post("/lists/import", json={"format": "infinity-list-builder", "version": 1,
                                               "draft": source.model_dump(mode="json")}).json()
    request = {"expected_revision": 0, "name": "My Joan team", "rating": "4"}
    result = client.post(f"/lists/{saved['id']}/library/command?list_revision=1", json=request)
    assert result.status_code == 201, result.text
    (template_id,) = result.json()["templates"]
    created = client.post("/lists", json={"army_id": 103}).json()
    route = f"/lists/{created['id']}"
    assert client.post(route + "/edits", json={"expected_revision": 0, "put_troopers": [
        {"id": "keep-warcor", "profile_id": "103/50/1/1/1", "group": 1}]}).status_code == 200
    (candidate,) = client.get(route + "/candidates", params={"personal_only": True}).json()
    assert candidate["rating"] is None and candidate["personal_rating"] == "4"
    (formation,) = candidate["formations"]
    select = {"expected_revision": 1, "personal_revision": 1, "block_id": template_id, "configuration_id": template_id,
              "instance_id": "new-joan", "formations": formation["choices"], "families": formation["families"]}
    result = client.post(route + "/configuration-edits", json=select)
    assert result.status_code == 200, result.text
    proposed = result.json()["proposed"]
    assert [t["id"] for t in proposed["troopers"] if t["profile_id"] == "103/50/1/1/1"] == ["keep-warcor"]
    assert proposed["teams"][0]["formation"] == "haris"
    assert all(t["id"] not in {row.id for row in source.troopers} for t in proposed["troopers"] if t["id"] != "keep-warcor")
    assert client.put("/library/templates/" + template_id, json={**request, "expected_revision": 1,
                                                                  "name": "Updated Joan"}).status_code == 200
    assert client.get(route).json()["draft"] == proposed
    extra = client.post("/lists", json={"army_id": 107}).json()
    assert client.post(f"/lists/{extra['id']}/configuration-preview", json={**select, "expected_revision": 0,
                                                                            "personal_revision": 2}).status_code == 409
    portable = client.get("/library/export").json()
    other = TestClient(create_app(snapshot))
    assert other.post("/library/import?expected_revision=0", json=portable).status_code == 200
    assert other.get("/library/export").json()["templates"] == portable["templates"]
    assert client.get("/armies/103/catalog").json() == other.get("/armies/103/catalog").json()
    app.state.store.close()


def test_mission_state_portable_undo_and_stale_notes(snapshot, tmp_path):
    db = tmp_path / "mission.sqlite"
    app = create_app(snapshot, db)
    client = TestClient(app)
    created = client.post("/lists", json={"army_id": 103}).json()
    route = f"/lists/{created['id']}"
    result = client.put(route + "/mission", json={"expected_revision": 0, "mission": "firefight", "game_plan": "defensive",
        "notes": [{"section": "First turn", "text": "Preserve the opening route.", "trooper_ids": ["removed"]}]})
    assert result.status_code == 200
    assert client.get(route + "/mission").json()["stale_references"] == {"0": ["removed"]}
    original = client.get(route + "/export").json()
    app.state.store.close()
    app = create_app(snapshot, db)
    client = TestClient(app)
    assert client.get(route + "/export").json() == original
    assert client.post(route + "/undo", json={"expected_revision": 1}).json()["draft"]["mission"] == "all-comers"
    assert client.post(route + "/redo", json={"expected_revision": 2}).json()["draft"]["mission"] == "firefight"
    assert client.post("/lists/import", json=original).json()["draft"] == original["draft"]
    app.state.store.close()


def test_personal_template_applies_collection_constraints_and_flags_obsolete_sources(snapshot):
    with TestClient(create_app(snapshot)) as client:
        source = client.post("/lists", json={"army_id": 107}).json()
        route = f"/lists/{source['id']}"
        assert client.post(route + "/edits", json={"expected_revision": 0, "put_troopers": [
            {"id": "drummer", "profile_id": "107/1806/1/1/7", "group": 1}]}).status_code == 200
        saved = client.post(route + "/library/independent:drummer?list_revision=1", json={
            "expected_revision": 0, "name": "Two Drumbots"}).json()
        (id_,) = saved["templates"]
        target = client.post("/lists", json={"army_id": 107, "collection_mode": "owned-only"}).json()
        route = f"/lists/{target['id']}"
        request = {"expected_revision": 0, "personal_revision": 1, "block_id": id_, "configuration_id": id_,
                   "instance_id": "exclusive", "formations": {}, "families": {}}
        result = client.post(route + "/configuration-preview", json=request).json()
        assert not result["accepted"] and result["collection"]["blocked"]
        assert result["collection"]["summary"]["unknown"] == 2
        assert client.post(route + "/configuration-edits", json=request).status_code == 409
        assert client.get(route).json() == target
        saved["templates"][id_]["roster_revision"] = "obsolete"
    with TestClient(create_app(snapshot)) as client:
        assert client.post("/library/import?expected_revision=0", json=saved).status_code == 200
        assert "different roster snapshot" in client.get("/library").json()["warnings"][id_]
        list_ = client.post("/lists", json={"army_id": 107}).json()
        assert client.get(f"/lists/{list_['id']}/candidates", params={"personal_only": True}).json() == []


def test_steel_phalanx_mission_eligibility_and_paid_pair(snapshot):
    missions, advisor = Missions(snapshot), Advisor(snapshot)
    draft = new_draft(snapshot, 702)
    base = advisor.baseline(draft)[1]
    entries, specialists, stats = missions.metrics(draft, base, classified=True)
    netrods = [r for r, _, _ in entries if r.profile == "702/595/1/1/1"]
    assert len(netrods) == 2
    assert all("combat jump" in r.traits and "mobile" not in r.traits for r in netrods)
    assert stats["airborne"] == 0 and stats["orders"] == 5 and not specialists
    assert missions.report(draft, base, "supplies").specialist_routes == 0

    selection = choose(draft, snapshot, "SPH-SP-12", "haris")
    assert selection.accepted, selection.blockers
    draft = selection.proposed
    assessment = advisor.baseline(draft)[1]
    supplies = missions.report(draft, assessment, "supplies")
    providers = supplies.objectives[0].providers
    assert {p.profile for p in providers} == {"702/1591/1/1/3", "702/721/1/1/7"}
    assert len(providers) == 2 and supplies.specialist_routes == 1
    assert {p.flexible_orders for p in providers} == {8}
    assert all(p.domain == draft.teams[0].id for p in providers)
    domination = missions.report(draft, assessment, "domination")
    assert domination.objectives[1].domains == 1
    assert len(domination.objectives[0].providers) == 8
    classified = missions.report(draft, assessment, deck="archive-2023")
    telemetry = next(c for c in classified.classified if c.objective.id == "designation")
    assert "702/721/1/1/7" in {p.profile for p in telemetry.providers}

    separate = choose(draft, snapshot, "SPH-SP-09")
    assert separate.accepted, separate.blockers
    supplies = missions.report(separate.proposed, advisor.baseline(separate.proposed)[1], "supplies")
    assert supplies.specialist_routes == 2 and supplies.mobile_routes == 2
    assert len(supplies.objectives[0].providers) == 3

    # A bundled Peripheral never becomes a second Specialist or Order-generating purchase.
    synced = choose(new_draft(snapshot, 702), snapshot, "SPH-HK-02")
    assert synced.accepted
    base = advisor.baseline(synced.proposed)[1]
    entries, specialists, stats = missions.metrics(synced.proposed, base)
    assert len(entries) == 6 and stats["orders"] == 6
    assert [r.profile for r in specialists] == ["702/721/1/1/1"]


def test_steel_phalanx_mission_layers_preferences_and_persistence(snapshot, tmp_path):
    db = tmp_path / "steel-mission.sqlite"
    app = create_app(snapshot, db)
    try:
        with TestClient(app) as client:
            created = client.post("/lists", json={"army_id": 702}).json()
            route = f"/lists/{created['id']}"
            edit = {"expected_revision": 0, "put_troopers": [
                {"id": "runner", "profile_id": "702/590/1/1/2", "group": 1}]}
            common = client.post(route + "/preview", json=edit).json()
            assert common["accepted"] and common["tactical"]["mission_score"] == 0
            state = LibraryState(scopes={
                "global": TacticalPreferences(weights={"orders": 1}),
                "army:702": TacticalPreferences(weights={"orders": 2}),
                "mission:supplies": TacticalPreferences(weights={"orders": 3}),
                "army:702:mission:supplies": TacticalPreferences(weights={"orders": 4}),
            })
            assert client.put("/library/preferences", json=state.model_dump(mode="json")).status_code == 200
            result = client.put(route + "/mission", json={
                "expected_revision": 0, "mission": "supplies", "game_plan": "balanced",
                "preferences": {"weights": {"orders": 5}},
                "notes": [{"section": "Opening", "text": "Protect the scoring route."}]})
            assert result.status_code == 200, result.text
            saved = result.json()
            assert saved["draft"]["mission_revision"]
            assert len(saved["draft"]["troopers"]) == 5
            assert saved["analysis"] == created["analysis"]
            edit["expected_revision"] = 1
            ranked = client.post(route + "/preview", json=edit).json()
            assert ranked["accepted"]
            assert ranked["analysis"] == common["analysis"]
            assert ranked["tactical"]["base_score"] == common["tactical"]["base_score"]
            assert ranked["tactical"]["mission_score"] > 0
            assert ranked["tactical"]["personal_score"] == 5
            compared = client.post(route + "/mission/compare", json={
                "left_mission": "supplies", "right_mission": "firefight"}).json()
            assert compared["left"]["mission"]["id"] == "supplies"
            assert compared["right"]["mission"]["id"] == "firefight"
            assert client.get(route).json() == saved
            exported = client.get(route + "/export").json()
    finally:
        app.state.store.close()
    app = create_app(snapshot, db)
    try:
        with TestClient(app) as client:
            assert client.get(route + "/export").json() == exported
            assert client.post(route + "/undo", json={"expected_revision": 1}).json()["draft"]["mission"] == "all-comers"
            assert client.post(route + "/redo", json={"expected_revision": 2}).json()["draft"]["mission"] == "supplies"
            assert client.post("/lists/import", json=exported).json()["draft"] == exported["draft"]
    finally:
        app.state.store.close()


def test_steel_phalanx_personal_haris_round_trip(snapshot):
    from collections import Counter

    source = choose(new_draft(snapshot, 702), snapshot, "SPH-SP-12", "haris").proposed
    block = next(b for b in source.blocks if b.template_id == "SPH-SP-12")
    with TestClient(create_app(snapshot, ":memory:")) as client:
        saved = client.post("/lists/import", json={
            "format": "infinity-list-builder", "version": 1, "draft": source.model_dump(mode="json")})
        assert saved.status_code == 201, saved.text
        route = f"/lists/{saved.json()['id']}"
        result = client.post(route + f"/library/{block.id}?list_revision={source.revision}", json={
            "expected_revision": 0, "name": "My Scylla Haris", "rating": "5"})
        assert result.status_code == 201, result.text
        (id_,) = result.json()["templates"]
        target = client.post("/lists", json={"army_id": 702}).json()
        route = f"/lists/{target['id']}"
        (candidate,) = client.get(route + "/candidates", params={"personal_only": True}).json()
        assert candidate["rating"] is None and candidate["personal_rating"] == "5"
        (formation,) = candidate["formations"]
        assert formation["points"] == 73 and formation["slots"] == 3
        assert formation["levels"] == {"ft1": 3}
        request = {"expected_revision": 0, "personal_revision": 1, "block_id": id_, "configuration_id": id_,
                   "instance_id": "my-haris", "formations": formation["choices"], "families": formation["families"]}
        result = client.post(route + "/configuration-edits", json=request)
        assert result.status_code == 200, result.text
        proposed = result.json()["proposed"]
        counts = Counter(t["profile_id"] for t in proposed["troopers"])
        assert counts == {"702/595/1/1/1": 2, "702/593/1/1/1": 2, "702/596/1/1/1": 1,
                          "702/1591/1/1/3": 1, "702/721/1/1/7": 1, "702/721/3/1/1": 1}
        assert proposed["teams"][0]["family_id"] == "steel" and proposed["teams"][0]["formation"] == "haris"
        assert result.json()["analysis"]["points"] == 107
        assert result.json()["analysis"]["groups"][0]["flexible_regular"] == 8
        assert client.put("/library/templates/" + id_, json={
            "expected_revision": 1, "name": "Updated Haris", "rating": "4"}).status_code == 200
        assert client.get(route).json()["draft"] == proposed
        extra = client.post("/lists", json={"army_id": 702}).json()
        assert client.post(f"/lists/{extra['id']}/configuration-preview", json=request).status_code == 409
        foreign = client.post("/lists", json={"army_id": 103}).json()
        assert client.get(f"/lists/{foreign['id']}/candidates", params={"personal_only": True}).json() == []
        portable = client.get("/library/export").json()
        with TestClient(create_app(snapshot, ":memory:")) as other:
            assert other.post("/library/import?expected_revision=0", json=portable).status_code == 200
            assert other.get("/library/export").json()["templates"] == portable["templates"]


def test_steel_phalanx_personal_default_package_collection_and_ava(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        source = client.post("/lists", json={"army_id": 702}).json()
        result = client.post(f"/lists/{source['id']}/library/cheerleaders?list_revision=0", json={
            "expected_revision": 0, "name": "My default support"})
        assert result.status_code == 201, result.text
        (id_,) = result.json()["templates"]
        request = {"expected_revision": 0, "personal_revision": 1, "block_id": id_, "configuration_id": id_,
                   "instance_id": "personal-support", "formations": {}, "families": {}}
        for mode in ("owned-only", "approved-proxy"):
            target = client.post("/lists", json={"army_id": 702, "collection_mode": mode}).json()
            route = f"/lists/{target['id']}"
            duplicate = client.post(route + "/configuration-preview", json=request)
            assert duplicate.status_code in {200, 409}
            if duplicate.status_code == 200:
                assert not duplicate.json()["accepted"]
            assert client.get(route).json() == target
            removal = client.post(route + "/workspace-preview", json={
                "kind": "remove_block", "id": "cheerleaders", "expected_revision": 0}).json()
            edit = next(o["edit"] for o in removal if o["preview"]["accepted"])
            assert client.post(route + "/edits", json=edit).status_code == 200
            empty = client.get(route).json()
            assert not empty["draft"]["troopers"]
            selection = {**request, "expected_revision": empty["draft"]["revision"]}
            result = client.post(route + "/configuration-preview", json=selection)
            assert result.status_code == 200, result.text
            assert result.json()["accepted"] == (mode == "approved-proxy")
            if mode == "owned-only":
                assert result.json()["collection"]["blocked"]
                assert client.post(route + "/configuration-edits", json=selection).status_code == 409
                assert client.get(route).json() == empty
            else:
                applied = client.post(route + "/configuration-edits", json=selection)
                assert applied.status_code == 200, applied.text
                assert applied.json()["analysis"]["points"] == 34
                assert len(applied.json()["proposed"]["troopers"]) == 5


def test_steel_phalanx_personal_template_rejects_split_paid_pair(snapshot):
    import pytest
    from backend.models import SelectedBlock, Trooper
    from backend.personal import template_from_block

    draft = new_draft(snapshot, 702, include_defaults=False)
    scylla = Trooper(id="scylla", profile_id="702/721/1/1/7", group=1, owner_block_id="controller")
    bot = Trooper(id="bot", profile_id="702/721/3/1/1", group=1, owner_block_id="bot-block")
    draft = draft.model_copy(update={"troopers": (scylla, bot), "blocks": (
        *draft.blocks, SelectedBlock(id="controller", role="hacking", group=1, member_ids=("scylla",)),
        SelectedBlock(id="bot-block", role="custom", group=1, member_ids=("bot",)))})
    with pytest.raises(ValueError, match="both Scylla FTO and Charybdis FTO"):
        template_from_block(draft, "bot-block", snapshot, "Invalid standalone bot", "", ("custom",), None)
    solo = template_from_block(draft, "controller", snapshot, "Standalone Scylla", "", ("hacking",), None)
    assert [m.profile_id for m in solo.configuration.members] == ["702/721/1/1/7"]


def test_steel_phalanx_personal_marks_are_scoped_and_persistent(snapshot, tmp_path):
    db = tmp_path / "steel-library.sqlite"
    app = create_app(snapshot, db)
    try:
        with TestClient(app) as client:
            steel = client.post("/lists", json={"army_id": 702}).json()
            route = f"/lists/{steel['id']}/candidates"
            rows = client.get(route, params={"category": "network_projection"}).json()
            candidate = next(c for c in rows if c["configuration"]["id"] == "SPH-NP-02:base")
            key = candidate["configuration"]["id"]
            mark = {"army": 702, "kind": "configuration", "key": key, "favorite": True,
                    "hidden": True, "rating": "5", "note": "Pitcher preference"}
            assert client.put("/library/marks?expected_revision=0", json=mark).status_code == 200
            assert client.get(route, params={"favorites_only": True}).json() == []
            foreign = client.post("/lists", json={"army_id": 103}).json()
            assert client.get(f"/lists/{foreign['id']}/candidates", params={"favorites_only": True}).json() == []
    finally:
        app.state.store.close()
    app = create_app(snapshot, db)
    try:
        with TestClient(app) as client:
            (restored,) = client.get(route, params={"favorites_only": True, "show_hidden": True}).json()
            assert restored["configuration"]["id"] == key
            assert restored["rating"] == candidate["rating"] and restored["personal_rating"] == "5"
            assert client.put("/library/marks?expected_revision=1", json={**mark, "hidden": False}).status_code == 200
            (visible,) = client.get(route, params={"favorites_only": True}).json()
            assert visible["configuration"]["id"] == key
    finally:
        app.state.store.close()
