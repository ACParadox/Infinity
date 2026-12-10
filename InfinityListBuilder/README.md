# InfinityListBuilder

InfinityListBuilder is a local backend for assembling and checking modular Infinity army lists. It covers standard 300-point N5.3 + FAQ v0.1 lists for Military Orders and Kestrel Colonial Force. Both rosters are current against their respective pins. Their JSON catalogs supply the selectable configurations.

## Install and import

Run from the repository root with Python 3.11 or newer. The first import needs network access to the immutable Army backup URLs.

~~~powershell
Set-Location InfinityListBuilder
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m backend.import_data --download
.\.venv\Scripts\python.exe -m pytest
~~~

On macOS or Linux, use `.venv/bin/python` in place of the Windows executable. The importer checks the three Army exports against their pinned SHA-256 digests before use. Subsequent imports run offline from `.source-cache/`. Use `--root`, `--cache`, or `--output` to select other paths. Set `INFINITY_LIST_BUILDER_CACHE` to use an alternate cache for tests.

The importer writes `.snapshot/snapshot.json`, a machine-readable `.snapshot/import-report.json`, and a readable `.snapshot/catalog-audit.md` with every configuration and formation checked. These outputs and the source cache are local artifacts. Regenerate the snapshot after updating the backend or catalog sources.

## Run the API

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn backend.api:create_app --factory --host 127.0.0.1
~~~

The OpenAPI interface is at [localhost:8000/docs](http://127.0.0.1:8000/docs). Set `INFINITY_LIST_BUILDER_SNAPSHOT` to open a specific generated snapshot. A process reads the snapshot once at startup. Drafts and undo history live in that process and reset on restart.

| Endpoint | Use |
| --- | --- |
| `GET /armies` and `GET /armies/{army_id}` | Find armies and inspect exact profile IDs, rules data, and provenance. |
| `GET /armies/{army_id}/catalog` | Find approved configurations by `category`, `unit_id`, `profile_id`, `rating`, `tag`, `formation`, `max_points`, or `max_swc`. Pass `status=conditional,tentative` to opt in or `include_history=true` to read the source records. |
| `GET /catalog/import-report` | Inspect all configuration checks, source diagnostics, and exact-equivalent choices. |
| `POST /lists` | Create an empty draft with Command and Cheerleaders placeholders. Set `army_id` to `103` for Military Orders or `107` for Kestrel. |
| `GET /lists/{id}/candidates` | Apply the catalog filters to the current draft and selected `group`, including budget, existing support, and Fireteam allowances. Tactical priorities are separate from catalog ratings. |
| `POST /lists/{id}/configuration-preview` and `POST /lists/{id}/configuration-edits` | Preview or apply a curated purchase with explicit formation choices, including independent support reuse. |
| `POST /lists/{id}/preview` and `POST /lists/{id}/edits` | Check or apply the same edit payload. Use the current `expected_revision`. |
| `GET /lists/{id}/core-extensions/{team_id}` | Preview legal fourth or fifth members that improve the Core's capabilities or bonus. |
| `POST /lists/{id}/budget-suggestions` | Preview single-member swaps from curated variants. Use `mode` of `spend_points`, `spend_swc`, `free_points`, `free_swc`, `points_for_swc`, or `swc_for_points`. `amount` is the minimum target in the relevant resource. |
| `POST /lists/{id}/tactics` | Evaluate the structured tactical policies. Supply `exposed_lieutenant` or `expensive_primary` trooper IDs when those judgments are known. |
| `POST /lists/{id}/undo` | Restore the previous draft content and advance the revision. |
| `GET /lists/{id}/analysis?complete=true` | Check the final Lieutenant and Command arrangement along with other supported rules. |
| `POST /lists/{id}/order-scenario` | Recalculate Orders with unavailable trooper IDs, disrupted teams, or Strategos disabled. |

For example, send the following to `/configuration-preview` for a new Military Orders draft. Send the same payload to `/configuration-edits` to confirm.

~~~json
{
  "expected_revision": 0,
  "block_id": "MO-FT-11",
  "configuration_id": "MO-FT-11:base",
  "instance_id": "joan-assault",
  "group": 1,
  "formations": {"ft1": "haris"},
  "families": {}
}
~~~

For a derived formation in a different family, copy both `choices` and `families` from the candidate. Use `opt_in: true` for conditional or tentative selections. Suggested Core extensions and budget swaps include an ordinary revision-checked `edit` payload. Review the preview before sending it to `/edits`. Legal-only profile selection remains available through the ordinary edit API.

The full scope and known data limitations are recorded in [Implementation status](IMPLEMENTATION_STATUS.md). The staged product roadmap is in [Design](DESIGN.md).
