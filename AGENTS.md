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


## 19. Frontend reference and multi-tool coordination

- The approved sign-in reference is `https://ketabrah.com/users/signin` (observed 2026-11-27): dark
  page `#131313`, green accent `#5e942b`, filled `#282a2c` inputs with 10px radius, solid green
  primary button, 400px column. The earlier read-only copy at
  `E:\talebi\extracted\auction-shop-dev\` (React + Tailwind) is a historical reference only. This
  repository's frontend is Vue 3 + TypeScript with hand-written CSS tokens: port layout, spacing,
  colours, and copy, never React components, Tailwind classes, vendor assets, or `package.json`.
- The sign-in look is owned by `frontend/src/components/auth/AuthShell.vue`,
  `frontend/src/components/ui/FormField.vue`, `frontend/src/views/LoginView.vue`, and
  `frontend/src/styles/tokens.css`. Restyle there; do not add a second login page, a CSS framework,
  or a separate theme store.
- The post-login landing is `frontend/src/views/DashboardView.vue` (route `/dashboard`): the
  ketabrah-style book catalog (F-018) inside `frontend/src/components/layout/CatalogHeader.vue`,
  which owns the brand, nav, account chip, and logout through `POST /api/v1/auth/logout`. A
  development-only «ورود به پنل مدیریت» shortcut in `LoginView.vue` signs in with
  `VITE_DEMO_ADMIN_EMAIL`/`VITE_DEMO_ADMIN_PASSWORD` from the gitignored
  `frontend/.env.development` and lands on `/admin`; it must stay behind `import.meta.env.DEV` with
  no role bypass, and production builds must never carry those values. The Admin account itself is
  created offline with `python -m app.services.identity.bootstrap`. Styles are
  the `.dash-*`, `.catalog-*`, and `.book-*` blocks in `frontend/src/styles/tokens.css`; `/login`
  and `/signup` must keep pushing `/dashboard` after success. The catalog and book detail are public
  (guest browsing); only `/profile` and `/admin` are guarded, and the header must show «ورود» and
  «ثبت‌نام» instead of the account chip for guests.
- The F-018 catalog is presentation-only demo data. Metadata lives in
  `frontend/src/data/books.ts` and was taken from public ketabrah.com book pages on 2026-11-27;
  covers live in `frontend/public/covers/` as `<id>.jpg` and must stay local (no hotlinking, no
  runtime calls to ketabrah.com). `frontend/src/views/BookDetailView.vue` (`/books/:id`) must keep
  the borrow action disabled and attributed until F-005/F-007 exist; do not invent stock, loans, or
  prices, and keep the source note visible.
- The support entry (F-019) is `frontend/src/components/layout/SupportWidget.vue` plus
  `frontend/src/views/SupportView.vue` (`/support`). The fixed «سوالی دارید؟» link belongs on
  browsing pages only (hidden on login/signup and on `/support`), and the page must stay honest that
  chat/ticket support is not implemented — never add fake support emails or phone numbers.
- The F-020 professional UX surfaces are `frontend/src/stores/shelf.ts`, `frontend/src/stores/theme.ts`,
  `frontend/src/views/AccountView.vue`, and `frontend/src/views/PrivacyView.vue`. `localStorage` may
  hold only `library.shelf.v1`, `library.holds.v1` (book ids only), and `library.theme.v1`; never
  tokens, passwords, email, or history. Loan, queue, and notification sections must stay honest empty
  states until F-007/F-009/F-011 exist; do not invent due dates, queue positions, or reminders.
  Backend-dependent professional features are tracked in F-021 and are not part of the UI build.
- F-023 owns the visual language: `frontend/src/styles/tokens.css` (the F-023 block: fonts, glass
  header, hero, spotlight, card polish, detail glow, footer, reduced motion), `frontend/public/fonts/`
  (Vazirmatn, SIL OFL — bundled, never a runtime CDN), and `frontend/src/components/layout/SiteFooter.vue`.
  Keep new surfaces on the `.dash-page` tokens so both themes work; the spotlight is data-derived
  from `BOOKS` and must stay hidden while a filter or query is active.
- Back navigation is one shared control, `frontend/src/components/layout/BackLink.vue` (rendered by
  `CatalogHeader`, `AuthShell`, `ProfileView`, `ForbiddenView`, and `AdminShell`). It calls
  `router.back()` when the session has in-app history and otherwise pushes `/dashboard`; it is hidden
  on the catalog home. Do not add a second back button inside individual pages.
- F-022 owns the public shelf page `frontend/src/views/ShelfView.vue` (`/shelf`), the shared grid
  `frontend/src/components/shelf/ShelfGrid.vue`, and `frontend/src/stores/holds.ts`. The «قفسهٔ من»
  navigation entry sits between «داشبورد من» and «پشتیبانی» in `CatalogHeader.vue`. «رزرو کتاب» on
  `/books/:id` records a device-local request only — keep the note that the server-side reservation
  queue (F-009) is not live; never render availability, queue position, or pickup dates.
- F-024 owns the admin console: `frontend/src/components/layout/AdminShell.vue` and
  `frontend/src/views/admin/` (`AdminHomeView` at `/admin`, `AdminBooksView` at `/admin/books`, both
  children of the shell's `<RouterView />`). Every number there is derived from `BOOKS`; the user,
  loan/fine, and report areas stay labelled `به زودی` until F-003/F-007/F-008/F-013 — never invent
  counts, queues, or due dates. «پنل مدیر» appears in `CatalogHeader` and on `/account` only for
  `role === 'Admin'`. The route guard is UX-only; backend RBAC stays authoritative. The console has
  its own fixed black-and-green palette (`.admin-console`, `--a-*` tokens mirroring the catalog
  `#101211`/`#191b19`/`#7fb33c` colours) and deliberately does not follow the light/dark toggle, so
  there is no theme toggle in `AdminShell`; don't reintroduce one. Its topbar search
  pushes `/admin/books?q=…`, which `AdminBooksView` must keep syncing with `route.query.q`. Book
