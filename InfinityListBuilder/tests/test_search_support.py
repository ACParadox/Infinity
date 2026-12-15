"""Regression for M6 provisional coverage and inferred attack roles."""
import pytest

from backend.advisor import Advisor
from backend.army_audit import representative
from backend.capability_analysis import assess, gunfighter_tier
from backend.edits import new_draft, preview
from backend.generator import purchases, candidate_edit, validate_new_configurations
from backend.models import Diagnostic, Edit, Item, Trooper
from backend.optimizer import objective
from backend.rules import analyze, search_blockers, search_valid


def test_registered_provisional_subsets_keep_original_coverage_warning(snapshot):
    for army in snapshot.armies.values():
        if army.verification != "partial":
            continue
        draft = representative(snapshot, army.id, search_supported=True)
        value = analyze(draft, snapshot, complete=True)
        assert value.status == "unverified", army.name
        assert any(d.code == "roster-coverage" and d.severity == "unverified" for d in value.diagnostics)
        assert search_valid(value, draft, snapshot, complete=True), (army.name, search_blockers(value, draft, snapshot, complete=True))
        for code, severity in (("unknown-profile", "unverified"), ("profile-coverage", "unverified"),
                               ("unknown-family", "unverified"), ("team-special-condition", "unverified"),
                               ("unknown-allowance", "unverified"), ("block-catalog", "unverified"),
                               ("purchase-dependency", "error"), ("ava", "error"), ("lieutenant", "incomplete")):
            bad = value.model_copy(update={"diagnostics": (*value.diagnostics,
                Diagnostic(code=code, severity=severity, message="Regression blocker"))})
            assert not search_valid(bad, draft, snapshot, complete=True), (army.name, code)


def test_selected_unresolved_grouped_relation_blocks_but_other_units_do_not(snapshot):
    draft = representative(snapshot, 101, search_supported=True)
    army = snapshot.armies[101]
    uid = army.profiles[draft.troopers[0].profile_id].unit_id
    issue = Diagnostic(code="grouped-roster-relation", severity="unverified", message="Unresolved relation",
                       source=army.sources[0], entities=(str(uid),))
    blocked = snapshot.model_copy(update={"issues": (*snapshot.issues, issue)})
    assert not search_valid(analyze(draft, blocked, complete=True), draft, blocked, complete=True)
    unrelated = issue.model_copy(update={"entities": ("99999999",)})
    allowed = snapshot.model_copy(update={"issues": (*snapshot.issues, unrelated)})
    assert search_valid(analyze(draft, allowed, complete=True), draft, allowed, complete=True)


def test_tentative_opt_in_excludes_historical_and_unreviewed(snapshot):
    found = False
    for army in snapshot.armies.values():
        default = purchases(snapshot, army)
        extended = purchases(snapshot, army, allow_tentative=True)
        assert all(p.curated.status == "approved" for p in default if p.curated)
        assert all(p.curated.status in {"approved", "tentative", "conditional"} for p in extended if p.curated)
        found |= any(p.curated and p.curated.status == "tentative" for p in extended)
    assert found, "Expected audited tentative expansion configurations."


def test_inferred_gunfighter_uses_weapon_and_bs_evidence(snapshot):
    army = snapshot.armies[103]
    p = next(p for p in army.profiles.values() if p.slots and not p.unresolved)
    stats = p.statline.model_copy(update={"bs": 13})
    base = p.model_copy(update={"statline": stats, "base_skills": (), "option_skills": (),
                                "base_weapons": (), "option_weapons": ()})
    strong = base.model_copy(update={"option_weapons": (Item(id=999, name="Heavy Machine Gun"),)})
    medium = base.model_copy(update={"option_weapons": (Item(id=999, name="Marksman Rifle"),)})
    flash = base.model_copy(update={"option_weapons": (Item(id=999, name="Flash Pulse"),)})
    reactive = strong.model_copy(update={"base_skills": (Item(id=999, name="Total Reaction"),)})
    assert gunfighter_tier(strong) == 2
    assert gunfighter_tier(medium) == 1
    assert gunfighter_tier(flash) == 0
    assert gunfighter_tier(reactive) == 0
    assert gunfighter_tier(strong.model_copy(update={"unresolved": ("unverified",)})) == 0


def test_independent_attacker_is_derived_and_missing_attack_penalized(snapshot):
    army = snapshot.armies[103]
    p = next(p for p in army.profiles.values() if gunfighter_tier(p) == 2 and not p.orders.get("LIEUTENANT"))
    draft = new_draft(snapshot, 103, include_defaults=False)
    trial = preview(draft, Edit(expected_revision=draft.revision,
                  put_troopers=(Trooper(id="gun", profile_id=p.id, group=1),)), snapshot)
    assert trial.accepted
    before = assess(draft, snapshot)
    after = assess(trial.proposed, snapshot)
    primary = next(c for c in after.coverage if c.id == "primary")
    assert any(x.trooper_id == "gun" and x.confidence == "derived" for x in primary.providers)
    policy = Advisor(snapshot).policy
    assert objective(after, policy) > objective(before, policy)


def test_tentative_purchase_requires_opt_in_at_save(snapshot):
    for army in snapshot.armies.values():
        source = new_draft(snapshot, army.id, include_defaults=False)
        for purchase in purchases(snapshot, army, allow_tentative=True):
            if not purchase.curated or purchase.curated.status != "tentative":
                continue
            try:
                trial = preview(source, candidate_edit(source, purchase, 1, snapshot), snapshot)
            except ValueError:
                continue
            if trial.accepted and search_valid(trial.analysis, trial.proposed, snapshot):
                with pytest.raises(ValueError, match="explicit tactical opt-in"):
                    validate_new_configurations(source, trial.proposed, snapshot)
                validate_new_configurations(source, trial.proposed, snapshot, allow_tentative=True)
                # Keeping an already selected tentative configuration needs no new opt-in.
                validate_new_configurations(trial.proposed, trial.proposed, snapshot)
                return
    pytest.fail("No selectable audited tentative configuration found.")
