# Task List — Digital Library Management System

This file is the project-wide intake and delivery control. Every feature must be registered here before implementation. A task is not Ready until its `SPEC.md` and `PLAN.md` exist and are reviewed.

## Status definitions

- `Proposed` — captured, not yet specified.
- `Specifying` — SPEC/PLAN are being prepared.
- `Review` — awaiting product/architecture approval.
- `Ready` — approved and eligible for implementation.
- `In Progress` — implementation underway using TDD.
- `Blocked` — waiting for a dependency or decision.
- `In Review` — implementation complete, awaiting review/verification.
- `Done` — Definition of Done satisfied.
- `Deferred` — intentionally postponed with rationale.

## Priority definitions

- `P0` — release blocker, security, or core data integrity.
- `P1` — required for first usable release.
- `P2` — valuable, can follow initial release.
- `P3` — optional enhancement.

## Feature intake checklist

For every new feature:
- [ ] Assign a unique ID (`F-###`).
- [ ] Add the task below with priority, dependencies, status, and links.
- [ ] Create `docs/features/F-###-short-name/SPEC.md`.
- [ ] Create `docs/features/F-###-short-name/PLAN.md`.
- [ ] Define member/librarian/admin journey as applicable.
- [ ] Add testable acceptance criteria and edge cases.
- [ ] Identify data, API, authorization, privacy, and operational impact.
- [ ] Create required ADR(s), or document why no ADR is needed.
- [ ] Review and approve before implementation.
- [ ] Implement Red → Green → Refactor.
- [ ] Update this list and the feature PLAN at completion.

## Initial project backlog

