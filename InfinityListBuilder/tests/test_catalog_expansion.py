"""Regression gate for the newly registered, still-provisional catalogs."""

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.catalog import accepted_formations
from backend.edits import new_draft
from backend.expansion import EXPANSIONS, EXPANSION_ARMY_IDS
from backend.import_data import PROJECT, audit_report, matches_pin
from backend.recommendations import catalog_candidates


def test_every_registered_expansion_imports_and_audits(snapshot):
    failures = [issue.message for issue in snapshot.issues if issue.code == "expansion-import-failed"]
    assert not failures, "\n".join(failures)
    assert EXPANSION_ARMY_IDS <= snapshot.armies.keys()
    assert len(EXPANSIONS) == len(EXPANSION_ARMY_IDS)
    report = audit_report(snapshot)
    for entry in EXPANSIONS:
        army = snapshot.armies[entry.army_id]
        assert army.verification == "partial"
        assert army.slug == entry.slug
        assert army.faction == entry.faction
        assert tuple(army.teams) == entry.families
        assert any(s.revision == entry.commit and s.path.endswith(f"/{entry.version}.json")
                   for s in army.sources)
        path = PROJECT.parent / "notes/factions" / entry.folder / "list-building/list-building-blocks.json"
        raw = json.loads(path.read_text(encoding="utf-8"))
        count = sum(len(block["configurations"]) for block in raw["blocks"])
        audit = snapshot.catalog_audit[entry.army_id]
        assert len(audit) == count == report["armies"][entry.army_id]["configurations"]
        assert report["armies"][entry.army_id]["blocks"] == len(raw["blocks"])
        assert bool(new_draft(snapshot, entry.army_id).troopers) == (entry.army_id in snapshot.default_configurations)
        assert not new_draft(snapshot, entry.army_id, include_defaults=False).troopers
        # An unverified source entry is never silently made selectable.
        for candidate in catalog_candidates(snapshot, entry.army_id,
                    statuses={"approved", "conditional", "tentative", "unreviewed"}):
            assert accepted_formations(audit[candidate.configuration.id])
            assert all(m.profile_id in army.profiles for m in candidate.configuration.members)
            assert all(not f.diagnostics for f in candidate.formations)
        assert report["armies"][entry.army_id]["valid"] > 0, entry.folder


def test_expansion_pins_and_provisional_api(snapshot):
    cache = Path(os.environ.get("INFINITY_LIST_BUILDER_CACHE", PROJECT / ".source-cache"))
    for entry in EXPANSIONS:
        data = (cache / f"{entry.pin}.json").read_bytes()
        assert matches_pin(data, entry.pin)
        assert not matches_pin(data + b" ", entry.pin)
    with TestClient(create_app(snapshot, ":memory:")) as client:
        summaries = {army["id"]: army for army in client.get("/armies").json()}
        for entry in EXPANSIONS:
            assert summaries[entry.army_id]["status"] == "partial"
            assert client.get(f"/armies/{entry.army_id}/catalog?include_history=true").status_code == 200
            created = client.post("/lists", json={"army_id": entry.army_id,
                                                  "collection_mode": "unrestricted"})
            assert created.status_code == 201, created.text
            assert bool(created.json()["draft"]["troopers"]) == (entry.army_id in snapshot.default_configurations)
            assert any(d["code"] == "roster-coverage" for d in created.json()["analysis"]["diagnostics"])


def test_expansion_special_rules_do_not_broaden_membership(snapshot):
    for issue in snapshot.issues:
        if issue.code == "expansion-withheld-unit":
            army, = (a for a in snapshot.armies.values() if issue.source in a.sources)
            assert not any(str(p.unit_id) in issue.entities for p in army.profiles.values())
    assert snapshot.armies[201].allowances == {"core": 0, "haris": 1, "duo": 2}
    assert snapshot.armies[701].allowances == {"core": 0, "haris": 1, "duo": 2}
    assert snapshot.armies[106].allowances["haris"] == 2
    assert not snapshot.armies[204].teams["forward"].wildcards
    corregidor = snapshot.armies[502]
    surface = {r.unit_id for r in corregidor.teams["corregidor-surface"].wildcards}
    deep = {r.unit_id for r in corregidor.teams["corregidor-deepspace"].wildcards}
    assert 1902 in surface and 1902 not in deep  # Shifta is Surface only.
    assert not corregidor.teams["correctional"].wildcards


def test_december_catalog_registration_and_chart_boundaries(snapshot):
    expected = {801, 902, 904, 905, 908, 1001, 1002, 1003, 1101, 1103}
    assert expected <= EXPANSION_ARMY_IDS
    assert expected <= snapshot.armies.keys()
    for army_id in (904, 905):
        army = snapshot.armies[army_id]
        assert army.reference_verification == "current"
        assert army.verification == "partial"
    for army_id in (1001, 1101):
        assert snapshot.armies[army_id].allowances == {"core": 0, "haris": 1, "duo": 2}
    tohaa = snapshot.armies[801]
    assert tohaa.allowances == {"core": 0, "haris": None, "duo": 2}
    assert any("triad" in row.counts_as for row in tohaa.teams["triad"].members
               if row.unit_id == 1940)
    druze = snapshot.armies[902]
    assert any(row.unit_id == 1749 for row in druze.teams["druze"].members)
    for army_id in (902, 904, 905, 908, 1002, 1003, 1103):
        assert snapshot.armies[army_id].allowances == {"core": 1, "haris": 1, "duo": None}


