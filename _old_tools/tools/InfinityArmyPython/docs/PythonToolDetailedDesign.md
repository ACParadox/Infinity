# Python Infinity Army Data Tool Detailed Design

## 1. Overview

This document translates `Docs/PythonToolSoftwareRequirements.md` into an implementation design for a Python project.

The tool has two layers:

1. Raw extraction layer:
   - Downloads Corvus Belli Infinity Army N5 API responses.
   - Stores exact or reserialized JSON under `resources/`.
   - Preserves the current `Infinity-Army-Tools` resource layout.

2. Analysis layer:
   - Reads the raw JSON cache.
   - Normalizes nested army data into tabular datasets.
   - Writes Parquet files optimized for pandas, DuckDB, Polars, and repeated analysis.

The raw JSON layer is the durable source cache. The Parquet layer is the analysis product.

## 2. Design Goals

The implementation should:

1. Keep network access isolated to a small API client.
2. Always send the required `Origin` header.
3. Preserve raw API data before transforming it.
4. Create one stable, typed Parquet file for analysis.
5. Use simple, testable Python modules.
6. Avoid porting JavaFX, Tabletop Simulator, army-code decoding, decal, and physical model catalogue features.
7. Make failures visible without corrupting existing output.

## 3. Source Inputs And Outputs

### 3.1 API Inputs

Metadata endpoint:

```text
GET https://api.corvusbelli.com/army/infinity/en/metadata
```

Unit endpoint:

```text
GET https://api.corvusbelli.com/army/units/en/{target_id}
```

Required headers for all requests:

```http
Origin: https://infinityuniverse.com
Referer: https://infinityuniverse.com/army/infinity
Accept: application/json
User-Agent: infinity-army-python-tool/{version}
```

### 3.2 Raw JSON Outputs

Default raw output directory:

```text
resources/
```

Files:

```text
resources/metadata_n5.json
resources/{target_id}.json
```

Example:

```text
resources/101.json
resources/102.json
resources/1001.json
```

### 3.3 Analysis Outputs

Default analysis output directory:

```text
data/parquet/
```

The tool writes one analysis Parquet file and a matching Excel workbook sidecar. All unit/profile/loadout rows for all factions and sectorials are stored in those files. Variable-length relationships are represented as compact JSON strings inside stable columns.

Required table output for version 1:

```text
data/parquet/unit_profiles.parquet
data/parquet/unit_profiles.xlsx
```

When `build-parquet` writes `unit_profiles.parquet`, it also writes `unit_profiles.xlsx` and removes stale `.parquet`/`.xlsx` files from the configured output directory so the directory contains a single current table export in both formats.

## 4. Package Layout

Proposed repository additions:

```text
pyproject.toml
src/
  infinity_army_tools_python/
    __init__.py
    __main__.py
    api.py
    cli.py
    config.py
    discovery.py
    errors.py
    json_io.py
    logging_config.py
    models.py
    normalize.py
    analysis.py
    fireteams.py
    parquet_io.py
    pipeline.py
    validation.py
tests/
  fixtures/
    metadata_n5_minimal.json
    units_101_minimal.json
  test_api.py
  test_cli.py
  test_discovery.py
  test_json_io.py
  test_fireteams.py
  test_normalize.py
  test_parquet_io.py
  test_pipeline.py
  test_validation.py
```

## 5. Runtime Dependencies

Recommended dependencies:

1. `httpx`
   - HTTP client with timeout support and async support.

2. `pandas`
   - Dataframe generation and Parquet writing.

3. `pyarrow`
   - Parquet engine and stable column types.

4. `typer`
   - CLI implementation.

5. `rich`
   - Optional. Cleaner CLI progress and tables.

Development dependencies:

1. `pytest`
2. `respx`
3. `pytest-cov`
4. `ruff`
5. `mypy`, optional for static checks.

Python version:

```text
Python >= 3.11
```

## 6. Core Concepts

### 6.1 Target

A target is any N5 faction or sectorial ID that can be passed to:

```text
/army/units/en/{target_id}
```

The API and current Java project call both vanilla factions and sectorials "factions" in some contexts. The Python tool should avoid ambiguous naming by using `Target` internally.

Fields:

```python
@dataclass(frozen=True)
class Target:
    id: int
    name: str
    parent_id: int | None
    slug: str | None = None
    discontinued: bool | None = None
    logo: str | None = None
    source: str = "metadata"
```

`source` values:

1. `metadata`
2. `fallback`
3. `manual`

### 6.2 Raw Payload

Raw payloads are Python dictionaries produced by `json.loads`.

The tool should preserve unknown keys. Validation must check shape but should not discard data.

### 6.3 Normalized Record

A normalized record is a flat dictionary ready to become a dataframe row. Every normalized row should include lineage columns where useful:

```text
game
target_id
target_name
source_file
api_version
```

For nested data, include stable IDs:

```text
unit_id
profile_group_id
profile_id
option_id
item_kind
item_id
item_order
```

### 6.4 Fireteam Chart Model

The Fireteam construction layer reads a sectorial unit payload's `fireteamChart` without mutating raw JSON. The parsed chart keeps:

1. Sectorial Fireteam type limits from `spec`, where large sentinel limits such as `DUO: 256` become unlimited.
2. Named Fireteam tables with allowed types (`DUO`, `HARIS`, `CORE`) and chart rows.
3. Chart row membership constraints: unit name, slug, minimum, maximum, comments, and required/starred status.
4. Wildcard rows, stored separately and appended to every regular table during validation.

Core data classes:

```python
@dataclass(frozen=True)
class FireteamMember:
    label: str
    unit_name: str | None = None
    unit_slug: str | None = None
    profile_name: str | None = None
    option_name: str | None = None
    unit_option_name: str | None = None
    skills: tuple[str, ...] = ()
    equipment: tuple[str, ...] = ()
    weapons: tuple[str, ...] = ()

@dataclass(frozen=True)
class SectorialFireteamChart:
    sectorial_id: int | None
    limits: Mapping[str, int | None]
    tables: tuple[FireteamTable, ...]
    wildcard_rules: tuple[FireteamUnitRule, ...]
```

`build_fireteam(...)` returns `FireteamBuildResult`. A successful result contains a `BuiltFireteam` with the Fireteam type, table name, members, member-to-chart-row matches, and same-unit or note/bracket bonus groups for later scoring. A failed result contains validation errors and does not silently coerce the roster.

## 7. CLI Design

CLI entry point:

```powershell
python -m infinity_army_tools_python
```

### 7.1 Commands

`update`

Downloads metadata and unit JSON files.

```powershell
python -m infinity_army_tools_python update --output-dir resources
```

Flow:

1. Download metadata.
2. Validate metadata.
3. Atomically write `metadata_n5.json`.
4. Discover targets from metadata.
5. Merge fallback targets if configured.
6. Download all unit JSON files.
7. Validate each unit payload.
8. Atomically write each `{target_id}.json`.
9. Print summary.

`update-metadata`

Downloads only metadata.

```powershell
python -m infinity_army_tools_python update-metadata
```

`update-units`

Downloads unit JSON files only.

```powershell
python -m infinity_army_tools_python update-units
```

Flow:

1. Load existing metadata from `resources/metadata_n5.json`.
2. Discover targets.
3. Download and write unit JSON.

If metadata is missing, fail with a helpful message unless `--download-metadata-if-missing` is supplied.

`validate`

Validates local raw JSON files.

```powershell
python -m infinity_army_tools_python validate --input-dir resources
```

`list-targets`

Prints target IDs and names.

```powershell
python -m infinity_army_tools_python list-targets
```

`build-parquet`

Builds the single analysis Parquet file and matching Excel workbook from the local JSON cache.

```powershell
python -m infinity_army_tools_python build-parquet --input-dir resources --output-dir data/parquet
```

Flow:

1. Load and validate metadata.
2. Load and validate unit JSON files.
3. Build the `unit_profiles` pandas dataframe.
4. Write `unit_profiles.parquet`.
5. Remove stale `.parquet` files from the output directory.

`score-fireteams`

Builds scored valid Fireteam recommendations from raw Fireteam charts plus `unit_profiles.parquet`.

```powershell
python -m infinity_army_tools_python score-fireteams --raw-dir resources --parquet-dir data/parquet --output-dir data/parquet
python -m infinity_army_tools_python score-fireteams --fireteam-score-weights-file fireteam_score_weights.json
```

Flow:

1. Load and validate metadata.
2. Load and validate unit JSON files.
3. Read `unit_profiles.parquet`.
4. Parse each sectorial's Fireteam chart, including Wildcards and type limits.
5. Generate bounded valid candidate Fireteams for each named table and type.
6. Score each valid Fireteam using `fireteam_score_weights`, optionally loaded from `fireteam_score_weights_path` in the main config or from `--fireteam-score-weights-file`.
7. Write `optimal_fireteams.parquet` and `optimal_fireteams.xlsx` to the output directory. By default the output directory is the configured Parquet folder, so the default project output is `_output/_units`.
8. Refresh `fireteam_score_best` in `unit_profiles.parquet` and `unit_profiles.xlsx` from the best scored Fireteam containing each exact unit option.

`refresh`

Convenience command that runs `update` then `build-parquet`.

```powershell
python -m infinity_army_tools_python refresh --raw-dir resources --parquet-dir data/parquet
```

### 7.2 Common Options

```text
--game N5
--output-dir PATH
--input-dir PATH
--raw-dir PATH
--parquet-dir PATH
--timeout SECONDS
--retries COUNT
--concurrency COUNT
--force
--dry-run
--pretty
--verbose
```

Default values:

```text
game = N5
raw_dir = resources
parquet_dir = data/parquet
timeout = 30
retries = 3
concurrency = 4
pretty = false
```

## 8. Module Design

### 8.1 `config.py`

Responsibilities:

1. Store endpoint constants.
2. Store required headers.
3. Store fallback target IDs.
4. Store default paths and settings.

Key constants:

```python
API_BASE_URL = "https://api.corvusbelli.com"
N5_METADATA_PATH = "/army/infinity/en/metadata"
UNIT_PATH_TEMPLATE = "/army/units/en/{target_id}"
ORIGIN = "https://infinityuniverse.com"
REFERER = "https://infinityuniverse.com/army/infinity"
DEFAULT_RAW_DIR = Path("resources")
DEFAULT_PARQUET_DIR = Path("data/parquet")
```

Fallback targets should be represented as dictionaries, not just integers, when names are known:

```python
FALLBACK_N5_TARGETS = [
    {"id": 101, "name": "PanOceania", "parent_id": 101},
    {"id": 102, "name": "Shock Army of Acontecimento", "parent_id": 101},
]
```

### 8.2 `app_config.py`

Responsibilities:

1. Load `infinity_army_tools_config.json`.
2. Validate `api_base_url`, `json_output_dir`, `parquet_output_dir`, `weapon_scoring_weights`, `fireteam_score_weights_path`, `fireteam_score_weights`, and `fireteam_category_caps`.
3. Resolve relative output directory values from the config file location.
4. Preserve absolute output directory values.
5. Merge partial weapon-scoring, Fireteam-score weight, and Fireteam category-cap overrides with defaults.
6. Resolve `fireteam_score_weights_path` relative to the main config file, load that separate JSON object, then apply inline `fireteam_score_weights` and `fireteam_category_caps` overrides on top. The separate file can be a flat weight object or a structured object with `fireteam_category_caps`, `primary_role_package_weights`, `fireteam_score_weights`, and `fireteam_efficiency_weights`.
7. Provide defaults when the config file is missing.

Default config shape:

```json
{
  "api_base_url": "https://api.corvusbelli.com",
  "json_output_dir": "resources",
  "parquet_output_dir": "data/parquet",
  "scoring_weights_path": "scoring_weights.json",
  "weapon_scoring_weights": {
    "state": 0.35,
    "state_cap": 1.0,
    "non_lethal": 0.15,
    "direct_template": 0.35,
    "impact_template": 0.15,
    "suppressive_fire_trait": 0.2,
    "intuitive_attack": 0.2,
    "speculative_attack": 0.25,
    "targetless": 0.15,
    "silent": 0.2,
    "disposable_1": -0.8,
    "disposable_2": -0.55,
    "disposable_3": -0.35,
    "non_reloadable": -0.35
  },
  "fireteam_score_weights_path": "fireteam_score_weights.json"
}
```

### 8.3 `errors.py`

Responsibilities:

1. Define domain-specific exceptions.
2. Avoid raising generic exceptions from pipeline code.

Exception types:

```python
class InfinityArmyToolsError(Exception): ...
class ApiError(InfinityArmyToolsError): ...
class ApiResponseError(ApiError): ...
class ValidationError(InfinityArmyToolsError): ...
class DiscoveryError(InfinityArmyToolsError): ...
class AtomicWriteError(InfinityArmyToolsError): ...
class NormalizationError(InfinityArmyToolsError): ...
```

### 8.4 `models.py`

Responsibilities:

1. Define dataclasses for internal control flow.
2. Avoid heavy schema modeling of every API object.

Recommended dataclasses:

```python
@dataclass(frozen=True)
class Target:
    id: int
    name: str
    parent_id: int | None
    slug: str | None = None
    discontinued: bool | None = None
    logo: str | None = None
    source: str = "metadata"

@dataclass(frozen=True)
class DownloadResult:
    target_id: int | None
    url: str
    output_path: Path
    ok: bool
    status_code: int | None = None
    error: str | None = None

@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

@dataclass(frozen=True)
class BuildManifest:
    game: str
    generated_at: datetime
    metadata_file: Path
    unit_file_count: int
    target_count: int
    api_versions: tuple[str, ...]
```

### 8.5 `api.py`

Responsibilities:

1. Build URLs.
2. Send required headers.
3. Fetch JSON.
4. Retry transient failures.

Suggested class:

```python
class InfinityArmyApiClient:
    def __init__(
        self,
        base_url: str = API_BASE_URL,
        timeout: float = 30.0,
        retries: int = 3,
        user_agent: str | None = None,
    ) -> None: ...

    def metadata_url(self) -> str: ...

    def units_url(self, target_id: int) -> str: ...

    def get_metadata(self) -> dict[str, Any]: ...

    def get_units(self, target_id: int) -> dict[str, Any]: ...
```

Async support is recommended for unit downloads:

```python
async def aget_units(self, target_id: int) -> dict[str, Any]: ...
```

Retry policy:

