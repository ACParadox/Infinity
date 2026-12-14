import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.collection import CollectionEngine
from backend.edits import new_draft, preview
from backend.import_data import PROJECT
from backend.models import CollectionPreferences, Edit, Fireteam, Trooper
from backend.recommendations import SelectConfiguration, configuration_edit
from backend.rules import OrderState, analyze


@pytest.mark.parametrize(("army_id", "lieutenant", "key_profile", "unit_id", "family"), [
    (104, "104/1/1/1/10", "104/4/1/1/4", 4, "ft-nca-02"),
    (305, "305/227/1/1/8", "305/234/1/1/5", 234, "line"),
    (302, "302/259/1/1/2", "302/250/1/1/3", 250, "heavy"),
])
def test_advisor_uses_audited_options_and_collection(snapshot, army_id, lieutenant, key_profile, unit_id, family):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        saved = client.post("/lists", json={"army_id": army_id, "name": "Milestone 3",
                                           "collection_mode": "owned-only"})
        assert saved.status_code == 201
        route = f"/lists/{saved.json()['id']}"
        initial = client.post(route + "/edits", json={"expected_revision": 0, "put_troopers": [
            {"id": "lt", "profile_id": lieutenant, "group": 1},
        ]}).json()
        assert initial["accepted"] and initial["collection"]["summary"]["exact"] == 1
        candidates = client.get(route + "/candidates", params={
            "unit_id": unit_id, "sort": "contextual", "exact_owned": True,
        }).json()
        assert candidates
        assert all(option["collection"]["status"] == "exact" for entry in candidates for option in entry["availability"])
        assert candidates[0]["availability"][0]["tactical"]["score"] > 0
        options = client.get(route + "/advisor/formations", params={"profile_id": key_profile}).json()
        assert any(t["family_id"] == family for entry in options
                   if entry["preview"] and entry["preview"]["accepted"]
                   for t in entry["preview"]["proposed"]["teams"])
        proposals = client.get(route + "/advisor/next").json()
        best = proposals[0]
        assert best["fit"]["score"] > 0
        assert best["preview"]["collection"]["summary"]["status"] == "exact"
        applied = client.post(route + "/edits", json=best["edit"]).json()
        assert applied["accepted"]
        assert applied["analysis"]["points"] == best["preview"]["analysis"]["points"]
        complete = client.get(route + "/analysis", params={"complete": True}).json()
        assert complete["analysis"]["status"] == "valid-for-supported-rules"


def test_nca_wildcard_restrictions_and_peripheral(snapshot):
    army = snapshot.armies[104]
    assert {p.option_id for p in army.profiles.values() if p.unit_id == 8 and p.fto} == {5, 7, 8}
    assert not next(row for row in army.teams["ft-nca-02"].wildcards if row.unit_id == 1862).fto_only
    draft = new_draft(snapshot, 104)
    for agent, accepted in (("104/1862/1/1/2", True), ("104/1862/1/1/1", False)):
        result = preview(draft, Edit(expected_revision=0, put_troopers=(
            Trooper(id="bolt", profile_id="104/4/1/1/4", group=1),
            Trooper(id="agent", profile_id=agent, group=1),
        ), put_teams=(Fireteam(id="duo", family_id="ft-nca-02", formation="duo",
                               member_ids=("bolt", "agent")),)), snapshot)
        assert result.accepted == accepted
        if not accepted:
            assert any(issue.code == "team-member" for issue in result.blockers)
    assert any(weapon.name == "Pitcher" for weapon in army.profiles["104/1750/1/1/1"].option_weapons)
    assert all(weapon.name != "Pitcher" for weapon in army.profiles["104/1750/1/1/2"].option_weapons)


