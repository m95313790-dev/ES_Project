# PLAN — F-017 Vue Frontend Foundation: Persian Auth + Admin Shell

## Linked documents

- `docs/features/F-017-vue-admin-shell/SPEC.md`
- `docs/adr/0004-vue-frontend-stack.md`
- Reference (read-only, outside this repo): `E:\talebi\extracted\auction-shop-dev\`
- Sign-in visual reference (2026-11-27): `https://ketabrah.com/users/signin` — dark page, green
  accent, filled inputs, solid green button. Observed values are recorded in SPEC R14.
- The member dashboard (`/dashboard`, SPEC R15) reuses that palette in a top-bar shell and shows only
  `/me` data plus labelled empty states; it is the post-login landing since 2026-11-27.

## Dependencies and blocker

- F-002 identity API is complete and verified.
- F-016 is superseded as the browser entry point; its page routes and tests will be updated.
- **Blocking dependency:** Node.js and npm are not installed in this environment. Vue 3, Vite,
  Vitest, and TypeScript cannot be installed, built, or verified until Node is available. The intake
  documents may be approved now; implementation starts only after this is resolved.
- No new Python dependency. No database or migration change.

## Ordered implementation steps

1. Obtain approval of SPEC, PLAN, and ADR-0004. Do not write code before approval.
2. Provision Node.js/npm. Move F-017 from `Review` to `In Progress`; mark F-016 as superseded in
   `Task-List.md` with rationale; add the change-log entry.
3. **Red:** update/add failing backend integration tests for the new `/login` and `/register`
   behavior, and add frontend Vitest tests for validation, error mapping, auth flow, role guard, and
   admin placeholder. Confirm every test fails for the expected reason.
4. **Green — backend:** change `app/api/pages.py` and, if needed, `app/core/config.py` and
   `app/main.py` so dev/test redirects to the Vite server and production serves the built SPA.
5. **Green — frontend scaffold:** create `frontend/` with `package.json`, `tsconfig*.json`,
   `vite.config.ts` (proxy `/api` → `:8000`), `index.html` (`lang="fa"`, `dir="rtl"`), and
   `.gitignore`.
6. **Green — frontend features:** add `src/main.ts`, `App.vue`, `router/index.ts`, `api/client.ts`,
   `types/auth.ts`, `composables/useAuth.ts`, `styles/tokens.css`, `components/auth/AuthShell.vue`,
   `components/ui/FormField.vue`, `components/auth/RoleGuard.vue`,
   `components/layout/AdminShell.vue`, `views/LoginView.vue`, `views/SignupView.vue`,
   `views/ProfileView.vue`, and `views/admin/AdminHomeView.vue`.
7. **Refactor:** keep tests green while simplifying components and checking that no token/password
   reaches browser storage or rendered markup.
8. Run all checks, then update `README.md`, `Task-List.md`, this PLAN, and ADR-0004 status.

## Tests to write first (Red)

Backend (pytest / FastAPI `TestClient`):

- `GET /login` in dev/test → `307` to `<frontend_base_url>/login`; body does **not** contain F-016
  markers such as `id="login-form"` or `/api/v1/auth/me`.
- `GET /register` → `307` to `<frontend_base_url>/register` (or `/signup`, whichever is documented).
- Existing F-016 route tests are rewritten to assert the new behavior, not silently deleted.
- Production mode with a temporary built `index.html` → `200` HTML containing the SPA mount div.
- Production mode without a build → `503` with the standard error envelope (no HTML fallback).

Frontend (Vitest, after Node is available):

- `validation.ts`: email format, required password, confirm-password mismatch, Persian messages.
- `errors.ts`: each F-002 code maps to the specified Persian text; unknown codes fall back safely.
- `useAuth.ts` with a mocked `fetch`: register → login → `/me` → profile state; token is memory-only;
  duplicate/wrong-password errors are surfaced.
- `RoleGuard`: guest redirected to `/login`; wrong role sees the access-denied view.
- `AdminHomeView`: placeholder text is rendered and no CRUD action is present.

Manual (no automated browser runner is assumed):

- Register → auto-login → profile; login → profile; wrong password; duplicate email; loading state;
  guest `/admin` and wrong-role `/admin`; desktop and narrow RTL layout.

## ADR requirement

**Yes — ADR-0004 is required.** It changes the frontend technology, introduces a Node/Vite build and
dev-server boundary, and supersedes the F-016 no-build entry point. It is created alongside this
PLAN and must be approved before implementation.

## Migration and rollback approach

- No Alembic revision, no data migration.
- Rollback: restore F-016's `app/api/pages.py` behavior and its original tests, remove any new
  setting, delete `frontend/`, and revert `README.md`/`Task-List.md`. Revert ADR-0004 to `Superseded`
  only if the whole Vue direction is abandoned.
- `node_modules` and `frontend/dist` are ignored and require no manual cleanup in git.

## Documentation changes

- `README.md`: how to run the Vite dev server, the proxy target, and the FastAPI redirect behavior.
- `Task-List.md`: F-017 status and change log; F-016 marked superseded.
- `docs/adr/0004-vue-frontend-stack.md`: status changes from Proposed to Accepted on approval.
- This PLAN: honest completion report with commands actually run.

## Development admin entry (2026-11-29)

The owner asked how to reach the admin panel, so a local-only way in was added without weakening
authorization:

- An Admin account was bootstrapped offline in the dev SQLite database (`admin@library.local`) with
  `python -m app.services.identity.bootstrap`; its password lives only in the gitignored
  `frontend/.env.development` (`VITE_DEMO_ADMIN_EMAIL`, `VITE_DEMO_ADMIN_PASSWORD`).
- `LoginView` renders a «ورود به پنل مدیریت» shortcut only when `import.meta.env.DEV` and both
  variables exist; it signs in through the normal API and pushes `/admin`.
- The production bundle keeps no demo block and no credential because Vite inlines the variables at
  build time only from `.env.development`.

## Completion checks

- [x] SPEC, PLAN, and ADR-0004 approved before implementation (2026-11-24).
- [x] Node.js/npm provisioned: portable Node.js v22.23.5 / npm 10.9.9 in the approved temp folder
      (PowerShell's `.ps1` shim is blocked by execution policy, so `npm.cmd` is used).
- [x] Backend Red tests written and observed failing for the expected reasons (5/5: four `200`
      instead of `307`/`503`, one missing SPA mount point). A duplicate-keyword flaw in the test
      settings helper was corrected before recording Red, so failures reflect behavior only.
- [x] `frontend/` builds and typechecks; Vitest suite passes (16 tests, `vue-tsc --noEmit` clean).
- [ ] FastAPI tests rewritten for redirect/production-serving behavior; full backend suite green.
- [ ] `ruff check .`, `ruff format --check .`, `mypy app` pass.
- [x] Browser verification (2026-11-27): real sign-in with the demo Member account
      (`demo@library.local`) on `/login` posted `200` twice, loaded `/me`, and landed on
      `/dashboard`; the page showed that account's email, role, status, and verification state;
      «خروج» posted `/api/v1/auth/logout` → `204` and returned to `/login`. No console errors.
- [ ] Admin shell at narrow widths and the register flow are **not** re-verified in this revision.
- [ ] No token in browser storage and no external asset reference in the source.
- [ ] `Task-List.md`, this PLAN, ADR-0004, and `README.md` updated with an honest report.