1. Retry on timeout and connection errors.
2. Retry on status codes `408`, `429`, `500`, `502`, `503`, `504`.
3. Do not retry on `400`, `401`, `403`, `404`, unless a future endpoint-specific need appears.
4. Use exponential backoff:

```text
sleep = min(30, 0.5 * 2 ** attempt) + random jitter
```

Header test must assert:

```python
request.headers["Origin"] == "https://infinityuniverse.com"
request.headers["Referer"] == "https://infinityuniverse.com/army/infinity"
```

### 8.6 `json_io.py`

Responsibilities:

1. Read JSON files.
2. Write JSON files atomically.
3. Preserve existing files on failure.

Functions:

```python
def read_json(path: Path) -> dict[str, Any]: ...

def write_json_atomic(
    path: Path,
    payload: Mapping[str, Any],
    *,
    pretty: bool = False,
) -> None: ...
```

Atomic write algorithm:

1. Ensure parent directory exists.
2. Create a temporary file in the same directory.
3. Serialize JSON to the temporary file.
4. Flush and close the temporary file.
5. Re-open and parse the temporary file to verify it is valid JSON.
6. Use `Path.replace(target)` to replace the destination.
7. Delete the temporary file on failure.

### 8.7 `validation.py`

Responsibilities:

1. Validate metadata payload shape.
2. Validate unit payload shape.
3. Return structured validation results.

Functions:

```python
def validate_metadata(payload: Mapping[str, Any]) -> ValidationResult: ...

def validate_unit_list(payload: Mapping[str, Any]) -> ValidationResult: ...

def require_valid(result: ValidationResult) -> None: ...
```

Metadata required keys:

```python
METADATA_REQUIRED_KEYS = {
    "factions",
    "ammunitions",
    "weapons",
    "skills",
    "equips",
    "hack",
    "martialArts",
    "metachemistry",
    "booty",
}
```

Unit required keys:

```python
UNIT_REQUIRED_KEYS = {"version", "units", "filters"}
```

Validation should be shallow. It should not reject payloads because Corvus Belli adds new keys.

### 8.8 `discovery.py`

Responsibilities:

1. Extract targets from metadata.
2. Merge fallback targets.
3. Deduplicate by target ID.
4. Sort targets by ID for deterministic output.

Functions:

```python
def targets_from_metadata(metadata: Mapping[str, Any]) -> list[Target]: ...

def fallback_targets() -> list[Target]: ...

def merge_targets(
    discovered: Iterable[Target],
    fallback: Iterable[Target],
    *,
    include_discontinued: bool = True,
) -> list[Target]: ...
```

Metadata target extraction:

```python
for item in metadata["factions"]:
    target = Target(
        id=int(item["id"]),
        name=str(item["name"]),
        parent_id=item.get("parent"),
        slug=item.get("slug"),
        discontinued=item.get("discontinued"),
        logo=item.get("logo"),
        source="metadata",
    )
```

Filtering:

1. Version 1 should include discontinued targets by default, because existing resources include discontinued sectorials.
2. Add `--exclude-discontinued` only if requested later.
3. Exclude CodeOne IDs unless `--game CodeOne` is later implemented.

### 8.9 `normalize.py`

Responsibilities:

1. Convert raw nested JSON payloads into flat records.
2. Keep lineage columns on every relevant table.
3. Preserve enough identifiers to join tables.
4. Avoid over-flattening every nested field into one giant row.

Main function:

```python
def normalize_all(
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
) -> dict[str, pd.DataFrame]: ...
```

Sub-functions:

```python
def normalize_factions(metadata: Mapping[str, Any]) -> list[dict[str, Any]]: ...

def normalize_metadata_items(metadata: Mapping[str, Any]) -> list[dict[str, Any]]: ...

def normalize_units(
    target: Target,
    payload: Mapping[str, Any],
) -> NormalizedUnitTables: ...
```

Recommended internal container:

```python
@dataclass
class NormalizedUnitTables:
    units: list[dict[str, Any]]
    profile_groups: list[dict[str, Any]]
    profiles: list[dict[str, Any]]
    options: list[dict[str, Any]]
    profile_items: list[dict[str, Any]]
    option_items: list[dict[str, Any]]
    orders: list[dict[str, Any]]
    unit_filter_items: list[dict[str, Any]]
```

Normalization should handle missing optional lists with empty lists.

Helper:

```python
def as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []
```

### 8.10 `analysis.py`

Responsibilities:

1. Build the derived `unit_profiles` dataframe from raw JSON after validation.
2. Produce one row per target/unit/profile/option loadout.
3. Preserve exact multi-valued relationships in JSON-string columns while keeping the dataframe schema stable.
4. Keep peripheral, fireteam, main-unit, and required-unit summaries explicit and testable.
5. Build the `unit_option_name` display string using the legacy `_WebScrapper` `describe_unit_option` style, including inherited profile skills that are useful for readable loadout identity.

The module should not perform HTTP calls or write files directly. It should return pandas dataframes or record lists to `parquet_io.py`.

Main functions:

```python
def build_analysis_tables(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    game: str = "N5",
) -> dict[str, pd.DataFrame]: ...
```

The analysis builder may use normalized table records internally, but its input contract should remain raw JSON plus target metadata so it can be tested without reading Parquet back from disk.

### 8.10A `fireteams.py`

Responsibilities:

1. Parse `fireteamChart.spec` and `fireteamChart.teams` from one sectorial payload into typed chart objects.
2. Ignore Reinforcement Fireteams while preserving regular named tables and Wildcard rows.
3. Convert profile/loadout rows into `FireteamMember` objects when callers start from `unit_profiles` style records.
4. Validate a requested Fireteam roster against size rules, sectorial type limits, table type access, row minima/maxima, required/starred rows, wildcard maxima, FTO option restrictions, and static ineligible-Trooper rules.
5. Build bounded scored Fireteam recommendations for each sectorial, named Fireteam table, and legal Fireteam type from raw chart data plus `unit_profiles` rows.
6. Return member-to-chart-row matches and bonus identity groups for Fireteam analysis and scoring.
7. Write `optimal_fireteams.parquet` plus `optimal_fireteams.xlsx` through a thin output wrapper.

The roster validation and recommendation generation functions are pure Python and do not require pandas. The output wrapper imports pandas only to build the export dataframe and writes via `parquet_io.write_parquet_atomic`. The module is intentionally separate from `analysis.py`: `analysis.py` records whether a profile has Fireteam access, while `fireteams.py` validates and scores concrete Fireteam rosters.

Main functions:

```python
def parse_sectorial_fireteam_chart(
    payload: Mapping[str, Any],
    *,
    sectorial_id: int | None = None,
) -> SectorialFireteamChart: ...

def fireteam_member_from_profile_row(
    row: Mapping[str, Any],
    *,
    label: str | None = None,
) -> FireteamMember: ...

def build_fireteam(
    chart: SectorialFireteamChart | Mapping[str, Any],
    *,
    fireteam_type: str,
    members: Sequence[FireteamMember | Mapping[str, Any]],
    table_name: str | None = None,
    existing_fireteams: Sequence[BuiltFireteam | Mapping[str, Any]] = (),
    sectorial_id: int | None = None,
) -> FireteamBuildResult: ...

def build_optimal_fireteams(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    unit_profiles,
    fireteam_score_weights: Mapping[str, float] | None = None,
    max_results_per_table_type: int = DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    max_candidates_per_rule: int = DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    max_candidate_pool: int = DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    max_combinations_per_table_type: int = DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
) -> list[dict[str, Any]]: ...

def build_optimal_fireteams_to_output(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    unit_profiles,
    output_dir: Path,
    fireteam_score_weights: Mapping[str, float] | None = None,
    max_results_per_table_type: int = DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    max_candidates_per_rule: int = DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    max_candidate_pool: int = DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    max_combinations_per_table_type: int = DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
) -> FireteamRecommendationOutputSummary: ...
```

Validation flow:

1. Normalize the requested Fireteam type and check `DUO`, `HARIS`, or `CORE` size.
2. Check the parsed sectorial type limit against already-created Fireteams. A missing `spec` limit is treated as unknown/unbounded; an explicit `0` means that type is unavailable.
3. Select the requested named table, or try every table that allows the requested Fireteam type when no table name is provided.
4. Append Wildcard rows to the selected table's rows and assign each member to one matching row. Matching prefers slugs when available and falls back to normalized chart/unit/profile/option names.
5. Enforce row maximums during assignment, then row minimums and required/starred-row constraints after assignment.
6. Enforce `FTO` and specific `FTO-N` restrictions against profile option display names.
7. Reject Peripherals, Peripheral Controllers, marker-state Troopers, Infiltration, Airborne Deployment skills, Suppressive Fire, Decoy State, Isolated State, and Null State.
8. Build bonus groups from same-unit names plus chart comment/bracket keywords, without applying final score weights in this module.

Recommendation scoring flow:

1. Group `unit_profiles` rows by sectorial display name.
2. For each chart table/type, collect high-value profile rows matching the table rows plus Wildcards. Matching uses slugs where available and falls back to normalized display names with singular/plural tolerance because exported `unit_profiles.parquet` intentionally omits raw unit IDs and slugs.
3. Generate bounded combinations with replacement, then reject rosters that exceed AVA, violate Fireteam validation, or ignore required/minimum chart rows. Defaults keep the normal export practical at two retained top results, four profile rows per chart row, an eight-profile table pool, and 500 candidate rosters per table/type; CLI options can raise those budgets for deeper searches.
4. Score valid Fireteams with `fireteam_score_weights`.
5. Keep the top recommendations per sectorial/table/type.
6. Run a coverage pass that seeds each listed table row and each Wildcard into a small pool with required/minimum table anchors. Coverage is checked against the retained top/protected recommendations, not against every discarded generated combination, so a listed unit or Wildcard is still emitted when it would otherwise be absent from the final output.

Scoring uses configurable `fireteam_score_weights` and `fireteam_category_caps`. Positive weights are grouped into capped categories (`structure_score`, `attack_score`, `range_score`, `support_score`, `mission_utility_score`, `command_score`, `defense_score`, `movement_support_score`, `role_package_score`, `direct_synergy_score`, and `efficiency_score`), then normalized by Fireteam size so a Haris or Core does not outrank an otherwise equivalent Duo simply because it can fit more models. Negative weights and expensive-team penalty reducers are applied after the positive category caps and are not member-count normalized. The scorer keeps the output as boolean advantage columns so the workbook remains inspectable. Internally, an advantage may carry a positive numeric magnitude before it is written as a boolean column; `cheap member` uses this to scale linearly by cost for members under 20 points, so lower-cost members contribute more score and sub-10-point members get stronger cheap-filler value.

When a Fireteam table allows both Core and Haris, a three-member recommendation is the same practical roster for both Fireteam types. The output merge pass collapses duplicate three-member Core/Haris rows by sectorial, table, and normalized roster, then emits the combined `fireteam type` value `core/haris`. Four- and five-member Core rows remain `core`. Cost-analysis score attachment expands `core/haris` rows back into both `fireteam_score_core` and `fireteam_score_haris`.

Representative score advantages:

```text
same speed
bad speed mismatch
FT Bonus Level 2
resilient FT Bonus Level 2
cheap member
4+ trooper Core
has_active_attack
has_reactive_attack
primary active piece
high-burst active piece
secondary active piece
elite active piece
primary ARO piece
midfield assault piece
primary midfield assault piece
budget midfield assault piece
weak midfield assault piece
short range assault piece
long range anchor
cheap support active attack
short range
medium range
long range
doctor/paramedic support
doctor support for elite VITA
engineer/gizmokit support
engineer support for TAG/REM
mission utility: 1 specialist
mission utility: 2 distinct specialist types
specialist attacker
support specialist
cheap utility specialist
redundant hackers
hacker in Fireteam without clear payoff
second hacker in Fireteam
redundant doctor/paramedic
redundant engineer/gizmokit
deployable defense
minelayer or mine dispenser
ARO plus deployable defense
duplicate premium weapon
TAG active piece
TAG plus engineer
TAG plus cheap sensor specialist fast REM
TAG plus cheap repeater specialist
TAG plus cheap order specialist
primary anchor plus cheap support
ARO anchor plus cheap defender
midfield anchor plus cheap sensor/vision specialist
FT Master plus bracket target
hacker present
hacker plus pitcher/repeater
tinbot bonus
TinBot protects hacker
Chain of Command
Counterintelligence
FT Master regularized order
cheap regularized order
LT duplicate
LT plus Chain of Command
LT plus NCO
vision control
cheap vision control
redundant vision control
duplicate same vision control type
vision control in static ARO plan
long-range active in midfield plan
expensive short-range filler in ARO team
100+ total points
2+ super expensive units
2+ 60-point TAGs
2+ 70-point TAGs
expensive team coherent plan
no primary plan
```

Active and reactive attack use explicit weapon families and role gates instead of removed precomputed unit-profile offensive score columns; strong weapons can qualify on TAGs, HI, STR models, or unusual profiles. Candidate-pool ranking also gives explicit active, ARO, high-burst, secondary active, range, and elite-trait value to rows whose precomputed tactical scores are missing, so strong loadouts are not pruned before Fireteam scoring. Primary active weapons are limited to Heavy Machine Gun, AP Heavy Machine Gun, Spitfire, AP Spitfire, Red Fury, HRMC, and Portable Autocannon families, with extra active score for high-burst weapons in those families. Sniper Rifle, Marksman Rifle, and Plasma Rifle families receive smaller secondary active-piece and range credit without qualifying as primary active attack by themselves. MULTI Rifles and Mk12s may contribute medium range coverage but do not qualify as primary active pieces. ARO weapons include non-disposable Feuerbach, Missile Launcher, Heavy Rocket Launcher, MULTI Sniper Rifle, Sniper Rifle, Viral Sniper Rifle, Plasma Sniper Rifle, and Portable Autocannon. Disposable weapons such as Panzerfaust do not qualify active attack, reactive attack, primary ARO, or long-range anchor roles by themselves. Ordinary Combi Rifles do not qualify as Fireteam attack-piece weapons by themselves. Eligible active and ARO weapon families then pass through anchor-quality gates: quality 2.0 or higher becomes a primary anchor, quality from 1.0 to below 2.0 becomes a budget anchor, and lower quality remains a weak anchor for output/debug visibility.