| ID | Feature / Workstream | Priority | Status | Dependencies | Specification | Plan |
|---|---|---:|---|---|---|---|
| F-001 | Repository foundation, tooling, CI, configuration | P0 | Done | — | `docs/features/F-001-foundation/SPEC.md` | `docs/features/F-001-foundation/PLAN.md` |
| F-002 | Identity, registration, login, sessions, password reset, email verification | P0 | In Review | F-001 | `docs/features/F-002-identity/SPEC.md` | `docs/features/F-002-identity/PLAN.md` |
| F-003 | Role-based access control (Member, Librarian, Admin) | P0 | Proposed | F-002 | `docs/features/F-003-rbac/SPEC.md` | `docs/features/F-003-rbac/PLAN.md` |
| F-004 | Member management: registration, profile, membership status | P1 | Proposed | F-002, F-003 | `docs/features/F-004-members/SPEC.md` | `docs/features/F-004-members/PLAN.md` |
| F-005 | Book catalog management: CRUD for books, copies, categories | P1 | Proposed | F-003 | `docs/features/F-005-catalog/SPEC.md` | `docs/features/F-005-catalog/PLAN.md` |
| F-006 | Search engine: search by title, author, ISBN, category | P1 | Proposed | F-005 | `docs/features/F-006-search/SPEC.md` | `docs/features/F-006-search/PLAN.md` |
| F-007 | Borrowing core & double-borrow prevention | P0 | Proposed | F-004, F-005 | `docs/features/F-007-borrowing/SPEC.md` | `docs/features/F-007-borrowing/PLAN.md` |
| F-008 | Overdue fine calculation (timezone-aware) | P1 | Proposed | F-007 | `docs/features/F-008-fines/SPEC.md` | `docs/features/F-008-fines/PLAN.md` |
| F-009 | Reservation system: hold queue, availability notification | P1 | Proposed | F-007 | `docs/features/F-009-reservations/SPEC.md` | `docs/features/F-009-reservations/PLAN.md` |
| F-010 | Renewal and cancellation logic | P1 | Proposed | F-007, F-008 | `docs/features/F-010-renewal-cancel/SPEC.md` | `docs/features/F-010-renewal-cancel/PLAN.md` |
| F-011 | Notifications: due date reminders, reservation availability | P1 | Proposed | F-007, F-009 | `docs/features/F-011-notifications/SPEC.md` | `docs/features/F-011-notifications/PLAN.md` |
| F-012 | Member panel (customer-facing UI) | P1 | Proposed | F-006, F-007 | `docs/features/F-012-member-panel/SPEC.md` | `docs/features/F-012-member-panel/PLAN.md` |
| F-013 | Librarian panel and admin panel | P1 | Proposed | F-003, F-005, F-007 | `docs/features/F-013-admin-panels/SPEC.md` | `docs/features/F-013-admin-panels/PLAN.md` |
| F-014 | Reporting: borrowing stats, popular books | P2 | Proposed | F-007, F-013 | `docs/features/F-014-reporting/SPEC.md` | `docs/features/F-014-reporting/PLAN.md` |
| F-015 | Production hardening, backup/restore, security review | P0 | Proposed | F-001–F-013 | `docs/features/F-015-production-readiness/SPEC.md` | `docs/features/F-015-production-readiness/PLAN.md` |
| F-016 | Static authentication page (plain HTML/CSS/JS demo UI) | P1 | In Review | F-002 | `docs/features/F-016-static-auth-ui/SPEC.md` | `docs/features/F-016-static-auth-ui/PLAN.md` |
| F-017 | Vue 3 frontend foundation: Persian auth pages + admin shell | P1 | In Review | F-002; supersedes F-016 UI | `docs/features/F-017-vue-admin-shell/SPEC.md` | `docs/features/F-017-vue-admin-shell/PLAN.md` |
| F-018 | Demo catalog browsing: ketabrah-sourced sample books, search/filter, book detail | P1 | In Review | F-017; presentation data only | `docs/features/F-018-demo-catalog/SPEC.md` | `docs/features/F-018-demo-catalog/PLAN.md` |
| F-019 | Floating support entry («سوالی دارید؟») and help page | P2 | In Review | F-017, F-018 | `docs/features/F-019-support-help/SPEC.md` | `docs/features/F-019-support-help/PLAN.md` |
| F-020 | Professional UX pack: smart search, account dashboard, device shelf, citations, global theme, privacy | P1 | In Review | F-017–F-019; presentation only | `docs/features/F-020-professional-ux/SPEC.md` | `docs/features/F-020-professional-ux/PLAN.md` |
| F-021 | Professional services roadmap: real loans, holds, notifications, reading sync, federated search, offline | P1 | Proposed | F-005, F-007, F-009, F-011 | `docs/features/F-021-professional-services/SPEC.md` | `docs/features/F-021-professional-services/PLAN.md` |
| F-022 | Device shelf page («قفسهٔ من» nav entry) and device-local reservation requests | P1 | In Review | F-018, F-020; presentation only | `docs/features/F-022-device-shelf-reservations/SPEC.md` | `docs/features/F-022-device-shelf-reservations/PLAN.md` |
| F-023 | Visual refresh: Vazirmatn typography, glass header, hero band, spotlight shelf, detail glow, site footer | P1 | In Review | F-018–F-022; presentation only | `docs/features/F-023-visual-refresh/SPEC.md` | `docs/features/F-023-visual-refresh/PLAN.md` |
| F-024 | Admin console separated from the member dashboard: `/admin` overview + read-only book table | P1 | In Review | F-017, F-018; presentation only | `docs/features/F-024-admin-console/SPEC.md` | `docs/features/F-024-admin-console/PLAN.md` |
| F-025 | Explicit catalog search button and demo discount shelf | P1 | In Review | F-018, F-020, F-023 | `docs/features/F-025-catalog-search-discounts/SPEC.md` | `docs/features/F-025-catalog-search-discounts/PLAN.md` |
| F-026 | Role journey documents and Playwright end-to-end suite | P1 | In Review | F-017–F-025; test-only | `docs/features/F-026-e2e-journey-testing/SPEC.md` | `docs/features/F-026-e2e-journey-testing/PLAN.md` |
| F-027 | AI Studio visual parity: flat dark catalogue, underlined nav, split hero with photographic panel | P1 | Done | F-018, F-023, F-025; presentation only | `docs/features/F-027-aistudio-visual-parity/SPEC.md` | `docs/features/F-027-aistudio-visual-parity/PLAN.md` |
| F-028 | Reference auth visual parity: bordered card column, green logo tile, segmented login/sign-up tabs, labelled theme pill | P1 | In Review | F-002, F-017; presentation only | `docs/features/F-028-auth-visual-parity/SPEC.md` | `docs/features/F-028-auth-visual-parity/PLAN.md` |

