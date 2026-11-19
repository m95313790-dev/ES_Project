# AGENTS.md — Digital Library Management System

## 1. Mission and product context

You are contributing to a production-minded **Digital Library Management System** built as a **Modular Monolith**. The system manages book registration, borrowing and renewal, search, book reservation, member management, and overdue fines.

**Three primary user roles:**

1. **Member (عضو کتابخانه)** — searches books, reserves, borrows, renews, views fines and borrowing history.
2. **Librarian (کتابدار)** — manages books and copies, processes borrowing/returns, manages reservations, manages member accounts.
3. **Platform Administrator (مدیر)** — full system access, fine policy configuration, user role management, reporting, audit.

**Critical invariant:** No double borrowing of the same physical copy. A `BookCopy` cannot have two active borrow records at the same time.

Your job is to make the smallest correct, maintainable, secure change that satisfies an approved specification. Do not silently expand scope.

## 2. Source-of-truth hierarchy

When instructions conflict, use this order:

1. Explicit user instruction for the current task.
2. Approved feature `SPEC.md`.
3. Approved feature `PLAN.md`.
4. Accepted ADRs in `docs/adr/`.
5. `docs/SRS.md` and `docs/ARCHITECTURE.md`.
6. Existing implementation and tests.
7. Your assumptions.

Never treat an assumption as an approved requirement. Record unresolved product or technical questions in the feature spec.

## 3. Mandatory feature intake gate

Before implementing any new feature or material behavior change:

1. Read this file and the relevant architecture, SRS, ADRs, and existing code.
2. Add the feature to `Task-List.md` with a unique ID, owner/status, dependencies, priority, and links to its documents.
3. Create a feature folder: `docs/features/<FEATURE-ID>-<short-name>/`.
4. Create both `SPEC.md` and `PLAN.md` in that folder.
5. In `SPEC.md`, define problem, actors, scope, non-goals, user journey, requirements, business rules, API/UI behavior, data impact, security/privacy, edge cases, and measurable acceptance criteria.
6. In `PLAN.md`, list ordered implementation steps, tests to write first, migration/rollback approach, documentation changes, and completion checks.
7. Identify architectural decisions. If a decision changes system boundaries, data model strategy, consistency, security, deployment, integrations, or a long-lived dependency, create an ADR under `docs/adr/`. If no ADR is needed, state why in the plan.
8. Obtain human approval of the specification and plan when the work changes product behavior, data contracts, security, or architecture.
9. Only then begin implementation.

Do not create empty placeholder specs merely to bypass this gate.

## 4. Required development method: TDD

Use Red → Green → Refactor for every behavior change:

1. **Red:** Write a focused test that expresses the required behavior and fails for the expected reason.
2. **Green:** Implement the minimum code needed to pass the test.
3. **Refactor:** Improve structure without changing behavior; keep the tests green.
4. Add regression tests for discovered defects.
5. Run the relevant test suite after each meaningful change.

Do not write implementation first and retroactively add superficial tests. Tests must assert observable behavior, not private implementation details.

### Test layers

- Unit tests: pure business rules, validation, fine calculations, eligibility checks.
- Integration tests: database repositories, transactions, API endpoints, migrations.
- Contract tests: API schemas and integration payloads.
- End-to-end tests: critical journeys across browser and API.
- Security tests: authorization boundaries, object-level access, input validation, rate limits.
- Concurrency tests: simultaneous borrow attempts on the same `BookCopy`. These must run against PostgreSQL.

SQLite is useful for fast local tests, but it is not a substitute for PostgreSQL integration tests. Do not claim production-grade borrowing concurrency based only on SQLite test results.

## 5. Architecture principles

- Start with a **modular monolith** and explicit domain boundaries.
- Keep business rules out of FastAPI route handlers and Vue components.
- Separate API, application/use-case, domain, and infrastructure concerns.
- Depend on interfaces/ports in application logic; isolate database, email, and notification vendors behind adapters.
- Use dependency injection at module boundaries.
- Prefer boring, proven technology over novelty.
- Avoid premature microservices, event sourcing, CQRS, and unnecessary abstractions.
- Make important side effects explicit and observable.
- Use UTC for persisted instants; store the library's IANA timezone for interpreting due dates and fine calculations.