Midfield assault uses a separate quality gate. A candidate must have a medium- or short-range fighting tool plus a mission role, deployable defense, assault skill, forward role, or primary active weapon. Quality then scores medium-range weapons, short-range pressure, active weapon tier, specialist utility, deployable defense, assault modifiers such as Mimetism/Albedo/MSV/Marksmanship/Stealth, forward deployment or marker-state delivery, strong CC/templates, and credible point tier. Secondary-active-only pieces, expensive non-primary/non-deployable pieces, and long-range weapons without forward-role support are reduced. Quality 2.0 or higher becomes `primary midfield assault piece`; quality from 1.2 to below 2.0 becomes `budget midfield assault piece`; lower quality remains weak/debug-only. A full `midfield_assault` plan requires a primary midfield piece, while `budget_midfield_assault` requires a budget midfield piece plus direct support.

Short, medium, and long range are lower-weight coverage flags. A Nanopulser or direct template can satisfy short range, while mines, Drop Bears, Minelayer, and Mine Dispenser are scored through deployable-defense signals instead of being treated as equivalent to a short-range assault package. Discoballs and Discoballers are vision-control tools rather than deployable defense. Vision control is weighted above standalone hacker presence because it supports the whole Fireteam's movement and engagement plan, cheap vision-control specialists get an extra utility signal, Smoke plus MSV is scored through the narrower `smoke plus MSV attack` flag instead of a generic vision-synergy flag, ARO-focused Disco/Eclipse support receives a stronger penalty, duplicate same-type vision control receives a penalty instead of another bonus, and vision control without an active/specialist plan is reduced. A distinct long-range ARO piece added to a short/medium/midfield active plan receives `long-range ARO in active plan` as a plan-mismatch penalty. A long-range active gun dragged into a full midfield plan without being the primary midfield piece receives `long-range active in midfield plan`, with extra penalties for weak or non-elite long-range active pieces. Doctor/Paramedic and Engineer/GizmoKit are split between support presence and a stronger bonus when there is a supported elite VITA or STR/REM/TAG target. Duplicate support roles are penalized for Hackers, Doctor/Paramedic support, and Engineer/GizmoKit support so the optimizer does not pick repeated support profiles when a different cheap utility member would broaden the Fireteam. A generic Hacker no longer counts as cheap DZ defense by itself; it scores well in a Fireteam only when it also brings a good gun, Pitcher/FastPanda/deployable Repeater, a repeater-network or TinBot/Firewall plan, an attack role, or another direct plan-support job.

Repeated premium weapon families are penalized through `duplicate premium weapon`. The detector works on normalized non-disposable weapon families such as Heavy Machine Gun, Spitfire, Red Fury, Feuerbach, Sniper Rifle, Marksman Rifle, Plasma Rifle, Missile Launcher, Heavy Rocket Launcher, HRMC, and Portable Autocannon. ARO-piece weights are lower than primary high-burst active-piece weights, so a Feuerbach ARO plan is useful but should not usually outrank an equivalent Heavy Machine Gun active plan.

Support-efficiency scoring is plan-aware. A high-value anchor, TAG, elite active gunfighter, credible ARO piece, or budget anchor can earn support-shell score from cheap specialists, cheap Sensor/vision control, cheap Paramedics or Engineers, cheap Minelayer/deployable defense, cheap Decoy or command protection, cheap repeater/hacker utility, and cheap order support, with lower weights for budget anchors. Expensive support is penalized when it is paired with a cheap anchor or lacks an elite/apex target. TAG support must enable the TAG through real Engineer/GizmoKit support, cheap Sensor specialist REM support, cheap repeater/specialist REM support, cheap order utility, or non-competing mission utility; a fast REM active gunfighter, Mimetism REM active gunfighter, or other non-TAG high-burst active candidate is treated as a competing second attacker, not automatic support. Static ARO pieces paired with forward assault pieces, active anchors, or mobile/order-hungry specialists receive posture-conflict penalties unless the Fireteam has a clearer support plan.

Command and order-shell scoring is deliberately strict. The FT Master helper parses bracketed skill text such as `FT Master [Jackals]`, normalizes singular/plural forms, and checks for a matching irregular partner in the same Fireteam. A matching irregular partner receives `FT Master regularized order`; if it costs 10 points or less it also receives `cheap regularized order`. FT Master profiles receive stronger efficiency score when paired with bracket targets, and receive an opportunity-cost penalty when they lack one. A `command_shell` primary plan requires actual Lieutenant plus Decoy, actual Lieutenant plus Chain of Command protection, FT Master plus a bracket target, or a command piece plus two cheap defensive shell members. Standalone Chain of Command, Counterintelligence, Strategos, or NCO does not create a command-shell primary plan by itself.

After table scoring, recommendations from the same table and Fireteam size are compared for Fireteam Bonus Level 2 availability. If a legal same-size alternative can keep level 2 and a selected roster skips it, the row receives missing-expected-bonus penalties, with stronger penalties when elite anchors are involved.

Expensive teams receive plain cost penalties for 100+ total points and for two or more 50+ point members. Fireteams with two 60+ point TAGs receive an extra penalty, and two 70+ point TAGs receive a large extra penalty. `expensive team coherent plan` is an uncapped reducer, not a capped support bonus, and only applies when one of the normal cost penalties is active. The reducer requires an expensive member to be actively enabled by a TAG/major STR plan, elite attack support plan, double-threat plan, command anchor plan, hacking protection/network plan, or smoke/eclipse/discoball assault plan. The reducer does not erase the extra TAG-pair penalties, and does not trigger for two expensive attackers doing the same job in the same range band, unsupported expensive support pieces, generic Fireteam bonuses only, or expensive command pieces without a command/protection/support shell.

Disco Baller and Eclipse tools are treated as vision-control support, but receive a penalty when paired with a primary ARO plan that has no active attack or Eclipse close-assault reason to use that vision control. A direct-template fallback on the ARO piece does not remove this penalty or make the primary plan `midfield_assault`; `reactive_aro_anchor` takes precedence. `discoball plus gunfighter` requires an active attack plan; reactive-only ARO pieces no longer qualify for that synergy by themselves. Cheap DZ defense requires an actual defensive utility package; a low-cost long-range-only missile or sniper profile is a weak/budget ARO candidate rather than a DZ shell unless it also brings templates, deployables, Sensor, Decoy, repeater utility, or similar defensive value. Expensive short-range-only or FT-bonus-only members in ARO teams receive opportunity-cost penalties when they do not provide Minelayer/deployable defense, Sensor, Number 2, Doctor support, or another direct ARO support role.

Output columns start with:

```text
Sectorial name
fireteam table name
fireteam type
number of units in FT
FT score
FT Plan
FT unit 1
FT unit 2
FT unit 3
FT unit 4
FT unit 5
```

`FT Plan` is a single primary-purpose slug derived from the same helpers and advantage flags used for scoring. The classifier prioritizes `tag_support`, `reactive_aro_anchor`, `long_range_active_gunfighting`, `command_shell`, `midfield_assault`, `short_range_assault`, `specialist_attack_package`, `budget_long_range_active_gunfighting`, `budget_reactive_aro_anchor`, `budget_midfield_assault`, `cheap_dz_defense`, `mixed_active_reactive_anchor`, `double_threat_gunfighting`, and `utility_delivery_package`. Mixed active/reactive and double-threat plans are usually secondary; they become primary only when there are two distinct credible supported pieces, neither is redundant, and no cleaner single-purpose plan dominates. Low-coverage recommendations that match none of those purposes leave the column blank.

The remaining columns are the boolean advantage and penalty columns in `ADVANTAGE_COLUMNS`. Each `FT unit N` value keeps the exact option display name first, then appends a ` - ` suffix with unit-specific Fireteam contributions such as `specialist`, `primary active`, `deployable defense`, `order bonus`, or `FT Bonus`. Speed is intentionally omitted from per-unit suffixes because it is a whole-team compatibility signal. Suffix labels describe only what that specific unit contributes to the current Fireteam, not every flag that the Fireteam as a whole covers. The `cheap support` suffix is reserved for support members costing 15 points or less; higher-cost Tactical Awareness, NCO, Doctor, or similar support profiles use their specific order/support labels instead.

### 8.11 `parquet_io.py`

Responsibilities:

1. Enforce dataframe columns.
2. Convert Python records to pandas dataframes.
3. Write Parquet files atomically.
4. Write matching Excel sidecar files.
5. Read Parquet files for smoke tests.

Functions:

```python
def records_to_dataframe(
    records: Sequence[Mapping[str, Any]],
    columns: Sequence[str],
) -> pd.DataFrame: ...

def write_parquet_atomic(path: Path, df: pd.DataFrame) -> None: ...

def write_dataset(output_dir: Path, tables: Mapping[str, pd.DataFrame]) -> None: ...

def write_single_table_dataset(output_dir: Path, table_name: str, df: pd.DataFrame) -> None: ...
```

`write_single_table_dataset` removes stale `.parquet` and `.xlsx` files from the output directory before writing the current single-table export.

Parquet write settings:

```python
df.to_parquet(
    temp_path,
    engine="pyarrow",
    index=False,
    compression="zstd",
)
```

If `zstd` is unavailable, fall back to `snappy`.

Every successful Parquet table write also writes an Excel sidecar with the same stem, for example `unit_profiles.parquet` and `unit_profiles.xlsx`. Both outputs use the same rounded dataframe, so float values match between formats.

### 8.12 `pipeline.py`

Responsibilities:

1. Orchestrate commands.
2. Keep CLI thin.
3. Return result objects suitable for summaries and tests.

Functions:

```python
def update_raw_data(options: UpdateOptions) -> UpdateSummary: ...

def validate_raw_data(options: ValidateOptions) -> ValidationSummary: ...

def build_parquet(options: BuildParquetOptions) -> BuildParquetSummary: ...

def refresh(options: RefreshOptions) -> RefreshSummary: ...
```

Pipeline design:

```mermaid
flowchart TD
    Start["CLI"] --> UpdateRaw["update_raw_data"]
    UpdateRaw --> Metadata["Download and validate metadata"]
    Metadata --> Targets["Discover targets"]
    Targets --> Units["Download and validate units"]
    Units --> RawSummary["Raw update summary"]
    RawSummary --> BuildDecision{"Build parquet?"}
    BuildDecision -->|Yes| Analyze["Build unit_profiles dataframe"]
    Analyze --> Parquet["Write unit_profiles.parquet"]
    Parquet --> Done["Summary and exit code"]
    BuildDecision -->|No| Done
```

### 8.13 `cli.py`

Responsibilities:

1. Define Typer app and commands.
2. Translate command options to pipeline options.
3. Print summaries.
4. Set exit codes.

The CLI should not contain business logic beyond argument parsing.

## 9. Raw JSON Processing Design

### 9.1 Metadata Update

Algorithm:

1. Build metadata URL.
2. Fetch payload with required headers.
3. Validate payload.
4. Write to `metadata_n5.json` atomically.
5. Return target candidates from metadata.

Failure behavior:

1. If request fails, stop `update`.
2. If validation fails, stop `update`.
3. Existing metadata file remains unchanged.

### 9.2 Unit Update

Algorithm:

1. Discover targets from metadata.
2. Merge fallback targets.
3. For each target, fetch `/army/units/en/{target_id}`.
4. Validate payload.
5. Write to `{target_id}.json` atomically.
6. Continue after per-target failures.
7. Report all failures at the end.

Failure behavior:

1. Per-target request failures do not stop remaining downloads.
2. Per-target validation failures do not replace existing files.
3. Return exit code `1` if any target fails.

### 9.3 Raw File Compatibility

By default, JSON output should be compact and UTF-8 encoded.

Pretty output should be available for debugging:

```powershell
python -m infinity_army_tools_python update --pretty
```

The code should avoid sorting keys unless a future option asks for it, because preserving API ordering makes raw diffs easier to understand.

## 10. Parquet Normalization Design

### 10.1 Why Multiple Parquet Files

Infinity Army data is nested:

```text
target
  units
    profileGroups
      profiles
        skills, weapons, equipment, chars, includes, peripheral
      options
        skills, weapons, equipment, chars, includes, peripheral, orders
```

A single dataframe would duplicate parent data many times and would still contain nested columns. Multiple related tables provide cleaner analysis:

1. Filter units by faction, type, category, or availability.
2. Join options to weapons, skills, and equipment.
3. Compare sectorials without re-parsing JSON.
4. Build one-off wide dataframes when needed.

### 10.2 Table Schemas

#### `factions.parquet`

Source: `metadata_n5.json` `factions`

Columns:

```text
game: string
faction_id: int64
parent_id: int64 nullable
name: string
slug: string nullable
discontinued: bool nullable
logo: string nullable
is_vanilla: bool
```

`is_vanilla` is true when `faction_id == parent_id`.

#### `metadata_items.parquet`

Source: metadata lists such as `weapons`, `skills`, `equips`, `ammunitions`, `hack`, `martialArts`, `booty`, `metachemistry`

Columns:

```text
game: string
item_kind: string
item_id: int64 nullable
name: string nullable
abbr: string nullable
payload_json: string
```

`payload_json` stores the source item as compact JSON so unknown metadata fields remain available.

#### `units.parquet`

Source: every unit in every target file.

Columns:

```text
game: string
target_id: int64
target_name: string
api_version: string
unit_id: int64
id_army: int64 nullable
canonical: int64 nullable
isc: string nullable
isc_abbr: string nullable
name: string nullable
slug: string nullable
notes: string nullable
unit_factions_json: string
source_file: string
```

`unit_factions_json` stores the unit-level `factions` array, if present.

#### `profile_groups.parquet`

Source: unit `profileGroups`.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64
category_id: int64 nullable
isc: string nullable
notes: string nullable
source_file: string
```

#### `profiles.parquet`

Source: each profile inside each profile group.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64
profile_id: int64
name: string nullable
move_first: int64 nullable
move_second: int64 nullable
cc: int64 nullable
bs: int64 nullable
ph: int64 nullable
wip: int64 nullable
arm: int64 nullable
bts: int64 nullable
w: int64 nullable
s: int64 nullable
ava: int64 nullable
type_id: int64 nullable
is_structure: bool nullable
logo: string nullable
notes: string nullable
source_file: string
```

The API field `str` should become `is_structure` to avoid confusion with Python's `str`.

#### `options.parquet`

Source: each option under profile group `options`, plus unit-level `options` when present.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64 nullable
option_scope: string
option_id: int64
name: string nullable
points: int64 nullable
swc: string nullable
minis: int64 nullable
disabled: bool nullable
source_file: string
```

`option_scope` values:

1. `profile_group`
2. `unit`

`swc` remains string because API values include forms such as `"0.5"`.

#### `profile_items.parquet`

Source: profile-level item arrays.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64
profile_id: int64
item_kind: string
item_id: int64 nullable
item_order: int64 nullable
quantity: int64 nullable
extra_json: string nullable
payload_json: string
source_file: string
```

