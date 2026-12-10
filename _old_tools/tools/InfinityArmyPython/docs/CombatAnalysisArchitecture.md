# Combat Analysis Architecture

`all_weapon_analysis.py` is a compatibility facade. New implementation code belongs in the layered
`combat_analysis` package and must follow the dependency direction shown below.

## Module Dependencies

```mermaid
flowchart LR
    CLI[cli.py] --> Pipeline[pipeline.py]
    Facade[all_weapon_analysis.py<br/>compatibility facade] --> Models
    Facade --> Core
    Facade --> ProfileAttributes
    Facade --> WeaponScores
    Facade --> SimulationRoles
    Facade --> Output

    Pipeline --> Output
    Pipeline --> RoleAttachment

    Models[combat_analysis/models.py]
    CombatRules[combat_analysis/combat_rules.py] --> Models
    Core[combat_analysis/core.py] --> CombatRules
    Core --> Models
    ProfileAttributes[combat_analysis/profile_attributes.py] --> Core
    ProfileAttributes --> Models
    WeaponScores[combat_analysis/weapon_scores.py] --> Core
    WeaponScores --> Models
    RoleSpecs[combat_analysis/role_specs.py] --> Models
    RoleCommon[combat_analysis/role_common.py] --> WeaponScores
    RoleCommon --> Core
    RoleCommon --> Models
    RoleAttachment[combat_analysis/role_attachment.py] --> RoleSpecs
    RoleAttachment --> RoleCommon
    RoleAttachment --> WeaponScores
    HeuristicCommon[combat_analysis/role_heuristic_common.py] --> RoleCommon
    PositioningRoles[combat_analysis/positioning_roles.py] --> HeuristicCommon
    NetworkRoles[combat_analysis/network_roles.py] --> HeuristicCommon
    UtilityRoles[combat_analysis/utility_roles.py] --> HeuristicCommon
    CommandRoles[combat_analysis/command_roles.py] --> HeuristicCommon
    DerivedRoles[combat_analysis/derived_roles.py<br/>derived-role dispatcher] --> PositioningRoles
    DerivedRoles --> NetworkRoles
    DerivedRoles --> UtilityRoles
    DerivedRoles --> CommandRoles
    SupportRoles[combat_analysis/support_roles.py] --> RoleCommon
    SupportRoles --> WeaponScores
    SimulationRoles[combat_analysis/simulation_roles.py<br/>orchestrator] --> RoleSpecs
    SimulationRoles --> RoleAttachment
    SimulationRoles --> DerivedRoles
    SimulationRoles --> SupportRoles
    SimulationRoles --> RoleCommon
    SimulationRoles --> WeaponScores
    SimulationRoles --> Core
    SimulationRoles --> Models
    Output[combat_analysis/output.py] --> WeaponScores
    Output --> SimulationRoles
    Output --> Models

    Core --> Firefight[firefight.py]
    Core --> WeaponMetadata[weapon_analysis.py]
    SupportRoles --> Hacking[hacking_weight.py]
    SupportRoles --> Specialist[specialist_weight.py]
    Output --> ParquetIO[parquet_io.py]
    RoleAttachment --> ParquetIO
```

The package has no reverse dependencies. In particular, `core.py` does not import scoring or role
modules, and `weapon_scores.py` does not import `simulation_roles.py`.

## Domain Types

```mermaid
classDiagram
    class TargetSpec {
        +str label
        +StatBlockSpec stat_block
        +float weight
        +str id
    }
    class StatBlockSpec {
        +str label
        +int attacker_bs
        +int attacker_ph
        +int target_arm
        +int target_bts
        +int target_wounds
    }
    class WeaponCategory {
        +str key
        +str label
        +tuple name
        +StatBlockSpec stat_block
    }
    class Combatant {
        +str label
        +FighterProfile profile
        +frozenset traits
        +WeaponProfile default_weapon
    }
    class SimulationScoreRoleSpec {
        +str key
        +str label
        +str turn
        +tuple range_bands
        +tuple category_keys
    }
    class AllWeaponAnalysisSummary
    class ProfileAttributeWeightOutputSummary

    TargetSpec o-- StatBlockSpec
    WeaponCategory o-- StatBlockSpec
    Combatant o-- FighterProfile
    Combatant o-- WeaponProfile
    SimulationRoles ..> SimulationScoreRoleSpec
    WeaponScores ..> TargetSpec
    WeaponScores ..> WeaponCategory
    Output ..> AllWeaponAnalysisSummary
    ProfileAttributes ..> ProfileAttributeWeightOutputSummary
```

