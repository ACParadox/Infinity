from __future__ import annotations

from pathlib import Path

import typer

from .all_weapon_analysis import (
    build_profile_attribute_weights_to_output,
    default_all_weapon_analysis_dir,
    default_all_weapon_scores_dir,
)
from .app_config import DEFAULT_CONFIG_PATH, load_app_config, load_fireteam_scoring_config_file
from .config import (
    DEFAULT_CONCURRENCY,
    DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
    DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    DEFAULT_GAME,
    DEFAULT_RETRIES,
    DEFAULT_TIMEOUT_SECONDS,
)
from .cost_analysis import default_cost_analysis_dir
from .discovery import fallback_targets
from .errors import InfinityArmyToolsError
from .face_to_face_random import DEFAULT_RANDOM_FACE_TO_FACE_TRIALS
from .logging_config import configure_logging
from .models import (
    AllWeaponScoresOptions,
    BuildParquetOptions,
    CostAnalysisOptions,
    FireteamScoreOptions,
    RandomFaceToFaceOptions,
    RefreshOptions,
    SimulateFirefightOptions,
    SimulationScoresOptions,
    UnitWeaponBandScoresOptions,
    UpdateOptions,
    ValidateOptions,
)
from .pipeline import (
    build_all_weapon_scores,
    build_cost_analysis,
    build_parquet,
    build_simulation_scores,
    build_unit_weapon_band_scores,
    load_metadata_and_targets,
    score_fireteams,
    simulate_random_face_to_face,
    update_metadata_only,
    update_raw_data,
    update_units_only,
    validate_raw_data,
)
from .pipeline import (
    refresh as run_refresh,
)
from .pipeline import (
    simulate_firefight as run_simulate_firefight,
)
from .smoke_order_weight import build_smoke_order_weights_to_output
from .weapon_analysis import default_weapon_analysis_dir

app = typer.Typer(help="Infinity Army N5 raw JSON extractor and Parquet builder.")


def _fail(exc: Exception, *, code: int = 1) -> None:
    typer.echo(f"Error: {exc}", err=True)
    raise typer.Exit(code)


def _print_update_summary(summary) -> None:
    prefix = "Dry run:" if summary.dry_run else "Updated"
    typer.echo(f"{prefix} metadata path: {summary.metadata_path}")
    typer.echo(f"Targets: {summary.target_count}")
    typer.echo(f"Files updated: {summary.updated_count}")
    if summary.failed:
        typer.echo(f"Failed: {len(summary.failed)}", err=True)
        for failure in summary.failed:
            typer.echo(
                f"  {failure.target_id}: {failure.error or 'unknown error'}",
                err=True,
            )


def _update_options(
    *,
    raw_dir: Path,
    api_base_url: str,
    game: str,
    timeout: float,
    retries: int,
    concurrency: int,
    force: bool,
    dry_run: bool,
    pretty: bool,
    verbose: bool,
    no_fallback: bool,
    download_metadata_if_missing: bool = False,
) -> UpdateOptions:
    return UpdateOptions(
        raw_dir=raw_dir,
        api_base_url=api_base_url,
        game=game,
        timeout=timeout,
        retries=retries,
        concurrency=concurrency,
        force=force,
        dry_run=dry_run,
        pretty=pretty,
        verbose=verbose,
        merge_fallback=not no_fallback,
        download_metadata_if_missing=download_metadata_if_missing,
    )


def _configured_json_dir(config_path: Path, explicit_dir: Path | None) -> Path:
    if explicit_dir is not None:
        return explicit_dir
    return load_app_config(config_path).json_output_dir


def _configured_parquet_dir(config_path: Path, explicit_dir: Path | None) -> Path:
    if explicit_dir is not None:
        return explicit_dir
    return load_app_config(config_path).parquet_output_dir


