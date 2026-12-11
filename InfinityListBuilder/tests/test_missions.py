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