All classes in this diagram are owned by `combat_analysis/models.py`, except `FighterProfile` and
`WeaponProfile`, which are owned by `firefight.py`.

## Data Flow And Outputs

```mermaid
flowchart TB
    Metadata[_output/metadata_n5.json]
    Profiles[_output/_units/unit_profiles.parquet]
    Config[scoring_weights.json]

    Metadata --> WeaponScores
    Profiles --> WeaponScores
    Config --> WeaponScores
    WeaponScores[build_all_weapon_scores_to_output] --> AllScores[_output/weapon_analysis/all_weapons_scores.parquet]
    WeaponScores --> AllScoresXlsx[_output/weapon_analysis/all_weapons_scores.xlsx]
    WeaponScores --> RawAnalysis[_output/weapon_analysis/raw_simulations/all_weapon_analysis.parquet]
    WeaponScores --> RawAnalysisXlsx[_output/weapon_analysis/raw_simulations/all_weapon_analysis.xlsx]

    Metadata --> UnitBands
    Profiles --> UnitBands
    Config --> UnitBands
    UnitBands[build_unit_weapon_band_scores_to_output] --> BandParquet[_output/weapon_analysis/unit_weapons_band_score_all.parquet]
    UnitBands --> BandXlsx[_output/weapon_analysis/unit_weapons_band_score_all.xlsx]

    Metadata --> RoleScores
    Profiles --> RoleScores
    Config --> RoleScores
    AllScores --> RoleScores
    RoleScores[build_simulation_scores_to_output] --> SimulationParquet[_output/weapon_analysis/simulation_scores.parquet]
    SimulationParquet --> AttachScores[attach_simulation_role_scores_to_profiles]
    AttachScores --> Profiles
    AttachScores --> ProfilesXlsx[_output/_units/unit_profiles.xlsx]

    Metadata --> AttributeWeights
    Config --> AttributeWeights
    AttributeWeights[build_profile_attribute_weights_to_output] --> AttributeXlsx[_output/weapon_analysis/profile_attribute_weights.xlsx]
    AttributeWeights --> AttributeJson[_output/weapon_analysis/profile_attribute_weights_data.json]
```

## Ownership Rules

1. `models.py` owns immutable schemas, constants, and output filenames. It contains no orchestration.
2. `combat_rules.py` owns configurable combat probabilities, role-specific counter-matchup branches, and cached BS/weapon/visual modifier parsing.
3. `core.py` owns shared deterministic combat mechanics and metadata-to-combat conversion.
4. `profile_attributes.py` owns only profile attribute/skill weight simulation.
5. `weapon_scores.py` owns weapon ranking, profile weapon resolution, and weapon-band candidates.
6. `role_specs.py` owns the declarative role catalog; `role_common.py` owns shared role matching and record helpers.
7. `role_attachment.py` owns profile attachment, deduplication, and transformation weighting.
8. `positioning_roles.py`, `network_roles.py`, `utility_roles.py`, and `command_roles.py` own distinct deterministic heuristic families. `role_heuristic_common.py` contains only their shared predicates and score-component helpers.
9. `derived_roles.py` dispatches deterministic role calculations; `support_roles.py` adapts hacking and specialist simulators.
10. `simulation_roles.py` coordinates role scoring and re-exports the role API for compatibility.
11. `output.py` owns serialization and build-to-output orchestration.
12. `all_weapon_analysis.py` contains no implementation and exists only for import compatibility.
13. Tests patch dependencies in the module that owns them, rather than through the compatibility facade.