def test_nca_auxilia_and_peacemaker_share_one_auxbot(snapshot):
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    draft = new_draft(snapshot, 104).model_copy(update={"collection": CollectionPreferences(
        mode="approved-proxy", local_approvals=("104-fennec-22",),
    )})
    army = snapshot.armies[104]
    peacemaker = next(p.id for p in army.profiles.values() if p.unit_id == 36 and p.attached)
    result = preview(draft, Edit(expected_revision=0, put_troopers=(
        Trooper(id="auxilia", profile_id="104/22/1/1/1", group=1),
        Trooper(id="peacemaker", profile_id=peacemaker, group=1),
    )), snapshot)
    assert result.accepted
    report = collection.assess(result.proposed)
    assert report.summary.required == 4 and report.summary.missing == 1
    assert sum(item.choice is not None and item.choice.pool_id == "auxbot" for item in report.items) == 1
    assert any(item.choice and item.choice.mapping_id == "104-fennec-22" for item in report.items)


def test_tak_alternate_forms_and_shared_dog_proxies(snapshot):
    army = snapshot.armies[305]
    ratnik = army.profiles["305/1127/1/1/4140"]
    assert not ratnik.attached
    alternate, = ratnik.alternate_profiles
    assert (army.profiles[alternate].name, army.profiles[alternate].slots) == ("BATTLE RAVAGED", 0)
    assert not {1915, 1929} & army.units.keys()
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    draft = new_draft(snapshot, 305).model_copy(update={
        "collection": CollectionPreferences(mode="approved-proxy"),
    })
    profiles = {
        "dog": "305/242/1/1/837", "ratnik": ratnik.id, "pack": "305/241/1/1/1",
        "strelok": "305/1126/1/1/5", "carmen": "305/1153/1/1/4264",
    }
    result = preview(draft, Edit(expected_revision=0, put_troopers=tuple(
        Trooper(id=key, profile_id=value, group=1) for key, value in profiles.items()
    )), snapshot)
    assert result.accepted and result.analysis.slots == 5
    report = collection.assess(result.proposed)
    dog = [item for item in report.items if item.body.trooper_id == "dog"]
    assert {item.choice.pool_id for item in dog} == {"dogface", "dog-warriors"}
    assert sum(item.body.trooper_id == "ratnik" for item in report.items) == 1
    s5_dogs = [item for item in report.items if item.body.silhouette == 5 and item.body.kind == "peripheral"]
    assignments = {item.choice.model_id for item in s5_dogs if item.choice}
    assert len(s5_dogs) == 5 and len(assignments) == 4
    assert {key.split(":")[0] for key in assignments} == {"usariadna-devil-dog-on-s5-base", "caledonia-s5-dog"}


def test_tak_artillery_and_dozer_use_independent_ava(snapshot):
    draft = new_draft(snapshot, 305)
    lieutenant = "305/227/1/1/8"
    mul = ("305/257/1/2/1", "305/257/1/2/3")
    kuryer = ("305/1524/1/1/1", "305/1524/1/1/2")
    dozer = ("305/256/1/1/1", "305/256/1/1/3")
    confirmed = (
        ("305/257/1/2/2",), kuryer[:1], (*mul, *kuryer),
        ("305/257/1/2/2", kuryer[1], dozer[0]), (*mul, *kuryer, *dozer),
    )

    def check(profiles):
        troopers = tuple(Trooper(id=f"t{i}", profile_id=profile_id, group=1)
                         for i, profile_id in enumerate((lieutenant, *profiles)))
        result = preview(draft, Edit(expected_revision=0, put_troopers=troopers), snapshot)
        return analyze(result.proposed, snapshot, complete=True) if result.accepted else result.analysis

    for profiles in confirmed:
        assert check(profiles).status == "valid-for-supported-rules"
    for profile_id, unit_id in (("305/257/1/2/2", "257"), (kuryer[0], "1524"), ("305/256/1/1/5", "256")):
        result = check((*confirmed[-1], profile_id))
        assert result.status == "illegal"
        assert [(issue.code, issue.entities) for issue in result.diagnostics] == [("ava", (unit_id,))]
    observation, = (issue for issue in snapshot.issues if issue.code == "tak-independent-artillery-ava")
    assert observation.severity == "info"
    assert not any(issue.code == "grouped-roster-relation" and issue.source in snapshot.armies[305].sources
                   for issue in snapshot.issues)