@app.command("update")
def update_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Raw JSON output folder. Overrides json_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    timeout: float = typer.Option(DEFAULT_TIMEOUT_SECONDS, "--timeout", help="Request timeout."),
    retries: int = typer.Option(DEFAULT_RETRIES, "--retries", help="Total attempts per request."),
    concurrency: int = typer.Option(DEFAULT_CONCURRENCY, "--concurrency", help="Unit download concurrency."),
    force: bool = typer.Option(False, "--force", help="Re-download files even when they already exist."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show intended work without network writes."),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print raw JSON."),
    verbose: bool = typer.Option(False, "--verbose", help="Verbose logging."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
) -> None:
    configure_logging(verbose)
    try:
        app_config = load_app_config(config)
        summary = update_raw_data(
            _update_options(
                raw_dir=output_dir or app_config.json_output_dir,
                api_base_url=app_config.api_base_url,
                game=game,
                timeout=timeout,
                retries=retries,
                concurrency=concurrency,
                force=force,
                dry_run=dry_run,
                pretty=pretty,
                verbose=verbose,
                no_fallback=no_fallback,
            )
        )
        _print_update_summary(summary)
        raise typer.Exit(0 if summary.ok else 1)
    except InfinityArmyToolsError as exc:
        _fail(exc)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("update-metadata")
def update_metadata_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Raw JSON output folder. Overrides json_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    timeout: float = typer.Option(DEFAULT_TIMEOUT_SECONDS, "--timeout", help="Request timeout."),
    retries: int = typer.Option(DEFAULT_RETRIES, "--retries", help="Total attempts per request."),
    force: bool = typer.Option(False, "--force", help="Re-download metadata even when it exists."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show intended work without writing."),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print raw JSON."),
    verbose: bool = typer.Option(False, "--verbose", help="Verbose logging."),
) -> None:
    configure_logging(verbose)
    try:
        app_config = load_app_config(config)
        summary = update_metadata_only(
            _update_options(
                raw_dir=output_dir or app_config.json_output_dir,
                api_base_url=app_config.api_base_url,
                game=game,
                timeout=timeout,
                retries=retries,
                concurrency=1,
                force=force,
                dry_run=dry_run,
                pretty=pretty,
                verbose=verbose,
                no_fallback=False,
            )
        )
        _print_update_summary(summary)
        raise typer.Exit(0 if summary.ok else 1)
    except InfinityArmyToolsError as exc:
        _fail(exc)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("update-units")
def update_units_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Raw JSON output folder. Overrides json_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    timeout: float = typer.Option(DEFAULT_TIMEOUT_SECONDS, "--timeout", help="Request timeout."),
    retries: int = typer.Option(DEFAULT_RETRIES, "--retries", help="Total attempts per request."),
    concurrency: int = typer.Option(DEFAULT_CONCURRENCY, "--concurrency", help="Unit download concurrency."),
    force: bool = typer.Option(False, "--force", help="Re-download files even when they already exist."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show intended work without network writes."),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print raw JSON."),
    verbose: bool = typer.Option(False, "--verbose", help="Verbose logging."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
    download_metadata_if_missing: bool = typer.Option(
        False,
        "--download-metadata-if-missing",
        help="Fetch metadata first when metadata_n5.json is missing.",
    ),
) -> None:
    configure_logging(verbose)
    try:
        app_config = load_app_config(config)
        summary = update_units_only(
            _update_options(
                raw_dir=output_dir or app_config.json_output_dir,
                api_base_url=app_config.api_base_url,
                game=game,
                timeout=timeout,
                retries=retries,
                concurrency=concurrency,
                force=force,
                dry_run=dry_run,
                pretty=pretty,
                verbose=verbose,
                no_fallback=no_fallback,
                download_metadata_if_missing=download_metadata_if_missing,
            )
        )
        _print_update_summary(summary)
        raise typer.Exit(0 if summary.ok else 1)
    except InfinityArmyToolsError as exc:
        _fail(exc)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("validate")
def validate_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    input_dir: Path | None = typer.Option(
        None,
        "--input-dir",
        help="Raw JSON input folder. Defaults to json_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
    verbose: bool = typer.Option(False, "--verbose", help="Print warnings."),
) -> None:
    configure_logging(verbose)
    try:
        raw_dir = _configured_json_dir(config, input_dir)
        summary = validate_raw_data(
            ValidateOptions(
                raw_dir=raw_dir,
                game=game,
                merge_fallback=not no_fallback,
            )
        )
        typer.echo(f"Checked files: {summary.checked_count}")
        if verbose:
            for warning in summary.warnings:
                typer.echo(f"Warning: {warning}")
        if summary.errors:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("list-targets")