## 6. Backend rules

- Use Python type hints throughout production code.
- Use FastAPI routers only for HTTP concerns: parsing, authentication context, response mapping, and status codes.
- Put use cases in application services and invariants in domain logic.
- Use Pydantic request/response schemas; never expose ORM objects directly.
- Use SQLAlchemy 2.x typed mappings and explicit transaction boundaries.
- Use Alembic for every schema change. Never rely on `create_all()` in production.
- Keep database sessions request-scoped and close them reliably.
- Do not perform network calls while holding a database transaction or row lock.
- Use stable error codes and a consistent error response envelope.
- Validate ownership and authorization server-side on every protected operation.
- Use pagination for potentially unbounded collections.
- Use idempotency keys for borrow creation, renewal, and other retry-sensitive commands.
- Do not log passwords, access tokens, or unnecessary personal data.

## 7. Borrowing and time correctness rules

Borrowing correctness is a critical invariant:

- A `BookCopy` must never have two active borrow records at the same time.
- Availability shown to a member is advisory. The borrow command must revalidate availability inside the authoritative database transaction.
- Use a consistent interval convention for reservations: **half-open intervals `[start, end)`**.
- Store borrow timestamps in UTC. Store the library's IANA timezone (e.g., `Asia/Tehran`) for interpreting due dates and displaying local time.
- Define behavior for daylight-saving transitions and repeated local times. Do not silently guess.
- Include borrowing duration, max renewals, reservation pickup window, and fine grace period in eligibility calculations.
- A borrow record must retain a snapshot of material terms at borrow time (book title, copy identifier, due date, fine policy version) so later edits do not rewrite history.
- Use database-level protection where possible. PostgreSQL is authoritative for double-borrow prevention; evaluate a partial unique index on active borrows per `BookCopy`, or a transaction/locking strategy with equivalent guarantees. Document the chosen implementation in an ADR.
- Handle duplicate client retries with idempotency keys.
- Never rely on frontend checks to prevent double borrowing.

## 8. Frontend rules

- Use Vue 3 Composition API with TypeScript and `<script setup>`.
- Keep pages, reusable components, composables, API clients, stores, and domain-specific view models separate.
- Use Pinia for shared client state only where needed; do not mirror all server state globally.
- Use a typed API client generated from or checked against the OpenAPI schema.
- Centralize authentication handling, error mapping, and request correlation.
- Validate forms for usability, but treat backend validation as authoritative.
- Provide loading, empty, success, error, and retry states.
- Ensure keyboard navigation, semantic HTML, visible focus, labels, and accessible error messages.
- Do not put authorization decisions only in the UI.
- Avoid giant components and duplicated business logic.

## 9. API and compatibility

- Prefix public APIs with `/api/v1`.
- Use explicit request and response schemas.
- Use consistent naming, status codes, pagination, filtering, and error structures.
- Do not make breaking API changes without a documented migration/deprecation plan.
- Keep OpenAPI accurate and review generated schema changes.
- Use UTC ISO 8601 timestamps in API payloads and include timezone identifiers where local date interpretation is required.

## 10. Security and privacy baseline

- Apply least privilege and deny by default.
- Enforce role permissions and resource ownership in backend use cases.
- Hash passwords using a modern password-hashing algorithm such as Argon2id via a maintained library.
- Use secure, HttpOnly, SameSite cookies for browser sessions where feasible.
- Protect state-changing cookie-authenticated requests against CSRF.
- Rate-limit login, password reset, search, and borrow endpoints.
- Verify email addresses before enabling sensitive account actions.
- Use short-lived, single-use password-reset tokens.
- Validate uploads by type, size, and content; store outside the web root.
- Keep secrets out of source control and frontend bundles.
- Maintain audit records for privileged actions and important borrowing state transitions.
- Define retention, export, and deletion processes for personal data.
- Do not claim legal compliance (GDPR or otherwise) without a documented legal and operational review.

