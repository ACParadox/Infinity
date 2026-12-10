from __future__ import annotations

import asyncio
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .all_weapon_analysis import (
    ALL_WEAPON_SCORES_FILENAME,
    StatBlockSpec,
    TargetSpec,
    WeaponCategory,
    attach_simulation_role_scores_to_profiles,
    build_all_weapon_scores_to_output,
    build_simulation_scores_to_output,
    build_unit_weapon_band_scores_to_output,
)
from .analysis import build_analysis_tables
from .api import InfinityArmyApiClient
from .config import DEFAULT_CONCURRENCY, MAX_CONCURRENCY, metadata_filename_for_game
from .cost_analysis import (
    attach_cost_bloat_scores,
    attach_fireteam_recommendation_scores,
    build_cost_analysis_to_output,
)
from .discovery import fallback_targets, merge_targets, targets_from_metadata
from .errors import ApiResponseError, InfinityArmyToolsError, ValidationError
from .face_to_face_random import (
    simulate_random_face_to_face_to_output,
    target_specs_from_values,
)
from .fireteams import OPTIMAL_FIRETEAMS_FILENAME, build_optimal_fireteams_to_output
from .json_io import read_json, write_json_atomic
from .models import (
    AllWeaponScoresBuildSummary,
    AllWeaponScoresOptions,
    BuildParquetOptions,
    BuildParquetSummary,
    CostAnalysisBuildSummary,
    CostAnalysisOptions,
    DownloadResult,
    FirefightBuildSummary,
    FireteamScoreBuildSummary,
    FireteamScoreOptions,
    RandomFaceToFaceBuildSummary,
    RandomFaceToFaceOptions,
    RefreshOptions,
    RefreshSummary,
    SimulateFirefightOptions,
    SimulationScoresBuildSummary,
    SimulationScoresOptions,
    Target,
    UnitWeaponBandScoresBuildSummary,
    UnitWeaponBandScoresOptions,
    UpdateOptions,
    UpdateSummary,
    ValidateOptions,
    ValidationSummary,
)
from .parquet_io import write_parquet_atomic, write_single_table_dataset
from .validation import require_valid, validate_metadata, validate_unit_list
from .weapon_analysis import simulate_unit_option_firefight, write_firefight_result
from .weapons_analysis_config import (
    WeaponAnalysisTargetSpec,
    WeaponCategorySpec,
    WeaponStatBlockSpec,
)


def _weapon_target_specs(
    specs: Sequence[WeaponAnalysisTargetSpec] | None,
) -> tuple[TargetSpec, ...] | None:
    if specs is None:
        return None
    return tuple(
        TargetSpec(
            label=spec.label,
            unit=spec.unit,
            option=spec.option,
            weapon=spec.weapon,
            sectorial=spec.sectorial,
            stat_block=_weapon_stat_block(spec.stat_block),
            weight=spec.weight,
            id=spec.id,
        )
        for spec in specs
    )


def _weapon_stat_block(spec: WeaponStatBlockSpec | None) -> StatBlockSpec | None:
    if spec is None:
        return None
    return StatBlockSpec(
        label=spec.label,
        bs=spec.attacker_bs,
        cc=spec.attacker_cc,
        arm=spec.arm,
        bts=spec.bts,
        ph=spec.ph,
        wip=spec.wip,
        wounds=spec.wounds,
        unit_type=spec.unit_type,
        is_structure=spec.is_structure,
        skills=tuple(spec.skills),
        equipment=tuple(spec.equipment),
        can_fireteam=spec.can_fireteam,
    )


def _weapon_categories(
    specs: Sequence[WeaponCategorySpec] | None,
) -> tuple[WeaponCategory, ...] | None:
    if specs is None:
        return None
    return tuple(
        WeaponCategory(
            key=spec.key,
            label=spec.label,
            name=tuple(spec.name),
            match_direct_template=spec.match_direct_template,
            match_impact_template=spec.match_impact_template,
            stat_block=_weapon_stat_block(spec.stat_block),
            target_weight_multipliers=spec.target_weight_multipliers,
            active_target_weight_multipliers=spec.active_target_weight_multipliers,
            aro_target_weight_multipliers=spec.aro_target_weight_multipliers,
        )
        for spec in specs
    )


def metadata_path(raw_dir: Path, game: str = "N5") -> Path:
    return raw_dir / metadata_filename_for_game(game)


def unit_path(raw_dir: Path, target_id: int) -> Path:
    return raw_dir / f"{target_id}.json"


