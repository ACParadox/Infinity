import json
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, ValidationError

from backend.api import create_app
from backend.catalog import CATALOG_SCHEMA, accepted_formations, audit_catalog, materialize, signature
from backend.edits import new_draft, preview
from backend.import_data import PROJECT, audit_report
from backend.models import Edit, Fireteam, Predicate, SelectedBlock, Trooper
from backend.recommendations import (
    BudgetTarget, SelectConfiguration, catalog_candidates, configuration_edit, core_extensions, curated_budget,
)
from backend.rules import analyze
from backend.tactics import TacticalContext, evaluate_predicate, tactical_advice


def troop(profile, id_, group=1, parent=None):
    return Trooper(profile_id=profile, id=id_, group=group, parent_id=parent)


def choice(draft, block, config=None, formation=None, **kwargs):
    return SelectConfiguration(
        expected_revision=draft.revision, block_id=block, configuration_id=config or f"{block}:base",
        instance_id=kwargs.pop("instance_id", "package"), formations={"ft1": formation} if formation else {},
        **kwargs,
    )


def select(draft, request, snapshot):
    return preview(draft, configuration_edit(draft, request, snapshot), snapshot)


def test_schema_and_all_authored_formations(snapshot):
    root = PROJECT.parent
    schema = json.loads((root / CATALOG_SCHEMA).read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    validator.check_schema(schema)
    validator.validate(json.loads((PROJECT / "data/block-catalog.template.json").read_text(encoding="utf-8")))
    for army_id, folder, records, count in (
        (103, "MO", 248, 374), (107, "Kestrel", 70, 158), (104, "NCA", 251, 353), (305, "TAK", 125, 162),
        (302, "Caledonia", 154, 154), (702, "SteelPhalanx", 136, 136), (909, "WhiteCo", 85, 87),
    ):
        catalog = root / "notes/factions" / folder / "list-building/list-building-blocks.json"
        source = json.loads(catalog.read_text(encoding="utf-8"))
        validator.validate(source)
        assert len(source["blocks"]) == records
        assert sum(len(block["configurations"]) for block in source["blocks"]) == count
        audit = snapshot.catalog_audit[army_id]
        assert len(audit) == count
        for block in snapshot.catalogs[army_id].values():
            for config in block.configurations:
                assert accepted_formations(audit[config.id])
                for team in config.fireteams:
                    assert set(team.formations) <= {form.choices[team.id] for form in audit[config.id].formations}
                for member in config.members:
                    profile = snapshot.armies[army_id].profiles[member.profile_id]
                    assert (profile.unit_id, profile.option_id) == (member.unit_id, member.option_id)
    source["blocks"][0]["configurations"][0]["members"][0]["profile_id"] = "broken"
    with pytest.raises(ValidationError):
        validator.validate(source)
    report = audit_report(snapshot)
    assert report["armies"][107]["selectable"] == 131
    assert report["armies"][107]["bundled"] == 14
    assert report["armies"][103]["superseded"] == 9
    steel = report["armies"][702]
    assert (steel["units"], steel["selectable"], steel["bundled"]) == (34, 108, 4)
    assert (steel["blocks"], steel["configurations"], steel["valid"]) == (136, 136, 136)
    assert (steel["approved"], steel["conditional"]) == (134, 2)
    assert all(steel[status] == 0 for status in ("quarantined", "rejected", "superseded", "unreviewed", "tentative"))
    assert steel["formation_checks"] >= steel["configurations"]
    assert steel["status"] == "current"
    configurations = [c for c in report["configurations"] if c["army_id"] == 702]
    assert len(configurations) == 136
    assert all(c["disposition"] in {"approved", "conditional"} for c in configurations)


def test_audit_quarantines_unresolved_inputs_and_keeps_valid_other_formations(snapshot):
    army = snapshot.armies[103]
    block = snapshot.catalogs[103]["MO-FT-13"]
    config = block.configurations[0]
    wrong = config.fireteams[0].model_copy(update={"formations": ("duo", "haris")})
    alternative = config.model_copy(update={"fireteams": (wrong,)})
    missing = config.members[0].model_copy(update={"profile_id": "103/99999/1/1/1"})
    broken = config.model_copy(update={"id": "broken", "members": (missing, *config.members[1:])})
    wrong_quote = config.source_quote.model_copy(update={"points": 1})
    bad_quote = config.model_copy(update={"id": "bad-quote", "source_quote": wrong_quote})
    changed = block.model_copy(update={"configurations": (alternative, broken, bad_quote)})
    bad = snapshot.model_copy(update={"armies": {army.id: army}, "catalogs": {army.id: {block.id: changed}}})
    audit = audit_catalog(bad)[103]
    assert [formation.choices for formation in accepted_formations(audit[config.id])] == [{"ft1": "duo"}]
    assert not accepted_formations(audit["broken"])
    assert "configuration-profile" in {issue.code for issue in audit["broken"].diagnostics}
    assert not accepted_formations(audit["bad-quote"])
    assert "source-quote" in {issue.code for issue in audit["bad-quote"].formations[0].diagnostics}


def test_multiple_fireteams_and_quantity_expansion(snapshot):
    draft = new_draft(snapshot, 103)
    block = snapshot.catalogs[103]["MO-FT-01"]
    base = block.configurations[0]
    solo_member = base.members[-1].model_copy(update={"id": "extra", "quantity": 2})
    duo = base.fireteams[0].model_copy(update={"id": "ft2", "formations": ("duo",),
                                             "member_ids": ("extra",), "quoted_level": 2})
    multi = base.model_copy(update={"members": (*base.members, solo_member), "fireteams": (*base.fireteams, duo),
                                    "source_quote": None})
    troops, teams = materialize(multi, {"ft1": "core", "ft2": "duo"}, 1, "multi")
    result = preview(draft, Edit(expected_revision=0, put_troopers=troops, put_teams=teams), snapshot)
    assert result.accepted
    assert len(troops) == len({item.id for item in troops}) == 5
    assert result.analysis.points == 73
    assert result.analysis.allowances_used == {"core": 1, "duo": 1}
    assert [team.level for team in result.analysis.teams] == [3, 2]


def test_same_members_cross_family_and_visibility(snapshot):
    audit = snapshot.catalog_audit[103]
    for id_ in ("MO-FT-89", "MO-FT-92"):
        original = audit[f"{id_}:base"]
        other = audit[f"{id_}:base:family-ft-mo-01"]
        assert {f.choices["ft1"] for f in accepted_formations(original) if f.authored} == {"haris"}
        assert any(f.choices == {"ft1": "core"} and f.families == {"ft1": "ft-mo-01"}
                   for f in accepted_formations(original))
        assert {f.choices["ft1"] for f in accepted_formations(other)} == {"haris", "core"}
        assert {f.levels["ft1"] for f in accepted_formations(original)} == {2}
        assert {f.levels["ft1"] for f in accepted_formations(other)} == {2}
    default = catalog_candidates(snapshot, 103)
    assert all(item.status == "approved" for item in default)
    opt_in = catalog_candidates(snapshot, 103, statuses={"conditional", "tentative"})
    assert {candidate.status for candidate in opt_in} == {"conditional", "tentative"}
    assert not catalog_candidates(snapshot, 103, statuses={"superseded", "rejected"})
    assert not [candidate for candidate in catalog_candidates(snapshot, 107, formation="solo", unit_id=1810)
                if any(member.profile_id in {"107/1810/1/1/1", "107/1810/1/1/3"}
                       for member in candidate.configuration.members)]
    manual = preview(new_draft(snapshot, 107), Edit(expected_revision=0,
                     put_troopers=(troop("107/1810/1/1/3", "griffin"),)), snapshot)
    assert manual.accepted
    fingerprints = [signature(candidate.configuration, entry.choices, entry.families)
                    for candidate in default for entry in candidate.formations]
    assert len(fingerprints) == len(set(fingerprints))
    santiago = [candidate for candidate in catalog_candidates(snapshot, 103, profile_id="103/27/1/1/3", formation="solo")
                if [member.profile_id for member in candidate.configuration.members] == ["103/27/1/1/3"]]
    assert len(santiago) == 1
    assert {"MO-AK-05", "MO-AB-03"} <= set(santiago[0].source_blocks)


def test_joan_configuration_reuses_owned_support_and_existing_lieutenant(snapshot):
    draft = new_draft(snapshot, 103)
    before = preview(draft, Edit(expected_revision=0, put_troopers=(
        troop("103/42/1/1/4", "existing-joan"), troop("103/50/1/1/1", "existing-warcor", 2))), snapshot)
    request = choice(before.proposed, "MO-FT-11", formation="core")
    result = select(before.proposed, request, snapshot)
    assert result.accepted
    assert result.delta.points == 61 and result.analysis.points == 109
    assert sum(item.profile_id == "103/50/1/1/1" for item in result.proposed.troopers) == 1
    assert result.analysis.allowances_used == {"core": 1}
    assert "existing-joan" in result.proposed.teams[0].member_ids
    assert "existing-warcor" not in result.proposed.teams[0].member_ids
    assert result.proposed.troopers[1].group == 2
    coc = select(draft, choice(draft, "MO-FT-11", "MO-FT-11:base:coc-2", "haris", opt_in=True), snapshot)
    assert coc.accepted and "missing-lieutenant" in {i.code for i in coc.analysis.diagnostics}
    assert all(item.profile_id != "103/50/1/1/1" for item in coc.proposed.troopers)
    assert any(item.role == "chain_of_command" for item in coc.proposed.blocks)
    assert not any(order.kind == "lieutenant" for group in coc.analysis.groups for order in group.restricted)


def test_core_candidates_never_include_fourth_or_fifth_member(snapshot):
    for army_id in snapshot.catalogs:
        candidates = catalog_candidates(snapshot, army_id, statuses={"approved", "conditional", "tentative", "unreviewed"})
        for candidate in candidates:
            config = candidate.configuration
            quantities = {member.id: member.quantity for member in config.members}
            assert all(sum(quantities[id_] for id_ in team.member_ids) <= 3
                       for team in config.fireteams)


def test_core_additions_fourth_and_fifth_member(snapshot):
    draft = new_draft(snapshot, 103)
    base = select(draft, choice(draft, "MO-FT-01", formation="core"), snapshot)
    team = base.proposed.teams[0]
    fourth = next(proposal for proposal in core_extensions(base.proposed, team.id, snapshot)
                  if proposal.replacement_profile == "103/1560/1/1/1")
    assert fourth.preview.delta.points == 11
    assert fourth.preview.delta.orders == {"1:regular": 1}
    assert fourth.preview.delta.team_levels == {team.id: 1}
    assert base.analysis.teams[0].level == 3
    fifth = next(proposal for proposal in core_extensions(fourth.preview.proposed, team.id, snapshot)
                 if proposal.replacement_profile == "103/1560/1/1/1")
    assert fifth.preview.analysis.teams[0].level == 5
    assert fifth.preview.delta.slots == 1


def test_budget_pathfinder_curated_substitution_only(snapshot):
    draft = new_draft(snapshot, 107)
    base = select(draft, choice(draft, "KES-PG-08", formation="duo"), snapshot)
    saving = curated_budget(base.proposed, BudgetTarget(mode="free_points", amount=3), snapshot)
    change = next(p for p in saving.suggestions if p.original_profile == "107/16/1/1/2")
    assert change.replacement_profile == "107/16/1/1/1"
    assert change.preview.delta.points == -3 and change.preview.delta.swc_spent == Decimal(0)
    assert change.preview.delta.orders == {"1:tactical": -1}
    assert not change.preview.delta.team_levels
    reverse = curated_budget(change.preview.proposed, BudgetTarget(mode="spend_points", amount=3), snapshot)
    assert any(p.replacement_profile == "107/16/1/1/2" and p.preview.delta.points == 3 for p in reverse.suggestions)
    assert not curated_budget(base.proposed, BudgetTarget(mode="free_points", amount=4), snapshot).suggestions
    assert not curated_budget(draft, BudgetTarget(mode="swc_for_points"), snapshot).suggestions
    assert base.proposed.revision == 1 and change.preview.proposed.revision == 2


def test_tactical_rules_and_satisfied_conditions(snapshot):
    def advice(army, troops, blocks=(), teams=(), context=TacticalContext()):
        draft = new_draft(snapshot, army).model_copy(update={"troopers": troops, "teams": teams, "blocks": blocks})
        return {item.rule_id: item for item in tactical_advice(draft, snapshot, context)}

    joan = troop("103/42/1/1/4", "joan")
    active = TacticalContext(exposed_lieutenant=joan.id, expensive_primary=joan.id)
    finding = advice(103, (joan,), context=active)
    assert {"mo-joan-lt-warcor", "active-lt-coc", "independent-backup-gun"} <= finding.keys()
    coc = troop("103/1561/1/1/1", "coc")
    warcor = troop("103/50/1/1/1", "warcor")
    gun = troop("103/30/1/1/6", "gun")
    gun_block = SelectedBlock(id="backup", role="Secondary gunfighter", member_ids=(gun.id,))
    assert not advice(103, (joan, coc, warcor, gun), (gun_block,), context=active)
    assert "active-lt-coc" not in advice(103, (joan,))
    commander = troop("103/1561/1/1/3", "commander")
    assert "mo-commander-nco" in advice(103, (commander,))
    assert "mo-commander-nco" not in advice(103, (commander, gun), (gun_block,))
    magistrate = troop("107/1804/1/1/5", "magistrate")
    found = advice(107, (magistrate,), context=TacticalContext(exposed_lieutenant=magistrate.id))
    assert found["kes-magistrate-strategos"].priority == "decrease"
    assert "active-lt-coc" not in found
    tag = troop("107/33/1/1/1", "tag")
    bee = troop("107/935/1/1/2", "bee", 2)
    engineer = troop("107/1809/1/1/4", "engineer")
    found = advice(107, (tag, bee))
    assert "tag-engineer" in found and found["tag-techbee"].existing_providers == ("bee",)
    assert not advice(107, (tag, engineer, bee.model_copy(update={"group": 1})))
    hacker = troop("107/1809/1/1/7", "hacker")
    assert "hacking-projection" in advice(107, (hacker,))
    assert "hacking-projection" not in advice(107, (hacker, bee))
    doctor = troop("103/1487/1/1/2", "doctor")
    bot = troop("103/37/1/1/1", "bot", parent="doctor")
    team = Fireteam(id="team", family_id="ft-mo-04", formation="duo", member_ids=("doctor", "joan"))
    assert "linked-recovery-palbot" in advice(103, (joan, doctor, bot), teams=(team,))
    invalid = new_draft(snapshot, 103).model_copy(update={"troopers": (joan, doctor, bot), "teams": (team,)})
    assert "team-member" in {issue.code for issue in analyze(invalid, snapshot).diagnostics}
    unknown = Predicate.model_validate({"not": {"fact": "missing.fact", "equals": True}})
    assert evaluate_predicate(unknown, {}, lambda _: False, set(), {}) is None
    groups = Predicate.model_validate({"same_group": ["a", "b"]})
    assert evaluate_predicate(groups, {}, lambda _: False, set(), {"a": 2, "b": 2}) is True


def test_http_configuration_and_undo(snapshot):
    client = TestClient(create_app(snapshot))
    created = client.post("/lists", json={"army_id": 103}).json()
    url = "/lists/" + created["id"]
    filtered = client.get(f"{url}/candidates", params={"category": "command", "unit_id": 42, "formation": "core"})
    assert filtered.status_code == 200
    assert any(candidate["configuration"]["id"] == "MO-FT-11:base" for candidate in filtered.json())
    draft = new_draft(snapshot, 103)
    payload = choice(draft, "MO-FT-11", formation="core").model_dump(mode="json")
    suggested = client.post(f"{url}/configuration-preview", json=payload)
    assert suggested.status_code == 200 and suggested.json()["accepted"]
    assert client.get(f"{url}/analysis").json()["draft"]["revision"] == 0
    applied = client.post(f"{url}/configuration-edits", json=payload)
    assert applied.status_code == 200 and applied.json() == suggested.json()
    assert client.post(f"{url}/configuration-edits", json=payload).status_code == 409
    assert client.get(f"{url}/analysis?complete=true").json()["analysis"]["status"] == "valid-for-supported-rules"
    restored = client.post(f"{url}/undo", json={"expected_revision": 1})
    assert restored.json()["analysis"]["points"] == 0


def test_kestrel_pinned_details_and_bundled_orders(snapshot):
    army = snapshot.armies[107]
    assert army.allowances == {"core": 1, "haris": 1, "duo": None}
    assert set(army.teams) == {"fennecs", "kestrel", "armored", "colcorp"}
    assert army.profiles["107/1890/1/1/1"].category_id == 10  # Character in the source taxonomy.
    redeye = army.profiles["107/1816/1/1/2"]
    assert redeye.points == 42 and not any(w.name == "Chain Rifle" for w in redeye.option_weapons)
    dart = army.profiles["107/1130/1/1/4"]
    assert dart.points == 42 and dart.attached[0].profile_id == "107/1130/2/1/1"
    assert not any(item.name == "E/M Grenades" for item in dart.option_weapons)
    for id_, expected in (("107/1862/1/1/1", 48), ("107/1806/1/1/7", 47),
                           ("107/1720/1/1/1", 82), ("107/1130/1/1/4", 42)):
        profile = army.profiles[id_]
        parent = troop(id_, "controller")
        children = tuple(troop(attachment.profile_id, str(i), parent=parent.id)
                         for i, attachment in enumerate(profile.attached))
        draft = new_draft(snapshot, 107)
        base = preview(draft, Edit(expected_revision=0, put_troopers=(parent,)), snapshot)
        bundled = preview(draft, Edit(expected_revision=0, put_troopers=(parent, *children)), snapshot)
        assert children and bundled.accepted
        assert bundled.analysis == base.analysis
        assert bundled.analysis.points == expected
        assert bundled.analysis.slots == 1