`item_kind` values:

```text
weapon
skill
equip
char
include
peripheral
```

For scalar arrays such as `chars`, `item_id` is the scalar value and `payload_json` is the scalar encoded as JSON.

#### `option_items.parquet`

Source: option-level item arrays.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64 nullable
option_scope: string
option_id: int64
item_kind: string
item_id: int64 nullable
item_order: int64 nullable
quantity: int64 nullable
extra_json: string nullable
payload_json: string
source_file: string
```

`item_kind` values:

```text
weapon
skill
equip
char
include
peripheral
```

#### `orders.parquet`

Source: option `orders`.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64 nullable
option_scope: string
option_id: int64
order_type: string
list_value: int64 nullable
total: int64 nullable
payload_json: string
source_file: string
```

#### `unit_filter_items.parquet`

Source: unit `filters`.

Columns:

```text
game: string
target_id: int64
unit_id: int64
filter_kind: string
filter_id: int64 nullable
payload_json: string
source_file: string
```

Observed filter kinds include:

```text
categories
skills
equip
chars
types
weapons
ammunition
```

#### `fireteams.parquet`

Source: target payload keys such as `fireteams` and `fireteamChart`.

Columns:

```text
game: string
target_id: int64
fireteam_id: int64 nullable
fireteam_name: string nullable
fireteam_kind: string nullable
unit_id: int64 nullable
profile_id: int64 nullable
option_id: int64 nullable
role: string nullable
minimum_count: int64 nullable
maximum_count: int64 nullable
counts_as_json: string nullable
wildcard: bool nullable
requirement_json: string nullable
payload_json: string
source_file: string
```

This table should preserve the source payload for every row. The initial implementation may store conservative rows with `payload_json` only where the exact shape is not yet known, then harden columns as fixtures are added.

#### `relations.parquet`

Source: unit payload keys such as `relations`, profile-level `peripheral`, option-level `peripheral`, `includes`, and any source fields that express required or linked purchases.

Columns:

```text
game: string
target_id: int64
unit_id: int64
profile_group_id: int64 nullable
profile_id: int64 nullable
option_scope: string nullable
option_id: int64 nullable
relation_kind: string
related_unit_id: int64 nullable
related_profile_id: int64 nullable
related_option_id: int64 nullable
related_item_id: int64 nullable
related_item_kind: string nullable
required: bool nullable
quantity: int64 nullable
owner: string nullable
payload_json: string
source_file: string
```

`relation_kind` should use stable values such as:

```text
peripheral
peripheral_weapon
include
required_unit
controller
pilot
servant
synchronized
counts_as
fireteam_requirement
unknown
```

When source semantics are ambiguous, use `relation_kind = "unknown"` and preserve the full source object in `payload_json` rather than inventing meaning.

#### `unit_profiles.parquet`

Source: derived directly from raw metadata plus all target unit JSON payloads.

Grain:

```text
one row per sectorial / profile_name / unit_option_name
```

Before expanding `profileGroups`, raw units are filtered to those whose `factions` list contains the current target/faction/sectorial ID. Units with an empty, missing, or mismatched `factions` list are ignored for that target. Exact duplicate unit objects in the filtered raw `units` array are removed by a canonical JSON key. This avoids duplicate rows from repeated API unit entries while preserving same-ID entries that differ in actual profile data.

The in-memory profile table may retain `unit_id` and `option_name` while attaching scores and de-duplicating source rows, but the exported `unit_profiles.parquet` and `unit_profiles.xlsx` omit both columns.

Required scalar columns:

```text
faction: string nullable
sectorial: string
profile_name: string nullable
unit_option_name: string
category: string nullable
type: string nullable
move_first: int64 nullable
move_second: int64 nullable
cc: int64 nullable
bs: int64 nullable
ph: int64 nullable
wip: int64 nullable
arm: int64 nullable
bts: int64 nullable
w: int64 nullable
s: int64 nullable
ava: int64 nullable
is_structure: bool nullable
points: int64 nullable
swc: string nullable
predicted_swc: float64
delta_prediction: float64
swc_heuristic_rules_json: string
known_swc_exception: bool
is_irregular: bool
is_impetuous: bool
is_peripheral: bool
has_cube: bool
is_hackable: bool
is_specialist: bool
fireteam_score_best: float64
Weapon Type: string
Deployed: bool
Hidden: bool
Mobile: bool
Vision Control: bool
Minelayer: bool
Leadership: string
Offense: string
Defense: string
ARO: string
```

Required compact multi-value columns:

```text
has_vision_control: string
skill_names_json: string
equipment_names_json: string
weapon_names_json: string
peripherals_json: string
fireteams_json: string
parent_unit: string
required_units_json: string
```

There are no ordered weapon slot columns. Direct weapons, skills, and equipment are exposed as readable name JSON only; the relationship JSON columns contain richer embedded unit summaries when needed. Item extras are included in display names with bracketed modifiers, such as `Mimetism [-3]`, `TinBot: Firewall [-3]`, or `Combi Rifle [+1B]`. The internal readable `option_name` uses the raw option name plus merged profile/option skill and equipment tags, including tags inherited from the profile. The exported readable `unit_option_name` uses the short option base plus inherited profile skill tags, option skill tags, equipment tags such as `Multispectral Visor L2`, and one or two main weapons, without `weapons =`. Deployable weapons are always appended to the option display even beyond the main-weapon limit; this covers Mines, CrazyKoalas, Dazers, Drop Bears, Armed Turrets, WildParrots or WilParrots, and FastPandas.

`swc` keeps the API's string shape after normalization: positive SWC bonuses such as `+1` become negative values such as `-1`, and placeholder `-` values become `0`. `predicted_swc` applies the same SWC heuristic used by cost analysis, `delta_prediction` is actual `swc` minus `predicted_swc`, and `swc_heuristic_rules_json` records the matched heuristic tags. `known_swc_exception` is computed from the configured `known_swc_exceptions` list. Each entry matches by partial option/profile display name; comma qualifiers named `Lieutenant` require the option to have a Lieutenant order or skill, and other comma qualifiers are matched against the option's displayed loadout text, including weapons, skills, and equipment. `Weapon Type` is one of `Premium Wpn`, `Good Wpn`, `Ok Wpn`, `Ok Sniper`, `Borderline Wpn`, or `Poor Weapon (any other weapon)`. `Deployed`, `Hidden`, `Mobile`, `Vision Control`, and `Minelayer` expose the broad SWC category flags. `Leadership`, `Offense`, `Defense`, and `ARO` are comma-separated spreadsheet helper summaries: Leadership uses compact labels such as `LT`, `CoC`, `NCO`, and `Tacaware`; Offense uses `MSV1`/`MSV2`/`MSV3` and only the explicit BS Attack traits `BS Attack [-3]`, `BS Attack [+1B]`, `BS Attack [+1SD]`, and `BS Attack [Continuous Damage]`; Defense uses labels such as `2+ Wounds`, `mim3`, `mim6`, Immunity variants, `Remote Presence`, and `No Wound Incapacitation`, with `2+ Wounds` added when the profile has at least 2 VITA or at least 2 STR; ARO uses `Neurocinetics`, `Total Reaction`, `Sapper`, and `BS Attack [+1SD]`. `is_peripheral` is true when another unit profile or option in the same payload grants the current profile/option as a peripheral. `parent_unit` is a JSON object for that granting profile/option, or for the highest-points profile/option in a same-time required relation when the current row is the lower-cost member; rows without a parent write JSON `null`. `has_cube` is calculated from Army Builder characteristic filters (`Cube`, `Cube 2.0`, and `No Cube`) rather than direct equipment rows. `is_structure = true` always overrides cube characteristics and writes `has_cube = false`. `No Cube` also takes precedence over positive cube characteristics. `is_hackable` is derived from the resolved profile type and is true for `HI`, `VH`, `REM`, and `TAG`. `is_specialist` is true when the merged profile/option skills include `Doctor`, `Engineer`, `Forward Observer`, `Hacker`, `Paramedic`, `Specialist Operative`, or `Chain of Command`, except `Chain of Command` with the `Non Specialist` extra.


`has_vision_control` is a compact JSON-string list for vision-control tools available to the merged profile/option loadout. It records `Smoke Grenades`, `Smoke Grenade Launcher`, `Eclipse Grenade`, `Eclipse Grenade Launcher`, and `White Noise`. White Noise is inferred from explicit White Noise text in skills, equipment, or weapons, and from Hacking Device Plus equipment or skill naming. Loadouts without any detected source write `[]`.










Column strategy:

1. Do not put one column per weapon or skill in `unit_profiles.parquet`.
2. Keep vision-control, weapon, skill, equipment, peripheral, fireteam, main-unit, and required-unit membership in compact JSON references.
3. Weapon variant keys should include ID plus mode/ammunition/properties when present, because metadata may contain multiple ways to represent the same display weapon name.
4. Skill variant keys should include ID plus `extra_json` or resolved extra names when available.
5. Notebook users can explode JSON columns into long form when they need joins or one-hot features, but the saved Parquet schema stays stable.

SWC handling:

- API values such as `0`, `0.5`, and `2` are preserved as strings.
- API values beginning with `+`, such as `+1`, are written as negative strings such as `-1`, because these options grant SWC back instead of costing SWC.

Weapon display name handling:

- `BS Attack: AP` and similar ammunition extras prefix non-deployable BS weapons in `weapon_names_json`, for example `AP Combi Rifle`; item-specific extras that are not used as an ammo prefix are included as bracketed display modifiers.
- `CC Attack: AP` and similar ammunition extras prefix CC weapons, for example `AP CC Weapon`.
- Deployable weapons such as mines are not prefixed.

Classification handling:

- Missing category values are written as `Others`.
- `0` -> `Others`
- `1` -> `Garrison Troops`
- `2` -> `Line Troops`
- `3` -> `Spec. Trained Troops`
- `4` -> `Veteran Troops`
- `5` -> `Elite Troops`
- `6` -> `Headquarters Troops`
- `7` -> `Mechanized Troops`
- `8` -> `Support Troops`
- `10` -> `Character`
- `11` -> `Mercenary Troops`
- `12` -> `Garrison Troops`

### 10.3 Notebook-Derived Views

The saved export remains a single `unit_profiles.parquet` file. Notebook or downstream users may derive long-form, summary, or one-hot views by exploding JSON columns such as `weapon_names_json`, `skill_names_json`, `fireteams_json`, `peripherals_json`, and `required_units_json`.

Derived views are intentionally not written by the default build command so the configured Parquet output folder remains a single-file handoff.

### 10.4 Firefight Simulation And Weapon Analysis Design

The fight simulator is split into two modules:

1. `firefight.py` contains pure rule math and has no pandas dependency.
2. `weapon_analysis.py` resolves Army metadata/unit profiles into simulator inputs and writes output artifacts.

The core simulator models one active side and one reactive side:

```text
WeaponProfile:
  weapon_id
  name
  mode
  burst
  damage
  ammunition
  saving
  saving_num
  properties
  range_bands

FighterProfile:
  name
  arm
  bts
  ph
  wounds
  is_structure
  cover_save_mod
  other_save_mod
  immunity_critical

SideInput:
  name
  action_type: attack | dodge | none
  burst
  special_dice
  success_value
  weapon
  profile
```

The exact enumerator:

1. Builds probability distributions for all d20 roll multisets.
2. Classifies each die as failure, success, or Critical according to final Success Value.
3. Resolves Face to Face cancellation or Normal Roll/direct-template interactions.
4. Converts uncancelled hits into Saving Roll wound distributions.
5. Aggregates marginal and joint distributions into calculator-style metrics.

`firefight.py` maintains a process-local hash table for completed exact firefights. Before enumerating dice or checking the raw roll-combination budget, `calculate_firefight` builds a SHA-256 key from the mechanics that can change a Face to Face result: action type, Burst, Special Dice, final Success Value, raw and kept roll counts, relevant profile durability/save fields, weapon damage/save/ammunition/properties, orders, max wound bucket, and named rule-version descriptors for Criticals, cancellation, Special Dice retention, direct templates, and Critical Saving Rolls. Display names are excluded from the key; cached results are copied back with the current active/reactive names. Weapon scoring fields, band scores, or other arbitrary analysis scores are never part of the firefight hash.

Saving Roll support uses Army metadata fields where possible:

- `damage` is treated as PS.
- `saving` drives ARM, BTS, ARM/2, BTS/2, ARM=0, BTS=0, PH modifiers, or ARM and BTS.
- `savingNum` drives repeated saves for DA/EXP-style profiles.
- T2 failed saves count as 2 Wounds, while the Critical extra save remains 1 Wound.
- Direct Template weapons do not roll to hit and can be opposed by a Dodge Normal Roll.

All-weapon unit-target scoring reads `metadata_n5.json` and `unit_profiles.parquet`, equips the matching weapon category stat block with each usable metadata weapon, runs active-turn and ARO simulations against representative targets from the top-level `targets` section in `scoring_weights.json`, and writes:

The implementation is split across the layered `combat_analysis` package: `models.py` owns schemas/constants, `core.py` owns shared combat mechanics, `profile_attributes.py` owns attribute weighting, `weapon_scores.py` owns generic and unit-band weapon scoring, the `*_roles.py` modules own focused role families and orchestration, and `output.py` owns serialization. `all_weapon_analysis.py` is a compatibility facade only. The dependency and output diagrams are maintained in [CombatAnalysisArchitecture.md](CombatAnalysisArchitecture.md).

```text
_output/weapon_analysis/all_weapons_scores.parquet
_output/weapon_analysis/raw_simulations/all_weapon_analysis.parquet
```