def _client_from_options(options: UpdateOptions) -> Any:
    return options.client or InfinityArmyApiClient(
        base_url=options.api_base_url,
        timeout=options.timeout,
        retries=options.retries,
    )


def _bounded_concurrency(value: int) -> int:
    if value <= 0:
        return DEFAULT_CONCURRENCY
    return min(value, MAX_CONCURRENCY)


def discover_targets_from_payload(
    metadata: dict[str, Any],
    *,
    merge_fallback: bool = True,
    include_discontinued: bool = True,
) -> list[Target]:
    discovered = targets_from_metadata(metadata, include_discontinued=include_discontinued)
    if not merge_fallback:
        return discovered
    return merge_targets(
        discovered,
        fallback_targets(),
        include_discontinued=include_discontinued,
    )


def load_metadata_and_targets(
    raw_dir: Path,
    *,
    game: str = "N5",
    merge_fallback_enabled: bool = True,
    include_discontinued: bool = True,
) -> tuple[dict[str, Any], list[Target]]:
    path = metadata_path(raw_dir, game)
    payload = read_json(path)
    result = validate_metadata(payload)
    require_valid(result)
    targets = discover_targets_from_payload(
        payload,
        merge_fallback=merge_fallback_enabled,
        include_discontinued=include_discontinued,
    )
    return payload, targets


def update_metadata_only(options: UpdateOptions) -> UpdateSummary:
    path = metadata_path(options.raw_dir, options.game)
    if options.dry_run:
        return UpdateSummary(
            ok=True,
            metadata_path=path,
            target_count=0,
            updated_count=0,
            dry_run=True,
        )

    if path.exists() and not options.force:
        payload = read_json(path)
        result = validate_metadata(payload)
        require_valid(result)
        return UpdateSummary(
            ok=True,
            metadata_path=path,
            target_count=0,
            updated_count=0,
        )

    client = _client_from_options(options)
    payload = client.get_metadata()
    result = validate_metadata(payload)
    require_valid(result)
    write_json_atomic(path, payload, pretty=options.pretty)
    return UpdateSummary(
        ok=True,
        metadata_path=path,
        target_count=0,
        updated_count=1,
    )


async def _download_one_unit(
    *,
    client: Any,
    target: Target,
    raw_dir: Path,
    pretty: bool,
    dry_run: bool,
    force: bool,
) -> DownloadResult:
    path = unit_path(raw_dir, target.id)
    url = client.units_url(target.id) if hasattr(client, "units_url") else str(path)
    if dry_run:
        return DownloadResult(target.id, url, path, ok=True)
    if path.exists() and not force:
        return DownloadResult(target.id, url, path, ok=True, skipped=True)
    try:
        payload = await client.aget_units(target.id)
        result = validate_unit_list(payload)
        require_valid(result)
        write_json_atomic(path, payload, pretty=pretty)
        return DownloadResult(target.id, url, path, ok=True)
    except ApiResponseError as exc:
        return DownloadResult(
            target.id,
            url,
            path,
            ok=False,
            status_code=exc.status_code,
            error=str(exc),
        )
    except Exception as exc:
        return DownloadResult(target.id, url, path, ok=False, error=str(exc))


async def _download_units(
    *,
    client: Any,
    targets: list[Target],
    raw_dir: Path,
    pretty: bool,
    dry_run: bool,
    force: bool,
    concurrency: int,
) -> list[DownloadResult]:
    semaphore = asyncio.Semaphore(_bounded_concurrency(concurrency))

    async def guarded(target: Target) -> DownloadResult:
        async with semaphore:
            return await _download_one_unit(
                client=client,
                target=target,
                raw_dir=raw_dir,
                pretty=pretty,
                dry_run=dry_run,
                force=force,
            )

    return list(await asyncio.gather(*(guarded(target) for target in targets)))


