from fastapi.testclient import TestClient

from backend.advisor import Advisor, RankedBudget
from backend.api import create_app
from backend.capability_analysis import Conditions
from backend.edits import new_draft, preview
from backend.models import Edit, Trooper
from backend.recommendations import catalog_candidates
from backend.tactics import tactical_advice
from test_workspace import choose


def coverage(assessment, key):
    return next(item for item in assessment.coverage if item.id == key)


def purchase(draft, snapshot, *profiles):
    edit = Edit(expected_revision=draft.revision, put_troopers=tuple(
        Trooper(id=id_, profile_id=profile, group=group) for id_, profile, group in profiles))
    result = preview(draft, edit, snapshot)
    assert result.accepted, result.blockers
    return result


def test_exact_specialists_shared_domains_and_absent_statuses(snapshot):
    advisor = Advisor(snapshot)
    empty = new_draft(snapshot, 103)
    base = advisor.baseline(empty)[1]
    assert coverage(base, "projection").status == "missing"
    assert coverage(base, "msv3").status == "unavailable"
    assert coverage(base, "white_noise").status == "unknown"
    draft = choose(empty, snapshot, "MO-FT-105", "haris").proposed
    report = advisor.stress(draft, Conditions(disrupted_teams=(draft.teams[0].id,)))
    assert len(report.baseline.specialists) == len(set(report.baseline.specialists)) == 2
    assert len(report.baseline.scoring_routes) == 1
    assert len(report.scenario.scoring_routes) == 2
    assert coverage(report.baseline, "specialists").status == "thin"
    assert coverage(report.scenario, "specialists").status == "covered"
    assert report.orders == {}


def test_contextual_fit_rewards_projection_and_preserves_catalog_evidence(snapshot):
    advisor = Advisor(snapshot)
    draft = purchase(new_draft(snapshot, 103), snapshot, ("hacker", "103/40/1/1/1", 1)).proposed
    net = purchase(draft, snapshot, ("pitcher", "103/24/1/1/5", 1))
    duplicate = purchase(draft, snapshot, ("another", "103/27/1/1/2", 1))
    _, gain = advisor.decorate(draft, net)
    _, redundancy = advisor.decorate(draft, duplicate)
    assert gain.score > redundancy.score
    assert any(item.kind == "first_provider" and item.id == "projection" for item in gain.capabilities)
    assert any(item.kind == "independent_backup" and item.id == "hackers" for item in redundancy.capabilities)
    assert gain == advisor.decorate(draft, net)[1]
    before, after = (advisor.baseline(value)[1] for value in (draft, net.proposed))
    assert any(item.rule_id == "hacking-projection" for item in tactical_advice(draft, snapshot))
    omitted = draft.model_copy(update={"intentional_omissions": ("projection",)})
    assert all(item.rule_id != "hacking-projection" for item in tactical_advice(omitted, snapshot))
    assert coverage(after, "projection").providers[0].availability == "conditional"
    assert coverage(after, "projection").usable == 0
    confirmed = advisor.stress(net.proposed, Conditions(placed_network=("pitcher",)))
    assert coverage(confirmed.scenario, "projection").usable == 1
    assert any(item.id == "hacking-network" and item.availability == "usable" for item in confirmed.scenario.synergies)
    assert before.specialists == ("hacker",)
    assert len(after.specialists) == 2  # Hacker skill and Device do not create two purchased Specialists.
    policy = advisor.policy.model_copy(update={"focus": {**advisor.policy.focus, "projection": 0}})
    assert Advisor(snapshot, policy).decorate(draft, net)[1].score < gain.score

    with TestClient(create_app(snapshot, ":memory:")) as client:
        saved = client.post("/lists", json={"army_id": 103}).json()
        path = f"/lists/{saved['id']}/candidates"
        query = {"include_unavailable": True, "status": "approved,conditional,tentative", "category": "primary_gunfighter"}
        catalog = client.get(path, params=query).json()
        ranked = client.get(path, params={**query, "sort": "contextual"}).json()
        assert ranked == client.get(path, params={**query, "sort": "contextual"}).json()
        assert ranked and any(choice["tactical"] for item in ranked for choice in item["availability"])
        grades = {item["configuration"]["id"]: item["rating"] for item in catalog}
        assert {item["configuration"]["id"]: item["rating"] for item in ranked} == grades
        assert any(grade is None for grade in grades.values())
        assert client.get("/advisor/policy").json()["version"] == 1


