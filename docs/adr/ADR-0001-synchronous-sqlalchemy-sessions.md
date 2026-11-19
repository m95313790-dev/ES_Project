# ADR-0001 — Synchronous SQLAlchemy 2.x Sessions in FastAPI

## Status

Accepted

## Context

`AGENTS.md` mandates SQLAlchemy 2.x typed mappings, explicit transaction boundaries,
request-scoped sessions, and no network calls while holding a transaction. It does not choose
between synchronous and asynchronous database access. `docs/ARCHITECTURE.md` likewise leaves the
persistence execution model open.

The library domain is dominated by small, transactional operations (borrow, return, renew,
reserve) with strict consistency requirements. Availability must be revalidated inside the
authoritative transaction, and PostgreSQL row locks / partial unique indexes are central to the
double-borrow invariant.

## Decision

Use **synchronous SQLAlchemy 2.x** with the standard `psycopg`/`pysqlite` drivers:

- FastAPI route handlers and use cases are declared as regular `def` functions so that FastAPI
  runs them in its threadpool. `async def` is reserved for genuinely asynchronous I/O that has no
  synchronous alternative.
- A single `Engine` per application instance is created in `create_app()` and stored on
  `app.state`; it is disposed on shutdown.
- A `sessionmaker` produces a request-scoped `Session` via the `get_db_session` dependency.
  Sessions are closed when the request ends; use cases own `commit()`/`rollback()` boundaries.
- Repositories accept an injected `Session` and never create their own engines or sessions.
- Tests inject a session/engine factory bound to SQLite (fast) or PostgreSQL (authoritative
  concurrency tests), without changing production code paths.

## Consequences

- Straightforward, well-understood transaction and locking semantics; blocking calls cannot stall
  the event loop because they execute in the threadpool.
- All repository and use-case code shares one execution style; mixing sync and async access is
  explicitly disallowed.
- A very high-concurrency deployment would need more worker threads/processes rather than async
  I/O. This is acceptable for a library system and can be revisited with evidence.
- Streaming mobile-scale workloads are out of scope for the initial release.

## Alternatives considered

- **Async SQLAlchemy with `asyncpg`:** higher concurrency for I/O-bound workloads, but more
  complex session/transaction handling, async test fixtures, and no meaningful benefit for the
  expected load. Rejected for the initial release.
- **Sync SQLAlchemy inside `async def` handlers:** would block the event loop. Rejected.
- **Per-request engine creation:** wasteful and complicates pooling and shutdown. Rejected.

## Links

- `docs/features/F-001-foundation/SPEC.md`
- `docs/features/F-001-foundation/PLAN.md`
- `AGENTS.md` §6, §7, §11
- `docs/ARCHITECTURE.md`