def update_raw_data(options: UpdateOptions) -> UpdateSummary:
    path = metadata_path(options.raw_dir, options.game)
    if options.dry_run:
        if path.exists():
            metadata, targets = load_metadata_and_targets(
                options.raw_dir,
                game=options.game,
                merge_fallback_enabled=options.merge_fallback,
                include_discontinued=options.include_discontinued,
            )
            del metadata
        else:
            targets = fallback_targets()
        return UpdateSummary(
            ok=True,
            metadata_path=path,
            target_count=len(targets),
            updated_count=0,
            dry_run=True,
        )

    if path.exists() and not options.force:
        metadata_payload = read_json(path)
        metadata_result = validate_metadata(metadata_payload)
        require_valid(metadata_result)
        metadata_updated = 0
    else:
        client = _client_from_options(options)
        metadata_payload = client.get_metadata()
        metadata_result = validate_metadata(metadata_payload)
        require_valid(metadata_result)
        write_json_atomic(path, metadata_payload, pretty=options.pretty)
        metadata_updated = 1

    client = _client_from_options(options)
    targets = discover_targets_from_payload(
        metadata_payload,
        merge_fallback=options.merge_fallback,
        include_discontinued=options.include_discontinued,
    )
    unit_results = asyncio.run(
        _download_units(
            client=client,
            targets=targets,
            raw_dir=options.raw_dir,
            pretty=options.pretty,
            dry_run=False,
            force=options.force,
            concurrency=options.concurrency,
        )
    )
    failed = tuple(result for result in unit_results if not result.ok)
    updated = metadata_updated + sum(1 for result in unit_results if result.ok and not result.skipped)
    return UpdateSummary(
        ok=not failed,
        metadata_path=path,
        target_count=len(targets),
        updated_count=updated,
        failed=failed,
    )


def update_units_only(options: UpdateOptions) -> UpdateSummary:
    path = metadata_path(options.raw_dir, options.game)
    if not path.exists():
        if not options.download_metadata_if_missing:
            raise InfinityArmyToolsError(
                f"{path} is missing. Run update-metadata first or pass download_metadata_if_missing."
            )
        update_metadata_only(options)

    metadata, targets = load_metadata_and_targets(
        options.raw_dir,
        game=options.game,
        merge_fallback_enabled=options.merge_fallback,
        include_discontinued=options.include_discontinued,
    )
    del metadata
    if options.dry_run:
        return UpdateSummary(
            ok=True,
            metadata_path=path,
            target_count=len(targets),
            updated_count=0,
            dry_run=True,
        )

    client = _client_from_options(options)
    unit_results = asyncio.run(
        _download_units(
            client=client,
            targets=targets,
            raw_dir=options.raw_dir,
            pretty=options.pretty,
            dry_run=False,
            force=options.force,
            concurrency=options.concurrency,
        )
    )
    failed = tuple(result for result in unit_results if not result.ok)
    return UpdateSummary(
        ok=not failed,
        metadata_path=path,
        target_count=len(targets),
        updated_count=sum(1 for result in unit_results if result.ok and not result.skipped),
        failed=failed,
    )


def validate_raw_data(options: ValidateOptions) -> ValidationSummary:
    errors: list[str] = []
    warnings: list[str] = []
    checked_count = 0

    try:
        metadata, targets = load_metadata_and_targets(
            options.raw_dir,
            game=options.game,
            merge_fallback_enabled=options.merge_fallback,
            include_discontinued=options.include_discontinued,
        )
        metadata_result = validate_metadata(metadata)
        errors.extend(metadata_result.errors)
        warnings.extend(metadata_result.warnings)
        checked_count += 1
    except Exception as exc:
        return ValidationSummary(False, checked_count, (str(exc),), ())

    for target in targets:
        path = unit_path(options.raw_dir, target.id)
        if not path.exists():
            errors.append(f"missing unit file: {path}")
            continue
        try:
            payload = read_json(path)
            result = validate_unit_list(payload)
            errors.extend(f"{path}: {error}" for error in result.errors)
            warnings.extend(f"{path}: {warning}" for warning in result.warnings)
            checked_count += 1
        except Exception as exc:
            errors.append(f"{path}: {exc}")

    return ValidationSummary(not errors, checked_count, tuple(errors), tuple(warnings))


def _load_unit_payloads(raw_dir: Path, targets: list[Target]) -> tuple[dict[int, dict[str, Any]], list[str]]:
    payloads: dict[int, dict[str, Any]] = {}
    errors: list[str] = []
    for target in targets:
        path = unit_path(raw_dir, target.id)
        if not path.exists():
            errors.append(f"missing unit file: {path}")
            continue
        try:
            payload = read_json(path)
            result = validate_unit_list(payload)
            if not result.ok:
                errors.extend(f"{path}: {error}" for error in result.errors)
                continue
            payloads[target.id] = payload
        except Exception as exc:
            errors.append(f"{path}: {exc}")
    return payloads, errors