def test_critical_loss_and_independent_attack_routes(snapshot):
    advisor = Advisor(snapshot)
    em_profile = "103/1560/1/1/3"
    draft = purchase(new_draft(snapshot, 103), snapshot, ("em1", em_profile, 1)).proposed
    redundant = purchase(draft, snapshot, ("em2", em_profile, 2)).proposed
    solo_loss = preview(draft, Edit(expected_revision=draft.revision, remove_troopers=("em1",),
                                    remove_blocks=("independent:em1",)), snapshot)
    duplicate_loss = preview(redundant, Edit(expected_revision=redundant.revision, remove_troopers=("em2",),
                                             remove_blocks=("independent:em2",)), snapshot)
    assert advisor.decorate(draft, solo_loss)[1].score < advisor.decorate(redundant, duplicate_loss)[1].score

    draft = purchase(new_draft(snapshot, 103), snapshot, ("lead", "103/1560/1/1/6", 1),
                     ("backup", "103/6/1/1/7", 2)).proposed
    roles = {"independent:lead": "primary_gunfighter", "independent:backup": "secondary_gunfighter"}
    edit = Edit(expected_revision=draft.revision, put_blocks=tuple(
        block.model_copy(update={"role": roles[block.id]}) for block in draft.blocks if block.id in roles))
    result = preview(draft, edit, snapshot)
    assert result.accepted
    assert advisor.stress(result.proposed, Conditions(unavailable=("lead",))).scenario.attack_routes == ("backup",)


def test_opportunity_keeps_competing_team_and_prefers_eligible_compact_choice(snapshot):
    advisor = Advisor(snapshot)
    draft = choose(new_draft(snapshot, 103), snapshot, "MO-FT-01", "haris").proposed
    options = advisor.opportunity(draft, "103/42/1/1/4", 1)
    conflict = next(item for item in options if item.competing_teams and "haris" in item.formations[0])
    assert conflict.standalone.allowances == {"haris": 1}
    assert conflict.standalone.orders["1:regular"] > 0 and conflict.standalone.points > 0
    assert conflict.edit is None and conflict.preview.proposed.teams[0] == draft.teams[0]
    assert "haris" in conflict.limitation

    kestrel = choose(new_draft(snapshot, 107), snapshot, "KES-PG-02", "duo").proposed
    owned = next(block for block in kestrel.blocks if block.template_id)
    alternatives = advisor.opportunity(kestrel, "107/1810/1/1/2", 1, replace_block=owned.id)
    compact = next(item for item in alternatives if item.kind == "current")
    haris = next(item for item in alternatives if item.edit and "haris" in item.formations[0])
    assert compact.fit.score > haris.fit.score
    assert haris.preview.analysis.allowances_used["haris"] == 1
    assert haris.standalone.points == haris.preview.analysis.points
    assert haris.preview.analysis.teams[0].bonuses == haris.team_bonuses
    locked = kestrel.model_copy(update={"blocks": tuple(block.model_copy(update={"locked": True})
                                                        if block.id == owned.id else block for block in kestrel.blocks)})
    assert all(item.edit is None for item in advisor.opportunity(locked, "107/1810/1/1/2", 1, replace_block=owned.id))


def test_stress_scenarios_keep_team_and_restricted_order_semantics(snapshot):
    advisor = Advisor(snapshot)
    draft = choose(new_draft(snapshot, 103), snapshot, "MO-FT-11", "haris").proposed
    team = draft.teams[0]
    lt = next(t.id for t in draft.troopers if snapshot.armies[103].profiles[t.profile_id].orders.get("LIEUTENANT"))
    member = next(id_ for id_ in team.member_ids if id_ != lt)
    loss = advisor.stress(draft, Conditions(unavailable=(member,)))
    disruption = advisor.stress(draft, Conditions(disrupted_teams=(team.id,)))
    all_lost = advisor.stress(draft, Conditions(unavailable_teams=(team.id,)))
    no_lt = advisor.stress(draft, Conditions(unavailable=(lt,)))
    assert loss.scenario.teams[0].formation == "haris" and loss.scenario.teams[0].level > 0
    assert disruption.scenario.teams[0].level == 0 and not disruption.scenario.unavailable
    assert all_lost.scenario.teams[0].available_points == 0
    assert no_lt.scenario.command == () and no_lt.scenario.points == disruption.scenario.points
    assert any("not simulated" in item for item in no_lt.scenario.findings["Command"])
    assert all(order.provider != lt for group in no_lt.scenario.groups for order in group.restricted)
    assert lt in advisor.baseline(draft)[1].command