The score command computes detailed per-target simulations once, optionally writes them as the raw sidecar, then groups them before writing the score file. The score file includes one row per `weapon_name`. When metadata provides multiple modes for the same weapon, every mode is simulated against every target, and the best-scoring mode's metrics are kept for that weapon-target pair before target aggregation. After the baseline rows are scaled and summarized, the scorer selects the baseline top 25 weapons by `active_overall_score`, the baseline top 20 weapons by `aro_overall_score`, plus disposable weapons, filters out direct-template weapons, close-combat weapons, `Grenades`, and `E/M Grenades`, and reruns that selected set with one extra Special Die on the scored side. Those generated rows are named `Weapon Name [+1SD]` and then normalized together with the baseline rows. All-weapon simulations intentionally strip unit/profile skills, equipment traits, Fireteam access, and Fireteam Special Dice from category stat-block shooters and targets; this keeps the table focused on weapon behavior against stat lines rather than profile packages. Target identity values become compact `target_*_json` lists, including configured target IDs, target numeric stats become `target_average_*` columns, and active/ARO result metrics are averaged across targets. Wound distributions are capped at the target's effective VITA/STR capacity before expected wounds and wounds-per-order are derived, so extra wounds beyond incapacitating the target do not score as useful damage. The final 1-10 score columns are scaled from the aggregated raw scores, rounded to the nearest `0.5`, and written immediately after `weapon_name` as active short range, active medium range, active long range, active best range, active overall, then ARO short range, ARO medium range, ARO long range, ARO best range, and ARO overall. Short range uses 8 inches and direct-template weapons, Zone of Control weapons without explicit range bands also use 8 inches, CC-only weapon modes use range 0 and report `range_0`, medium range uses the better of 16 or 24 inches, and long range uses 32 inches. The summary score file omits raw mode/debug columns such as `weapon_mode`, `weapon_display_name`, `main_unit`, `main_profile_source`, `main_traits_json`, `main_can_fireteam`, `target_fireteam_rate`, `target_structure_rate`, `special_dice_assumed`, `special_dice_fallback_used`, reset/comms flags, disposable and trait bonus columns, and weapon-category JSON helper columns. It excludes repeaters, smoke/eclipse/discoballer effects, targetless/deployable weapons, D-Charges, and similar non-gunfighting entries. The Excel sidecar writes non-CC rows to `All Weapons` and writes close-combat rows to a separate `CC Weapons` sheet ranked by active overall score, then ARO overall score.

Hacking programs are converted from the metadata `hack` table into weapon-like profiles for unit weapon-band scoring and lower-level compatibility helpers, but they are excluded from `all_weapons_scores`. Carbonite, Oblivion, Spotlight, Total Control, Trinity, and any equivalent attack-capable metadata programs carry `Hacking Program`, `Comms Attack`, target-class, device-access, state, ammunition, Burst, Damage/PS, and attack-MOD properties. If metadata lacks the `hack` table, a small default program list is used for tests and older caches. A unit profile receives only the programs allowed by its Hacking Device, Hacking Device Plus, Killer Hacking Device, EVO Hacking Device, or explicit upgrade/program text. Hacking rolls use WIP instead of BS, ignore cover and visual MODs, do not receive Fireteam Special Dice, and resolve saves against BTS or BTS/2 according to the program ammunition. Active hacking is opposed by Reset by default; when the target has a Killer Hacking Device and the attacker is a hacker, the target answers with Trinity. Program target filters are enforced before scenario creation, so Trinity only scores into hackers, Total Control only scores into TAGs, Carbonite/Oblivion score into hackable classes or hackers, and Spotlight can score broadly. Dedicated hacking EV, repeater risk, and marginal hacking-feature analysis live in `hacking_weight.py` and `hacking_weight_config.json`.

Target selection comes from the top-level `targets` array in `scoring_weights.json`. Each target has an `id`, display `label`, optional representative `weapon`, stat block, and base weight. `score-all-weapons` and `score-unit-weapon-bands` receive this same configured target pool, and the target's representative weapon is used when that target returns fire. Weapon categories can define target-weight multipliers that apply generally, only to active-turn scoring, or only to ARO scoring. The checked-in config uses target IDs as multiplier keys; the scorer also recognizes target labels, stat-block labels, troop type, and broad tags such as `hackable`, `hacker`, `structure`, `multi_wound`, `arm 4 plus`, `arm 6 plus`, and `heavy armor` for lower-level experiments. Matching multipliers are multiplied into the target base weight. Active-turn target multipliers are treated as a complete configured active target distribution for that category: configured targets without a matching active key receive active weight `0`, which lets close-range/close-combat categories score only into `CC` and other specialized weapon categories focus on their relevant targets. All-weapon detailed rows write `target_id`, `target_weight`, `target_weight_active`, and `target_weight_aro`; all-weapon summary rows use those weights when averaging target metrics and raw scores, and write `target_ids_json`, `target_weights_json`, `active_target_weight_total`, and `aro_target_weight_total`. Unit weapon-band candidates use active target weights for their target-average metrics and include target IDs in `target_weights_json`. Focused lower-level simulation helpers may still receive explicit ad hoc targets for tests and experiments, but the checked-in batch scoring config does not use run-level `target_specs`.

Shared `all_weapon_scores.scoring_weights` controls the raw score blend and range-band weighting used by both batch scorers. Shared `weapon_scoring_weights` controls only static weapon adjustments: state-causing effects, non-lethal effects, direct templates, impact templates, built-in weapon traits (`suppressive_fire_trait`, `intuitive_attack`, `speculative_attack`, `targetless`, and `silent`), disposable and non-reloadable penalties, and optional dynamic `trait:<property name>` or `ammo:<ammunition name>` adjustments after case/spacing normalization. In addition to that static trait adjustment, `score-all-weapons` creates ARO-only `Weapon Name [suppressive]` rows for weapons with the Suppressive Fire trait. Those rows use the Suppressive Fire profile (B3, 8/16/24 inch MODs of 0/0/-3), apply the -3 enemy Face-to-Face MOD inside 24 inches, leave active score columns empty, and never receive Fireteam `+1SD` variants.


Weapon categories are configured in `scoring_weights.json` as ordered exact weapon `name`/direct-template/impact-template matchers. The first matching category is the primary category, while all matching categories are retained in JSON output columns. Exact `name` entries are normalized for case and spacing, then compared to the weapon's exact metadata name rather than treated as partial text patterns. Category names must be unique across the configuration. Categories provide representative shooter stat blocks and can also provide target-weight multipliers; they do not define representative target weapons, because target weapons come from the top-level `targets` array. `score-all-weapons` uses the matching category stat block as the shooter profile when the shared setting is enabled and does not accept `all_weapon_scores.main_spec`. `score-unit-weapon-bands` follows the shared `all_weapon_scores.use_category_stat_blocks` setting so the mechanics use the representative profile while output identity still belongs to the real unit option. If no exact category name matches a scored weapon, the scorer assigns the configured `ok` category instead of emitting a synthetic `uncategorized` category. The default category set includes `long-range`, `long-range-aro`, `premium-aro`, `close-combat`, `premium-mid-range`, `sniper`, `pistols`, and `good`; the default `anti_armor_active` category biases AP Spitfire and MULTI Red Fury-style active scoring toward configured target IDs.

Unit weapon-band scoring reads `metadata_n5.json` and `unit_profiles.parquet`, resolves each unit profile/option's usable direct weapons and available hacking programs, runs active-turn Face-to-Face simulations against configured representative targets at representative 8, 16, 24, 32, 40, 48, and 96 inch bands, and writes:

```text
_output/weapon_analysis/unit_weapons_band_score_all.parquet
```

The band score file has one row per unit profile/option. For each range band it keeps the best weapon name, score from 1-10, win/loss probabilities, wounds per order, opponent wounds per order, and failure probability. It intentionally omits the bulky per-band `weapon_band_stats_*_json` debug payloads from the public Parquet/Excel output. It remains a standalone weapon-analysis output and is not joined into `unit_profiles.parquet`. All simulator paths apply X-Visor to negative range MODs by improving them by 3.

Simulation role scoring reads the same metadata, `unit_profiles.parquet`, configured targets, weapon categories, and current `all_weapons_scores.parquet` when present. It de-duplicates equivalent profile/options before running combat mechanics, then writes one row per unique profile/option for Long Range Gunfighter, Armor Killer, Hacker, Killer Hacker, Specialist, Engineer/GizmoKit, Doctor/Paramedic, MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, Guided Attack, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template:

```text
_output/weapon_analysis/simulation_scores.parquet
```

After writing the detailed Parquet rows, the simulation pipeline pivots applicable `role_score` values back onto `unit_profiles.parquet` and `unit_profiles.xlsx` as one nullable score column per `simulation_role_label`. Long Range Gunfighter, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template use true 0-10 min-max normalization within each role, so valid combat candidates can appear as `0`. Not-applicable rows remain empty in the unit-profile outputs.

Profile weapon-combat roles run to a configurable maximum kill horizon, default three orders. Terminal wound states are absorbing: once either combatant reaches its effective VITA/STR limit, later orders and return-fire wounds are not charged. NWI adds one effective wound, Dogged adds a configurable probabilistic wound, and the firefight wound bucket expands beyond three for profiles that need it. The output records `expected_orders_spent`; wounds per order use that expected cost, and the configured probability component uses target kill probability. The first exchange is evaluated separately so Hidden Deployment never removes cover in active-turn attacks and removes it for reactive attacks at the configured probability, default `1.0`, while Camouflaged State alone does not remove cover and Surprise Attack applies its opponent MOD only to the first Face-to-Face exchange. Nanoscreen prevents Hidden Deployment cover removal; Nanoscreen and Sapper force the profile's own cover. Configurable Active/ARO wrong-facing branches replace only the opening attack with PH Dodge and are suppressed by 360 Visor, Camouflage, or Impersonation. Triangulated Fire is selected for a configurable fraction of valid active-turn uses, default `0.5`.

Before evaluating the long/medium/short Active and ARO role scenarios, `combat_rules.fight_interaction_variants` expands the scored profile into weighted opponent-counter branches. It models MSV reductions to Mimetism, Warhorse versus BS Attack -3, Combat Instinct/MSV3 versus Surprise Attack -3, and Albedo -3/-6 versus MSV or Marksmanship. Active and ARO keys are independent. Mutually exclusive alternatives are validated to total at most one, actual opponent traits suppress the corresponding synthetic branch, and branch weights are folded into the normal target/cover scenario weights. Profile-attribute fights enable the same expansion; generic all-weapon and unit-band candidate generation leaves it disabled to keep those outputs role-neutral.

E/M effectiveness is an independent branch enabled for every fight simulation. `WeaponProfile.is_em` recognizes E/M ammunition and E/M weapon names. The target receives effective Isolated immunity at the configured probability, default `1/12` Active and `1/10` ARO; real Warhorse or `Immunity [Isolated]` makes the immunity deterministic. `FighterProfile.immunity_isolated` suppresses all E/M save groups. The Face-to-Face result remains valid, while `weapon_effect_probability` removes state, template, and positive weapon-trait score in the no-effect branch without removing disposable penalties.

Rows that represent paired numeric Transmutation/Transformation states are blended after all normal and derived role scores are available. The primary grouping uses the same sectorial option and displayed loadout label; numeric Escape System rows can also pair with same-option Operator rows when they share a unit-name token. The numeric value is treated as the amount of VITA/STR spent in the stronger state. A 3 VITA/STR row with `Transmutation [2]` therefore receives `2/3` of the stronger-state role score and `1/3` of the weaker-state role score. Nonnumeric state swaps such as `Transmutation [Auto]`, `Transmutation [Hatching]`, and `Transmutation [WIP]` are left as independent profiles.

Each weapon-combat role reads its result blend from `scoring_weights.json` under `simulation_scores.role_weights.<role_key>`, constrains its legal category and range surface, then chooses the best legal profile weapon using `all_weapons_scores` range/turn columns when available and raw simulated score as a fallback. Armor Killer is an active-turn custom role that matches weapons in the configured `anti_armor_active` category plus AP, K1, and E/M ammunition weapons, excludes close-combat weapons, and gives target weight only to TAG and HI targets. Direct Template is a reactive role that matches only weapons in the configured `direct_template_trade` category. Hacker and Killer Hacker roles use `hacking_weight.py` with the profile's WIP, BTS, VITA/STR, skills, equipment, and actual Hacking Device/Killer Hacking Device program access; Dogged uses `hacking_weight_config.resilience.dogged_extra_wounds`, default `0.5`, as fractional durability against incoming hacking damage. Specialist, Engineer/GizmoKit, and Doctor/Paramedic roles use `specialist_weight.py` with the profile's WIP, MOV, PH, BS, ARM, BTS, VITA/STR, silhouette, specialist/support type, marker/deployment skills, mobility skills, hacking exposure, weapon response context, and Fireteam access, and write `role_specialist_*` diagnostic columns. Dogged uses `specialist_weight_config.resilience.dogged_extra_wounds`, default `0.5`, as temporary fractional durability and keeps the configured Dogged arrival-quality penalty. Engineer/GizmoKit and Doctor/Paramedic rows are gated to their matching support type and use `support_target` as their role band. MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack are derived profile-loadout roles that bypass combat normalization and read their scoring table from `scoring_weights.json` `simulation_scores.role_weights`: default MSV scores are MSV1 5, MSV2 8, and MSV3 1; default Albedo scores are -3 4 and -6 10; the hacking-access and utility roles default to binary score 10/0. DZ Defender adds configured defensive deployment components and clamps the score at the configured cap. Hidden Deployment is not a DZ Defender scoring component by default. Midfield Defender first requires forward-positioning access from Forward Deployment [4"], Forward Deployment [8"], Infiltration, or Strategic Deployment; Hidden Deployment alone does not satisfy that gate. It then adds capped access, board-control payload, concealment/durability, and deterrence subtotals and clamps the final score to the configured role cap. Midfield Ambusher first requires midfield or airborne access from Forward Deployment [4"], Forward Deployment [8"], Infiltration, Strategic Deployment, Parachutist, or Combat Jump; Hidden Deployment alone does not satisfy that gate. It then adds capped access plus surprise/concealment subtotals, treating Parachutist and Combat Jump as one bucket, and clamps the final score to the configured role cap. Fast Alpha Striker adds capped deployment/insertion score to capped movement-to-enemy-DZ score. It uses configurable DZ edges, starting positions, safe-route multiplier, MOV, Climbing Plus, Super-Jump, Dodge movement bonuses, PH-adjusted Combat Jump/Infiltration values, and Combat Jump/Parachutist order tax. DZ Alpha Striker first requires a valid enemy-DZ insertion method: Impersonation, Parachutist with an enemy-DZ/deployment-zone variant, Combat Jump with effective PH at least 13, or Infiltration with effective PH at least 13. Effective PH uses skill overrides such as `Infiltration [PH=18]` or `Combat Jump [PH=14]` before falling back to the profile PH. The role adds capped insertion and reliability subtotals, with reliability coming from Camouflage, Hidden Deployment, Impersonation, Killer Hacking Device or Cybermask access, and Stealth, then clamps the total to the configured role cap. Network Projector scores Repeater, Deployable Repeater, FastPanda, and Pitcher as separate projection methods and records each method's base/modifier/capped score in `role_derived_score_breakdown_json`; it takes the best method, then adds a capped secondary bonus for additional Repeater-like tools, Hacker/Killer Hacker access, or Minelayer with Deployable Repeater, and clamps the final role score to 10. Combat Instinct Hacker scores 10 only for a Hacker or Killer Hacker profile with Combat Instinct and 0 otherwise. HD+/White Noise scores 10 only for Hacking Device Plus or explicit White Noise access and 0 otherwise. Cheap Order converts Regular, Impetuous, Tactical Awareness, NCO, and TA/NCO Fireteam synergy into effective order value, then divides profile points by that value and scores points per effective order from 7 points/order = 10 to 30 points/order = 0. Bonus Orders Spender scores the best available extra-order outlet, defaulting to Mine Dispenser 10, long-range Speculative Fire weapon 9, perimeter weapon/CrazyKoala/MadTrap/Drop Bears 7, mines/offensive deployables 6, Deployable Repeater/FastPanda/Pitcher 5, Doctor/Paramedic/Engineer/GizmoKit 2, short-range Speculative Fire weapon/grenades 2, Sensor 2, and Deactivator 1. Lieutenant adds capped command, cost/SWC efficiency, and safety subtotals from WIP, Strategos/Inspiring Leadership, Lieutenant +1 Order, Lieutenant +1 Command Token, points, SWC rebate/surcharge versus equivalent non-LT loadouts, cheap same-loadout non-LT shells, same-sectorial same-WIP LT ambiguity, wounds/NWI, Camouflage, Holomask/Holoprojector, ARM, Mimetism, and Decoy. Chain of Command adds capped cost, safety, and identity/opportunity-cost subtotals from point cost, identical same-sectorial non-CoC profiles, wounds/NWI, Camouflage, Holomask/Holoprojector, ARM, Mimetism, and Decoy. Lieutenant Decoy scores non-LT profiles that match a same-sectorial LT loadout; Loss of LT Resist adds capped Warhorse, Tactical Awareness, Impetuous, and Irregular resilience; FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack are binary 10/0 profile-loadout roles. Holoprojector and Holoecho use a configurable first-incoming-attack projection check, default `1/6`, then the rest of the exchange proceeds normally. Specialist objective-run ARO response checks cap active response roll count with `specialist_weight_config.simulation.max_active_response_rolls`, so the mission-role heuristic does not spend full weapon-score enumeration time on high-burst side calculations. This keeps Fireteam `+1SD`, Total Reaction, Neurocinetics, and suppressive-fire ARO selection aligned with the weapon score table while still scoring the actual unit profile's stats, skills, equipment, and fireteam access.