def test_p1_catalogs_and_restored_imports(snapshot):
    expected = {101, 601, 602, 603, 604, 605, 1102}
    assert expected | {201, 202, 404} <= snapshot.armies.keys()
    assert snapshot.armies[404].reference_verification == "partial"
    for army_id in (201, 202):
        assert {p.group_id for p in snapshot.armies[army_id].profiles.values() if p.unit_id == 146} == {1, 2}
    for army_id in (101, 601):
        assert snapshot.armies[army_id].allowances == {"core": 0, "haris": 1, "duo": 2}
    for army_id in (602, 604, 605):
        assert snapshot.armies[army_id].allowances == {"core": 1, "haris": 2, "duo": None}
    for army_id in (603, 1102):
        assert snapshot.armies[army_id].allowances == {"core": 1, "haris": 1, "duo": None}
    for army_id in (601, 604):
        assert snapshot.armies[army_id].profiles[f"{army_id}/1763/1/1/2"].has("Exrah")
    for army_id in expected:
        for audit in snapshot.catalog_audit[army_id].values():
            assert accepted_formations(audit), audit.configuration_id


def test_p1_fireteam_restrictions(snapshot):
    from backend.models import Fireteam
    from backend.rules import determine_team

    def check(army_id, family, *members):
        army = snapshot.armies[army_id]
        profiles = {str(i): army.profiles[f"{army_id}/{unit}/1/1/{option}"]
                    for i, (unit, option) in enumerate(members)}
        team = Fireteam(id="test", family_id=family, member_ids=tuple(profiles),
                        formation="duo" if len(members) == 2 else "haris")
        errors = []
        determine_team(team, army, profiles, dict.fromkeys(profiles, 1), set(),
                       lambda code, *_: errors.append(code))
        return errors

    assert not snapshot.armies[605].teams["achilles"].wildcards
    assert not check(605, "achilles", (1863, 3), (1516, 5))
    assert "team-member" in check(605, "achilles", (1863, 3), (1516, 4))
    assert "team-member" in check(605, "harbingers", (1876, 9), (1516, 5))
    assert "team-member" in check(1102, "sayo", (1819, 3), (1822, 2))
    assert not check(1102, "sayo", (1819, 3), (1822, 3))
    assert not check(604, "onyx", (1513, 2), (495, 4))
    assert "team-member" in check(604, "onyx", (1513, 2), (517, 2))
    assert "team-member" in check(604, "onyx", (783, 5), (517, 2))
    assert "team-member" in check(603, "nox", (1290, 7), (1290, 8), (1299, 2))


def test_tarlok_grants_terrain_only_while_linked(snapshot):
    from backend.catalog import materialize
    from backend.rules import analyze

    family = snapshot.armies[602].teams["tarlok"]
    assert not family.conditional
    benefit, = family.automatic_benefits
    assert "Terrain (Jungle)" in benefit
    for block_id, level in (("MAF-23", 3), ("MAF-24", 2), ("MAF-25", 3)):
        config, = snapshot.catalogs[602][block_id].configurations
        spec, = config.fireteams
        bodies, teams = materialize(config, {spec.id: spec.formations[0]}, 1, "body")
        draft = new_draft(snapshot, 602).model_copy(update={"troopers": bodies, "teams": teams})
        summary, = analyze(draft, snapshot, complete=False).teams
        assert summary.level == level
        assert summary.bonuses == snapshot.rules.fireteam_bonuses[:level] + (benefit,)
        assert not analyze(draft.model_copy(update={"teams": ()}), snapshot, complete=False).teams


def test_tohaa_and_oban_authored_formations(snapshot):
    for army_id, configs, teams, checks in ((801, 115, 50, 115), (1103, 113, 46, 133)):
        audits = snapshot.catalog_audit[army_id]
        assert len(audits) == configs
        assert sum(bool(c.fireteams) for b in snapshot.catalogs[army_id].values()
                   for c in b.configurations) == teams
        assert sum(len(a.formations) for a in audits.values()) == checks
        for audit in audits.values():
            assert audit.formations and accepted_formations(audit) == audit.formations, audit.configuration_id
        assert snapshot.armies[army_id].profiles[f"{army_id}/1683/1/1/1"].has("Exrah")

    servant = snapshot.armies[801].profiles["801/656/1/1/1"]
    assert servant.servant and servant.slots == 0
    assert snapshot.catalog_audit[1103]["OBA-FT-07:base"].formations[0].levels["ft1"] == 3


@pytest.mark.parametrize("army_id,points,slots", [
    (101, 14, 2), (102, 22, 3), (105, 15, 2), (106, 22, 3),
    (701, 26, 4), (703, 26, 4),
])
def test_p3_default_packages_are_legal_owned_and_editable(snapshot, army_id, points, slots):
    from backend.collection import CollectionEngine
    from backend.rules import analyze

    draft = new_draft(snapshot, army_id)
    result = analyze(draft, snapshot)
    assert (result.points, result.slots, result.swc_spent) == (points, slots, 0)
    assert not any(issue.severity == "error" for issue in result.diagnostics)
    assert len(draft.troopers) == slots and not draft.teams
    assert all(not t.locked for t in draft.troopers)
    assert next(b for b in draft.blocks if b.id == "cheerleaders").locked is False
    collection = CollectionEngine(snapshot, PROJECT / "data/inventory.json", PROJECT / "data/proxies.json")
    report = collection.assess(draft, "owned-only")
    assert report.summary.exact == slots and report.summary.missing == 0
    with TestClient(create_app(snapshot, ":memory:")) as client:
        saved = client.post("/lists", json={"army_id": army_id, "collection_mode": "owned-only"})
        assert saved.status_code == 201
        assert len(saved.json()["draft"]["collection"]["assignments"]) == slots