title/details links and the overview deal list go to the admin-only `/admin/books/:id`
(`AdminBookDetailView`: cover, specifications, price/discount, publisher summary), not to the public
`/books/:id`; keep that page read-only and behind `meta.requiresAdmin`.
- F-025 owns the catalog search control and demo discounts: `DashboardView.vue`'s
  `.catalog-search` form (`draft` vs committed `query`; «جست‌وجو» submit + `×` clear; typing only
  feeds suggestions), the «تخفیف‌های ویژه» shelf, card/detail badges, `Book.discountPercent` in
  `frontend/src/data/books.json`, and `originalPrice`/`formatPercent` in
  `frontend/src/utils/format.ts`. Discount percentages are demo data and the page note must say so;
  never claim they came from ketabrah or attach a checkout/stock meaning to them.
- Several AI tools edit this repository. Read `git status` first, keep changes inside the files your
  task owns (see the Tool coordination table in `Task-List.md`), and do not rename, move, or reformat
  files you do not own.
- Frontend commands: Node/npm are not on `PATH`. Use the portable toolchain at
  `C:\Users\Afifeh\AppData\Local\Temp\opencode\node-portable\node-v22.23.5-win-x64`
  (add it to `PATH` for the session). Bun's bundled `vue-tsc` cannot resolve `.vue` shims, so run
  `npm run typecheck`, `npm run test`, and `npm run build` with that Node, not with Bun.
- Every material change must update `Task-List.md` and the owning feature's `SPEC.md`/`PLAN.md` in the
  same change.

## 20. Role journeys and end-to-end testing (Playwright) — required process

Every capability change must be reflected in the browser-level journey suite. The process is
mandatory, in this order:

1. **Inventory capabilities per role.** For each role — Guest (بازدیدکننده), Member (عضو کتابخانه),
   Librarian (کتابدار), Administrator (مدیر سامانه) — list what the product can actually do *today*
   and what is still waiting on a feature. Only merged behaviour counts; a `Planned` capability names
   its blocking feature id. Never present an unimplemented capability as available.
2. **Write the journey.** Each role owns a document in `docs/journeys/` (`guest.md`, `member.md`,
   `librarian.md`, `admin.md`, indexed by `README.md`). A journey is numbered (`J-G1`, `J-M1`, `J-L1`,
   `J-A1`), lists ordered user steps with the observable expected result, and names its Playwright
   test. `Planned` journeys stay documented without a test — do not write a test that only asserts
   something is missing.
3. **Generate the E2E test.** One spec per role in `frontend/e2e/journeys/<role>.spec.ts`. The test
   title starts with the journey id (`J-M3: …`), so a failure names the regressed journey. Drive the
   UI through accessible selectors (`getByRole`, labels, URLs) or stable class hooks, assert visible
   outcomes (`fa-IR` counts, headings, status text), and give each test its own browser context.
4. **Run the suite.** `cd frontend && npm run test:e2e`. It needs the real FastAPI app and the real Vue
   app: `frontend/playwright.config.ts` reuses servers already listening on 8000/5173 and starts them
   when they are absent. Report the executed command and the actual pass/fail counts; never claim a
   run that did not happen.
5. **Update the records in the same change.** Journey document, `Task-List.md`, and the owning
   feature's `SPEC.md`/`PLAN.md`. If a capability is added or removed, the journey changes with it.

Rules:

- Tests assert only data the product can produce (catalog data, the signed-in profile, device-local
  shelf/holds). Never invent loans, queues, due dates, fines, or reports to make a journey pass.
- Do not weaken or skip a journey to get a green run. Fix the cause; if a journey is genuinely blocked,
  mark it `Planned` in the document and say so in the report.
- Development fixtures live in `frontend/e2e/fixtures.ts`. The member account
  (`e2e.member@library.local`) is seeded through the public API on first use; the administrator is the
  bootstrapped `admin@library.local` reached through the existing `import.meta.env.DEV` shortcut, so no
  credential enters `src/` or a production bundle. `e2e/` is excluded from `tsconfig.json` and from
  Vitest (`src/**/*.test.ts`), so browser tests never run twice.
- Chromium only, one worker: the sign-in endpoint is rate limited and the session is per-tab.
  `playwright-report/`, `test-results/`, and `playwright-install.log` are ignored; keep traces and
  screenshots out of git.
- This suite is a local gate. CI integration and librarian journeys stay open until F-013 lands.
