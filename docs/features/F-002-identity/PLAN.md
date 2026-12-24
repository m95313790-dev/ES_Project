# PLAN — F-002 Identity, Registration, Login, Sessions, Password Reset, Email Verification

## Linked SPEC

`docs/features/F-002-identity/SPEC.md` — **Approved 2026-11-19 with two simplifications**: email
verification is optional (no borrow/reserve gate) and access tokens last 1 hour instead of 15
minutes. All other decisions are as originally proposed. ADR-0002 and ADR-0003 are created as part
of this step before implementation begins.

## Dependencies

- **F-001** (committed as `928d16c`): app factory, settings, SQLAlchemy base/engine/session factory,
  Alembic baseline `0001`, F-001 error envelope and `/api/v1` mounting.
- **F-003** follows this feature and owns the RBAC matrix and staff provisioning. F-002 only
  defines role identifiers and assigns `Member` on self-registration.
- **F-011/F-015** later replace the minimal SMTP adapter/outbox retry with a full notification
  worker and operational runbook.

### Intake-gate status (completed 2026-11-19)

`Task-List.md` lists F-002 with links to this SPEC/PLAN. The status was moved to `In Progress`
before implementation and to `In Review` after the Green phase completed, with change-log entries.
ADR-0002 and ADR-0003 were accepted before any implementation code was written.

## Ordered implementation steps

1. Obtain approval of the SPEC decisions and accept ADR-0002 and ADR-0003.
2. Update `Task-List.md` (intake gate) as described above.
3. **Red:** write the tests listed below against the intended public interfaces; run them and
   record the expected failures.
4. **Green — domain (pure rules):** `app/domain/identity/` for email normalization, password
   policy, token purpose/expiry rules, and session rotation decisions. No ORM or FastAPI imports.
5. **Green — ports and settings:** `EmailSender` protocol, JWT/token settings, cookie/CSRF settings;
   add only the fields needed by this feature to `app/core/config.py`.
6. **Green — persistence:** Alembic `0002_identity`, typed ORM models in
   `app/repositories/identity/`, repositories injected with `Session`; no `create_all()`.
7. **Green — application services:** registration, verification, login, refresh, logout, `me`,
   forgot/reset, rate limiting, audit events, outbox dispatch after commit, bootstrap command.
8. **Green — API:** `app/api/v1/routes/identity.py` with Pydantic schemas and dependency-injected
   services; routers stay free of business rules. Register auth dependencies and CSRF middleware.
9. **Refactor:** keep tests green while tightening types, naming, and error codes; ensure no secret
   is logged and every response uses the F-001 envelope.
10. Run the full verification suite; update `Task-List.md`, this PLAN, and README/`.env.example`.

## Tests to write first (Red)

**Unit (pure, no DB/API):**

- email normalization (trim, NFC, lowercase) and rejection of malformed addresses.
- password policy boundaries: 11/12/128/129 characters, letter+digit rule, deny-list match,
  whitespace-only, Unicode NFKC equivalence.
- token purpose and expiry rules (verify 24h, reset 30m, expired/consumed/wrong purpose).
- session rotation decisions: idle/absolute expiry, 60s grace replay, reuse-after-grace revocation.
- rate-limit counter logic at each threshold.

**Integration (SQLite; fake `EmailSender`):**

- registration → Argon2id hash stored, `201` body shape, verification email queued after commit;
  duplicate with different casing → `409`.
- login success/failure, token claims (`sub`, `jti`, `role`, `email_verified`, `iss`, `aud`, `exp`),
  disabled account, timing-equalized failure for unknown email.
- `/auth/me` field allow-list (no hash/token leakage), unverified flag.
- verification and reset token single-use, replay → `400 invalid_token`, wrong purpose rejected.
- forgot-password generic `202` for known and unknown email; no email for unknown address.
- password reset changes hash and revokes all session families.
- refresh rotation, grace-window idempotency, post-grace family revocation, logout revocation.
- CSRF mismatch on cookie-authenticated POST → `403`; bearer client unaffected.
- Access-token lifetime is 1 hour (`exp - iat == 3600`) and an unverified principal is never
  rejected solely for verification state (approved simplifications).
- rate-limit thresholds and window reset → `429 rate_limited`.
- audit rows contain event type/correlation id/hashed IP and no secrets.

**Security/privacy:**

- assert no password/token/hash string appears in response bodies, captured logs, or audit metadata.
- assert cookies are `HttpOnly`, `SameSite=Lax`, `Secure` in production settings, with correct paths.
- concurrency test (SQLite where practical, PostgreSQL in F-015) for duplicate registration and
  simultaneous refresh rotation of the same token: exactly one succeeds.

**Migration:**

- `alembic upgrade head` from `0001` to `0002_identity` creates all tables and constraints.
- `alembic downgrade 0001` drops only F-002 tables, leaving F-001 schema intact; repeatable.

## Test corrections during Green phase

Approved by the user (Option A, 2026-11-19) after the first Green run exposed three flaws in the
Red-phase tests. Each correction fixes the test's setup or expectation without weakening any
assertion; no production shortcut or test-only token backdoor was introduced.

1. **F-001 migration tests (`tests/integration/test_migrations.py`).** The old tests asserted that
   `alembic upgrade head` reached `0001`, which became impossible once the required
   `0002_identity` revision was added. `HEAD_REVISION` is now `0002_identity` for all head
   assertions, and a dedicated round-trip test verifies `0002_identity → 0001 → 0002_identity`.
   The existing base downgrade/repeatability coverage is retained.
