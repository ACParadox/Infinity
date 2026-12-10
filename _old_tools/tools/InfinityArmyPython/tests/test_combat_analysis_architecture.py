from __future__ import annotations

import ast
from pathlib import Path

import infinity_army_tools_python.all_weapon_analysis as compatibility_facade
import infinity_army_tools_python.combat_analysis as combat_analysis

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "src" / "infinity_army_tools_python"
COMBAT_ANALYSIS_ROOT = PACKAGE_ROOT / "combat_analysis"
IMPLEMENTATION_MODULES = {
    "models",
    "combat_rules",
    "core",
    "profile_attributes",
    "weapon_scores",
    "role_specs",
    "role_common",
    "role_heuristic_common",
    "role_attachment",
    "positioning_roles",
    "network_roles",
    "utility_roles",
    "command_roles",
    "derived_roles",
    "support_roles",
    "simulation_roles",
    "output",
}
ALLOWED_INTERNAL_DEPENDENCIES = {
    "models": set(),
    "combat_rules": {"models"},
    "core": {"models", "combat_rules"},
    "profile_attributes": {"models", "core"},
    "weapon_scores": {"models", "core"},
    "role_specs": {"models"},
    "role_common": {"models", "core", "weapon_scores"},
    "role_heuristic_common": {"core", "role_common"},
    "role_attachment": {"core", "role_common", "role_specs", "weapon_scores"},
    "positioning_roles": {"models", "core", "role_common", "role_heuristic_common"},
    "network_roles": {"core", "role_common", "role_heuristic_common"},
    "utility_roles": {"models", "core", "role_common", "role_heuristic_common"},
    "command_roles": {"core", "role_common", "role_heuristic_common", "weapon_scores"},
    "derived_roles": {
        "models",
        "role_common",
        "role_heuristic_common",
        "positioning_roles",
        "network_roles",
        "utility_roles",
        "command_roles",
        "weapon_scores",
    },
    "support_roles": {"models", "core", "role_common", "weapon_scores"},
    "simulation_roles": {
        "models",
        "core",
        "weapon_scores",
        "role_specs",
        "role_common",
        "role_attachment",
        "derived_roles",
        "support_roles",
    },
    "output": {"models", "weapon_scores", "simulation_roles"},
}


def _internal_dependencies(module_name: str) -> set[str]:
    tree = ast.parse((COMBAT_ANALYSIS_ROOT / f"{module_name}.py").read_text(encoding="utf-8"))
    dependencies: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or node.level != 1 or node.module is None:
            continue
        dependency = node.module.split(".", 1)[0]
        if dependency in IMPLEMENTATION_MODULES:
            dependencies.add(dependency)
    return dependencies


def test_combat_analysis_modules_follow_one_way_dependency_layers() -> None:
    actual = {module: _internal_dependencies(module) for module in IMPLEMENTATION_MODULES}
    assert actual == ALLOWED_INTERNAL_DEPENDENCIES


def test_compatibility_facade_reexports_public_package_api() -> None:
    for name in combat_analysis.__all__:
        assert getattr(compatibility_facade, name) is getattr(combat_analysis, name)


def test_compatibility_facade_and_implementation_modules_stay_bounded() -> None:
    facade_lines = (PACKAGE_ROOT / "all_weapon_analysis.py").read_text(encoding="utf-8").count("\n") + 1
    implementation_lines = {
        module: (COMBAT_ANALYSIS_ROOT / f"{module}.py").read_text(encoding="utf-8").count("\n") + 1
        for module in IMPLEMENTATION_MODULES
    }

    assert facade_lines < 1_500
    assert max(implementation_lines.values()) < 3_000
