# InfinityListBuilder

InfinityListBuilder is a local backend for assembling and checking modular Infinity army lists. The foundation covers standard 300-point N5.3 + FAQ v0.1 lists for Military Orders and Kestrel Colonial Force. Both references are now current against their respective pinned snapshots; Kestrel was reconciled against the November export and December 10 screenshots. Full official Army compatibility and the JSON catalog loader remain pending.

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

The generated `.snapshot/snapshot.json` contains versioned normalized data and `.snapshot/import-report.json` lists source reconciliation and catalog issues. The cache, snapshot, and test environment are local artifacts.

## Run the API

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn backend.api:create_app --factory --host 127.0.0.1
~~~

The OpenAPI interface is at [localhost:8000/docs](http://127.0.0.1:8000/docs). Set `INFINITY_LIST_BUILDER_SNAPSHOT` to open a specific generated snapshot. A process reads the snapshot once at startup. Drafts and undo history live in that process and reset on restart.

| Endpoint | Use |
| --- | --- |
| `GET /armies` and `GET /armies/{army_id}` | Find armies and inspect exact profile IDs, rules data, and provenance. |
| `GET /armies/{army_id}/catalog` | Browse executable retained bases. Use `profile_id` for exact profile discovery and `include_history=true` for historical or unresolved records. |
| `GET /catalog/import-report` | Inspect catalog, profile, and coverage diagnostics. |
| `POST /lists` | Create an empty draft with Command and Cheerleaders placeholders. Set `army_id` to `103` for Military Orders or `107` for Kestrel. |
| `POST /lists/{id}/preview` and `POST /lists/{id}/edits` | Check or apply the same edit payload. Use the current `expected_revision`. |
| `POST /lists/{id}/undo` | Restore the previous draft content and advance the revision. |
| `GET /lists/{id}/analysis?complete=true` | Check the final Lieutenant and Command arrangement along with other supported rules. |
| `POST /lists/{id}/order-scenario` | Recalculate Orders with unavailable trooper IDs, disrupted teams, or Strategos disabled. |

For example, create a Military Orders draft and preview selecting the Joan v2 Lieutenant as a solo trooper. Use the returned draft ID and the same payload with `/edits` when ready.

~~~json
{
  "expected_revision": 0,
  "put_troopers": [
    {"id": "joan", "profile_id": "103/42/1/1/4", "group": 1}
  ]
}
~~~

The full scope and known data limitations are recorded in [Implementation status](IMPLEMENTATION_STATUS.md). The staged product roadmap is in [Design](DESIGN.md).