## Tool coordination (multiple AI tools in one repository)

More than one AI assistant edits this repository (OpenCode, DeepSeek, Codebuff). To keep edits from
colliding:

| Path | Owner | Rule |
|---|---|---|
| `frontend/src/views/LoginView.vue`, `frontend/src/views/SignupView.vue`, `frontend/src/components/auth/AuthShell.vue`, `frontend/src/components/ui/FormField.vue`, `frontend/src/views/DashboardView.vue`, `frontend/src/styles/tokens.css` | F-017/F-018 signed-in UI | Restyle the auth/catalog look here only; do not create a parallel login component, theme system, or CSS framework. |
| `frontend/src/views/BookDetailView.vue`, `frontend/src/components/layout/CatalogHeader.vue`, `frontend/src/data/books.ts`, `frontend/src/utils/format.ts`, `frontend/public/covers/` | F-018 demo catalog | Sample metadata and covers are attributed to ketabrah.com (2026-11-27); keep covers local (no hotlinking), keep the page honest about unavailable borrowing. |
| `frontend/src/components/layout/SupportWidget.vue`, `frontend/src/views/SupportView.vue` | F-019 support entry | Keep the fixed «سوالی دارید؟» link pointing at `/support`; the page must stay honest that ticket/chat support is not live (no fake addresses). |
| `frontend/src/stores/shelf.ts`, `frontend/src/stores/theme.ts`, `frontend/src/views/AccountView.vue`, `frontend/src/views/PrivacyView.vue` | F-020 professional UX | `localStorage` may hold only `library.shelf.v1` (book ids) and `library.theme.v1`; never tokens, passwords, email, or history. Loan sections stay honest empty states until F-007 — do not fake due dates. |
| `frontend/src/styles/tokens.css` (visual refresh blocks), `frontend/public/fonts/`, `frontend/src/components/layout/SiteFooter.vue` | F-023 visual refresh | Vazirmatn is bundled under the SIL Open Font License (`public/fonts/OFL.txt`); never switch to a runtime font CDN or a second typeface. New catalog surfaces use the `.dash-page` tokens so both themes stay correct. |
| `frontend/src/components/layout/BackLink.vue` | Cross-page navigation | One back control reused by `CatalogHeader`, `AuthShell`, `ProfileView`, `ForbiddenView`, and `AdminShell`; change it there rather than adding per-page back buttons. |
| `frontend/src/components/layout/AdminShell.vue`, `frontend/src/views/admin/**`, `.admin-console` block in `frontend/src/styles/tokens.css` | F-024 admin console | `/admin` and `/admin/books` live under the shell's `<RouterView />`; the console derives every number from `BOOKS` and must keep user/loan/fine/report sections labelled as API-dependent (no invented counts). It uses its own fixed black-and-green palette (`--a-*`, mirroring the catalog `#101211`/`#191b19`/`#7fb33c` colours), so the theme toggle is intentionally absent; the topbar search feeds `/admin/books?q=…`, which the table must keep synced with `route.query.q`. |
| `frontend/src/views/DashboardView.vue` (search form, discount shelf), `frontend/src/utils/format.ts` (`originalPrice`, `formatPercent`), `frontend/src/data/books.json` (`discountPercent`) | F-025 search + discounts | Search commits on submit only (`draft` vs `query`); discounts are demo values declared in the page note — never present them as sourced promotions. |
| `frontend/src/stores/holds.ts`, `frontend/src/components/shelf/ShelfGrid.vue`, `frontend/src/views/ShelfView.vue` | F-022 device shelf/reservations | `localStorage` may also hold `library.holds.v1` (book ids only). A reservation request is device-local until F-009 exists: never show queue position, availability, or pickup dates. |
| `app/api/pages.py`, `app/core/config.py`, `tests/integration/test_auth_page.py` | F-017 backend entry points | Change only as part of an approved F-017 change. |
| F-027 AI Studio parity: `.catalog-hero.hero` / `.hero-copy` / `.hero-media` / `.hero-stats` / `.dash-auth-pill` / `.dash-nav-link` rules in `frontend/src/styles/tokens.css`, `frontend/public/images/catalog-hero.jpg`, `DashboardView.vue` hero block, `CatalogHeader.vue` guest pill | F-027 visual parity | Appearance only: keep every route, count, and capability. The hero image stays a local asset (no hotlinking), statistics stay derived from `BOOKS` (`.hero-stats dd` is asserted by the guest journey), and the copy must never promise a wallet, checkout, or loans the product does not have. |
| F-028 auth parity: `.auth-page` / `.auth-card` / `.auth-top` / `.auth-theme` / `.auth-brand-tile` / `.auth-tabs` / `.auth-tab` / `.auth-heading` rules appended to `frontend/src/styles/tokens.css`, `frontend/src/components/auth/AuthShell.vue`, `frontend/src/views/LoginView.vue`, `frontend/src/views/SignupView.vue`, `frontend/e2e/journeys/guest.spec.ts` | F-028 auth visual parity | Appearance only: keep both routes, validation, the member-only registration rule, the dev-only admin shortcut, and its accessible name. The reference's password-reset link, publisher account type, and quick member/publisher sign-in are intentionally not copied because the product has no such capability. |
| `frontend/e2e/**`, `frontend/playwright.config.ts`, `docs/journeys/**` | F-026 E2E journeys | Journeys are written per role and each implemented one maps to a spec whose title starts with its `J-*` id. Tests may only assert real product data; never fabricate loans, queues, fines, or reports. Reuse `e2e/fixtures.ts` instead of adding accounts; keep artifacts (`playwright-report/`, `test-results/`) out of git. |
| `app/api/v1/**`, `app/domain/**`, `app/services/**`, `app/repositories/**`, `migrations/**` | F-002 identity and later features | Not touched by F-017. |