Fireteam Glue is a derived utility role. It reads each row's `fireteams_json`, requires at least one Fireteam entry, chooses the single best type component from required normal table membership, wildcard glue, or bracketed Fireteam keywords, then adds a capped low-cost component before applying the final configured cap.

Repeater role checks count TinBot Repeater entries such as `TinBot (Repeater)`, while TinBot Firewall entries stay on the firewall/protection path.
TinBot Support reads TinBot Firewall equipment modifiers and scores `Firewall -3` as 4 and `Firewall -6` as 10 by default.

Smoke/eclipse order-weight scoring is a deterministic utility analysis that writes:

```text
_output/weapon_analysis/smoke_eclipse_order_weights.parquet
_output/weapon_analysis/smoke_eclipse_order_weights.xlsx
```

The simulator estimates the expected orders needed to land two valid smoke/eclipse placements at 8, 16, 24, and 32 inches for Eclipse Grenades, Disco Baller, Smoke Grenades, and Smoke Grenade Launcher. It uses the weapon's BS or PH roll attribute, credits a 4-inch move inside non-Triangulated attack orders, optionally buys 8-inch move-only orders before attacking when that lowers expected total orders, and models Burst and Special Dice as the probability distribution of zero, one, or two placements per order. Triangulated Fire is modeled as a Long Skill with no move before the attack and no positive or negative range MODs, while still requiring the target point to be inside the weapon's maximum range. X-Visor removes negative range MODs in this order-cost model. The workbook includes `Feature Weights`, `Scenario Summary`, `Range Detail`, and `Assumptions` sheets; feature weights are additive 0-10 values normalized from mean order savings versus the BS/PH 11 baseline.

#### Efficient Unit Weapon-Band Scoring Design

The current `score-unit-weapon-bands` implementation is correct but too monolithic for full-data reruns. It resolves every unit row, every usable weapon, every representative range band, and every configured target inside one in-memory loop, then scales scores and pivots the best weapon per band only after all simulations are finished. On the current dataset shape this creates roughly 53,000 unit/weapon/band candidates and then multiplies those candidates by the configured target pool. A timeout loses all in-memory progress, and the final Parquet file is not refreshed until the last scenario completes.

A more efficient design should split the command into four explicit stages while keeping the final `unit_weapons_band_score_all.parquet` schema unchanged:

1. Candidate materialization.
   Build a narrow `unit_weapon_band_candidates` table before running any firefights. Each row represents one unit profile/option, one usable weapon/mode, and one range band. It contains output identity columns, weapon rule stats, range-band values, X-Visor-adjusted range MOD, and a deterministic `candidate_key`. This stage is cheap and should log candidate counts, unique unit count, weapon count, and estimated target-scenario count before simulation starts.

2. Scenario-key expansion and deduplication.
   Expand each candidate against the configured target set into target-specific scenario specs, then compute a mechanics-only `scenario_key` before execution. The key should be derived from the same data as `firefight_hash_key`: final Success Values after cover, visual MODs, range MODs, X-Visor, Burst, Special Dice, action type, save/durability profile, weapon damage/save/ammunition/properties, orders, max bucket, and explicit rule-version descriptors. It must not include unit display names, sectorial names, candidate scores, raw scores, range-band score weights, or any arbitrary scoring value. Group by `scenario_key` and execute each unique scenario once.

3. Persistent scenario-result cache.
   Write completed target-specific scenario metrics to a resumable cache under `_output/weapon_analysis/cache`, for example `unit_weapon_band_scenarios.parquet`. Cache rows should include `scenario_key`, `engine_version`, `orders`, `max_bucket`, `calculation_mode` (`exact` or `fallback`), target metric columns, and wound-distribution JSON. The command should read this cache first, skip already-completed keys, append new chunks atomically, and compact duplicate keys at the end. This makes interrupted runs resumable and allows later unit-profile reruns to reuse unchanged mechanics.

4. Aggregation and final write.
   Join candidate rows to cached scenario metrics, average the four target metrics per candidate, compute `raw_score`, scale scores globally per range band, then select the best candidate per `(sectorial_id, unit_id, profile_id, option_id, range_band)`. Finally pivot to the existing wide output columns and write `unit_weapons_band_score_all.parquet` plus the Excel sidecar atomically. Because scoring weights only affect `raw_score` and final scaling, changing run `scoring_weights` or static `weapon_scoring_weights` should not invalidate the mechanics cache; it should only rerun aggregation and output writing.

The command should expose execution controls for this staged design:

- `--resume/--no-resume`: default to resume from the persistent scenario cache.
- `--force`: clear the unit-band scenario cache and recompute all mechanics.
- `--chunk-size`: number of unique scenario keys to execute before flushing a cache chunk.
- `--max-workers`: optional parallel scenario workers. Workers should write partitioned cache chunks and let the parent process merge them, rather than sharing mutable process-local caches.
- `--calculation-mode exact|fallback|auto`: `auto` keeps the current exact-combination budget behavior, `fallback` forces the fast independent normal-roll approximation, and `exact` fails fast when a scenario exceeds the budget.
- `--dry-run-plan`: materialize counts and cache-hit estimates without executing scenarios.

The staged pipeline should also avoid repeated expensive setup:

- Resolve metadata weapon profiles once and pass the catalog through every stage.
- Resolve configured target combatants once and store their target-side mechanics payloads.
- Resolve each unit profile/option combatant once per unique mechanics signature, then fan it out to duplicated faction/sectorial output rows.
- Precompute range-band contexts per weapon profile, including the X-Visor-adjusted MOD for display and the final MOD used by `success_value`.
- Keep process-local `SAFE_CALCULATE_CACHE` and `firefight.py` caches as a second-level optimization, but do not rely on them for command-level resumability.

Correctness checks for the efficient design:

- A small fixture run must produce byte-equivalent or value-equivalent final band-score rows compared with the current implementation, after normal numeric rounding.
- A run interrupted after a few scenario chunks must resume without recomputing cached `scenario_key` rows and must produce the same final output as a fresh run.
- Re-running with different run `scoring_weights` or static `weapon_scoring_weights` must not invalidate or rewrite the mechanics cache, but must update raw scores, scaled scores, and best weapons in the standalone band-score output.
- Cache keys must change when rule-version descriptors, orders, max bucket, calculation mode, or weapon/profile mechanics change.
- Cache keys must stay stable when only display names, sectorial identity, output folder, or scoring weights change.
- Performance tests should cover a full-size synthetic candidate table with heavy duplication and assert that scenario execution count equals the number of unique `scenario_key` values, not `candidate_count * target_count`.

The batch scorers cache scenario results by the same mechanics hash used by exact firefights, so identical roll mechanics across renamed units, duplicated sectorial entries, or equivalent loadouts are reused. `score-all-weapons` and `score-unit-weapon-bands` default to a low exact-combination budget and use the normal-roll fallback above that budget; callers can pass `--exact-combination-budget` to spend more time on exact enumeration.

The default batch targets are configured stat-block targets in `scoring_weights.json`.

Single unit-option simulation reads `unit_profiles.parquet`, resolves each selected unit/option and weapon against metadata, applies range and cover MODs, runs the exact firefight, and writes:

```text
_output/weapon_analysis/firefight_result.json
```

The CLI commands are:

```powershell
python -m infinity_army_tools_python score-all-weapons
python -m infinity_army_tools_python score-unit-weapon-bands
python -m infinity_army_tools_python simulate-firefight --active-unit "..." --reactive-unit "..."
```

A separate randomized Face-to-Face generator supports fast one-main-vs-many-target sampling and Parquet output. It resolves the default active unit by ISC `Fireflies Clandestine Demo Squad`, defaults to 500 trials per target, chooses the active weapon's best range band, and writes one summary row per target:

```text
_output/weapon_analysis/raw_simulations/face_to_face_simulation.parquet
```

For each trial, it rolls d20s for the active and reactive sides, including any +SD from non-TAG fireteam eligibility. Success Values above 20 Critical on 20 plus the wrapped low values, for example SV 23 Criticals on 20, 1, 2, and 3. When +SD creates more dice than Burst, the retention rule keeps Criticals first, then hits, and discards the lowest non-Critical hit; if all candidates are Criticals, it discards the lowest Critical. Uncancelled hits are then converted to randomized Saving Rolls and aggregated into wound distributions and Face-to-Face win/loss/tie rates.

Default randomized targets are Fusilier/Fennec with `Combi Rifle`, Firefly, ORC Trooper with `MULTI Rifle`, and Squalos with `Heavy Machine Gun`. CLI options can override the main unit, main option, main weapon, and repeat targets:

CLI:

```powershell
python -m infinity_army_tools_python simulate-random-face-to-face --trials 500 --seed 42
python -m infinity_army_tools_python simulate-random-face-to-face --main-unit "Orc Troops" --main-option "ORC" --main-weapon "MULTI Rifle" --target-unit "Fennec Fusiliers" --target-option "FENNEC" --target-weapon "Combi Rifle" --target-unit "Squalos" --target-option "SQUALO" --target-weapon "Heavy Machine Gun"
```

### 10.5 Cost Analysis Design

`cost_analysis.py` estimates average points contribution from the already-built `unit_profiles.parquet` table and compares SWC against explicit rules. When `optimal_fireteams.parquet` exists next to `unit_profiles.parquet`, the pipeline passes it to the cost-analysis builder so each exact matching unit option receives its top Fireteam score before feature extraction. It does not try to encode Corvus Belli's true pricing formula; it combines a statistical points model with a deterministic SWC heuristic so suspicious point or SWC exceptions can be inspected separately.

The module first prepares point-model rows by removing `points = 0` rows, deduplicating repeated sectorial copies of the same unit/profile/option, and excluding non-independent aggregate rows such as peripherals, pilots/operators, inactive symbiont states, transmutation secondary profiles, and G: Jumper proxy subprofiles.

It then extracts two sparse feature groups:

- `chassis:*` features: coarse type bucket (`HI`, `TAG`, `VH`, `REM`, or `LI/MI/SK/WB`), MOV, CC, BS, WIP, PH, ARM, BTS, VITA/STR, irregular status, and impetuous status;
- `loadout:*` features: primary weapons, secondary weapons, non-baseline weapons, non-wrapper skills, equipment, specialist status, and normalized top Fireteam recommendation scores.

Attribute feature values are deltas rather than raw profile values where a baseline applies. BS, CC, PH, and WIP use a baseline of `10` and feature names such as `chassis:attribute:bs_above_10`. VITA/STR uses `chassis:attribute:vita_or_str_above_1` with a baseline of `1`. Army metadata commonly stores MOV in centimetre-style values, so `10/10` is treated as `4-4`, `15/10` as `6-4`, and `20/10` as `8-4`; the cost model receives the converted inch values. MOV is modeled as level buckets instead of deltas: `chassis:attribute:move_first4`, `move_first6`, or `move_first8`, plus observed total-MOV buckets such as `chassis:attribute:move_total8`, where total MOV is first MOV plus second MOV. ARM is emitted as `chassis:attribute:arm`; BTS is emitted as `chassis:attribute:bts_plus_1`. Values at or below baseline are omitted. High-stat tiers use additional hinge features, for example `chassis:attribute:bs_above_12` or `chassis:attribute:cc_above_18`, but no raw attribute feature such as `chassis:attribute_raw:cc` is emitted.

Loadout weapon extraction treats Pistol, CC Weapon, PARA CC Weapon, Combi Rifle, and Rifle as baseline weapons and omits them from add-on costs. Before weapon grouping it strips display modifiers and ammo prefixes, so weapon variants share the same base weapon feature. It groups HMG variants, Spitfire variants, Missile Launcher, all Sniper Rifle variants, Feuerbach, Red Fury variants, HRMC, Heavy Rocket Launcher, and Portable Autocannon as `loadout:primary_weapon:*` features. Panzerfaust, Blitzen, Pitcher, Drop Bears, Mines, D-Charges, Nanopulser, and Pulzar are `loadout:secondary_weapon:*` features. The skill wrapper `Hacker` is ignored so hacking device equipment is the source of truth; Regular, Irregular, and Impetuous skill labels are also ignored in favor of one-sided chassis flags.