def test_strategos_and_nco_share_one_source(snapshot):
    advisor = Advisor(snapshot)
    nco = next(p for p in snapshot.armies[107].profiles.values() if p.slots and p.has("NCO")
               and p.unit_id != 1804 and not p.orders.get("LIEUTENANT"))
    draft = purchase(new_draft(snapshot, 107), snapshot, ("lt", "107/1804/1/1/5", 1), ("nco", nco.id, 2)).proposed
    report = advisor.stress(draft, Conditions(strategos=False))
    assert coverage(report.baseline, "nco").providers[0].availability == "blocked"
    provider = coverage(report.scenario, "nco").providers[0]
    assert provider.availability == "usable" and provider.support_ids == ("lt",)
    assert report.orders == {"1:lieutenant": 1, "1:regular": -1}


def test_advisor_preferences_proposals_and_comparison_are_transactional(snapshot, tmp_path):
    path = tmp_path / "advisor.sqlite3"
    app = create_app(snapshot, path)
    client = TestClient(app)
    saved = client.post("/lists", json={"army_id": 107, "name": "Field test"}).json()
    route = f"/lists/{saved['id']}"
    assert client.post(route + "/edits", json={"expected_revision": 0, "put_troopers": [
        {"id": "tag", "profile_id": "107/1651/1/1/1", "group": 2},
        {"id": "bee", "profile_id": "107/935/1/1/2", "group": 1},
        *({"id": f"support-{index}", "profile_id": key, "group": group} for index, (key, group) in enumerate((
            ("107/19/1/1/1", 1), ("107/38/1/1/1", 1), ("107/1804/1/1/5", 1), ("107/1813/1/1/1", 1),
            ("107/33/1/1/1", 2), ("107/1810/1/1/2", 1), ("107/1809/1/1/4", 1),
            ("107/1811/1/1/2", 1), ("107/16/1/1/1", 1),
        ))),
    ]}).status_code == 200
    assert client.put(route + "/advisor/preferences", json={"expected_revision": 1, "omissions": ["dedicated_aro"],
                      "protected": ["medium"]}).status_code == 200
    before = client.get(route).json()
    removal = {"expected_revision": 2, "remove_troopers": ["tag"], "remove_blocks": ["independent:tag"]}
    blocked = client.post(route + "/preview", json=removal).json()
    assert not blocked["accepted"] and blocked["blockers"][0]["code"] == "protected-capability"
    assert client.post(route + "/edits", json=removal).status_code == 409
    stress = client.post(route + "/advisor/stress", json={"unavailable": ["tag"]}).json()
    assert stress["scenario"]["unavailable"] == ["tag"]
    assert client.get(route).json() == before
    app.state.store.close()
    app = create_app(snapshot, path)
    client = TestClient(app)
    assessment = client.get(route + "/advisor").json()
    assert next(item for item in assessment["coverage"] if item["id"] == "dedicated_aro")["status"] == "omitted"
    assert client.get(route).json()["draft"]["protected_capabilities"] == ["medium"]
    proposals = client.get(route + "/advisor/next").json()
    move = next(item for item in proposals if item["kind"] == "move")
    assert move["fit"]["score"] > 0 and move["edit"]["expected_revision"] == 2
    duplicate = client.post(route + "/duplicate", json={"expected_revision": 2, "name": "Variant"}).json()
    other = f"/lists/{duplicate['id']}"
    comparison = route + f"/advisor/compare/{duplicate['id']}?differences=true"
    assert client.get(comparison).json() == []
    assert client.get(other).json() == duplicate
    assert client.post(route + "/edits", json=move["edit"]).status_code == 200
    assert client.post(route + "/edits", json=move["edit"]).status_code == 409
    assert any("Group 2 Orders" == row["label"] for row in client.get(comparison).json())
    assert client.get(other).json() == duplicate
    assert client.get(route).json()["draft"]["revision"] == 3
    app.state.store.close()


def test_budget_candidates_are_audited_bounded_and_keep_formation(snapshot):
    advisor = Advisor(snapshot)
    draft = choose(new_draft(snapshot, 107), snapshot, "KES-PG-08", "duo").proposed
    options = advisor.budget(draft, RankedBudget(mode="free_points", amount=4, include_partial=True))
    assert options.audited_variants == 158 and advisor.variant_coverage(103) == 134
    swap = next(item for item in options.options if item.preview.delta.points == -3)
    assert swap.limitation and swap.preview.proposed.teams == draft.teams
    assert swap.preview.proposed.blocks[-1].variant_id in {c.configuration.id for c in catalog_candidates(snapshot, 107)}
    assert all(abs(item.preview.delta.points) <= 2 for item in advisor.budget(
        draft, RankedBudget(mode="free_points", max_points=2)).options)
    locked = draft.model_copy(update={"troopers": tuple(t.model_copy(update={"locked": True}) for t in draft.troopers)})
    assert not advisor.budget(locked, RankedBudget(mode="free_points")).options