def list_targets_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    input_dir: Path | None = typer.Option(
        None,
        "--input-dir",
        help="Raw JSON input folder. Defaults to json_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
) -> None:
    try:
        raw_dir = _configured_json_dir(config, input_dir)
        try:
            _, targets = load_metadata_and_targets(
                raw_dir,
                game=game,
                merge_fallback_enabled=not no_fallback,
            )
        except Exception:
            targets = fallback_targets()
        typer.echo("id\tparent\tname\tsource\tdiscontinued")
        for target in targets:
            typer.echo(
                f"{target.id}\t{target.parent_id or ''}\t{target.name}\t"
                f"{target.source}\t{target.discontinued if target.discontinued is not None else ''}"
            )
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("build-parquet")
def build_parquet_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    input_dir: Path | None = typer.Option(
        None,
        "--input-dir",
        help="Raw JSON input folder. Defaults to json_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Parquet output folder. Defaults to parquet_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Build tables without writing Parquet."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
) -> None:
    try:
        app_config = load_app_config(config)
        raw_dir = input_dir or app_config.json_output_dir
        parquet_dir = output_dir or app_config.parquet_output_dir
        summary = build_parquet(
            BuildParquetOptions(
                raw_dir=raw_dir,
                parquet_dir=parquet_dir,
                game=game,
                merge_fallback=not no_fallback,
                dry_run=dry_run,
                known_swc_exceptions=app_config.known_swc_exceptions,
            )
        )
        if summary.table_row_counts:
            for name, count in sorted(summary.table_row_counts.items()):
                typer.echo(f"{name}: {count}")
        if summary.errors:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        if summary.ok:
            prefix = "Dry run built" if summary.dry_run else "Wrote"
            typer.echo(f"{prefix} Parquet and Excel files in {summary.output_dir}")
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-all-weapons")
def score_all_weapons_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Weapon score output folder. Defaults to raw_dir/weapon_analysis.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    orders: int | None = typer.Option(None, "--orders", help="Repeat each simulated exchange this many times."),
    exact_combination_budget: int | None = typer.Option(
        None,
        "--exact-combination-budget",
        help="Maximum exact d20 combinations before using approximation fallback.",
    ),
    write_raw_analysis: bool | None = typer.Option(
        None,
        "--write-raw-analysis/--no-write-raw-analysis",
        help="Also write raw all-weapon simulation rows under output_dir/raw_simulations.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_parquet_dir = _configured_parquet_dir(config, parquet_dir)
        configured_output_dir = output_dir or default_all_weapon_scores_dir(configured_raw_dir)
        app_config = load_app_config(config)
        scoring_config = app_config.weapons_analysis.all_weapon_scores
        summary = build_all_weapon_scores(
            AllWeaponScoresOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                game=game,
                orders=orders if orders is not None else scoring_config.orders,
                max_bucket=scoring_config.max_bucket,
                exact_combination_budget=(
                    exact_combination_budget if exact_combination_budget is not None else scoring_config.exact_combination_budget
                ),
                partial_cover_probability=scoring_config.partial_cover_probability,
                combat_rules=app_config.weapons_analysis.combat_rules,
                weapon_scoring_weights={
                    **app_config.weapon_scoring_weights,
                    **scoring_config.scoring_weights,
                },
                targets=app_config.weapons_analysis.targets,
                weapon_categories=app_config.weapons_analysis.weapon_categories,
                use_category_stat_blocks=scoring_config.use_category_stat_blocks,
                write_raw_analysis=(write_raw_analysis if write_raw_analysis is not None else scoring_config.write_raw_analysis),
            )
        )
        if summary.ok:
            typer.echo(f"all_weapons_scores: {summary.row_count}")
            if summary.raw_parquet_path is not None:
                typer.echo(f"all_weapon_analysis: {summary.raw_row_count}")
            typer.echo(f"Wrote all-weapon scores in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-unit-weapon-bands")