Ammo is modeled as separate `loadout:ammo:*` point features for AP, Shock, T2, Viral, E/M, DA, EXP, PARA, Stun, MULTI, and combined ammo labels such as AP+DA. A weapon emits at most one ammo feature for a combined or already-bundled ammo, so Viral does not also emit DA and Shock. Ammo features are skipped for CC weapons, pistols, mines, D-Charges, and similarly low-cost/secondary payloads.

The default points estimator uses Huber-weighted ridge-regularized least-squares fits. The current tuned defaults are `ridge_alpha = 10.0`, `robust_huber_c = 2.5`, and `pairwise_blend_scale = 1.75`. Before fitting, loadout-style features are scoped within each unit/profile family: features present on every sibling option are promoted from `loadout:*` to `chassis:*`, while features present only on some options stay as loadout features. The chassis fit uses the lowest-cost baseline option for each unit/profile family, including promoted shared features such as `chassis:skill:Mimetism [-3]` or shared equipment. The loadout fit predicts `option_points - family_baseline_points`, so options are compared to siblings in the same unit/profile family rather than unrelated units, and only option-specific deltas remain. Within both chassis and loadout fitting, exact option features such as `exact_weapon:*`, `skill:*`, and `equipment:*` are fit before broader backoff features such as weapon families, weapon roles, ammo, skill roles, skill levels, and equipment roles. The broad features then fit the residual, so they act as backoff/context signals rather than taking cost already explained by exact option items. Predictions are the sum of chassis and loadout predictions. Rare features can be filtered with `--min-feature-count`; regularization can be tuned with `--ridge-alpha`.

Final point predictions blend the additive chassis/loadout prediction with same-unit pairwise evidence. The pairwise blend weight is higher when the profile family has several siblings and the comparison changes only one or two features, and lower when the comparison is noisy. After blending, the model applies a conservative residual correction for broad troop-type or role buckets such as `TAG`, `REM`, `HI`, `VH`, marker skirmishers, warband-like profiles, and active-gun profiles. These corrections require at least 20 training rows, are shrunk toward zero, and are capped at `0.75` points.

Feature occurrences are tracked two ways. `fit_occurrence_count` counts the rows that actually expose a scoped feature to the chassis or loadout-delta fit. `unique_isc_occurrence_count` counts distinct `isc` values from the full source feature rows using the same family scope, so shared family traits are counted as chassis features and option-only traits are counted as loadout features. The internal `occurrence_count` is the higher of those counts, and `occurrence_validation` records whether the unique-ISC count or fit count was higher.

Before writing `cost_feature_estimates.parquet`, the module converts internal scoped keys to public feature keys. Chassis and loadout feature rows with the same public key are merged, with contribution columns averaged by occurrence count and the occurrence columns summed. Configured variant groups are then merged into one row. Bracketed variants with the same base become compact names such as `skill:BS Attack [AP | SR-2 | T2 | Continuous Damage]`. Public weapon estimates are displayed as `exact_weapon:<weapon name>` rows only. Each exact weapon row adds the modeled contributions from the exact weapon, primary/secondary/generic weapon bucket, weapon family, weapon roles, weapon traits, and ammo features for that weapon, then variant rows are merged under a canonical public weapon name. Simple display modifiers such as `[+1B]`, `[+1SD]`, `[+2B]`, `[PS=X]`, `[Continuous Damage]`, `[ARM=0]`, and `[AP]` are stripped for public exact-weapon names; Shock wrappers are merged into the non-Shock weapon, and AP Viral wrappers are merged into the non-AP Viral weapon. Public attribute estimates hide the internal hinge component rows and instead emit total level rows such as `attribute:BS13`, `attribute:PH14`, `attribute:CC18`, and `attribute:VITA/STR2`; each row is calculated by applying the same hinge values that a profile with that attribute level would emit. For example, `attribute:BS13` uses `3 * bs_above_10 + 2 * bs_above_11 + 1 * bs_above_12` from the fitted coefficients. CC level rows start at `attribute:CC18`. MOV is already emitted as observed level rows such as `attribute:move_first6` and `attribute:move_total10`, so the old `attribute:move_first` and `attribute:move_second` rows are not emitted. Public Mimetism estimates hide the exact skill, level, package, quality-interaction, and wounds-interaction component rows and emit only full-total `skill_level_flag:mimetism_3` and `skill_level_flag:mimetism_6` rows. `skill_level_flag:mimetism_3` adds the fitted `Mimetism [-3]`, `3 * skill_level:mimetism`, and `skill_level_flag:mimetism_3` coefficients; `skill_level_flag:mimetism_6` adds the fitted `Mimetism [-6]`, `6 * skill_level:mimetism`, and `skill_level_flag:mimetism_6` coefficients. If same-unit pairwise evidence gives a higher full total than the fitted coefficient total, the public `estimated_points_average` uses that stronger same-unit total. Transmutation skill variants are bundled into `skill:Transmutation`, and `flag:two_phase` is not emitted. The old `interaction:mimetism_level_wounds` row is not emitted. The component rows such as `primary_weapon:*`, `weapon_family:*`, `weapon_role:*`, `weapon_trait:*`, `ammo:*`, `attribute_raw:*`, `attribute:*_above_*`, `skill:Mimetism [-3]`, `skill:Mimetism [-6]`, and `skill_level:mimetism` are hidden from the public feature-estimate output. The output filter also removes `weapon:+ CC Weapon`, the selected broad zero-value backoff rows, and any zero-valued public `derived:*`, `equipment_role:*`, or `hacking_package:*` rows.

Features with 10 or fewer validated occurrences, plus explicit outliers such as SymbioMate, Inspiring Leadership, and Transmutation skill labels, are emitted with `estimated_points = 0` and rows containing them are excluded from coefficient fitting. Those rows are still scored for exceptions using the learned non-rare coefficients. Features with 11 to 30 validated occurrences have their fitted coefficient shrunk toward zero by occurrence count. This avoids raw learned values for very sparse variants such as uncommon ammo or weapon variants.

The ridge solver supports per-feature non-negative constraints and re-solves after pinning protected negative coefficients to zero. Attribute, Impetuous, equipment, weapon, ammo, and Fireteam score point coefficients are constrained non-negative. Skill point coefficients are also constrained non-negative except known drawback skills such as Frenzy, Aerial, Religious Troops, No Cover, Limited Cover, Vulnerability, Exrah, and low fixed-PH Dodge variants from `Dodge [PH=9]` through `Dodge [PH=13]`. Transmutation skill labels are handled by the explicit zero-cost filter rather than by a positive skill coefficient.

The model intentionally omits `base:intercept`, `attribute:ava`, vision-control, category, faction, sectorial, silhouette, cube, hackable, Shasvastii, peripheral count, peripheral order-efficiency, raw weapon-band-score, false-valued boolean baselines, and default weapon features. The feature-estimate table reports average points contribution plus low-, medium-, and high-cost-unit contribution columns per modeled output feature; it does not include SWC, feature-reliability columns, or per-unit-type coefficient columns.

`cost_feature_merge_groups` in `infinity_army_tools_config.json` controls output-only merge groups. Each group is a non-empty array of unscoped feature patterns. A pattern without `*` is an exact feature key, and a trailing `*` is a prefix match, so `skill:Combat Jump*` merges all Combat Jump variants while leaving the internal point fit untouched.

SWC is not learned from sparse features. `swc_cost_heuristic` returns a non-negative predicted SWC and a compact JSON rule trace. The canonical rule list is `docs/swc_cost_heuristics.md`, where each machine rule tag also explains how the code applies it. Implementation and tests should stay aligned to that file rather than preserving older code-only heuristics. The code applies broad markdown-backed categories for generic premium weapons, good weapons, ok weapons, ok sniper rifles, non-standard deployables, borderline weapons, high Martial Arts, vision-control tools, Mimetism, deployed traits, hidden traits, mobile traits, specialist traits, basic troop types, and premium troop types. Notable details include TAG hidden/camo and ARM 8+ HRMC overrides at `2.0`, lower-ARM TAG HRMC at `1.5`, TAG MULTI HMG plus ARM 8 or higher at `2.0` only when Lieutenant and `1.5` otherwise, generic premium weapons, including Heavy Rocket Launcher and Feuerbach, at `1.5` without Irregular discount, MULTI Sniper Rifle and Plasma Sniper Rifle at `1.5` except LI Line Troops and REM Line Troops at `1.0`, no Irregular discount for the `1.5` MULTI/Plasma Sniper context, Red Fury/Spitfire/MRL/Viral Sniper good weapons with HI/VH overrides, Red Fury on HI at `1.0` unless a HI/VH Red Fury profile also has Mobile plus `BS Attack [+1SD]` or `BS Attack [Continuous Damage]`, TacAware plus MSV, Red Fury Continuous Damage, or 3 VITA/STR, REM good weapons at `0.5` for ARM 0-1 or `1.0` for ARM 2+, ok sniper rifles at `0.5` with K1 and T2 excluded, K1 Sniper Rifle at `1.0`, T2 Sniper Rifle at `1.0` for ARM 3+ or LI, or `0.5` for ARM 0-2 on non-LI troopers, AP Thunderbolt `[+2B]` and Total Reaction REM Plasma Rifle at `1.0`, Sepsitor Plus and low-cost LI Grenade Launcher packages at `0.5`, low-cost LI Grenade Launcher plus hidden Borderline Weapon at total `1.0`, low-cost LI Grenade Launcher plus deployed Minelayer at total `1.0`, hidden Borderline Weapon plus non-standard mine Minelayer at total `0.5` through the hidden Borderline package, standard/EVO Hacking Device at `0.5`, Hacking Device/Hacking Device Plus plus Minelayer at total `0.5`, Hacking Device Minelayer plus non-standard mine at total `0.5` through the Hacking Device Minelayer package, HMG low-SWC contexts only for exactly 1 VITA/STR Total Reaction REM, Garrison Troops, LI, and Line REM rows, and Minelayer surcharges for deployed, irregular mobile, infiltration specialist, impersonation, or the HI Mobile/Hidden/Specialist deployed-Minelayer combo. Martial Arts Level 5 only adds a half-SWC package when paired with Camouflage or an FTO option name. Deployed Minelayer plus Infiltration Specialist remains a `0.5` total surcharge, while deployed Minelayer plus Irregular Mobile stacks to `1.0`; deployed Minelayer with non-standard deployables such as Deployable Repeater, CrazyKoala, Dazer, or MadTraps adds no deployed surcharge, and non-standard mines emit no independent SWC rule. Missile Launcher plus Minelayer plus Hidden is `2.0`. Hidden Spitfire is `1.0`, or `1.5` when also Deployed. Package/override rules also cover `Impersonation [IMP-2]`, Killer Hacking Device plus `UPGRADE: Oblivion` or `UPGRADE: Spotlight` plus Deployable Repeater, MULTI/K1/Shock AP Marksman Rifle plus MSV2 plus Mimetism `[-3]`, and Light Rocket Launcher plus No Wound Incapacitation plus Mimetism `[-3]`. Operator rows with a populated `parent_unit` predict `0.0`; Category `Others` rows with `Peripheral [Synchronized]` also predict `0.0`. AP Sniper Rifle with Irregular discount remains `0.5`; T2 Sniper Rifle only receives the Irregular trace when the discount lowers its prediction. If a loadout has `peripherals_json`, the prediction uses the higher of the controller SWC and the highest peripheral SWC. REM peripherals with any Heavy Machine Gun type apply a `-0.5` adjustment to that peripheral weapon SWC before the higher-of comparison.

The command writes:

```text
_output/cost_analysis/cost_feature_estimates.parquet
_output/cost_analysis/cost_feature_estimates.xlsx
_output/cost_analysis/unit_cost_points_exceptions.parquet
_output/cost_analysis/unit_cost_points_exceptions.xlsx
_output/cost_analysis/unit_cost_swc_exceptions.parquet
_output/cost_analysis/unit_cost_swc_exceptions.xlsx
_output/cost_analysis/unit_cost_combined_exceptions.parquet
_output/cost_analysis/unit_cost_combined_exceptions.xlsx
```

`cost_feature_estimates.parquet` contains one row per modeled feature with:

```text
feature_key
feature_kind
feature_name
occurrence_count
fit_occurrence_count
unique_isc_occurrence_count
occurrence_validation
estimated_points
```

`unit_cost_points_exceptions.parquet` contains point exceptions with identity columns, actual points, predicted points, point residuals, point residual z-scores, point flags, modeled feature count, and `modeled_features_json`.

`unit_cost_swc_exceptions.parquet` contains SWC exceptions with trimmed review columns: sectorial, unit option name, type, category, `is_lieutenant`, `is_irregular`, `skills`, `equipment`, actual option `points`, actual SWC, heuristic predicted SWC, `delta_prediction`, `swc_heuristic_rules_json`, and `valid_heuristic_occurence`. The valid count is the number of non-exception source unit options with the same exact heuristic rule JSON, so a high value suggests the rule is generally supported while a low value suggests the exception may point at a weak heuristic. The old individual `Minelayer`, `Special_deploy`, and `is_hiding` review columns are replaced by a trailing category block that includes the SWC categories from `docs/swc_cost_heuristics.md`, plus `Minelayer` and `Chain Of Command`. It omits broad identity fields such as `sectorial_id`, `faction_id`, `faction`, `unit_id`, `profile_id`, `profile_name`, `isc`, `unit_name`, `option_id`, and `option_name` to keep the SWC exception review focused on option-level context.

`unit_cost_combined_exceptions.parquet` contains rows that are point or SWC exceptions, with both point and SWC diagnostics plus an aggregate `cost_exception_score`. It also carries `valid_heuristic_occurence` next to `swc_heuristic_rules_json` for the same heuristic-support review workflow.

The CLI command is:

```powershell
python -m infinity_army_tools_python analyze-costs --parquet-dir data/parquet
```

## 11. Target Discovery Design

### 11.1 Primary Discovery From Metadata

The metadata `factions` list is the primary source.

Observed shape:

