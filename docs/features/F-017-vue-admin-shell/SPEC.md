# SPEC — F-017 Vue Frontend Foundation: Persian Auth + Admin Shell

> Status: **Approved (2026-11-24); implemented, In Review (2026-11-24)**. Node.js/npm were provided
> as portable Node v22.23.5, so the Vue app and the FastAPI page routes are implemented and build
> cleanly; the sign-in view was revised for exact visual parity with the reference. This feature
> supersedes F-016 as the browser entry point but changes no F-002 API contract.

## Problem

F-002 delivered a working identity API and F-016 a one-file English demo page. For the professor
demo the owner wants a maintainable frontend structure based on the supplied
`auction-shop-dev.zip` reference, with a formal Persian RTL sign-in/sign-up experience and the shell
of an Admin panel. The UI must remain honest: registration is Member-only, roles are enforced by
the backend, and the Admin panel is visibly a placeholder rather than a fake working product.

## Actors

- **Member (عضو)** — signs in with email/password and lands on the member dashboard.
- **Applicant** — creates a Member account through the Persian sign-up form.
- **Administrator (مدیر سامانه)** — signs in and sees the admin shell/placeholder dashboard. Admin
  accounts are created offline, never through this UI.
- **Demo presenter** — shows the Persian flow and the admin structure during evaluation.

## Scope

1. A `frontend/` Vue 3 + TypeScript + Vite application with a clear folder structure.
2. Persian RTL auth pages (`/login`, `/signup`, `/register` alias), dark by default with a
   page-scoped light variant.
3. Client-side form validation, loading state, success message, and F-002 envelope error mapping.
4. Authenticated profile view showing email, role, and informational verification state.
5. A client-side role guard, a member dashboard at `/dashboard` as the post-login landing, and an
   Admin shell with sidebar plus a placeholder admin panel.
6. FastAPI serves/redirects `/login` and `/register` to the new frontend, replacing F-016 HTML.
7. Vite development proxy for `/api` so the SPA calls the real F-002 endpoints same-origin.

## Non-goals

- No admin CRUD: no user, book, copy, fine, or report management yet (F-013/F-014).
- No backend changes: no F-002 endpoint, schema, cookie, error-code, or role-registration change.
- No role selector or admin self-registration. Registration always produces a `Member`.
- No password reset, email-verification, or refresh UI (deferred to F-012/F-013). Logout is the only
  session action the UI offers.
- No Vazirmatn font package, CDN, or new image assets.
- The sign-in page is dark by default, following the reference, and its switch flips **only this
  page** to a light variant of the same palette (explicit user instructions 2026-11-24 and
  2026-11-27). It is not a global theming system: the dashboard uses its own scoped copy of the dark
  palette and has no switch, and the choice is kept in memory only.
- The dashboard shows no catalog, loan, fine, or report data and invents no statistics; those arrive
  with F-005/F-007/F-013.
- No client-side authorization treated as security; the backend remains authoritative (F-003).
- No PostgreSQL or migration work; this feature is UI plus the FastAPI page routes.

## User journey

1. Presenter opens `/login` (FastAPI redirects to the Vite dev server) and sees the Persian RTL
   sign-in card.
2. They switch to «ثبت‌نام», enter email + password + confirmation, and submit; the button shows a
   loading state.
3. Registration calls `POST /api/v1/auth/register`; success automatically calls
   `POST /api/v1/auth/login`, then `GET /api/v1/auth/me`.
4. The app lands on `/dashboard`, which greets the member with the account's own email, role,
   status, and verification state, and shows honest empty states for loans and reservations.
5. If the account's role is `Admin`, `/dashboard` also offers the admin shell; its sidebar links are
   visibly placeholders («به زودی») and the admin panel states that management features are pending.
   «خروج» on the dashboard revokes the session and returns to `/login`.
6. Any failed request shows a clear Persian error and leaves the form usable.

## Requirements

- **R1** — `frontend/` contains a Vue 3 + TypeScript + Vite app with separated views, components,
  router, API client, auth composable/store, types, and styles.
- **R2** — Routes: `/login`, `/signup`, `/register` (alias of signup), `/dashboard` (public catalog
  landing, `/` and unknown paths redirect here), `/books/:id` (public detail), `/profile` (auth), and
  `/admin` (admin).
- **R3** — Document language is Persian and RTL (`lang="fa"`, `dir="rtl"`); all user-facing copy is
  formal Persian. Email/password inputs remain LTR for usability.