2. **Logout CSRF contradiction (`tests/integration/identity/test_login_and_sessions.py`).**
   `test_logout_revokes_refresh_token` sent `POST /api/v1/auth/logout` without a CSRF header while
   `test_csrf_header_is_required_for_cookie_authenticated_post` sent the identical request and
   expected `403 csrf_failed`. Per ADR-0002, logout is a state-changing cookie-authenticated
   request, so the revocation test now reads `dl_csrf` from the client cookies and sends the
   `X-CSRF-Token` header. The CSRF-required test is unchanged. Body-supplied refresh remains exempt.
3. **Placeholder recovery tokens (`tests/integration/identity/test_password_recovery.py`).**
   Three tests posted literal placeholder strings and expected success, which would require a
   test-only token backdoor and violate ADR-0003's 256-bit, hashed, single-use token contract. They
   now read the real raw token from `app.state.email_sender.messages` for the `reset_password` and
   `verify_email` templates via a `_token_from_sender` helper that asserts the message and token
   exist. No acceptance assertion was weakened.

## Migration and rollback approach

- Add one deterministic Alembic revision `0002_identity` after `0001`. Every table gets a working
  `downgrade()`. Use the F-001 naming convention for constraints.
- Upgrade: `alembic upgrade head`. Rollback: `alembic downgrade 0001` (removes identity data —
  documented as destructive for user accounts; take a backup before running in production).
- Never call `create_all()`; tests build schema through Alembic or a transactional fixture derived
  from the same metadata.
- Deployment order: apply migration before releasing code; roll back code before rolling back the
  migration.
- PostgreSQL is authoritative for unique constraints; SQLite tests do not prove production-grade
  concurrency.

## Documentation changes

- ADR-0002 — session tokens, cookies, CSRF, and rotation/reuse detection.
- ADR-0003 — Argon2id parameters, password policy, and hashed single-use reset tokens.
- `Task-List.md`: F-002 status, links, change log (after approval).
- `README.md`: identity endpoints summary and new environment variables.
- `.env.example`: JWT secret, issuer/audience, token lifetimes, SMTP settings, frontend base URL,
  rate-limit and bootstrap settings (no real secrets).
- `docs/SRS.md`: replace the six resolved open questions with references to the approved SPEC.

## Completion checks

- [x] SPEC decisions approved; ADR-0002 and ADR-0003 accepted; `Task-List.md` updated.
- [x] Red phase executed and recorded before implementation code is written (56 failing tests).
- [x] `pytest` passes (unit, integration, security, migration); no external services required.
- [x] `ruff check .`, `ruff format --check .`, and `mypy app` pass.
- [x] Alembic upgrade/downgrade between `0001` and `0002_identity` verified (including the
      `0002 → 0001 → 0002` round-trip).
- [x] No secret/password/token in responses, logs, or audit records (test-asserted).
- [x] No RBAC policy, member profile, borrowing, or frontend code added.
- [x] `Task-List.md` and this PLAN updated with an honest completion report.

### Green-phase completion report (2026-11-19)

Implementation followed the ordered steps: pure domain rules, ports/settings, persistence,
application services, API routes, then full verification. `python -m pytest -q` reports
**72 passed, 1 warning** (the warning is Starlette's `httpx` deprecation notice, unrelated to
F-002). `ruff check .`, `ruff format --check .`, and `mypy app` all pass.

Delivered surfaces: nine `/api/v1/auth/*` endpoints, JWT access tokens with 1-hour lifetime,
rotating opaque refresh tokens with idle/absolute caps and grace-window replay handling,
Argon2id password hashing, hashed single-use verification/reset tokens dispatched through a fake
SMTP adapter after commit, rate limits, audit events, an after-commit outbox, and an offline
Admin bootstrap command.

Known limitations carried forward: no dedicated outbox worker (F-011/F-015), no PostgreSQL
concurrency tests for refresh rotation (F-015), and an access token remains usable for up to one
hour after logout (accepted in ADR-0002). Status is `In Review` pending human verification.

### Post-review defect fix: outbox retry storm (2026-11-27)

Registration looked broken in the browser: it took 28–34 s and kept getting slower. Each request
dispatched *every* unsent outbox row, and with the developer SMTP server absent each attempt costs
~4 s on Windows; failed rows were retried forever regardless of `attempts` or `next_attempt_at`.
`dispatch_pending_emails` now selects only rows with `sent_at IS NULL`, `attempts <
outbox_max_attempts`, and a due `next_attempt_at`; exhausted messages stay queued for review. A
regression test asserts that exhausted and backed-off rows are not retried. Measured after the fix:
registration returns in ~4 s and no longer grows with the backlog; 78 tests pass, ruff
check/format pass. Undeliverable pending verification rows in the local dev database were removed so
the demo starts clean (verification is optional in F-002).

## ADR requirement (yes/no and why)

**Yes — two ADRs are required.**

- **ADR-0002 (Session and authentication transport):** choice of JWT access tokens plus rotating
  opaque refresh tokens, cookie vs bearer modes, CSRF, idle/absolute lifetimes, and reuse detection
  changes security posture and creates a long-lived cross-feature contract.
- **ADR-0003 (Password policy and credential recovery):** Argon2id parameters, Unicode handling,
  hashed single-use reset tokens, URL-fragment delivery, and after-commit email dispatch are
  long-lived security decisions that all future account features depend on.

Role boundaries, email uniqueness, and Alembic usage are already fixed by `AGENTS.md` /
`docs/ARCHITECTURE.md` and need no additional ADR beyond the decisions recorded in the SPEC.

## Original scope of the intake step (superseded)

The intake step initially created only `SPEC.md` and `PLAN.md`. The user later approved the full
Red and Green phases; the implementation and verification deliverables are recorded above.