Before editing, run `git status`. Keep changes inside the files your task owns, never rename, move,
or reformat files you do not own, and never rewrite another feature's SPEC/PLAN.

## Current sprint

No sprint has been committed yet. Select work only from tasks whose status is `Ready`.

## Change log

| Date | Change |
|---|---|
| 2026-11-19 | Initial backlog for Digital Library Management System created. |
| 2026-11-19 | F-001 SPEC/PLAN created; status set to In Progress; ADR-0001 accepted. |
| 2026-11-19 | F-001 implemented (skeleton, settings, DB, Alembic, health/readiness, error envelope, tooling, CI); 15 tests passing; status set to Done. |
| 2026-11-19 | F-002 SPEC/PLAN approved with two simplifications (optional email verification, 1-hour access tokens); ADR-0002 and ADR-0003 accepted; status set to In Progress; TDD Red phase started. |
| 2026-11-19 | F-002 Green phase completed (domain, settings/ports, migration, services, API); three flawed Red tests corrected with approval and documented in PLAN; 72 tests passing; status set to In Review pending human verification. |
| 2026-11-19 | F-016 SPEC/PLAN created for a self-contained static auth demo page (plain HTML/CSS/JS, no build step); status set to Review; awaiting approval before implementation. |
| 2026-11-19 | F-016 SPEC/PLAN approved; status set to In Progress; TDD Red phase started. |
| 2026-11-19 | F-016 Green phase complete: 347-line self-contained auth page, page router, and `/static` mount; 6 new integration tests plus 72 existing tests pass; ruff/mypy clean; browser flows verified; status set to In Review pending user visual sign-off. |
| 2026-11-24 | F-017 intake created after reviewing `E:\talebi\auction-shop-dev.zip` as a UI reference; user chose Vue 3 + TS + Vite, RTL Persian light-only UI, admin shell + placeholder, replacing F-016 at `/login` and `/register`; Node/npm are not installed locally, so implementation is blocked until tooling is available. |
| 2026-11-24 | F-017 SPEC/PLAN and ADR-0004 approved; owner will install Node.js 20+; status set to Blocked pending that dependency. No implementation code written yet. |
| 2026-11-24 | Portable Node.js v22.23.5 / npm 10.9.9 installed under the approved temp folder; blocker resolved, status In Progress. Backend Red tests written: 5 failures for the expected reasons after correcting a duplicate-kwarg flaw in the test helper. |