def score_unit_weapon_bands_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Weapon score output folder. Defaults to raw_dir/weapon_analysis.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    orders: int | None = typer.Option(None, "--orders", help="Repeat each simulated exchange this many times."),
    exact_combination_budget: int | None = typer.Option(
        None,
        "--exact-combination-budget",
        help="Maximum exact d20 combinations before using approximation fallback.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_parquet_dir = _configured_parquet_dir(config, parquet_dir)
        configured_output_dir = output_dir or default_all_weapon_scores_dir(configured_raw_dir)
        app_config = load_app_config(config)
        scoring_config = app_config.weapons_analysis.all_weapon_scores
        summary = build_unit_weapon_band_scores(
            UnitWeaponBandScoresOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                game=game,
                orders=orders if orders is not None else scoring_config.orders,
                max_bucket=scoring_config.max_bucket,
                exact_combination_budget=(
                    exact_combination_budget if exact_combination_budget is not None else scoring_config.exact_combination_budget
                ),
                partial_cover_probability=scoring_config.partial_cover_probability,
                combat_rules=app_config.weapons_analysis.combat_rules,
                weapon_scoring_weights={
                    **app_config.weapon_scoring_weights,
                    **scoring_config.scoring_weights,
                },
                targets=app_config.weapons_analysis.targets,
                weapon_categories=app_config.weapons_analysis.weapon_categories,
                use_category_stat_blocks=scoring_config.use_category_stat_blocks,
            )
        )
        if summary.ok:
            typer.echo(f"unit_weapons_band_score_all: {summary.row_count}")
            typer.echo(f"Wrote unit weapon band scores in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-simulation-scores")
def score_simulation_scores_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Weapon score output folder. Defaults to raw_dir/weapon_analysis.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    orders: int | None = typer.Option(
        None,
        "--orders",
        help="Maximum exchanges in each kill simulation; combat stops sooner on a terminal wound state.",
    ),
    exact_combination_budget: int | None = typer.Option(
        None,
        "--exact-combination-budget",
        help="Maximum exact d20 combinations before using approximation fallback.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_parquet_dir = _configured_parquet_dir(config, parquet_dir)
        configured_output_dir = output_dir or default_all_weapon_scores_dir(configured_raw_dir)
        app_config = load_app_config(config)
        scoring_config = app_config.weapons_analysis.simulation_scores
        summary = build_simulation_scores(
            SimulationScoresOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                game=game,
                orders=orders if orders is not None else scoring_config.orders,
                max_bucket=scoring_config.max_bucket,
                exact_combination_budget=(
                    exact_combination_budget if exact_combination_budget is not None else scoring_config.exact_combination_budget
                ),
                partial_cover_probability=scoring_config.partial_cover_probability,
                combat_rules=app_config.weapons_analysis.combat_rules,
                weapon_scoring_weights=app_config.weapon_scoring_weights,
                targets=app_config.weapons_analysis.targets,
                weapon_categories=app_config.weapons_analysis.weapon_categories,
                use_category_stat_blocks=scoring_config.use_category_stat_blocks,
                simulation_role_weights=scoring_config.role_weights,
            )
        )
        if summary.ok:
            typer.echo(f"simulation_scores: {summary.row_count}")
            typer.echo(f"Wrote simulation scores in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-smoke-eclipse-order-weights")
def score_smoke_eclipse_order_weights_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Smoke/eclipse order-weight output folder. Defaults to raw_dir/weapon_analysis.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_output_dir = output_dir or default_all_weapon_scores_dir(configured_raw_dir)
        summary = build_smoke_order_weights_to_output(configured_output_dir)
        if summary.ok:
            typer.echo(f"smoke_eclipse_order_weights: {summary.row_count}")
            typer.echo(f"smoke_eclipse_order_detail: {summary.detail_row_count}")
            typer.echo(f"Wrote smoke/eclipse order weights in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-profile-attribute-weights")
