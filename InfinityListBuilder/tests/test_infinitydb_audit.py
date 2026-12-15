from decimal import Decimal
from types import SimpleNamespace

import pytest

from backend.infinitydb_audit import (AmbiguousLoadout, compare_profile, matching_loadout,
                                     signed_swc, version_identity)


@pytest.fixture
def profile():
    return SimpleNamespace(unit_id=77, group_id=1, base_id=2, option_id=3,
                           points=24, swc=Decimal("0.5"))


@pytest.fixture
def payload():
    return {"source_ids": [77], "armies": [
        {"id": 103, "profiles": [{"group_id": 1, "profile_id": 2}],
         "loadouts": [{"group_id": 1, "option_id": 3, "points": 24,
                       "swc": "0.5", "disabled": False}]}
    ]}


def test_exact_enabled_profile_matches(profile, payload):
    result = compare_profile(payload, 103, profile)
    assert result["status"] == "matched"
    assert result["identity_scope"] == "exact-source-unit"


def test_drift_and_disabled_are_discrepancies(profile, payload):
    option = payload["armies"][0]["loadouts"][0]
    option["points"] = 25
    assert compare_profile(payload, 103, profile)["status"] == "discrepancy"
    option["disabled"] = True
    assert compare_profile(payload, 103, profile)["status"] == "discrepancy"


def test_logical_unit_matches_without_claiming_raw_provenance(profile, payload):
    payload["source_ids"].append(78)
    result = compare_profile(payload, 103, profile)
    assert result["status"] == "matched"
    assert result["identity_scope"] == "logical-unit"
    assert result["reference_source_ids"] == [77, 78]
    payload["armies"][0]["loadouts"][0]["points"] = 25
    assert compare_profile(payload, 103, profile)["status"] == "discrepancy"


def test_wrong_source_or_army_is_not_guessed(profile, payload):
    with pytest.raises(ValueError):
        matching_loadout(payload, 104, profile)
    payload["source_ids"] = [78, 79]
    with pytest.raises(ValueError):
        matching_loadout(payload, 103, profile)


def test_duplicate_option_and_missing_base_are_not_guessed(profile, payload):
    army = payload["armies"][0]
    army["loadouts"].append(dict(army["loadouts"][0]))
    with pytest.raises(ValueError):
        matching_loadout(payload, 103, profile)
    army["loadouts"].pop()
    army["profiles"].clear()
    with pytest.raises(ValueError):
        matching_loadout(payload, 103, profile)


@pytest.mark.parametrize(("raw", "expected"), [("-", "0"), ("0.5", "0.5"), ("+1", "-1")])
def test_signed_swc(raw, expected):
    assert signed_swc(raw) == Decimal(expected)


@pytest.mark.parametrize("raw", [None, "NaN", "Infinity", "-1", True])
def test_unknown_swc_rejected(raw):
    with pytest.raises(ValueError):
        signed_swc(raw)


def test_missing_reference_revision_rejected():
    with pytest.raises(ValueError):
        version_identity({"version": "1.3.1"})

def test_merged_conflicting_options_remain_unresolved(profile, payload):
    payload["source_ids"].append(78)
    loadouts = payload["armies"][0]["loadouts"]
    loadouts.append(dict(loadouts[0], points=25))
    with pytest.raises(ValueError):
        compare_profile(payload, 103, profile)


def test_ambiguity_preserves_both_reference_candidates(profile, payload):
    payload["source_ids"].append(78)
    army = payload["armies"][0]
    army["loadouts"].append(dict(army["loadouts"][0], points=25))
    with pytest.raises(AmbiguousLoadout) as error:
        compare_profile(payload, 103, profile)
    assert error.value.details["reference_source_ids"] == [77, 78]
    assert [row["loadout"]["points"] for row in
            error.value.details["reference_candidates"]] == [24, 25]


@pytest.fixture
def overlapping_occurrences(payload):
    from copy import deepcopy

    native = payload["armies"][0]
    native["availability_flags"] = []
    native["official_army_links"] = [
        {"href": "https://infinityuniverse.com/army/infinity/military-orders/druze-shock-teams"}
    ]
    mercenary = deepcopy(native)
    mercenary["availability_flags"] = ["mercs"]
    mercenary["official_army_links"][0]["href"] = (
        "https://infinityuniverse.com/army/infinity/military-orders/merc-druze-shock-teams"
    )
    payload["source_ids"].append(10077)
    payload["armies"] = [mercenary, native]
    return payload


def test_native_mercenary_collision_uses_exact_source_slug(profile, overlapping_occurrences):
    result = compare_profile(overlapping_occurrences, 103, profile,
                             unit_slug="druze-shock-teams")
    assert result["status"] == "matched"
    assert result["identity_resolution"] == "source-unit-slug"
    assert result["identity_scope"] == "logical-unit"
    assert result["reference_availability_flags"] == []
    assert result["reference_unit_slug"] == "druze-shock-teams"


def test_route_selection_precedes_cost_comparison(profile, overlapping_occurrences):
    mercenary, native = overlapping_occurrences["armies"]
    native["loadouts"][0]["points"] = 25
    result = compare_profile(overlapping_occurrences, 103, profile,
                             unit_slug="druze-shock-teams")
    assert result["status"] == "discrepancy"
    assert result["observed"]["points"] == 25
    profile.unit_id = 10077
    result = compare_profile(overlapping_occurrences, 103, profile,
                             unit_slug="merc-druze-shock-teams")
    assert result["status"] == "matched"
    assert result["reference_availability_flags"] == ["mercs"]


def test_missing_or_duplicate_exact_route_remains_ambiguous(profile, overlapping_occurrences):
    with pytest.raises(AmbiguousLoadout):
        compare_profile(overlapping_occurrences, 103, profile, unit_slug="unrelated")
    mercenary, native = overlapping_occurrences["armies"]
    mercenary["official_army_links"] = native["official_army_links"]
    with pytest.raises(AmbiguousLoadout):
        compare_profile(overlapping_occurrences, 103, profile, unit_slug="druze-shock-teams")


def test_untrusted_route_host_does_not_resolve_collision(profile, overlapping_occurrences):
    native = overlapping_occurrences["armies"][1]
    native["official_army_links"][0]["href"] = (
        "https://example.org/army/infinity/military-orders/druze-shock-teams"
    )
    with pytest.raises(AmbiguousLoadout):
        compare_profile(overlapping_occurrences, 103, profile, unit_slug="druze-shock-teams")