| 2026-11-24 | F-017 frontend implemented end to end: Vue routes/views, in-memory auth store, admin shell, FastAPI `/login` + `/register` SPA redirects; 14 Vitest tests pass, `vue-tsc --noEmit` and the production build are clean; status set to In Review. |
| 2026-11-24 | F-017 sign-in view rebuilt for visual parity with the `E:\talebi` reference (448px card, shared tokens, password-visibility icon, top-left light/dark switch); R14 and the dark-mode exception recorded in SPEC; `/login` checked at 1280px in both themes. |
| 2026-11-27 | F-018 catalog expanded from 12 to 50 ketabrah-sourced books: metadata read from public book pages into `frontend/src/data/books.json`, 50 local covers (~6.3 MB), seven display groups for chips; dashboard/search/account tests updated (29 pass, typecheck and build green). |
| 2026-11-27 | F-020 professional UX pack delivered: autosuggest + ISBN search + rating filter + sorting, `/account` dashboard with account badges and honest loan/hold states, device shelf (add/remove, same-group suggestions), APA/MLA citation copy, global persisted dark/light theme across catalogue and auth, public `/privacy` page, and accessibility affordances; F-021 records the backend-dependent items (loans, holds, notifications, federated search, offline) as Proposed; 29 Vitest tests, typecheck, and build pass. |
| 2026-11-27 | F-019 support entry added: a fixed «سوالی دارید؟» pill (headset icon) on browsing pages links to the new public `/support` page with five honest FAQ items and a contact card; hidden on login/signup and on the support page itself; widget/page tests added (24 total), typecheck and build green. |
| 2026-11-27 | Catalog top band simplified per owner request: the «سلام، …! دنبال چه کتابی هستید؟» heading and helper copy are removed and the band is now only the full-width search field; dashboard test and F-018 SPEC updated; 21 tests, typecheck, and build pass. |
| 2026-11-27 | Guest browsing: `/dashboard` and `/books/:id` are now public; the shared `CatalogHeader` shows «ورود»/«ثبت‌نام» to guests and the account chip + logout to members (`/profile` and `/admin` stay guarded); a header test covers both states; F-017 R15/R2 and F-018 R1 plus the journey updated; 21 Vitest tests, typecheck, and build pass. |
| 2026-11-27 | F-002 defect fixed: signup/registration appeared to hang because every request re-sent all unsent outbox emails (7 stale rows × ~4 s on Windows); `dispatch_pending_emails` now honours `attempts < outbox_max_attempts` and `next_attempt_at`, a regression test covers exhausted/backed-off rows, the dev outbox was cleaned, and signup dropped from ~34 s to ~4 s; 78 tests and ruff pass. |
| 2026-11-27 | F-018 added at the owner's request: the post-login landing is now a ketabrah-style catalog with 12 books taken from public ketabrah.com pages (metadata + local covers), live search, category chips, and a `/books/:id` detail page with a disabled borrow action; the shared `CatalogHeader` keeps logout; F-017 R15 and the `/dashboard` row now point to F-018; 19 Vitest tests, typecheck, and build are green. |
| 2026-11-27 | F-017 member dashboard added as the post-login landing (`/dashboard`): ketabrah-derived dark top-bar shell, account summary from `/me`, labelled empty loan/reservation states, real bearer logout (`POST /auth/logout`); `/`, `/login`, and `/signup` now lead there; R15, journey, routes, PLAN, and `AGENTS.md` §19 updated; typecheck, 16 Vitest tests, and the production build are green; real sign-in → dashboard → logout checked in the browser. |
| 2026-11-28 | F-023 visual refresh at the owner's request: Vazirmatn (400/500/700/800, OFL) bundled locally as the app font, deeper dark palette with an ambient backdrop and a blurred glass header, a new `/dashboard` hero (headline, honest counts, search, three real statistics), a «پیشنهاد ویژه» row of the four highest-rated books, richer hover states, a blurred cover glow and «کتابهای مشابه» on `/books/:id`, and a shared `SiteFooter` on the six catalog pages; `prefers-reduced-motion` respected; 38 Vitest tests, typecheck, and build green. |
| 2026-11-28 | Back navigation added to every page at the owner's request: the shared `components/layout/BackLink.vue` uses `router.back()` and falls back to `/dashboard` when a page was opened directly; it is rendered by `CatalogHeader` (catalog, detail, shelf, account, support, privacy), `AuthShell` (login/signup), `ProfileView`, `ForbiddenView`, and `AdminShell`, and stays out of the catalog home; 38 Vitest tests, typecheck, and build green. |
| 2026-11-28 | F-022 added at the owner's request: «قفسهٔ من» is now a public `/shelf` page linked in the top navigation next to «پشتیبانی» (with a shelf count badge), the shelf grid is shared through `components/shelf/ShelfGrid.vue`, and «رزرو کتاب» records a device-local reservation request in `library.holds.v1` (toggle, cancel from `/shelf` and `/account`, honest note that the official queue is not live); privacy page updated; 35 Vitest tests, typecheck, and build green. |
| 2026-11-29 | F-024 added at the owner's request: the admin shell now actually renders its children (`/admin` overview, `/admin/books` read-only table), gets themed navigation, `BackLink`, theme toggle and logout, and shows only catalog-derived statistics with an explicit note that users/loans/fines/reports still need F-003/F-007/F-008/F-013; «پنل مدیر» appears in the catalog header and `/account` only for `Admin` accounts; 45 Vitest tests, typecheck, and build pass. |
| 2026-11-29 | F-024 restyled at the owner's request to match a reference dashboard: `AdminShell` is now a navy right-hand rail plus a light workspace with a breadcrumb/date/global-search/`BackLink` topbar, `AdminHomeView` is a greeting + status chip + four metric cards (last one dark) + distribution/discount panels + footnote, `AdminBooksView` uses the greeting header and reads `route.query.q`, and the old `.admin-*` CSS was replaced by the fixed light `.admin-console` palette (no theme toggle); SPEC/PLAN updated; 45 Vitest tests, typecheck, and build pass. |
| 2026-11-29 | F-025 added at the owner's request: the catalog search is now a form with a «جست‌وجو» button (typing only feeds suggestions, submit applies the query) and a `×` reset, and 12 titles carry demo `discountPercent` values surfaced by a «تخفیف‌های ویژه» shelf, card badges, struck-through original prices, a «بیشترین تخفیف» sort, and the detail-page price block; the page note states the percentages are demo data; 45 Vitest tests, typecheck, and build pass. |
| 2026-11-29 | F-024 detail page added at the owner's request: `/admin/books/:id` (`AdminBookDetailView`) gives administrators a separate read-only view of one book (cover, specifications, price/discount, summary) behind `meta.requiresAdmin`; the table titles/«جزئیات» column and the overview deal list link to it instead of the public `/books/:id`; SPEC/PLAN/AGENTS updated; tests, typecheck, and build pass. |
| 2026-11-29 | Admin console recoloured at the owner's request to match the catalog's green-and-black theme: the fixed `.admin-console` `--a-*` palette moved from light/navy/orange to `#101211` page, `#191b19` cards, `#0a0b0a` rail, `#7fb33c` accent and `#30342e` lines (same values as the `.dash-page` `--d-*` tokens), the fourth metric card and primary buttons are now solid green with dark text, and the rail/topbar/table/detail hard-coded colours were adjusted for the dark surface; still theme-toggle-free; SPEC/PLAN/AGENTS updated; CSS-only change, production build passes. |
| 2026-11-29 | Admin entry added at the owner's request: `/login` now shows a development-only «ورود به پنل مدیریت» shortcut that signs in with the bootstrapped `admin@library.local` account and lands on `/admin`; credentials come from the gitignored `frontend/.env.development` (`VITE_DEMO_ADMIN_*`), the block is absent from production builds and tests, and normal login/guards are unchanged; F-017 SPEC/PLAN, AGENTS §19, and README updated; tests, typecheck, build pass. |
| 2026-11-27 | F-017 sign-in view restyled on the `https://ketabrah.com/users/signin` pattern (dark `#131313` page, green `#5e942b` accent, filled `#282a2c` 10px-radius inputs, solid green 46px button, 400px column, page-scoped theme switch); R14, SPEC non-goals, acceptance criterion 0, PLAN reference and `AGENTS.md` §19 updated; typecheck, 14 Vitest tests and the production build are green |
| 2026-12-05 | F-027 added at the owner's request after the owner supplied a screenshot of the published AI Studio app: the catalog home now uses the reference's flat `#131313` page with `#1b1b1b` cards and solid `#5e942b` green, the brand is no longer gradient-filled, the active nav entry is white with a green underline, guests get one «ورود / ثبت‌نام» pill (both `/login` and `/signup` links kept), and the hero is a two-column card with the copy on one side and a locally stored photo panel (`public/images/catalog-hero.jpg`) on the other, inline `·`-separated statistics plus a new real «عنوان تخفیف‌دار» count, an inline-end search icon, and the «پیشنهاد ویژه تحریریه» title; the reference's wallet/purchase copy was intentionally reworded because the demo has no wallet or checkout; SPEC/PLAN added. |
| 2026-12-06 | F-027 verified: the guest and header unit tests now target the new `.dash-auth-pill` markup (both `/login` and `/signup` destinations still asserted, and no guest pill for signed-in users instead of no `a.dash-signup`), the guest journey's headline assertion follows the new hero copy, `vue-tsc --noEmit` passes, all 45 unit tests across 16 files pass, the production build succeeds, and all 17 Playwright journeys (guest, member, admin) are green against the real FastAPI and Vue apps; the rendered `/dashboard` was checked in the browser and shows the flat dark page, the underlined active nav, the green guest pill, the two-column hero with the local photo panel, and the inline `·`-separated statistics. |
| 2026-12-06 | F-028 added at the owner's request after the owner supplied screenshots of the published app's sign-in and sign-up pages: the auth pages now use a bordered 520px column (`#0d0d0d` page, `#141414` column, `#232323` fields) with a labelled theme pill, a centred green logo tile, segmented «ورود / ثبت‌نام» tabs, a centred «ورود به کتابخانه دیجیتال» / «ایجاد حساب کاربری» heading, and the dev-only admin shortcut restyled as quick role entry with its name and `import.meta.env.DEV` guard unchanged; the reference's password-reset link, publisher account type, and quick member/publisher sign-in were deliberately not copied (no such capability), SPEC/PLAN added. |
| 2026-12-06 | F-028 verified: `vue-tsc --noEmit` passes, all 45 unit tests across 16 files pass, the production build succeeds, and all 17 Playwright journeys are green against the real FastAPI and Vue apps; `/login` and `/signup` were viewed in the dark theme (segmented tabs with the open page active, centred green logo tile, centred heading, labelled theme pill, green submit) and the 1440 px desktop geometry was measured after the preview panel returned a blank capture at that size; the first render put the logo tile flush right because the renamed `.auth-brand` no longer matched the old `.brand` flex rule, now fixed inside the F-028 block; the light column was not screenshotted. |
| 2026-11-29 | F-026 added at the owner's request: per-role capability inventories and journey documents for Guest, Member, Librarian (planned, blocked on F-004/F-005/F-007/F-009/F-013) and Administrator in `docs/journeys/`, plus a Playwright suite (`frontend/e2e/journeys/*.spec.ts`, 17 journeys) against the real Vue and FastAPI apps with a self-seeding member fixture and `npm run test:e2e`; `AGENTS.md` §20 makes inventory → journey → E2E → run mandatory; no product code changed. |
