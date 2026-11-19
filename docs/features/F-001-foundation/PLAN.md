# PLAN — F-001 Repository Foundation, Tooling, and Configuration

## Linked SPEC

`docs/features/F-001-foundation/SPEC.md` (approved for implementation by explicit user
instruction on 2026-11-19; scope limited to the deliverables listed there).

## Dependencies

None. F-001 is the prerequisite for F-002..F-015.

## Ordered implementation steps

1. Register F-001 in `Task-List.md` and add `SPEC.md` / `PLAN.md` (intake gate).
2. **Red:** add tests for settings, health/readiness, error envelope, and Alembic round-trip; run
   `pytest` and record the expected failures (no `app` package yet).
3. **Green, step 1:** add `pyproject.toml`, `.gitignore`, `.env.example`, and the `app` package
   with `core/config.py`; run settings tests.
4. **Green, step 2:** add `core/db.py`, `api/deps.py`, `api/v1/routes/health.py`,
   `api/v1/router.py`, `api/main`-level factory in `app/main.py`; run API tests.
5. **Green, step 3:** add `core/errors.py` and register handlers; run error-envelope tests.
6. **Green, step 4:** add `alembic.ini`, `migrations/env.py`, `script.py.mako`, and baseline
   revision `0001`; run migration round-trip test.
7. **Refactor:** tighten typing, docstrings, and naming; run Ruff format/lint and mypy.
8. Add CI workflow and update `README.md` with local setup commands.
9. Update `Task-List.md` status/change log and this plan's completion notes.

## Tests to write first (Red)

- `tests/unit/test_config.py`
  - defaults: environment `development`, SQLite URL, `Asia/Tehran`.
  - `LIBRARY_`-prefixed env overrides are applied.
  - `.env` file values are honored when env vars are absent.
  - invalid `environment` and unknown `library_timezone` raise `ValidationError`.
- `tests/integration/test_health.py`
  - `/api/v1/health` → `200 {"status": "ok"}`.
  - `/api/v1/ready` → `200` with database `ok` using a temporary SQLite file.
  - readiness failure (session factory raising) → `503` with no leaked details.
  - unknown route → `404` envelope code `not_found`.
  - invalid query/payload → `422` envelope code `validation_error`.
- `tests/integration/test_migrations.py`
  - `alembic upgrade head` on a temp SQLite file creates `alembic_version` at revision `0001`.
  - `downgrade base` removes the revision row and is repeatable.

## Migration and rollback approach

- The initial migration is an empty baseline (`0001`) that only establishes the revision chain;
  it creates no domain tables.
- Upgrade: `alembic upgrade head`. Rollback: `alembic downgrade base` (no-op for schema, clears
  the version row). Both are exercised by an automated test.
- Future features must add a new revision with a working `downgrade()`; no `create_all()`.

## Documentation changes

- New `docs/features/F-001-foundation/SPEC.md` and `PLAN.md`.
- New `docs/adr/ADR-0001-synchronous-sqlalchemy-sessions.md`.
- `Task-List.md`: F-001 status transitions and change-log entries.
- `README.md`: local development quickstart (install, env, migrate, test, run).
- `.env.example`: every supported setting with safe defaults.

## Completion checks

- [x] `pytest` passes (unit + integration) with no PostgreSQL dependency.
- [x] `ruff check .` and `ruff format --check .` pass.
- [x] `mypy app` passes under strict settings.
- [x] Alembic upgrade/downgrade round-trip test passes.
- [x] Health/readiness and error-envelope behavior match the SPEC.
- [x] CI workflow present and consistent with local commands.
- [x] `Task-List.md` and this plan updated; no business feature implemented.

## Completion notes (2026-11-19)

Red phase: after adding the tests and before the `app` package existed, `python -m pytest` failed
at collection with `ModuleNotFoundError` for `app`, `fastapi`, `alembic`, and `pydantic`.

Green phase: implemented the package layout and ran, in `E:\ES_Project` with Python 3.14.3:

| Command | Result |
|---|---|
| `python -m pytest -q` | `15 passed` (1 third-party Starlette/httpx deprecation warning) |
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `36 files already formatted` |
| `mypy app` | `Success: no issues found in 17 source files` |
| `LIBRARY_DATABASE_URL=... alembic upgrade head` | `Running upgrade -> 0001` |
| `alembic current` | `0001 (head)` |

Deviations and decisions:

- SQLAlchemy resolved to 2.1.9, which no longer ships `sqlalchemy.ext.mypy.plugin`; the plugin
  entry was removed from `pyproject.toml`. SQLAlchemy 2.1 provides native typing, and strict mypy
  passes without a plugin.
- Installed versions at time of writing: FastAPI 0.165.0, Starlette 1.10.0, Pydantic 2.14.4,
  Alembic 1.20.1.
- CI pins Python 3.13 (local validation used 3.14); `requires-python` stays `>=3.12`.
- The remaining pytest warning comes from Starlette's TestClient deprecating `httpx` in favor of
  `httpx2`. It is third-party and does not affect behavior; revisit when Starlette removes the
  compatibility shim.


## ADR requirement (yes/no and why)

Yes — `ADR-0001-synchronous-sqlalchemy-sessions.md`. The execution model for persistence
(synchronous SQLAlchemy sessions, request-scoped, threadpool-based FastAPI endpoints) is a
long-lived, cross-cutting decision that every repository and use case must follow. It is not
already fixed by `AGENTS.md` or `docs/ARCHITECTURE.md`, both of which are silent on sync vs async
I/O. Other foundation choices (SQLite dev / PostgreSQL production, Alembic, modular monolith,
`/api/v1`) are already recorded and therefore need no new ADR.