def score_profile_attribute_weights_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Profile attribute weight output folder. Defaults to raw_dir/weapon_analysis.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_output_dir = output_dir or default_all_weapon_scores_dir(configured_raw_dir)
        summary = build_profile_attribute_weights_to_output(
            configured_output_dir,
            metadata_path=configured_raw_dir / "metadata_n5.json",
        )
        if summary.ok:
            typer.echo(f"profile_attribute_weight_summary: {summary.summary_row_count}")
            typer.echo(f"profile_attribute_weight_detail: {summary.detail_row_count}")
            typer.echo(f"Wrote profile attribute weights in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("score-fireteams")
def score_fireteams_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Fireteam score output folder. Defaults to parquet_dir.",
    ),
    fireteam_score_weights_file: Path | None = typer.Option(
        None,
        "--fireteam-score-weights-file",
        help="Separate JSON file with Fireteam score weight overrides.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    max_results_per_table_type: int = typer.Option(
        DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
        "--max-results-per-table-type",
        help="Maximum recommendations to keep for each sectorial/table/type.",
    ),
    max_candidates_per_rule: int = typer.Option(
        DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
        "--max-candidates-per-rule",
        help="Maximum high-value profile rows considered for each Fireteam chart row.",
    ),
    max_candidate_pool: int = typer.Option(
        DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
        "--max-candidate-pool",
        help="Maximum distinct profile rows considered per Fireteam table/type.",
    ),
    max_combinations_per_table_type: int = typer.Option(
        DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
        "--max-combinations-per-table-type",
        help="Maximum candidate rosters checked for each Fireteam table/type.",
    ),
) -> None:
    try:
        app_config = load_app_config(config)
        configured_raw_dir = raw_dir or app_config.json_output_dir
        configured_parquet_dir = parquet_dir or app_config.parquet_output_dir
        configured_output_dir = output_dir or configured_parquet_dir
        fireteam_score_weights = app_config.fireteam_score_weights
        fireteam_category_caps = app_config.fireteam_category_caps
        fireteam_quality_weights = app_config.fireteam_quality_weights
        if fireteam_score_weights_file is not None:
            fireteam_scoring_config = load_fireteam_scoring_config_file(
                fireteam_score_weights_file,
                base_weights=fireteam_score_weights,
                base_category_caps=fireteam_category_caps,
                base_quality_weights=fireteam_quality_weights,
                config_key="fireteam_score_weights_file",
            )
            fireteam_score_weights = fireteam_scoring_config.score_weights
            fireteam_category_caps = fireteam_scoring_config.category_caps
            fireteam_quality_weights = fireteam_scoring_config.quality_weights
        summary = score_fireteams(
            FireteamScoreOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                game=game,
                fireteam_score_weights=fireteam_score_weights,
                fireteam_category_caps=fireteam_category_caps,
                fireteam_quality_weights=fireteam_quality_weights,
                max_results_per_table_type=max_results_per_table_type,
                max_candidates_per_rule=max_candidates_per_rule,
                max_candidate_pool=max_candidate_pool,
                max_combinations_per_table_type=max_combinations_per_table_type,
            )
        )
        if summary.ok:
            typer.echo(f"optimal_fireteams: {summary.row_count}")
            typer.echo(f"Wrote Fireteam scores in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("analyze-costs")
def analyze_costs_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Cost analysis output folder. Defaults to raw_dir/cost_analysis.",
    ),
    min_feature_count: int = typer.Option(
        1,
        "--min-feature-count",
        help="Minimum loadout rows a feature must appear in to be modeled.",
    ),
    ridge_alpha: float = typer.Option(
        13.0,
        "--ridge-alpha",
        help="Ridge regularization strength for feature cost estimates.",
    ),
    point_training_outlier_percentage: float = typer.Option(
        0.0,
        "--point-training-outlier-percentage",
        help="Percentage of largest absolute point-residual percentage rows to exclude from point-model training.",
    ),
) -> None:
    try:
        app_config = load_app_config(config)
        configured_raw_dir = raw_dir or app_config.json_output_dir
        configured_parquet_dir = parquet_dir or app_config.parquet_output_dir
        configured_output_dir = output_dir or default_cost_analysis_dir(configured_raw_dir)
        summary = build_cost_analysis(
            CostAnalysisOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                min_feature_count=min_feature_count,
                ridge_alpha=ridge_alpha,
                point_training_outlier_percentage=point_training_outlier_percentage,
                cost_feature_merge_groups=app_config.cost_feature_merge_groups,
                cost_bloat_zero_feature_patterns=app_config.cost_bloat_zero_feature_patterns,
                cost_bloat_half_feature_patterns=app_config.cost_bloat_half_feature_patterns,
            )
        )
        if summary.ok:
            typer.echo(f"cost_feature_estimates: {summary.feature_row_count}")
            typer.echo(f"unit_cost_profile_predictions: {summary.profile_prediction_row_count}")
            typer.echo(f"Wrote cost analysis in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("simulate-random-face-to-face")
def simulate_random_face_to_face_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Output folder. Defaults to raw_dir/weapon_analysis/raw_simulations.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    trials: int = typer.Option(
        DEFAULT_RANDOM_FACE_TO_FACE_TRIALS,
        "--trials",
        help="Number of randomized Face-to-Face trials per target.",
    ),
    seed: int = typer.Option(42, "--seed", help="Random seed for reproducible simulations."),
    main_unit: str = typer.Option(
        "Fireflies Clandestine Demo Squad",
        "--main-unit",
        help="Main active unit ISC or option text.",
    ),
    main_option: str | None = typer.Option(
        "FIREFLY",
        "--main-option",
        help="Main active option text.",
    ),
    main_weapon: str | None = typer.Option(
        None,
        "--main-weapon",
        help="Main active weapon name. Defaults to the selected option's first weapon.",
    ),
    main_sectorial: str | None = typer.Option(
        None,
        "--main-sectorial",
        help="Main active sectorial text.",
    ),
    target_unit: list[str] | None = typer.Option(
        None,
        "--target-unit",
        help="Reactive target unit ISC or option text. Repeat for multiple targets.",
    ),
    target_option: list[str] | None = typer.Option(
        None,
        "--target-option",
        help="Reactive target option text. Repeat in target order.",
    ),
    target_weapon: list[str] | None = typer.Option(
        None,
        "--target-weapon",
        help="Reactive target weapon name. Repeat in target order.",
    ),
    target_sectorial: list[str] | None = typer.Option(
        None,
        "--target-sectorial",
        help="Reactive target sectorial text. Repeat in target order.",
    ),
    target_label: list[str] | None = typer.Option(
        None,
        "--target-label",
        help="Output label for a reactive target. Repeat in target order.",
    ),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_parquet_dir = _configured_parquet_dir(config, parquet_dir)
        configured_output_dir = output_dir or default_all_weapon_analysis_dir(configured_raw_dir)
        summary = simulate_random_face_to_face(
            RandomFaceToFaceOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                game=game,
                trials=trials,
                seed=seed,
                main_unit=main_unit,
                main_option=main_option,
                main_weapon=main_weapon,
                main_sectorial=main_sectorial,
                target_units=tuple(target_unit or ()),
                target_options=tuple(target_option or ()),
                target_weapons=tuple(target_weapon or ()),
                target_sectorials=tuple(target_sectorial or ()),
                target_labels=tuple(target_label or ()),
            )
        )
        if summary.ok:
            typer.echo(f"face_to_face_simulation: {summary.row_count}")
            typer.echo(f"Wrote Face-to-Face simulation in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("simulate-firefight")
def simulate_firefight_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet input folder. Defaults to parquet_output_dir in config.",
    ),
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Weapon analysis output folder. Defaults to raw_dir/weapon_analysis.",
    ),
    active_unit: str = typer.Option(..., "--active-unit", help="Active unit ISC or option text."),
    reactive_unit: str = typer.Option(..., "--reactive-unit", help="Reactive unit ISC or option text."),
    active_option: str | None = typer.Option(None, "--active-option", help="Active option text."),
    reactive_option: str | None = typer.Option(None, "--reactive-option", help="Reactive option text."),
    active_sectorial: str | None = typer.Option(None, "--active-sectorial", help="Active sectorial text."),
    reactive_sectorial: str | None = typer.Option(
        None,
        "--reactive-sectorial",
        help="Reactive sectorial text.",
    ),
    active_weapon: str | None = typer.Option(None, "--active-weapon", help="Active weapon name."),
    reactive_weapon: str | None = typer.Option(None, "--reactive-weapon", help="Reactive weapon name."),
    active_weapon_mode: str | None = typer.Option(
        None,
        "--active-weapon-mode",
        help="Active weapon mode.",
    ),
    reactive_weapon_mode: str | None = typer.Option(
        None,
        "--reactive-weapon-mode",
        help="Reactive weapon mode.",
    ),
    distance: int = typer.Option(15, "--distance", help="Range in inches."),
    active_mod: int = typer.Option(0, "--active-mod", help="Extra active roll MOD before cap."),
    reactive_mod: int = typer.Option(0, "--reactive-mod", help="Extra reactive roll MOD before cap."),
    active_in_cover: bool = typer.Option(
        True,
        "--active-cover/--no-active-cover",
        help="Whether the active trooper is in partial cover against reactive attacks.",
    ),
    reactive_in_cover: bool = typer.Option(
        True,
        "--reactive-cover/--no-reactive-cover",
        help="Whether the reactive trooper is in partial cover against active attacks.",
    ),
    active_burst: int | None = typer.Option(None, "--active-burst", help="Override active Burst."),
    reactive_burst: int | None = typer.Option(1, "--reactive-burst", help="Override reactive Burst."),
    orders: int = typer.Option(1, "--orders", help="Repeat the same firefight this many times."),
) -> None:
    try:
        configured_raw_dir = _configured_json_dir(config, raw_dir)
        configured_parquet_dir = _configured_parquet_dir(config, parquet_dir)
        configured_output_dir = output_dir or default_weapon_analysis_dir(configured_raw_dir)
        summary = run_simulate_firefight(
            SimulateFirefightOptions(
                raw_dir=configured_raw_dir,
                parquet_dir=configured_parquet_dir,
                output_dir=configured_output_dir,
                active_unit=active_unit,
                reactive_unit=reactive_unit,
                active_option=active_option,
                reactive_option=reactive_option,
                active_sectorial=active_sectorial,
                reactive_sectorial=reactive_sectorial,
                active_weapon=active_weapon,
                reactive_weapon=reactive_weapon,
                active_weapon_mode=active_weapon_mode,
                reactive_weapon_mode=reactive_weapon_mode,
                distance=distance,
                active_mod=active_mod,
                reactive_mod=reactive_mod,
                active_in_cover=active_in_cover,
                reactive_in_cover=reactive_in_cover,
                active_burst=active_burst,
                reactive_burst=reactive_burst,
                orders=orders,
            )
        )
        if summary.ok:
            result = summary.result or {}
            metrics = result.get("result", {}) if isinstance(result, dict) else {}
            typer.echo(f"active_expected_wounds: {metrics.get('active_expected_wounds')}")
            typer.echo(f"reactive_expected_wounds: {metrics.get('reactive_expected_wounds')}")
            typer.echo(f"Wrote firefight result in {summary.output_dir}")
        else:
            typer.echo(f"Errors: {len(summary.errors)}", err=True)
            for error in summary.errors:
                typer.echo(f"  {error}", err=True)
        raise typer.Exit(0 if summary.ok else 1)
    except ValueError as exc:
        _fail(exc, code=2)