def build_parquet(options: BuildParquetOptions) -> BuildParquetSummary:
    try:
        metadata, targets = load_metadata_and_targets(
            options.raw_dir,
            game=options.game,
            merge_fallback_enabled=options.merge_fallback,
            include_discontinued=options.include_discontinued,
        )
    except Exception as exc:
        return BuildParquetSummary(False, {}, options.parquet_dir, (str(exc),), options.dry_run)

    unit_payloads, errors = _load_unit_payloads(options.raw_dir, targets)
    if errors:
        return BuildParquetSummary(False, {}, options.parquet_dir, tuple(errors), options.dry_run)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads=unit_payloads,
        targets=targets,
        game=options.game,
        known_swc_exceptions=options.known_swc_exceptions,
    )
    row_counts = {name: len(df) for name, df in tables.items()}
    if not options.dry_run:
        write_single_table_dataset(options.parquet_dir, "unit_profiles", tables["unit_profiles"])
    return BuildParquetSummary(True, row_counts, options.parquet_dir, dry_run=options.dry_run)


def _attach_fireteam_score_best_to_profiles(unit_profiles, fireteam_scores):
    enriched = attach_fireteam_recommendation_scores(unit_profiles, fireteam_scores)
    columns = list(unit_profiles.columns)
    if "fireteam_score_best" not in columns:
        columns.append("fireteam_score_best")
    return enriched.loc[:, columns]