- **R4** — Login form posts `{email, password}` to `POST /api/v1/auth/login`; the returned
  `access_token` is kept only in memory.
- **R5** — Sign-up form posts only `{email, password}` to `POST /api/v1/auth/register`. Confirm
  password is a client-side check and is never sent. No `role` field is sent.
- **R6** — After either flow, the app calls `GET /api/v1/auth/me` with `Authorization: Bearer
  <access_token>` and renders `email`, `role`, and `email_verified`.
- **R7** — Submit buttons are disabled with a loading label while a request is in flight; success and
  error messages are visible and accessible (`role="status"` / `role="alert"`).
- **R8** — Error envelopes `{"error":{"code","message","details?"}}` are mapped to clear Persian
  messages for `invalid_credentials`, `email_already_registered`, `validation_error`,
  `rate_limited`, `account_disabled`, and `csrf_failed`, with a safe generic fallback.
- **R9** — A client-side guard redirects guests to `/login` and shows a «دسترسی مجاز نیست» view for
  a wrong role. This is UX only.
- **R10** — Admin shell: RTL sidebar with brand, user card, and placeholder sections; the dashboard
  explicitly says management tools are not implemented yet.
- **R11** — Vite config proxies `/api` to `http://127.0.0.1:8000`; the SPA uses relative `/api/...`
  URLs and needs no CORS change.
- **R12** — FastAPI `GET /login` and `GET /register` no longer return the F-016 HTML: in
  development/test they redirect to the configured frontend dev URL; in production they serve the
  built SPA `index.html`.
- **R13** — No secret, password, or token is written to browser storage, the DOM, logs, or frontend
  bundles.

**R14** — The sign-in view must follow the sign-in pattern of the approved reference
  (`https://ketabrah.com/users/signin`, captured 2026-11-27): a dark page (`#131313`) with a 400px
  centered column, the brand mark plus name in the green accent (`#5e942b`) centred above the form,
  a start-aligned title with a muted helper line, filled inputs (`#282a2c`, 10px radius, 46px min
  height) carrying a right-side password-visibility icon, a full-width solid green submit button
  with 10px radius, a muted footer line whose link uses the accent colour, and the theme switch at
  the top-left. The brand copy, validation, loading state, and API calls stay the library's own; only
  layout, spacing, colours, and icon treatment are ported — no React component, Tailwind class, or
  vendor asset is copied.

**R15** — `/dashboard` is the landing after sign-in for every authenticated role, and since
  2026-11-27 it is also public so guests can browse. It reuses the same ketabrah-derived dark palette
  and green accent as R14 in a top-bar shell (brand, nav, account chip, logout). For guests the top
  bar replaces the account chip with «ورود» and «ثبت‌نام» links to `/login` and `/signup`; `/profile`
  and `/admin` stay behind the route guard. Logout calls `POST /api/v1/auth/logout` with the
  in-memory bearer token, clears the store even if the request fails, and pushes `/login`; sign-in and
  sign-up success both push `/dashboard`. The account-summary cards originally specified here were
  replaced on 2026-11-27 by the F-018 book catalog landing; the header account chip keeps the session
  identity visible.

**R16** — Development-only admin entry (2026-11-29): when Vite runs in development and the
  gitignored `frontend/.env.development` provides `VITE_DEMO_ADMIN_EMAIL` and
  `VITE_DEMO_ADMIN_PASSWORD`, `/login` renders a «ورود به پنل مدیریت» shortcut under the form. It
  submits those credentials through the ordinary `POST /api/v1/auth/login` + `GET /api/v1/auth/me`
  flow and lands on `/admin`; there is no role bypass, the client guard and backend RBAC are
  unchanged, and a production build contains neither the block nor the credentials. If either
  variable is missing the block is not rendered.

## Business rules

- Registration always creates `Member`; the UI never offers Admin/Librarian selection.
- Email verification is optional/non-gating (F-002 simplification); the UI shows it as information
  only and never blocks.
- A page reload discards the in-memory session; there is no persisted login.
- The admin shell does not imply granted permissions; all privileged actions remain backend-guarded.
- Placeholder navigation is labelled and non-navigating so the demo is not misleading.

## API / UI behavior