@app.command("refresh")
def refresh_command(
    config: Path = typer.Option(DEFAULT_CONFIG_PATH, "--config", help="JSON config file."),
    raw_dir: Path | None = typer.Option(
        None,
        "--raw-dir",
        help="Raw JSON folder. Defaults to json_output_dir in config.",
    ),
    parquet_dir: Path | None = typer.Option(
        None,
        "--parquet-dir",
        help="Parquet output folder. Defaults to parquet_output_dir in config.",
    ),
    game: str = typer.Option(DEFAULT_GAME, "--game", help="Game system. Only N5 is supported."),
    timeout: float = typer.Option(DEFAULT_TIMEOUT_SECONDS, "--timeout", help="Request timeout."),
    retries: int = typer.Option(DEFAULT_RETRIES, "--retries", help="Total attempts per request."),
    concurrency: int = typer.Option(DEFAULT_CONCURRENCY, "--concurrency", help="Unit download concurrency."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show intended work without writing."),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print raw JSON."),
    verbose: bool = typer.Option(False, "--verbose", help="Verbose logging."),
    no_fallback: bool = typer.Option(False, "--no-fallback", help="Do not merge fallback targets."),
) -> None:
    configure_logging(verbose)
    try:
        app_config = load_app_config(config)
        configured_raw_dir = raw_dir or app_config.json_output_dir
        configured_parquet_dir = parquet_dir or app_config.parquet_output_dir
        update_options = _update_options(
            raw_dir=configured_raw_dir,
            api_base_url=app_config.api_base_url,
            game=game,
            timeout=timeout,
            retries=retries,
            concurrency=concurrency,
            force=True,
            dry_run=dry_run,
            pretty=pretty,
            verbose=verbose,
            no_fallback=no_fallback,
        )
        parquet_options = BuildParquetOptions(
            raw_dir=configured_raw_dir,
            parquet_dir=configured_parquet_dir,
            game=game,
            merge_fallback=not no_fallback,
            dry_run=dry_run,
            known_swc_exceptions=app_config.known_swc_exceptions,
        )
        summary = run_refresh(RefreshOptions(update_options, parquet_options))
        _print_update_summary(summary.update)
        if summary.parquet is not None:
            for name, count in sorted(summary.parquet.table_row_counts.items()):
                typer.echo(f"{name}: {count}")
        raise typer.Exit(0 if summary.ok else 1)
    except InfinityArmyToolsError as exc:
        _fail(exc)
    except ValueError as exc:
        _fail(exc, code=2)


def main() -> None:
    app()