def build_all_weapon_scores(options: AllWeaponScoresOptions) -> AllWeaponScoresBuildSummary:
    try:
        import pandas as pd

        metadata = read_json(metadata_path(options.raw_dir, options.game))
        result = validate_metadata(metadata)
        require_valid(result)
        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        summary = build_all_weapon_scores_to_output(
            metadata,
            unit_profiles,
            options.output_dir,
            target_specs=_weapon_target_specs(options.targets),
            weapon_categories=_weapon_categories(options.weapon_categories),
            use_category_stat_blocks=True,
            write_raw_analysis=options.write_raw_analysis,
            orders=options.orders,
            max_bucket=options.max_bucket,
            exact_combination_budget=options.exact_combination_budget,
            partial_cover_probability=options.partial_cover_probability,
            combat_rules=options.combat_rules,
            weapon_scoring_weights=options.weapon_scoring_weights,
        )
        return AllWeaponScoresBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            row_count=summary.row_count,
            parquet_path=summary.parquet_path,
            raw_parquet_path=summary.raw_parquet_path,
            raw_row_count=summary.raw_row_count,
        )
    except Exception as exc:
        return AllWeaponScoresBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def build_unit_weapon_band_scores(
    options: UnitWeaponBandScoresOptions,
) -> UnitWeaponBandScoresBuildSummary:
    try:
        import pandas as pd

        metadata = read_json(metadata_path(options.raw_dir, options.game))
        result = validate_metadata(metadata)
        require_valid(result)
        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        summary = build_unit_weapon_band_scores_to_output(
            metadata,
            unit_profiles,
            options.output_dir,
            target_specs=_weapon_target_specs(options.targets),
            weapon_categories=_weapon_categories(options.weapon_categories),
            use_category_stat_blocks=options.use_category_stat_blocks,
            orders=options.orders,
            max_bucket=options.max_bucket,
            exact_combination_budget=options.exact_combination_budget,
            partial_cover_probability=options.partial_cover_probability,
            combat_rules=options.combat_rules,
            weapon_scoring_weights=options.weapon_scoring_weights,
        )
        return UnitWeaponBandScoresBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            row_count=summary.row_count,
            parquet_path=summary.parquet_path,
        )
    except Exception as exc:
        return UnitWeaponBandScoresBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def build_simulation_scores(options: SimulationScoresOptions) -> SimulationScoresBuildSummary:
    try:
        import pandas as pd

        metadata = read_json(metadata_path(options.raw_dir, options.game))
        result = validate_metadata(metadata)
        require_valid(result)
        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        all_weapon_scores_path = options.output_dir / ALL_WEAPON_SCORES_FILENAME
        all_weapon_scores = (
            pd.read_parquet(all_weapon_scores_path)
            if all_weapon_scores_path.exists()
            else None
        )
        summary = build_simulation_scores_to_output(
            metadata,
            unit_profiles,
            options.output_dir,
            target_specs=_weapon_target_specs(options.targets),
            weapon_categories=_weapon_categories(options.weapon_categories),
            all_weapon_scores=all_weapon_scores,
            use_category_stat_blocks=options.use_category_stat_blocks,
            orders=options.orders,
            max_bucket=options.max_bucket,
            exact_combination_budget=options.exact_combination_budget,
            partial_cover_probability=options.partial_cover_probability,
            combat_rules=options.combat_rules,
            weapon_scoring_weights=options.weapon_scoring_weights,
            simulation_role_weights=options.simulation_role_weights,
        )
        if summary.ok and summary.parquet_path is not None and summary.parquet_path.exists():
            simulation_scores = pd.read_parquet(summary.parquet_path)
            profiles_with_role_scores = attach_simulation_role_scores_to_profiles(
                unit_profiles,
                simulation_scores,
            )
            write_parquet_atomic(options.parquet_dir / "unit_profiles.parquet", profiles_with_role_scores)
        return SimulationScoresBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            row_count=summary.row_count,
            parquet_path=summary.parquet_path,
        )
    except Exception as exc:
        return SimulationScoresBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def score_fireteams(options: FireteamScoreOptions) -> FireteamScoreBuildSummary:
    try:
        import pandas as pd

        metadata, targets = load_metadata_and_targets(
            options.raw_dir,
            game=options.game,
            merge_fallback_enabled=options.merge_fallback,
            include_discontinued=options.include_discontinued,
        )
        unit_payloads, errors = _load_unit_payloads(options.raw_dir, targets)
        if errors:
            return FireteamScoreBuildSummary(
                ok=False,
                output_dir=options.output_dir,
                row_count=0,
                errors=tuple(errors),
            )
        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        summary = build_optimal_fireteams_to_output(
            metadata=metadata,
            unit_payloads=unit_payloads,
            targets=targets,
            unit_profiles=unit_profiles,
            output_dir=options.output_dir,
            fireteam_score_weights=options.fireteam_score_weights,
            fireteam_category_caps=options.fireteam_category_caps,
            fireteam_quality_weights=options.fireteam_quality_weights,
            max_results_per_table_type=options.max_results_per_table_type,
            max_candidates_per_rule=options.max_candidates_per_rule,
            max_candidate_pool=options.max_candidate_pool,
            max_combinations_per_table_type=options.max_combinations_per_table_type,
        )
        if summary.ok and summary.parquet_path is not None and summary.parquet_path.exists():
            fireteam_scores = pd.read_parquet(summary.parquet_path)
            profiles_with_scores = _attach_fireteam_score_best_to_profiles(
                unit_profiles,
                fireteam_scores,
            )
            write_parquet_atomic(options.parquet_dir / "unit_profiles.parquet", profiles_with_scores)
        return FireteamScoreBuildSummary(
            ok=summary.ok,
            output_dir=summary.output_dir,
            row_count=summary.row_count,
            parquet_path=summary.parquet_path,
            errors=summary.errors,
        )
    except Exception as exc:
        return FireteamScoreBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def build_cost_analysis(options: CostAnalysisOptions) -> CostAnalysisBuildSummary:
    try:
        import pandas as pd

        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        fireteam_scores_path = options.parquet_dir / OPTIMAL_FIRETEAMS_FILENAME
        fireteam_scores = pd.read_parquet(fireteam_scores_path) if fireteam_scores_path.exists() else None
        summary = build_cost_analysis_to_output(
            unit_profiles,
            options.output_dir,
            fireteam_scores=fireteam_scores,
            min_feature_count=options.min_feature_count,
            ridge_alpha=options.ridge_alpha,
            point_training_outlier_percentage=options.point_training_outlier_percentage,
            feature_merge_groups=options.cost_feature_merge_groups,
        )
        if summary.ok and summary.feature_estimates_path is not None and summary.feature_estimates_path.exists():
            profiles_for_bloat = (
                attach_fireteam_recommendation_scores(unit_profiles, fireteam_scores)
                if fireteam_scores is not None
                else unit_profiles
            )
            cost_feature_estimates = pd.read_parquet(summary.feature_estimates_path)
            profiles_with_bloat = attach_cost_bloat_scores(
                profiles_for_bloat,
                cost_feature_estimates,
                zero_feature_patterns=options.cost_bloat_zero_feature_patterns,
                half_feature_patterns=options.cost_bloat_half_feature_patterns,
            )
            write_parquet_atomic(options.parquet_dir / "unit_profiles.parquet", profiles_with_bloat)
        return CostAnalysisBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            feature_row_count=summary.feature_row_count,
            exception_row_count=summary.exception_row_count,
            feature_estimates_path=summary.feature_estimates_path,
            profile_predictions_path=getattr(summary, "profile_predictions_path", None),
            pairwise_deltas_path=getattr(summary, "pairwise_deltas_path", None),
            validation_path=getattr(summary, "validation_path", None),
            residual_patterns_path=getattr(summary, "residual_patterns_path", None),
            exceptions_path=summary.exceptions_path,
            profile_prediction_row_count=getattr(summary, "profile_prediction_row_count", 0),
            pairwise_delta_row_count=getattr(summary, "pairwise_delta_row_count", 0),
            validation_row_count=getattr(summary, "validation_row_count", 0),
            residual_pattern_row_count=getattr(summary, "residual_pattern_row_count", 0),
            point_exception_row_count=summary.point_exception_row_count,
            swc_exception_row_count=summary.swc_exception_row_count,
            combined_exception_row_count=summary.combined_exception_row_count,
            point_exceptions_path=summary.point_exceptions_path,
            swc_exceptions_path=summary.swc_exceptions_path,
            combined_exceptions_path=summary.combined_exceptions_path,
        )
    except Exception as exc:
        return CostAnalysisBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            feature_row_count=0,
            exception_row_count=0,
            errors=(str(exc),),
        )