## 11. Database and migrations

- SQLite is the default local development database and may be used for fast unit/integration tests that do not depend on PostgreSQL-specific behavior.
- PostgreSQL is the production database and the authoritative database for concurrency, locking, and exclusion constraints.
- Use SQLAlchemy 2.x and Alembic.
- Keep migrations deterministic, reviewed, and reversible where practical.
- Test migrations from the previous released schema against PostgreSQL.
- Avoid SQLite-specific SQL in application logic.
- Use portable types and constraints where possible; isolate PostgreSQL-specific features behind migrations/repositories and document them.
- Never use SQLite in production.

## 12. External integrations and side effects

- Email and SMS notification providers must be behind adapter interfaces.
- Use an outbox pattern for reliable delivery of notifications when required.
- Do not send an email before the database transaction commits.
- Make webhook handlers authenticated, idempotent, and replay-safe.
- Retry transient failures with bounded exponential backoff; route exhausted failures to a reviewable failure state.

## 13. Observability and operations

- Use structured logs with request/correlation IDs.
- Expose health and readiness endpoints without leaking internals.
- Record metrics for API latency, error rates, borrow conflicts, notification failures, and integration failures.
- Provide database backups, restore tests, migration procedures, and an incident runbook before production launch.
- Define retention and redaction for logs.

## 14. Code quality

- Follow the repository's formatter, linter, and type-checker configuration.
- Prefer clear names and small functions with one responsibility.
- Avoid broad exception catches; translate known exceptions at boundaries.
- Never suppress a failing test or weaken an assertion just to obtain a green build.
- Do not add dependencies without explaining why.
- Remove dead code and unused dependencies introduced by your change.
- Do not add TODO comments as a substitute for completing required work. If deferred, create a tracked task.

## 15. Required workflow for every task

Before editing:
- Inspect repository structure, relevant modules, tests, and docs.
- Read linked SPEC, PLAN, and ADRs.
- Confirm the task is approved and not blocked.
- State assumptions and likely files to change in your work plan.

During work:
- Follow TDD.
- Keep changes scoped.
- Update tests, API schemas, migrations, docs, and examples together.
- Never fabricate command output or claim tests ran if they did not.

Before completion:
- Run formatter and linter.
- Run type checks.
- Run focused tests, then the relevant full suite.
- Run PostgreSQL integration/concurrency tests when the feature touches persistence or borrowing correctness.
- Review migration upgrade and rollback behavior.
- Check authorization and privacy implications.
- Update `Task-List.md`, feature `PLAN.md`, and relevant docs.
- Report exactly what changed, commands actually run, results, known limitations, and follow-up tasks.

## 16. Definition of Ready (DoR)

A feature is Ready only when:
- It has a Task-List entry and unique ID.
- `SPEC.md` and `PLAN.md` exist and are reviewed.
- User journey and acceptance criteria are testable.
- Dependencies and non-goals are explicit.
- Data/API/security implications are identified.
- Required ADRs exist or the plan records why none is required.
- Test strategy is defined, including PostgreSQL tests when relevant.

## 17. Definition of Done (DoD)

A feature is Done only when:
- All acceptance criteria pass.
- TDD evidence exists in the test suite.
- Relevant unit, integration, and E2E tests pass.
- PostgreSQL-specific tests pass where applicable.
- Authorization, validation, error, and edge cases are covered.
- Migrations and rollback notes are complete.
- API documentation and user-facing behavior are updated.
- Logs/metrics are adequate for operations.
- No known critical security or data-integrity defect remains.
- `Task-List.md` and `PLAN.md` are updated.
- The agent provides an honest completion report.

## 18. Agent communication protocol

For each task, report:
1. Task ID and linked specification.
2. Understanding of expected behavior.
3. Assumptions and unresolved questions.
4. Planned files/modules and tests.
5. Implementation summary.
6. Tests and commands actually executed with results.
7. Migration/operational impact.
8. Remaining risks or follow-up tasks.

If asked to implement a feature without its SPEC/PLAN, stop at the intake gate and create or request approval for those documents. Do not bypass this rule because the requested change appears small.