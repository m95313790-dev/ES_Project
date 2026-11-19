# SPEC — F-001 Repository Foundation, Tooling, and Configuration

## Problem

The repository currently contains only process and architecture documents. There is no runnable
backend, no automated test harness, and no database migration mechanism. Every later feature
(identity, catalog, borrowing, fines) depends on a stable, conventional foundation so that
business code can be added without re-litigating project layout, configuration, testing, or
schema-change workflow.

## Actors

- **Developer** — builds and tests the backend locally.
- **Reviewer / CI** — runs lint, type-check, and tests on every change.
- **Operator** — runs the application and applies migrations in deployed environments.

No library member, librarian, or administrator interacts with this feature directly.

## Scope

1. Modular-monolith backend layout under `app/` with explicit layers:
   `app/api`, `app/services`, `app/domain`, `app/repositories`, `app/core`.
2. Application factory (`create_app`) with versioned API mounting at `/api/v1`.
3. Typed, environment-driven settings with validation and a documented `.env.example`.
4. SQLAlchemy 2.x declarative base, engine factory, request-scoped session dependency, and
   clean engine disposal on shutdown. SQLite is the default local database.
5. Alembic initialized with an initial baseline revision and a deterministic `upgrade`/`downgrade`
   path driven by the same settings as the application.
6. Operational endpoints: liveness (`GET /api/v1/health`) and readiness
   (`GET /api/v1/ready`) that verifies database connectivity without leaking internals.
7. Consistent JSON error envelope for HTTP errors and request-validation failures.
8. pytest configured for unit and integration tests, with a sample test proving the harness works.
9. Tooling: Ruff (lint + format) and mypy (strict, SQLAlchemy plugin) in `pyproject.toml`.
10. `.gitignore`, `.env.example`, and a continuous-integration workflow.
11. Feature/task documentation and the applicable ADR.

## Non-goals

- No business domains: no users, roles, books, copies, borrows, fines, reservations, or search.
- No frontend, Vue, or API client generation.
- No production PostgreSQL provisioning, secrets management, or deployment pipeline beyond a
  test/lint CI job.
- No authentication, authorization, rate limiting, or notification adapters.
- No database tables other than Alembic's own `alembic_version` table in this feature.

## User journey

Developer:
1. Copies `.env.example` to `.env` (or relies on defaults).
2. Installs dependencies and runs `pytest` — tests pass on a clean checkout.
3. Runs `alembic upgrade head` — schema reaches the baseline revision.
4. Starts the app and calls `/api/v1/health` and `/api/v1/ready` — both report healthy.
5. Adds a new feature following the documented layout without changing foundation code.

CI:
1. Installs the project with dev dependencies.
2. Runs Ruff, mypy, and pytest; any failure blocks the change.

## Requirements

- **R1** — `create_app()` returns a FastAPI instance whose title, version, and API prefix come from
  settings; it can be constructed multiple times with different settings (test isolation).
- **R2** — Settings are read from environment variables prefixed `LIBRARY_`, falling back to a
  local `.env` file and documented defaults. Unknown variables are ignored.
- **R3** — Settings validate `environment` against `development|test|production` and validate
  `library_timezone` as a loadable IANA zone (e.g. `Asia/Tehran`).
- **R4** — The default database URL targets SQLite for local development; the database layer is
  driver-agnostic and contains no SQLite-only SQL.
- **R5** — A request-scoped SQLAlchemy session is provided via dependency injection and closed
  after the request; the engine is disposed on application shutdown.
- **R6** — Alembic reads the database URL from explicit Alembic configuration when supplied,
  otherwise from application settings. `upgrade head` and `downgrade base` both succeed on a
  fresh SQLite database.
- **R7** — `GET /api/v1/health` returns `200` with `{"status": "ok"}` and does not touch the
  database.
- **R8** — `GET /api/v1/ready` returns `200` with `{"status": "ready", "database": "ok"}` when the
  database answers `SELECT 1`. When it does not, the endpoint returns `503` using the standard
  error envelope with code `database_unavailable`. No exception details, DSNs, or stack traces
  are returned.
- **R9** — HTTP errors and request-validation failures use a single JSON envelope:
  `{"error": {"code": "<stable_code>", "message": "<human message>", "details": [...]?}}`.
- **R10** — `pytest` passes from a clean environment; tests do not require PostgreSQL.
- **R11** — Ruff lint/format checks and strict mypy pass on the foundation code.
- **R12** — CI runs install, lint, format check, type-check, and tests on a supported Python version.

## Business rules

None. This feature defines engineering contracts only. The only domain-relevant setting captured
now is the library's IANA timezone, which future due-date and fine logic will consume.

## API / UI behavior

- `GET /api/v1/health` → `200 {"status": "ok"}`.
- `GET /api/v1/ready` → `200 {"status": "ready", "database": "ok"}`, or `503` with the standard
  error envelope (`code: "database_unavailable"`).
- Non-existent route → `404` with error code `not_found`.
- Invalid request payload → `422` with error code `validation_error` and field details.
- No UI in this feature.

## Data impact

- No domain tables. Adds Alembic's `alembic_version` table when migrations are applied.
- `Base` declarative metadata and a migration chain are established for later features.

## Security and privacy

- Secrets and local databases stay out of source control (`.gitignore`, `.env.example` only).
- Readiness responses expose only coarse status, never credentials or stack traces.
- CORS is not enabled; the browser-facing policy will be decided with the frontend/identity features.
- No personal data is processed.

## Edge cases

- Missing or blank database URL → startup validation error rather than a runtime surprise.
- SQLite in-memory URL in tests → readiness must still work.
- Database unreachable at readiness check → `503`, no internal detail leaked.
- Invalid `LIBRARY_LIBRARY_TIMEZONE` (unknown zone) → configuration error at startup.
- Running Alembic without `LIBRARY_DATABASE_URL` → falls back to the documented dev default.
- Request validation errors must not include raw exception reprs.

## Acceptance criteria (testable)

1. `pytest` completes with all tests passing on a clean machine with only Python and dev deps.
2. `POST`/`GET` to `/api/v1/health` returns `200` and exactly `{"status": "ok"}`.
3. `/api/v1/ready` returns `200` with database `ok` against SQLite, and `503` when the database
   check raises; the failure response contains no connection string or exception text.
4. Settings tests prove defaults, `LIBRARY_` env overrides, `.env` support, and rejection of an
   unknown timezone and invalid environment value.
5. `alembic upgrade head` then `downgrade base` succeeds on a temporary SQLite database and leaves
   a consistent `alembic_version` table.
6. Unknown routes return the standard error envelope with code `not_found`; invalid payloads
   return `422` with code `validation_error`.
7. `ruff check .`, `ruff format --check .`, and `mypy app` pass.
8. `app/` contains the five required layer packages and no business logic.
9. `.gitignore` excludes `.env`, `.venv/`, caches, and SQLite database files; `.env.example`
   documents every supported setting.
10. CI workflow exists and runs the checks above.

## Open questions

- Which Python minor version should CI pin as the canonical baseline? Implemented as 3.13 in CI
  while requiring `>=3.12`; revisit when deployment images are chosen (F-015).
- Should readiness also verify migration state (`alembic current == head`)? Deferred to F-015;
  this feature verifies connectivity only.