def simulate_random_face_to_face(options: RandomFaceToFaceOptions) -> RandomFaceToFaceBuildSummary:
    try:
        import pandas as pd

        metadata = read_json(metadata_path(options.raw_dir, options.game))
        result = validate_metadata(metadata)
        require_valid(result)
        unit_profiles = pd.read_parquet(options.parquet_dir / "unit_profiles.parquet")
        main_spec = TargetSpec(
            label=options.main_label,
            unit=options.main_unit,
            option=options.main_option,
            weapon=options.main_weapon,
            sectorial=options.main_sectorial,
        )
        target_specs = target_specs_from_values(
            target_units=options.target_units,
            target_labels=options.target_labels,
            target_options=options.target_options,
            target_weapons=options.target_weapons,
            target_sectorials=options.target_sectorials,
        )
        summary = simulate_random_face_to_face_to_output(
            metadata,
            unit_profiles,
            options.output_dir,
            main_spec=main_spec,
            target_specs=target_specs,
            main_weapon=options.main_weapon,
            trials=options.trials,
            seed=options.seed,
        )
        return RandomFaceToFaceBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            row_count=summary.row_count,
            parquet_path=summary.parquet_path,
        )
    except Exception as exc:
        return RandomFaceToFaceBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def simulate_firefight(options: SimulateFirefightOptions) -> FirefightBuildSummary:
    try:
        import pandas as pd

        metadata = read_json(metadata_path(options.raw_dir, options.game))
        result = validate_metadata(metadata)
        require_valid(result)
        profiles_path = options.parquet_dir / "unit_profiles.parquet"
        unit_profiles = pd.read_parquet(profiles_path)
        simulation = simulate_unit_option_firefight(
            metadata,
            unit_profiles,
            active_unit=options.active_unit,
            reactive_unit=options.reactive_unit,
            active_option=options.active_option,
            reactive_option=options.reactive_option,
            active_sectorial=options.active_sectorial,
            reactive_sectorial=options.reactive_sectorial,
            active_weapon=options.active_weapon,
            reactive_weapon=options.reactive_weapon,
            active_weapon_mode=options.active_weapon_mode,
            reactive_weapon_mode=options.reactive_weapon_mode,
            distance=options.distance,
            active_mod=options.active_mod,
            reactive_mod=options.reactive_mod,
            active_in_cover=options.active_in_cover,
            reactive_in_cover=options.reactive_in_cover,
            active_burst=options.active_burst,
            reactive_burst=options.reactive_burst,
            orders=options.orders,
            max_bucket=options.max_bucket,
        )
        summary = write_firefight_result(options.output_dir, simulation)
        return FirefightBuildSummary(
            ok=True,
            output_dir=summary.output_dir,
            json_path=summary.json_path,
            result=summary.result,
        )
    except Exception as exc:
        return FirefightBuildSummary(
            ok=False,
            output_dir=options.output_dir,
            errors=(str(exc),),
        )


def refresh(options: RefreshOptions) -> RefreshSummary:
    update_summary = update_raw_data(options.raw)
    if not update_summary.ok:
        return RefreshSummary(False, update_summary, None)
    parquet_summary = build_parquet(options.parquet)
    return RefreshSummary(parquet_summary.ok, update_summary, parquet_summary)


def ensure_supported_game(game: str) -> None:
    try:
        metadata_filename_for_game(game)
    except ValueError as exc:
        raise ValidationError(str(exc)) from exc
