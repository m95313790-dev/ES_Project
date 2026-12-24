# SPEC — F-026 Role journeys and Playwright end-to-end tests

> Status: **Implemented, In Review (2026-11-29)**. Requested on 2026-11-29: «به ازای هر کاربر ولیت
> امکانات نرم‌افزار بعد Journey را تولید کنید بعد به ازای تمام این جریان کاربری end to end تست تولید
> کنید (Playwright) بعد تست‌ها را اجرا کنید (این فرایند را به AGENTS.md اضافه کنید)».

## Problem

The frontend has 45 Vitest component tests, but nothing exercises the application as a user does. The
component tests mount single views with stubs; they cannot catch a broken route guard, an API contract
mismatch, a selector that disappeared, or a journey that only works because a test double returned
data. The owner asked for role-by-role capability inventories, a journey for each role, browser tests
for every journey, an actual run of those tests, and the process recorded as repository policy.

## Actors

- **Guest (بازدیدکننده)** — browsing only.
- **Member (عضو کتابخانه)** — signed-in account.
- **Librarian (کتابدار)** — role exists in RBAC vocabulary, no surface yet.
- **Administrator (مدیر سامانه)** — the console.

## Scope

1. One journey document per role under `docs/journeys/`, each opening with a capability inventory that
   separates **Available** capabilities from **Planned** ones and names the blocking feature.
2. A Playwright suite in `frontend/e2e/` that runs every **Available** journey against the real Vue app
   and the real FastAPI app:
   - `guest.spec.ts` — 6 journeys,
   - `member.spec.ts` — 6 journeys (real account, real session),
   - `admin.spec.ts` — 5 journeys.
3. A local member fixture created through the public API (`e2e.member@library.local`) so the member
   journeys do not depend on a hand-made account.
4. `frontend/playwright.config.ts` reusing the running dev servers (and starting them when absent),
   plus the `npm run test:e2e` script.
5. `AGENTS.md` gains a numbered section that makes this process mandatory for every future
   capability change.
6. `Task-List.md` gains this feature and the file-ownership row.

## Non-goals

- No product behaviour change, no new route, no new API, no librarian UI.
- No E2E for the planner-only librarian journeys: a test would only assert that nothing exists.
- No CI workflow, no visual-regression snapshots, no cross-browser matrix (Chromium only), no
  performance/accessibility audit.
- No PostgreSQL concurrency test (that remains F-007's responsibility).
- No test may create fabricated product data; the only writes are the fixture account and the
  registration journey's own account, both in the development database.

## Role journeys

The journeys and their observable steps live in:

- `docs/journeys/guest.md` — J-G1…J-G6,
- `docs/journeys/member.md` — J-M1…J-M6,
- `docs/journeys/librarian.md` — J-L1…J-L5, all **Planned**, mapped to their blocking features,
- `docs/journeys/admin.md` — J-A1…J-A5.

Each implemented journey names the Playwright test that proves it; each test title starts with the
journey id.

## Requirements

- **R1** — `docs/journeys/` contains one document per role plus an index. Every capability row states
  `Available` with its owner or `Planned` with its blocker.
- **R2** — Every **Available** journey has at least one Playwright test whose title starts with its
  journey id; no **Planned** journey has a test.
- **R3** — Tests drive the UI through accessible selectors (role/label/URL) or stable class hooks, and
  assert what the user sees: headings, counts in `fa-IR` digits, status text, URLs.
- **R4** — The suite is self-preparing: `ensureMemberAccount()` logs in and registers only when the
  account is missing, and fails with an actionable message when the stored password differs.
- **R5** — `frontend/playwright.config.ts` uses `baseURL = http://127.0.0.1:5173`, Chromium, one worker
  (the sign-in endpoint is rate limited and the session is per-tab), and `reuseExistingServer: true`
  for both the Vite server (5173) and FastAPI (8000).
- **R6** — `npm run test:e2e` runs the suite from `frontend/`; `npm run test` (Vitest) keeps excluding
  `e2e/`, so component tests and browser tests never double-run.
- **R7** — `AGENTS.md` documents the process: inventory → journey document → Playwright test → run →
  report; it also forbids inventing capabilities to satisfy a test and records the artifact/credential
  rules.
- **R8** — Test artifacts (`playwright-report/`, `test-results/`, install logs) stay out of version
  control.

## Data impact

- Reads `frontend/src/data/books.json` through the app (50 titles, 7 groups, 12 discounted titles).
- Creates `e2e.member@library.local` in `library_dev.db` on the first run, and one
  `e2e.signup.<timestamp>@library.local` account per registration-journey run. Both are development
  data; no production database, migration, or schema change.
- `localStorage` keys used by the journeys: `library.shelf.v1`, `library.holds.v1`,
  `library.theme.v1` — ids only, as specified by F-020/F-022.

## Security and privacy

- The member fixture password is a development-only constant in `frontend/e2e/fixtures.ts`; it guards
  no real data and never reaches a production build (the file is not imported by `src/`).
- The admin shortcut used by `admin.spec.ts` is the existing `import.meta.env.DEV` block; tests run
  against the Vite dev server, so the production bundle still has no credentials.
- Tests assert that a member is refused `/admin`; they do not bypass the guard or the API.
- Traces are kept on failure only, and they stay in the ignored `test-results/` folder.

## Edge cases

- Account exists with a different password → global failure with the remediation message instead of a
  silent 409.
- Backend not running → Playwright starts it (or fails with its health URL); the suite never falls back
  to mocked API responses.
- A previous member test leaves a shelf id in storage → each test gets a fresh browser context, so
  device state does not leak.
- Persian digits: expectations use `fa-IR` formatting (`۵۰`, `۱۲`, `۱ نتیجه`), matching the UI.
- The registration journey uses a unique email per run, so re-runs do not collide.

## Acceptance criteria

1. `cd frontend && npm run test:e2e` passes all 17 tests on Chromium against the real servers.
2. `npm run test`, `npm run typecheck`, and `npm run build` still pass (no regression, E2E excluded).
3. `docs/journeys/` has the index, four role documents, and every implemented journey names its test.
4. `AGENTS.md` contains the mandatory process, and `Task-List.md` records F-026 and the new files.
5. An honest report is given: what was executed, with real counts, and what remains unverified
   (librarian journeys, non-Chromium browsers, CI).
