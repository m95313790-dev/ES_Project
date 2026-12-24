# SPEC — F-024 Admin console separated from the member dashboard

> Status: **Implemented, In Review (2026-11-29)**. Requested by the owner on 2026-11-29:
> «پنل ادمین برام درست کن برای ادمین و داشبورد یوزرها جدا باشه».

## Problem

F-017 delivered an admin *shell*: a sidebar of placeholders and a `AdminHomeView` that only said
«این بخش در حال توسعه است». Two problems followed:

1. The shell was not actually reachable as a console — `/admin` rendered `AdminShell` with no child
   route, so its `<RouterView />` stayed empty and `AdminHomeView` was orphaned.
2. Administrators and members saw the same surfaces: `/dashboard` is the shared catalog, `/account`
   is the member dashboard, and nothing showed an administrator where the admin tools live.

The owner wants a real admin panel that is clearly *separate* from the user dashboard.

## Actors

- **Administrator (مدیر سامانه)** — role `Admin`; opens the console, reads catalog operations data.
- **Member (عضو)** — never sees the console; keeps `/account` as «داشبورد من».
- **Librarian** — not addressed here; librarian tools need F-007/F-013.

## Scope

1. `/admin` becomes an overview view and `/admin/books` a catalog table, both children of
   `AdminShell` so the shell's `<RouterView />` works.
2. `AdminShell` becomes an office-style console modelled on the reference screenshot, recoloured to the
   catalog's black-and-green theme: a near-black rail on the right (brand, working navigation،
   `نیازمند API` items، account card with logout) and a dark workspace with a topbar (breadcrumb،
   `fa-IR` date، global search، shared `BackLink`).
3. `CatalogHeader` shows «پنل مدیر» only to `Admin` accounts; `/account` shows «ورود به پنل مدیریت» to
   `Admin` accounts. Guests and members see neither.
4. Overview numbers are computed from `BOOKS` and shown as a greeting plus four metric cards (the last
   one solid green), two panels (per-group distribution، active discounts), and a footnote.
5. The book table is read-only: search (submit button), group filter, price, discount, rating.

## Non-goals

- No admin CRUD (create/edit/delete) and no catalog API — those are F-005.
- No user, loan, fine, or report data: F-003/F-007/F-008/F-013 are not implemented. The console states
  this and shows no placeholder numbers, queues, or fake counts.
- No new role, permission, or backend endpoint; `/admin` keeps the existing client-side `requiresAdmin`
  guard, which remains UX-only (backend RBAC is the real boundary).
- No pagination: the demo catalog is 50 rows in memory.

## User journey

1. An `Admin` account signs in at `/login` and lands on `/dashboard`.
2. The header shows «پنل مدیر»; `/account` also offers «ورود به پنل مدیریت».
3. `/admin` shows the console greeting, four catalog-derived metric cards, the group distribution and
   active-discount panels, and the honest API-dependency footnote.
4. `/admin/books` lists every title; typing a term and pressing «جستوجو» (or Enter) filters, and the
   group select narrows further; «پاک کردن» resets both.
5. A guest opening `/admin` is redirected to `/login`; a `Member` sees `/forbidden`.

## Requirements

- **R1** — `/admin` renders `AdminHomeView` and `/admin/books` renders `AdminBooksView` as children of
  `AdminShell`; both stay behind `meta.requiresAdmin`.
- **R2** — `AdminShell` provides the near-black rail with working navigation links، an `is-active` state،
  visible focus، the `نیازمند API` list، the account card with logout، and the shared `BackLink` in
  the topbar (no per-page second back button).
- **R3** — The console keeps its own fixed black-and-green palette (`.admin-console`، `--a-*` tokens)
  that mirrors the catalog theme (`#101211` page، `#191b19` cards، `#0a0b0a` rail، `#7fb33c` accent،
  `#30342e` lines) and does **not** follow the light/dark toggle; the theme toggle was therefore removed
  from the admin shell. The four metric cards sit in one row (2×2 ≤1120px، stacked ≤560px)، and the
  last card is the green one with dark text.
- **R4** — Every statistic on `/admin` is derived from `BOOKS` at render time; no literal may claim
  loan, user, fine, or queue data.
- **R5** — `/admin/books` renders exactly `BOOKS.length` rows on load, one row per title, each linking
  to its admin detail page `/admin/books/:id`.
- **R6** — Admin search is explicit: typing alone does not filter; submitting the form applies the
  trimmed term. The status line announces the result count with `role="status"`. The topbar global
  search pushes `/admin/books?q=…`, and `AdminBooksView` keeps `draft`/`query` in sync with
  `route.query.q`, so the URL is the source of truth for that entry point.
- **R7** — «پنل مدیر» appears in `CatalogHeader` only for `role === 'Admin'`, and the member dashboard
  links to `/admin` only for administrators.
- **R8** — Pending areas (users, loans/fines, reports) are listed as `به زودی` and explained as
  API-dependent (F-003/F-007/F-008/F-013).
- **R9** — `/admin/books/:id` (`AdminBookDetailView`, child of `AdminShell`, behind the same
  `meta.requiresAdmin`) shows one book's cover, specifications (author, publisher, group, subject,
  pages, ISBN, id), price with the demo discount, and publisher summary. It is read-only, uses no
  public catalog chrome, and offers «بازگشت به فهرست» plus a link to the public page. An unknown id
  renders «کتاب پیدا نشد»; the shell breadcrumb reads «جزئیات کتاب».

## Data impact

- Reads `frontend/src/data/books.ts` (`BOOKS`, and `Book.discountPercent` from F-025).
- No API, database, migration, or storage-key change; `localStorage` is untouched by this feature.

## Security and privacy

- The console renders only the signed-in administrator's own email/role from `/me`.
- The route guard is presentation only; no privileged action is added, so no server check is bypassed.
- No token, password, or personal data is written to storage or logs.

## Edge cases

- Guest → `/login`; non-admin → `/forbidden` (existing guard tests stay green).
- Empty search result → «کتابی با این مشخصات پیدا نشد.» inside the table area.
- Narrow viewport → the sidebar stacks above the content and the table scrolls horizontally.
- A book without a discount renders `—` in the discount column.

## Acceptance criteria

1. `npm run test` passes, including new `AdminHomeView` and `AdminBooksView` tests and the admin-link
   header test.
2. `npm run typecheck` and `npm run build` pass.
3. `/admin` shows four catalog-derived metric cards (the last one dark) and one bar per catalog group.
4. `/admin/books` shows 50 rows, filters to 1 row for «کامو» after submitting, and to 2 rows for
   «کودک».
5. No page in the console displays a fabricated user, loan, fine, or report number.
6. `/admin/books/98834` shows the book's specifications and price; `/admin/books/unknown` shows
   «کتاب پیدا نشد»; a Member account is redirected to `/forbidden`.
