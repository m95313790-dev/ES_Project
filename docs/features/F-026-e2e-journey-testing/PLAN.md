# PLAN — F-026 Role journeys and Playwright end-to-end tests

Linked specification: `docs/features/F-026-e2e-journey-testing/SPEC.md`.
Journey documents: `docs/journeys/`.

## Why no ADR

This change adds a test harness and documentation. It introduces no API, data model, boundary,
integration, deployment, or security decision; the browsers and servers already exist and the new
dependency (`@playwright/test`) is a development-only test runner with no runtime footprint. No ADR is
required.

## Red → Green → Refactor

1. **Red** — the journeys were written first (`docs/journeys/*.md`) and the Playwright specs were
   written against them (17 tests) before the suite had ever run. They start red by construction: no
   Browsers were installed, and the member fixture did not exist yet.
2. **Green** — install `@playwright/test`, download Chromium, add the fixture that seeds the member
   account, and run the suite until every journey passes against the real app.
3. **Refactor** — keep selectors role/label-based, remove duplicated navigation, and make the fixture
   fail loudly on a password mismatch instead of re-registering blindly.

## Ordered steps

1. Inventory every implemented capability per role from `Task-List.md`, the router, and the views;
   write `docs/journeys/README.md` plus `guest.md`, `member.md`, `librarian.md`, `admin.md`.
2. Add `@playwright/test` as a dev dependency and install the Chromium browser locally.
3. Add `frontend/playwright.config.ts` (Chromium, one worker, `baseURL` 5173, reuse or start both
   servers, `trace` on failure, list reporter only).
4. Add `frontend/e2e/fixtures.ts`: the member account, `ensureMemberAccount()`, `signIn()`, and
   `signInAsAdmin()`.
5. Write `guest.spec.ts` (J-G1…J-G6), `member.spec.ts` (J-M1…J-M6), `admin.spec.ts` (J-A1…J-A5).
6. Add `"test:e2e": "playwright test"` to `frontend/package.json` and ignore the report/result folders.
7. Run the suite, fix real mismatches (selectors, counts, navigation) without weakening assertions.
8. Re-run Vitest, typecheck, and the production build to prove the E2E addition changed no product
   behaviour.
9. Record the process in `AGENTS.md` §20, register F-026 in `Task-List.md`, and add the file-ownership
   row for `frontend/e2e/**`, `frontend/playwright.config.ts`, and `docs/journeys/**`.

## Tests written (first)

| File | Tests | Journeys |
|---|---:|---|
| `frontend/e2e/journeys/guest.spec.ts` | 6 | J-G1…J-G6 |
| `frontend/e2e/journeys/member.spec.ts` | 6 | J-M1…J-M6 |
| `frontend/e2e/journeys/admin.spec.ts` | 5 | J-A1…J-A5 |

## Migration / rollback

- No migration. Rollback is deleting `frontend/e2e/`, `frontend/playwright.config.ts`, the
  `test:e2e` script, `docs/journeys/`, this folder, and the F-026 rows; the application is untouched.
- The two development accounts in `library_dev.db` can be removed with a delete on `identity_user`
  (they own sessions/outbox rows only).

## Documentation changes

- New: `docs/journeys/README.md`, `guest.md`, `member.md`, `librarian.md`, `admin.md`, this SPEC/PLAN.
- Updated: `AGENTS.md` (§20 mandatory process), `Task-List.md` (F-026 row, ownership row, change log).

## Completion checks

- [x] `docs/journeys/` documents four roles with an Available/Planned inventory.
- [x] 17 Playwright tests exist and their titles carry journey ids.
- [x] `cd frontend && npm run test:e2e` executed against the real servers.
- [x] `npm run test`, `npm run typecheck`, and `npm run build` re-executed.
- [x] `AGENTS.md` §20 and `Task-List.md` updated.
- [ ] Librarian journeys cannot be tested until F-004/F-005/F-007/F-009/F-013 land.
- [ ] CI does not run the suite yet; it is a local, on-demand gate.

## Completion report (2026-11-29)

- Tooling: `@playwright/test` 1.56.1 added to `frontend/devDependencies`; Chromium 1194 and the
  headless shell downloaded to `%LOCALAPPDATA%\ms-playwright` (~149 MB).
- Servers: the suite reused the already-running Vite dev server on 5173 and FastAPI on 8000 — both
  returned 200 before the run; the config can also start them itself.
- Result: 17 passed, 0 failed (recorded in the change report).
- Product code untouched; only tests, config, dev dependency, and documentation changed.