def test_caledonia_profiles_and_wallace_orders(snapshot):
    army = snapshot.armies[302]
    assert army.units[1570].ava == 2 and len(army.units) == 23
    assert set(army.teams) == {"caledonian", "scot", "heavy", "galwegians", "9th"}
    assert any(row.unit_id == 1749 for row in army.teams["galwegians"].members)
    assert all(army.profiles[f"302/263/1/1/{option}"].has("Specialist Operative") for option in (1, 2))
    scot = army.profiles["302/261/1/1/4"]
    assert scot.fto and scot.has("NCO") and scot.has("Forward Observer")
    armand = army.profiles["302/680/1/1/2338"]
    assert not armand.attached and army.profiles[armand.alternate_profiles[0]].name == "Inactive Symbiont Armor"
    beasthunter = army.profiles["302/1570/1/1/2"]
    assert beasthunter.has("Religious Troop")
    draft = new_draft(snapshot, 302)
    troops = (Trooper(id="wallace", profile_id="302/259/1/1/2", group=1),
              Trooper(id="beasthunter", profile_id=beasthunter.id, group=2))
    result = preview(draft, Edit(expected_revision=0, put_troopers=troops), snapshot)
    assert result.accepted
    assert result.analysis.groups[1].conditional_regular == {"beasthunter": ("wallace",)}
    assert result.analysis.groups[1].flexible_regular == 1
    lost = analyze(result.proposed, snapshot, state=OrderState(unavailable={"wallace"}))
    assert lost.groups[1].flexible_regular == 0 and lost.groups[1].irregular == 1
    coc = troops[0].model_copy(update={"profile_id": "302/259/1/1/1"})
    volunteer = Trooper(id="volunteer", profile_id="302/245/1/1/8", group=1)
    separate_lt = preview(draft, Edit(expected_revision=0, put_troopers=(coc, troops[1], volunteer)), snapshot)
    assert separate_lt.accepted and separate_lt.analysis.groups[1].irregular == 1


def test_caledonia_wallace_dependent_catalog_roles(snapshot):
    draft = new_draft(snapshot, 302)
    wallace = Trooper(id="lt", profile_id="302/259/1/1/2", group=1)
    with_wallace = preview(draft, Edit(expected_revision=0, put_troopers=(wallace,)), snapshot).proposed
    for block_id, formations in (("CHA-CH-04", {}), ("CHA-CH-09", {"ft1": "core"}), ("CHA-WB-11", {"ft1": "core"})):
        config, = snapshot.catalogs[302][block_id].configurations
        request = SelectConfiguration(expected_revision=0, block_id=block_id, configuration_id=config.id,
                                      instance_id="cheer", role="cheerleaders", formations=formations, opt_in=True)
        with pytest.raises(ValueError, match="requires Wallace as Lieutenant"):
            configuration_edit(draft, request, snapshot)
        assert configuration_edit(with_wallace, request, snapshot).put_troopers
    assault = request.model_copy(update={"role": "assault_warband"})
    assert configuration_edit(draft, assault, snapshot).put_troopers


def test_caledonia_proxy_pools_and_owned_only_mode(snapshot):
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    draft = new_draft(snapshot, 302)
    profiles = ("302/261/1/1/4",) * 3 + ("302/254/1/1/1",) * 3
    result = preview(draft, Edit(expected_revision=0, put_troopers=tuple(
        Trooper(id=f"t{i}", profile_id=profile, group=1) for i, profile in enumerate(profiles)
    )), snapshot)
    assert result.accepted
    owned = collection.assess(result.proposed, "owned-only").summary
    assert (owned.exact, owned.missing) == (1, 5)
    assigned = collection.assess(result.proposed, "approved-proxy")
    assert (assigned.summary.exact, assigned.summary.proxies, assigned.summary.missing) == (1, 5, 0)
    assert {item.choice.pool_id for item in assigned.items} == {
        "2nd-irregular-cameronians-reg", "dog-warriors", "marauder-5307", "kazak-spetsnazs",
    }


def test_previous_snapshot_can_load_new_collection_data(snapshot):
    older = snapshot.model_copy(update={"armies": {key: snapshot.armies[key] for key in (103, 107)}})
    collection = CollectionEngine(older, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    assert len(collection.instances) == 254
    assert {mapping.army_id for mapping in collection.catalog.mappings} == {103, 107}