```json
{
  "id": 101,
  "parent": 101,
  "name": "PanOceania",
  "slug": "panoceania",
  "discontinued": false,
  "logo": "https://assets.corvusbelli.net/army/img/logo/factions/panoceania.svg"
}
```

Target discovery should:

1. Include all `metadata["factions"]` entries for N5.
2. Treat each `id` as a unit-list API target.
3. Preserve `parent` to identify vanilla factions and parent groupings.
4. Include discontinued targets by default.
5. Exclude known container or duplicate sectorial names before downloads or builds. The current name blocklist is `Code: Capital`, `Daebak Force`, `L'Équipe Argent`, `Melek Reaction Group`, `Vipera Pursuit Force`, `the Exrah Comissariat`, `Ank Program`, `Deras kaar`, `Contracted Back-up`, `CONTRACTED BACK-UP`, `Teams Gladius`, `Hayabusa`, `Spiral Corps`, `Japanese Secessionist Army`, and `Foreign Company`. Matching normalizes case, accents, punctuation, and non-breaking spaces.

### 11.2 Fallback Discovery

Fallback targets are used when:

1. Metadata is unavailable and the user passes a fallback-only option.
2. Metadata omits a target that still exists in local raw files.
3. A regression test needs stable target fixtures.

Fallback targets should not override metadata names unless metadata lacks a name.
Fallback target discovery applies the same name blocklist as metadata discovery, so removed sectorials are not reintroduced by checked-in fallback data.

### 11.3 Excluding CodeOne

Version 1 targets N5 only. CodeOne IDs should not be discovered or emitted unless a later `--game CodeOne` mode is implemented.

## 12. Data Type Strategy

Pandas and Parquet types should be explicit where practical.

Recommended pandas dtypes:

```text
IDs: Int64
names/slugs/URLs: string
boolean flags: boolean
JSON payload columns: string
timestamps: datetime64[ns, UTC]
```

Use pandas nullable integer dtype `Int64` instead of plain NumPy `int64` for columns that can be missing.

Nested or unknown data should be stored in `payload_json` or specific `*_json` columns as compact JSON strings.

This keeps the Parquet file queryable while preserving fields the analysis builder does not yet model as scalar columns.

Before any Parquet or Excel table write, floating-point dataframe columns are rounded with half-up rounding to two decimal places. This keeps generated analysis outputs readable and stable while leaving integer, boolean, string, timestamp, and compact JSON-string columns unchanged.

## 13. Concurrency Design

Only unit downloads should use concurrency. Metadata download is a single prerequisite request.

Concurrency requirements:

1. Default concurrency: 4.
2. User configurable with `--concurrency`.
3. Maximum allowed value: 16, unless explicitly changed later.
4. Concurrency of 1 means sequential mode.

Async implementation:

```python
semaphore = asyncio.Semaphore(concurrency)

async def guarded_download(target: Target) -> DownloadResult:
    async with semaphore:
        return await download_one(target)
```

The tool should collect all results, not fail fast, for unit downloads.

## 14. Logging And User Output

Default output should be concise:

```text
Downloading metadata -> resources/metadata_n5.json
Discovered 46 N5 targets
Downloading units: 46 targets
Updated 47 raw files. Failed 0.
Wrote Parquet and Excel files to data/parquet
```

Verbose output should include:

1. URLs or URL paths.
2. Request attempt counts.
3. Retry delays.
4. Validation warnings.
5. Per-table row counts for Parquet.

Do not print full JSON payloads by default.

## 15. Exit Codes

```text
0 = success
1 = runtime failure, validation failure, or partial unit download failure
2 = invalid command-line usage or invalid configuration
```

For `build-parquet`, any missing required raw file or validation failure should return `1`.

## 16. Testing Design

### 16.1 Unit Tests

`test_api.py`

1. Metadata URL is correct.
2. Unit URL for `101` is correct.
3. Required headers are present.
4. Transient status code retries.
5. Permanent status code fails without retry exhaustion.

`test_validation.py`

1. Valid metadata fixture passes.
2. Missing metadata keys fail.
3. Valid unit fixture passes.
4. Missing `version`, `units`, or `filters` fails.
5. Optional missing keys produce warnings only where appropriate.

`test_discovery.py`

1. Targets are extracted from metadata.
2. Targets are sorted by ID.
3. Fallback targets merge without duplicates.
4. Metadata values override fallback values.

`test_json_io.py`

1. Atomic JSON write creates a valid file.
2. Failed serialization does not replace an existing file.
3. Parent directories are created.

`test_normalize.py`

1. Minimal unit fixture creates expected unit row.
2. Profile groups are flattened correctly.
3. Profiles split `move` into two columns.
4. Option weapons and skills become `option_items` rows.
5. Unit filters become `unit_filter_items` rows.
6. Unknown fields are preserved in payload JSON where designed.

`test_analysis.py`

1. Builds one `unit_profiles` row per profile/loadout combination.
2. Keeps scalar identity/stat columns stable.
3. Populates `weapon_names_json` for a multi-weapon loadout without ordered weapon slot columns.
4. Preserves weapon variants by mode, ammunition, properties, and variant key.
5. Preserves skill names in `skill_names_json` and richer skill details inside embedded relationship summaries.
6. Emits peripheral summaries with main attributes, skills, weapons, and equipment.
7. Emits wildcard-aware fireteam summaries in `fireteams_json`.
8. Emits reverse main-unit and required-unit summaries when source payloads include `relations`, `includes`, or `peripheral`.

`test_fireteams.py`

1. Parses sectorial Fireteam limits, tables, and Wildcards from `fireteamChart`.
2. Ignores Reinforcement Fireteams.
3. Builds valid `DUO`, `HARIS`, and `CORE` rosters from table and wildcard rows.
4. Enforces row minima, maxima, required/starred rows, FTO restrictions, and sectorial type quotas.
5. Rejects ineligible Troopers such as Peripherals, Peripheral Controllers, Infiltration, Airborne Deployment, Marker form, Decoy State, Isolated State, Suppressive Fire, and Null State.
6. Emits member-to-chart-row matches and bonus identity groups for later scoring tests.
7. Generates scored optimal Fireteam recommendations from exported `unit_profiles`-style rows.
8. Enforces AVA while generating duplicate loadouts.
9. Covers Military Orders-style required OR anchors where Crosiers, Teutonic Knights, or Santiago FTOs can start a Fireteam, while Order Sergeants with a `(Crosier)` keyword can join and contribute bonus identity but cannot start the Fireteam by themselves.
10. Writes `optimal_fireteams.parquet` and `optimal_fireteams.xlsx` with the expected recommendation columns.

`test_parquet_io.py`

1. Writes dataframes to Parquet.
2. Reads Parquet back with same row counts.
3. Empty tables still write with expected columns.

### 16.2 Integration Tests

Mock API integration:

1. Mock metadata and two unit targets.
2. Run `update`.
3. Assert raw files exist.
4. Assert headers were sent.
5. Run `build-parquet`.
6. Assert expected Parquet and Excel files and row counts.

Partial failure integration:

1. Metadata succeeds.
2. One unit target succeeds.
3. One unit target returns `500` after retries.
4. Command returns exit code `1`.
5. Successful target file exists.
6. Failed target does not replace existing data.

Live API tests:

1. Mark as optional.
2. Require environment variable:

```text
INFINITY_ARMY_TOOLS_LIVE_API=1
```

3. Do not run in normal CI by default.

## 17. Implementation Milestones

### Milestone 1: Project Skeleton

Deliverables:

1. `pyproject.toml`
2. `src/infinity_army_tools_python/`
3. Basic `python -m infinity_army_tools_python --help`
4. Ruff and pytest configured.

### Milestone 2: Raw Metadata Download

Deliverables:

1. API client.
2. Required headers.
3. Metadata validation.
4. Atomic JSON write.
5. `update-metadata` command.

### Milestone 3: Target Discovery And Unit Download

Deliverables:

1. Metadata target discovery.
2. Fallback target configuration.
3. Unit validation.
4. Concurrent unit downloads.
5. `update`, `update-units`, and `list-targets`.

### Milestone 4: Raw Validation Command

Deliverables:

1. `validate` command.
2. Summary output.
3. Exit codes.

### Milestone 5: Parquet Normalization

Deliverables:

1. Normalizer for metadata tables.
2. Normalizer for unit/profile/option/item/order/filter tables.
3. Normalizer for fireteam and relation tables.
4. Dataframe schemas.
5. Parquet writer.
6. `build-parquet` command.

### Milestone 5A: Profile Analysis Dataframe

Deliverables:

1. `analysis.py` module.
2. `unit_profiles.parquet`.
3. Stable scalar/list/JSON column policy implemented.
4. No ordered weapon display slots in the saved schema.
5. Variant keys for weapons and skills.
6. Peripheral, fireteam, main-unit, and required-relation summary columns.
7. Single-file Parquet writer.
8. Tests using raw fixtures that cover weapons, variants, skill extras, peripherals, fireteams, and required relations.

### Milestone 6: Refresh Pipeline

Deliverables:

1. `refresh` command.
2. End-to-end summary.
3. Manifest table.

### Milestone 7: Documentation And Examples

Deliverables:

1. README usage examples.
2. Example pandas analysis snippets.
3. Notes on raw JSON vs Parquet.

Example:

```python
import json
import pandas as pd

profiles = pd.read_parquet("data/parquet/unit_profiles.parquet")
has_combi = profiles["weapon_names_json"].map(lambda value: "Combi Rifle" in value)
cheap_combi_options = profiles[has_combi & (profiles["points"] <= 20)]
first_weapon_names = profiles["weapon_names_json"].map(json.loads).iloc[0]
```

## 18. Implementation Notes

### 18.1 JSON First, Parquet Second

The downloader should not write Parquet directly from HTTP responses. It should write validated raw JSON first, then build Parquet from local raw JSON.

Reasons:

1. Raw cache makes reruns faster.
2. Raw cache supports future schema changes.
3. Raw cache makes API changes easier to inspect.
4. Parquet normalizer can be tested without network access.

### 18.2 Preserve API Shape

The raw JSON files should not be filtered or normalized. The tool can reserialize JSON, but it must preserve all keys and values.

### 18.3 Single Dataframe With Stable JSON Columns

The saved Parquet output is intentionally a single dataframe. The schema must stay stable by avoiding dynamic columns such as `skill::Regular`, `equip::MediKit`, and `weapon::Combi Rifle`.

The legacy `_WebScrapper/infinity_profiles_all.csv` used dynamic columns that were convenient in notebooks but changed whenever Corvus Belli added or renamed a weapon, skill, equipment item, or variant. The Python export keeps that kind of expansion as a downstream notebook operation.

Default saved analysis columns should therefore be:

1. stable scalar columns for identity, stats, points, SWC, and order counts;
2. compact JSON-string columns for multi-valued display and filtering;
3. relationship JSON columns for fireteams, peripherals, main units, and required units;
4. `unit_option_name` for readable legacy-style display names.

### 18.3.1 Weapon, Skill, And Equipment Column Policy

Weapon, skill, and equipment data should be represented by stable profile/loadout columns:

1. `weapon_names_json`
2. `skill_names_json`
3. `equipment_names_json`

Numbered weapon slot columns are not part of the saved schema. The `unit_option_name` display column may include inherited profile skill tags, option skill tags, equipment tags, and the first one or two main weapons; every direct weapon name remains available in `weapon_names_json`.

Weapon variant keys should be deterministic. Recommended format:

```text
weapon:{id}|mode:{normalized_mode}|ammo:{ammunition}|burst:{burst}|damage:{damage}|props:{sorted_properties_hash}
```

Skill variant keys should be deterministic. Recommended format:

```text
skill:{id}|extra:{stable_json_or_resolved_extra_names}
```

Display names may be stored for readability, but exact IDs and variant keys must stay inside the JSON objects.

### 18.4 Handle API Evolution

The API may add fields. The analysis builder should ignore unknown fields in core scalar columns while preserving item details inside concept-specific JSON columns where practical.

The validator should only enforce fields required for current processing.

## 19. Risks And Mitigations

### 19.1 API Requires Browser-Like Headers

Risk:

- Requests fail if `Origin` is missing.

Mitigation:

- Centralize headers in `api.py`.
- Test headers in unit and integration tests.

### 19.2 Metadata Discovery Changes

Risk:

- `metadata["factions"]` changes shape.

Mitigation:

- Keep fallback target list.
- Validate metadata before discovery.
- Fail with clear error messages.

### 19.3 Nested JSON Edge Cases

Risk:

- Some units have unusual `profileGroups`, unit-level `options`, empty arrays, or optional fields.

Mitigation:

- Normalize defensively.
- Treat missing optional lists as empty.
- Keep raw JSON as source.
- Add fixtures for edge cases as they are found.

### 19.4 Single Dataframe Becomes Too Wide

Risk:

- Analysis becomes brittle if variable-length weapons, skills, fireteams, and relation data are expanded into dynamic columns.

Mitigation:

- Keep only stable scalar columns in the dataframe.
- Store variable-length concepts in JSON-string columns.
- Let notebooks derive long-form or one-hot views when needed.

### 19.5 Partial Downloads

Risk:

- Some files update while others fail, causing mixed versions.

Mitigation:

- Include API version per unit file.
- Report partial failures with exit code `1`.
- Preserve previous file on individual failures.

## 20. Open Design Decisions

1. Should `build-parquet` require every discovered target file to exist, or should it build from available valid files and warn about missing ones?
2. Should compact raw JSON preserve API key ordering exactly by writing response bytes after validation, or is Python reserialization acceptable?
3. Should Parquet include discontinued sectorials by default? This design says yes, matching current resources.
4. Should the initial fallback target list be generated from current metadata or hand-maintained in code?
5. Should live API tests be part of a manual script rather than pytest?

## 21. Definition Of Done

The project is ready for first use when:

1. `python -m infinity_army_tools_python refresh` downloads raw N5 JSON and builds Parquet.
2. All API requests include the required `Origin` and `Referer` headers.
3. Existing raw files are not corrupted by failed downloads.
4. `validate` catches malformed metadata and unit files.
5. `build-parquet` writes the required `unit_profiles.parquet` file and matching `unit_profiles.xlsx` sidecar.
6. `unit_profiles.parquet` can answer common unit analysis questions without reparsing raw JSON.
7. Weapon, skill, equipment, peripheral, fireteam, main-unit, and required-relation data are available in JSON-string columns.
8. The Parquet and Excel files can be loaded by pandas.
9. Unit and integration tests pass.
10. Documentation shows how to refresh data and start analysis.
