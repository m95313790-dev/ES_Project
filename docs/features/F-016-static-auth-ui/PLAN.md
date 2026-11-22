# PLAN — F-016 Static Authentication Page (plain HTML/CSS/JS)

## Linked SPEC

`docs/features/F-016-static-auth-ui/SPEC.md` — **Proposed, awaiting approval**.

## Dependencies

- **F-002** (backend verified working by the user): auth endpoints, error envelope, and
  cookie/bearer authentication. This feature adds no new backend behavior and changes no F-002
  contract.
- No new Python dependency. `starlette.staticfiles.StaticFiles` ships with FastAPI.

## Ordered implementation steps

1. Obtain approval of this SPEC and PLAN. No ADR is required (see below).
2. Move F-016 from `Review` to `In Progress` in `Task-List.md` and add a change-log entry.
3. **Red:** write integration tests for `GET /login`, `GET /register`, `GET /static/auth.html`, and
   the HTML content assertions; confirm they fail for the expected reasons.
4. **Green — page:** create `app/static/auth.html` with embedded CSS and JS implementing R1–R12
   and keeping the file under 400 lines.
5. **Green — serving:** add the page router (`app/api/pages.py`) with `GET /login` and
   `GET /register`, and wire `StaticFiles` plus the router into `create_app`.
6. **Refactor:** keep tests green while tightening markup, accessibility, and error mapping;
   confirm no secret is written to the DOM or browser storage.
7. Run full verification, then update `Task-List.md`, this PLAN, and README.

## Tests to write first (Red)

Integration (FastAPI `TestClient`, no browser required):

- `GET /login` → `200`, `text/html`, body contains both form identifiers and the three literal
  API paths.
- `GET /register` → `200`, `text/html`, body identical to `/login`.
- `GET /static/auth.html` → `200` and HTML content type.
- HTML has inline `<style>` and `<script>` and contains no `vue`, `node_modules`, `<script src`, or
  external stylesheet reference.
- HTML contains loading, success, error, and dashboard elements and tab-switching logic.
- Existing F-002 endpoints still return their documented status codes (regression guard).

Manual (not automated — no JS test runner by design):

- Browser flow: register → auto-login → dashboard; login → dashboard; invalid credentials error;
  duplicate-email error; loading state; desktop and mobile widths.

## ADR requirement (yes/no and why)

**No new ADR.** ADR-0002 already defines the browser session transport (HttpOnly cookies, CSRF,
bearer option) that this page consumes without modification. The page adds no new dependency, data
model, consistency model, or long-lived architectural decision. Serving a static HTML file from
FastAPI is an explicitly requested, temporary academic simplification for the professor demo; the
long-term frontend remains the Vue application planned in F-012. If this page ever becomes the
production UI, a new ADR covering static delivery, caching, and CSP would be required.

F-002's non-goal "No frontend, Vue components" is intentionally narrowed by this new feature for
demo purposes only; F-002 code and contracts are unchanged.

## Migration and rollback approach

- No database changes and no Alembic revision.
- Rollback: delete `app/static/auth.html`, remove the page router include and the `/static` mount
  from `create_app`, and delete the page-router module. No data migration is needed.

## Documentation changes

- `Task-List.md`: F-016 status transitions and change log.
- `README.md`: note that `/login` and `/register` serve the demo page and that it uses the F-002
  API directly.
- This PLAN: honest completion report at the end.

## Completion checks

- [x] SPEC approved and ADR decision confirmed ("no ADR needed" recorded above).
- [x] Red tests written and failing for the expected reasons before implementation (6/6 failed:
      five 404s plus a trivial-body line-count false pass, which was then strengthened to fail too).
- [x] `app/static/auth.html` is 347 lines with no external dependencies.
- [x] Routes and static mount implemented; all new and existing tests pass.
- [x] `ruff check .`, `ruff format --check .`, `mypy app` pass; full `pytest` green (78 passed).
- [x] Manual browser check of happy paths, error states, loading state, keyboard tabs, and desktop
      layout against the running dev server.
- [ ] Mobile-width visual check at ~375 px: this browser tooling has no viewport-resize control.
      The `(max-width: 480px)` rule exists and was reviewed statically; user sign-off requested.
- [x] `Task-List.md` and this PLAN updated with an honest completion report.

## Completion report (2026-11-19)

### What changed
- Added `app/static/auth.html`: one self-contained file (347 lines) with inline CSS and vanilla JS,
  accessible Login/Register tabs, loading/success/error banners, and an authenticated dashboard.
- Added `app/api/pages.py` with `GET /login` and `GET /register` (both return the same HTML,
  hidden from OpenAPI because they are browser pages, not API contracts).
- Updated `app/main.py` to include the page router and mount `/static` from `app/static`.
- Added `tests/integration/test_auth_page.py` with 6 integration tests covering route status,
  content type, identical bodies, static mount, self-contained HTML, interactive elements, and
  the 400-line limit.
- Updated `README.md` with a short section pointing at the demo page.

### Tests and commands actually run
- Red: `python -m pytest tests/integration/test_auth_page.py -q --tb=short` → 5 failed, 1 passed;
  after strengthening the line-count test → 6 failed, all with the expected reasons.
- Green: focused test file → 6 passed; full suite
  `python -m pytest -q --tb=short` → **78 passed**, 1 pre-existing Starlette httpx deprecation
  warning.
- `ruff check .` → All checks passed (after wrapping one long line in `app/main.py`).
- `ruff format --check .` → 75 files already formatted.
- `mypy app` → Success, no issues in 36 source files.
- `python -m alembic upgrade head` → applied revisions `0001` and `0002_identity` to the local
  SQLite dev database (no new revision for F-016).
- Manual browser verification against `http://localhost:8000`:
  - register → auto-login → `/me` → dashboard showed `professor.demo@f016.local`, role `Member`,
    "Not required" verification state, success banner, cleared password field, and empty
    `localStorage`/`sessionStorage`;
  - wrong password → "Invalid email or password." and no dashboard;
  - correct login → "Signed in successfully." and dashboard;
  - duplicate registration → "An account with that email already exists.", form remained usable;
  - delayed-`fetch` probe confirmed disabled button, visible spinner, "Signing in…" label, and
    disabled inputs during the request, then full restore afterwards;
  - keyboard ArrowRight moved focus from Sign in to Register and updated `aria-selected`;
  - console had zero errors; network list showed only same-origin requests to `/login`,
    `/api/v1/auth/login`, and `/api/v1/auth/me` — no CDN or third-party calls;
  - computed styles confirmed the 440 px card, 24 px radius, system/Inter font stack, and the
    `(max-width: 480px)` and `prefers-reduced-motion` media rules.
  - A screenshot was captured and opened in the Review pane for visual assessment.

### Migration / operational impact
- No database schema change, no Alembic revision, no new dependency, and no F-002 contract change.
- `/login` and `/register` are new browser routes; `/static` is a new mount. Static files are
  served by Starlette only from `app/static`, so application source is not exposed.
- The access token remains in JS memory only; no browser storage is written. Backend HttpOnly
  cookies are untouched.

### Limitations and follow-up
- Automated JS behavior tests were not added by design (no JS runner or build step).
- Mobile-width visual verification is still open because the available browser tooling cannot
  resize the viewport; the responsive CSS rule is present and statically reviewed.
- F-002 remains `In Review`; F-016 is `In Review` pending the user's visual sign-off for the
  professor demo.
