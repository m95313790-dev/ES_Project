# Journey — Administrator (مدیر سامانه)

**Role:** a signed-in account with `role = Admin`. Locally this is `admin@library.local`, created
offline with `python -m app.services.identity.bootstrap`; `/login` also offers a development-only
shortcut button that uses that account. The route guard is UX-only; server RBAC stays authoritative.

## Capability inventory

| Capability | Status | Owner |
|---|---|---|
| Enter the console from `/login` (dev shortcut), `/account`, or the catalog header | Available | F-017/F-024 |
| See catalog-derived metrics: titles, groups, discounted titles, average price | Available | F-024 |
| See per-group distribution and the active-discount list | Available | F-024 |
| Search the catalog table explicitly (submit + clear) and filter by group | Available | F-024 |
| Search from the console topbar, which drives `/admin/books?q=…` | Available | F-024 |
| Open a read-only admin book detail (`/admin/books/:id`) | Available | F-024 |
| Sign out from the rail; guards close the console afterwards | Available | F-017/F-024 |
| Create/edit/delete books and copies | Planned — F-005 | not implemented |
| Manage users and roles | Planned — F-003/F-004 | not implemented |
| Loans, fines, reservations, reports, audit | Planned — F-007/F-008/F-009/F-013/F-014 | not implemented |

## Journeys

### J-A1 — Open the console
1. Open `/login` and press «ورود به پنل مدیریت» (development shortcut), or sign in normally.
2. `/admin` renders the console rail, the greeting (`سلام، …`), and four metric cards.
3. Card 1 reads 50 titles, card 3 reads 12 discounted titles; the bar list has one row per group (7).
4. The «نیازمند API» list shows three `به زودی` items, and the footnote names the missing APIs.
**Expected:** every number is computed from the catalog; nothing pretends loans/users exist.
**Test:** `admin.spec.ts` › J-A1.

### J-A2 — Work the catalog table
1. Open `/admin/books`: 50 rows, status `۵۰ کتاب`.
2. Type «کامو» — the table does not filter while typing.
3. Press «جست‌وجو» — one row remains.
4. Press «پاک کردن» — 50 rows return.
**Test:** `admin.spec.ts` › J-A2.

### J-A3 — Global search from the topbar
1. Type «کامو» in the topbar field and press Enter.
2. The URL becomes `/admin/books?q=کامو`, the breadcrumb reads «مدیریت کتاب‌ها», and the table shows
   the single matching row — the URL is the source of truth.
**Test:** `admin.spec.ts` › J-A3.

### J-A4 — Read one book's admin detail
1. Click a row's title: `/admin/books/98834` shows cover, specifications, price/discount, and the
   publisher summary.
2. «مشاهده در کتابخانه» links to the public page.
3. `/admin/books/unknown` shows «کتاب پیدا نشد».
**Expected:** the page is read-only; editing waits for F-005.
**Test:** `admin.spec.ts` › J-A4.

### J-A5 — Role visibility and exit
1. On `/dashboard` the header shows «پنل مدیر»; on `/account` it shows «ورود به پنل مدیریت».
2. Signing out from the rail returns to `/login`.
3. Opening `/admin` afterwards redirects to `/login`.
**Test:** `admin.spec.ts` › J-A5.