| View | Behavior |
|---|---|
| `/login` | Persian sign-in form → R4 → R6 → `/dashboard`; wrong role may continue to `/admin` if applicable. |
| `/signup`, `/register` | Persian form (email, password, confirm) → R5 → R4 → R6 → `/dashboard`. |
| `/dashboard` | Public catalog landing (F-018) inside the shared header: guests see «ورود»/«ثبت‌نام», members see their account and logout (R15). |
| `/profile` | Shows `email`, `role`, `email_verified` from `/me`; links back to the dashboard. |
| `/admin` | Role guard; shell + placeholder dashboard for `Admin` only. |
| Any form error | Inline Persian alert mapped from the envelope; form remains editable. |

Persian error mapping:

| Code | Persian message |
|---|---|
| `invalid_credentials` | «ایمیل یا رمز عبور اشتباه است.» |
| `email_already_registered` | «حسابی با این ایمیل قبلاً ثبت شده است.» |
| `validation_error` | First detail message, or «لطفاً اطلاعات خود را بررسی کنید.» |
| `rate_limited` | «تعداد تلاش‌ها زیاد است. لطفاً کمی بعد تلاش کنید.» |
| `account_disabled` | «این حساب غیرفعال است.» |
| `csrf_failed` | «نشست شما منقضی شده است. لطفاً دوباره تلاش کنید.» |
| default | «مشکلی پیش آمد. لطفاً دوباره تلاش کنید.» |

## Data impact

- New directory `frontend/` with source files; `frontend/dist` and `node_modules` are ignored.
- `app/main.py` / `app/api/pages.py` route behavior changes; a new setting may be added for the
  frontend dev URL if the existing `frontend_base_url` is unsuitable.
- No database, Alembic revision, or F-002 schema change.

## Security and privacy

- Access token is held in a Vue module/store variable only — never web storage, cookies written by
  JS, or rendered markup.
- Passwords are read from inputs only for the request body; never logged or displayed. The show/hide
  toggle changes the input type only.
- Client-side role guard is explicitly non-authoritative; backend RBAC (F-003) remains mandatory.
- Same-origin `fetch`; no third-party scripts, fonts, styles, or analytics.
- Backend error envelope messages only; no stack traces or internals in the UI.

## Edge cases

- Backend unreachable → Persian network error; form remains usable.
- Duplicate email on sign-up → clear message; stay on sign-up.
- Wrong password on login → clear message; stay on login.
- Confirm-password mismatch → client-side error, no request sent.
- `/me` fails after login → error; no authenticated view.
- Guest opens `/admin` → redirect to `/login`; wrong role → «دسترسی مجاز نیست».
- Rapid double-submit → button disabled during the in-flight request.
- Very narrow viewport → single-column RTL layout with no horizontal overflow.
- Demo admin variables absent (fresh clone, test mode, production) → the quick-admin block is hidden
  and «ورود به پنل مدیریت» does not appear.

## Acceptance criteria (testable)

0. The login view reproduces the reference sign-in pattern at 1280px width — dark page, green accent
   brand, 400px column, filled inputs, solid green primary button — in the dark default and in the
   light variant (checked manually; see PLAN "Design parity revision").

1. ADR-0004, this SPEC, and `PLAN.md` are approved before code is written.
2. `frontend/` contains the structure required by R1 and builds successfully with `npm run build`.
3. `npm run typecheck` and `npm run test` (Vitest) pass for the frontend.
4. FastAPI tests assert `/login` and `/register` no longer return the F-016 HTML: dev/test redirect
   to the frontend dev URL, and production serves built SPA HTML when a dist exists.
5. Frontend unit tests cover validation, error mapping, role guard, and the admin placeholder.
6. Browser demo covers register → auto-login → profile, login → profile, wrong credentials, duplicate
   email, loading state, and guest/wrong-role admin access, at desktop and narrow widths.
7. No token, password, or personal data is written to `localStorage`/`sessionStorage`; since F-020,
   storage is limited to non-sensitive UI preferences (`library.shelf.v1` book ids and
   `library.theme.v1`). No external asset URL appears in built output.
8. Existing backend suite stays green (`pytest`), and `ruff check .`, `ruff format --check .`,
   `mypy app` pass.
9. `Task-List.md`, this PLAN, ADR-0004, and `README.md` are updated with an honest completion report.
10. With a real account, submitting `/login` lands on `/dashboard`, which shows that account's own
    email in the header (the catalog content is F-018); logout posts to `/api/v1/auth/logout`
    (`204`) and returns to `/login`. Verified in the browser on 2026-11-27 with the demo account.
