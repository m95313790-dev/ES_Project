# SPEC — F-016 Static Authentication Page (plain HTML/CSS/JS)

> Status: **Proposed — awaiting approval**. No implementation is authorized until this SPEC and
> `PLAN.md` are approved. This is a deliberate academic demo simplification; it does **not**
> replace the Vue member panel planned in F-012 and does not change any F-002 contract.

## Problem

F-002 delivered a working identity API (registration, login, `/me`) but no browser interface. For
the academic demo and the professor presentation, a single self-contained page is needed to show
the full sign-up → sign-in → authenticated-profile journey without introducing a frontend build
pipeline. The page must look polished and modern while remaining dependency-free and trivial to
serve from the existing FastAPI application.

## Actors

- **Applicant / Member** — opens the page, switches between Login and Register tabs, submits
  credentials, and views a small dashboard after authentication.
- **Demo presenter** — shows the flow during evaluation; visual quality is a stated priority.
- **System** — serves the static file and the pre-existing F-002 API; the page calls the API
  directly, same-origin, with no proxy or new backend behavior.

## Scope

1. One self-contained file `app/static/auth.html` with embedded CSS and vanilla JavaScript,
   **under 400 lines**.
2. Two forms on one page (Login and Register) switched with accessible tabs.
3. Calls to `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, and `GET /api/v1/auth/me`.
4. Loading state on submit, success feedback, and clear error messages mapped from the F-002 error
   envelope.
5. A simple dashboard section showing the authenticated user's email and role.
6. FastAPI routes `GET /login` and `GET /register` returning the same HTML file.
7. A `StaticFiles` mount at `/static` for assets.

## Non-goals

- No Vue, no build step, no `node_modules`, no external CSS/JS frameworks, and no CDN links.
- No password reset, verification, logout, or refresh UI (the API endpoints exist; UI is F-012).
- No token persistence in `localStorage`/`sessionStorage`; no "remember me" or auto-refresh.
- No changes to F-002 endpoints, schemas, cookies, error codes, or rate limits.
- No RBAC policy, member profile, catalog, borrowing, or other library features.
- No production hardening of static delivery (CDN, cache busting, strict CSP) beyond FastAPI
  defaults. F-012/F-015 own that work.

## User journey

1. Presenter opens `/login` (or `/register`); the same page loads with the Login tab active.
2. Presenter switches to Register, enters email + password, and submits; the button shows a loading
   state.
3. On `201`, the page automatically calls `/login` with the same credentials.
4. On `200`, the page calls `/me` with the returned access token; the dashboard shows email and
   role.
5. If any call fails, an inline error explains why (mapped from the envelope) and the form stays
   usable.
6. From the Login tab, steps 3–5 apply directly without registration.

## Requirements

- **R1** — A single `app/static/auth.html` contains all CSS and JS inline and is fewer than 400
  lines.
- **R2** — Two forms behind tabs; only the active tab's form is visible; tabs are keyboard
  accessible with correct selected state.
- **R3** — `POST /api/v1/auth/register` with `{email, password}`; on success auto-login (R4).
- **R4** — `POST /api/v1/auth/login` with `{email, password}`; the returned `access_token` is held
  in JS memory only.
- **R5** — `GET /api/v1/auth/me` with `Authorization: Bearer <access_token>`; render `email` and
  `role` in the dashboard.
- **R6** — Submit buttons are disabled and show a loading label while a request is in flight.
- **R7** — A success message is shown after login/registration, and the dashboard appears with the
  `email`, `role`, and informational `email_verified` state.
- **R8** — The error shape `{"error": {"code", "message"}}` is parsed; known codes get clear human
  messages; network/unknown failures get a safe generic message.
- **R9** — `GET /login` and `GET /register` return `200` with `text/html` and identical content.
- **R10** — `/static` is mounted and serves files from `app/static`.
- **R11** — Design: centered card with soft shadow, indigo/slate palette, Inter or system font,
  rounded inputs, clear primary buttons, and a responsive layout for mobile and desktop.
- **R12** — No password, token, or secret is written to the DOM, logs, or browser storage.

## Business rules

- Registration always creates a `Member`; the page offers no role selection and sends no `role`
  field. Backend validation remains authoritative.
- Email verification is optional and non-gating (F-002 approved simplification); the page never
  blocks on `email_verified` and only displays it as information.
- Tokens live in memory for the lifetime of the page; a reload discards the dashboard session.
- The page never calls `/logout` or `/refresh`; that UI belongs to F-012.

## API / UI behavior

| Element | Behavior |
|---|---|
| Login tab (default) | Email + password form; submit → R4 → R5 → dashboard. |
| Register tab | Email + password form; submit → R3 → R4 → R5 → dashboard. |
| Loading | In-flight request disables the active submit button and shows "Signing in…" / "Creating account…". |
| Success | Inline success banner; dashboard replaces the card body with email and role. |
| Error | Inline error banner with a mapped message; form stays editable. |
| Dashboard | Shows email, role, and `email_verified` as an informational badge. |

Error-code mapping (fallback to envelope message, then a generic string):

| Code | Message |
|---|---|
| `invalid_credentials` | "Invalid email or password." |
| `email_already_registered` | "An account with that email already exists." |
| `validation_error` | First detail message, or "Please check your input." |
| `rate_limited` | "Too many attempts. Please try again later." |
| `account_disabled` | "This account is disabled." |
| `csrf_failed` | "Your session expired. Please try again." |
| default | "Something went wrong. Please try again." |

## Data impact

- New file: `app/static/auth.html`.
- New Python module for the page routes (proposed `app/api/pages.py`) and a small addition to
  `app/main.py` to include that router and mount `/static`.
- No database or migration changes; no new tables, columns, or settings.

## Security and privacy

- The access token is stored in a module-scoped JS variable only — never in
  `localStorage`/`sessionStorage`, cookies written by JS, or the DOM.
- Backend-set HttpOnly cookies remain in force per ADR-0002; the page does not read or write them
  and does not need to send CSRF headers (login/register are public; `/me` is a GET).
- Password values are read from inputs only for the request body and are never logged or rendered.
- Only backend envelope messages are displayed; no stack traces or internal details.
- Same-origin `fetch`; no CORS changes and no third-party scripts, fonts, or stylesheets.
- `StaticFiles` is rooted at `app/static`, so no application source is exposed.

## Edge cases

- Backend unreachable → generic network error; form remains usable.
- `422 validation_error` → readable message derived from the envelope details.
- Duplicate email on register → clear message; stay on Register tab.
- Wrong password on login → clear message; stay on Login tab.
- Rapid double-submit → button disabled while the request is in flight.
- Very small viewport → card stacks and remains scrollable.
- `/me` fails after login (expired/invalid token) → error message; no dashboard.

## Acceptance criteria (testable)

1. `app/static/auth.html` exists, contains inline `<style>` and `<script>`, and is under 400 lines.
2. The file contains no `vue`, `node_modules`, `<script src`, or external stylesheet references.
3. `GET /login` and `GET /register` return `200` with `text/html` and identical bodies.
4. The HTML contains the literal paths `/api/v1/auth/register`, `/api/v1/auth/login`, and
   `/api/v1/auth/me`.
5. The HTML contains both forms and tab-switching logic.
6. The HTML contains loading, success, and error UI elements.
7. The HTML renders `email` and `role` in a dashboard section populated from `/me`.
8. `GET /static/auth.html` returns `200` (StaticFiles mount verified).
9. New Python integration tests for the routes and HTML content pass.
10. `ruff check .`, `ruff format --check .`, and `mypy app` pass; the existing 72 tests stay green.
11. Manual browser check passes on desktop and mobile widths, including the error and loading
    states.
