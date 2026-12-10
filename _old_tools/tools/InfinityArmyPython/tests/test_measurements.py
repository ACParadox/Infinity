from __future__ import annotations

from infinity_army_tools_python.measurements import (
    centimeters_to_game_inches,
    normalize_forward_deployment_extra,
    normalize_movement_extra,
    weapon_range_centimeters_to_inches,
)


def test_normalize_movement_extra_converts_decimal_centimeters_without_in_suffix_leak() -> None:
    assert normalize_movement_extra("+7.5", force=True) == "+3 in"
    assert normalize_movement_extra("+7.5 cm") == "+3 in"
    assert normalize_movement_extra("Dodge [+7.5]", force=True) == "Dodge [+3 in]"


def test_normalize_movement_extra_cleans_existing_inches_without_reconverting() -> None:
    assert normalize_movement_extra("+3 in.5", force=True) == "+3 in"
    assert normalize_movement_extra("+3 inches", force=True) == "+3 in"
    assert normalize_movement_extra('+3"', force=True) == "+3 in"
    assert normalize_movement_extra("+3", force=False) == "+3"


def test_normalize_movement_extra_does_not_convert_attribute_targets() -> None:
    assert normalize_movement_extra("PH=10", force=True) == "PH=10"


def test_normalize_forward_deployment_extra_handles_decimal_and_existing_inches() -> None:
    assert normalize_forward_deployment_extra("7.5 cm") == "3 in"
    assert normalize_forward_deployment_extra("8") == "8 in"
    assert normalize_forward_deployment_extra("8 in.5") == "8 in"


def test_measurement_conversions_reject_invalid_values_and_bound_ranges() -> None:
    assert centimeters_to_game_inches(None) is None
    assert centimeters_to_game_inches(True) is None
    assert centimeters_to_game_inches("bad") is None
    assert centimeters_to_game_inches("20") == 8
    assert weapon_range_centimeters_to_inches(None) is None
    assert weapon_range_centimeters_to_inches(False) is None
    assert weapon_range_centimeters_to_inches("bad") is None
    assert weapon_range_centimeters_to_inches(-20) == 0
    assert weapon_range_centimeters_to_inches(50) == 24


def test_measurement_normalizers_preserve_empty_and_unrecognized_text() -> None:
    assert normalize_movement_extra(None, force=True) == ""
    assert normalize_movement_extra("Jump farther", force=True) == "Jump farther"
    assert normalize_movement_extra("+5", force=False) == "+5"
    assert normalize_forward_deployment_extra(None) == ""
    assert normalize_forward_deployment_extra("Deployment zone") == "Deployment zone"
    assert normalize_forward_deployment_extra('+4"') == "+4 in"
    assert normalize_forward_deployment_extra("20 cm") == "8 in"
