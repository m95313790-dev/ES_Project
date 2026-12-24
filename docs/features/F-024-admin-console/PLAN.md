# PLAN — F-024 Admin console separated from the member dashboard

## Linked documents

- `docs/features/F-024-admin-console/SPEC.md`
- `docs/features/F-017-vue-admin-shell/SPEC.md` (the shell this feature completes)
- `docs/features/F-025-catalog-search-discounts/SPEC.md` (`Book.discountPercent` used by the overview)
- `Task-List.md`, `AGENTS.md` §19

## Dependencies

- F-017 shell, F-018 catalog data (`BOOKS`), F-020 theme store, F-022 `BackLink`.
- No backend dependency: the console reads only the client catalog and `/me`.
- No ADR: no system boundary, data model, security boundary, or dependency changes. The route guard
  stays UX-only, exactly as ADR-0004/F-003 describe.

## Ordered implementation steps

1. Route fix: nest `AdminHomeView` (`''`) and `AdminBooksView` (`books`) under `/admin` so
   `AdminShell`'s `<RouterView />` renders.
2. `AdminShell`: near-black right-hand rail (brand, working nav with count badge, `نیازمند API` list,
   account card with logout) and a dark workspace whose topbar holds the breadcrumb, `fa-IR` date,
   global search (`router.push('/admin/books?q=…')`), and the shared `BackLink`.
3. `AdminHomeView`: greeting with a role chip, four metric cards (last one solid green, discount card
   accented), per-group distribution bars, active deals panel, honest API-dependency footnote.
4. `AdminBooksView`: read-only table with explicit search (submit button), group filter, reset,
   status line, and the source/discount note.
5. Entry points: «پنل مدیر» in `CatalogHeader` for `Admin`; «ورود به پنل مدیریت» on `/account`.
6. Styles: the `.admin-console` block in `tokens.css` declares the fixed black-and-green palette
   (`--a-*`: `#101211` background, `#191b19` cards, `#0a0b0a` rail, `#7fb33c` accent, `#30342e` lines,
   matching the catalog `--d-*` theme) and styles
   the rail, topbar, greeting, metric cards, panels, table, and footnote; responsive rules at 1120px
   (2×2 cards, stacked panels), 980px (rail above content, search wraps), and 560px (single column).
7. Tests, then documentation.

## Tests written (Red → Green)

- `views/admin/AdminHomeView.test.ts` — four `.admin-metric` cards with exactly one `.is-dark`, one
  bar per group, six deals, the honest API note (F-003), and no buttons.
- `views/admin/AdminBooksView.test.ts` — 50 rows, discount badges count, first row link, search only
  after submit, group filter, reset.
- `components/layout/CatalogHeader.test.ts` — guests get no «پنل مدیر»; an `Admin` session gets
  `/admin`.
- `views/DashboardView.test.ts` and the rest of the suite stay green.

## Migration and rollback

- No database or API change. Rollback: restore the F-017 `AdminShell`/placeholder and the flat `/admin`
  route, drop the two admin views and tests, and re-add the old admin CSS block.

## Documentation changes

- `Task-List.md`: F-024 row, tool-coordination row, change-log entry.
- `AGENTS.md` §19: F-024 ownership bullet.
- This PLAN with the completion report below.

## Completion report (2026-11-29)

- Routes: `/admin` → `AdminHomeView`, `/admin/books` → `AdminBooksView`, both children of
  `AdminShell`.
- `AdminShell` now renders a near-black rail (real links + `نیازمند API` list + account card) and a dark
  topbar with the breadcrumb, `fa-IR` date, global search, and the shared `BackLink`.
- `AdminHomeView` shows 50 titles, 7 groups, 12 discounted titles, average price (green card), a group
  distribution, and the top six deals.
- `AdminBooksView` lists all 50 titles with price, demo discount, and rating; search is submit-based.
- Commands actually run (portable Node v22.23.5):
  - `npm run test` → 16 files, **45 tests passed**.
  - `npm run typecheck` (`vue-tsc --noEmit`) → clean.
  - `npm run build` → success (`AdminHomeView` and `AdminBooksView` chunks emitted).

## Visual redesign pass (2026-11-29, same day)

The owner sent a reference dashboard screenshot («میخام شبیه این پنل ادمین برام بزنی»), so the console
was restyled without changing its data contract:

- `AdminShell` rebuilt: navy rail, light workspace, topbar with breadcrumb/date/global search/`BackLink`;
  theme toggle removed because the console now has a fixed palette.
- `AdminHomeView` rebuilt: greeting + status chip، four metric cards (average price is the dark card)،
  distribution panel + active-discounts panel، footnote.
- `AdminBooksView` header moved to `.admin-greeting`/`.admin-status-chip`/`.admin-btn` and now reads
  `route.query.q` (watched) for topbar searches.
- `tokens.css`: old `.admin-*` block (`--d-*`) replaced by the `.admin-console` block (`--a-*`); the
  F-025 search/discount rules and `.sr-only` are preserved.
- Commands actually run (portable Node v22.23.5): `npm run test` → 16 files / **45 tests passed**،
  `npm run typecheck` → clean، `npm run build` → success.
- Not verified in a browser: no `Admin` account password is known, so `/admin` was not opened with a
  real session in this pass.

## Separate detail view (2026-11-29, same day)

The owner asked for an admin panel «که جزییات رو ببینه به صورت جداگانه», so each book now has its own
admin-only page instead of sending the administrator to the public catalog page:

- New child route `/admin/books/:id` → `frontend/src/views/admin/AdminBookDetailView.vue`, inheriting
  `meta.requiresAdmin` from `/admin`.
- The table titles and the new «جزئیات» column link there; the overview deal list does too.
- The page shows cover, rating, specifications, price/discount, and the publisher summary, with
  «بازگشت به فهرست» and «مشاهده در کتابخانه» actions and an unknown-id fallback.
- `AdminShell` breadcrumb knows the new route («جزئیات کتاب»); `.admin-detail*`/`.admin-facts` rules
  were added to the `.admin-console` block in `tokens.css`.

## Green-and-black recolour (2026-11-29, same day)

The owner asked for the console's colours to match the catalog page («تم رنگاشو مثل صفحه اصلیم سبز و
مشکی کن»). Only the `.admin-console` palette and its hard-coded colours changed; layout, data, and
routes are untouched:

- `--a-*` tokens now mirror the catalog `.dash-page` values: `#101211` background، `#191b19` cards،
  `#0a0b0a` rail (with `#20241d` hover surface)، `#f4f7f1` text، `#9da79b` muted، `#30342e` lines،
  `#7fb33c` accent، `#4a8b1f` accent-strong، `#a3d167` accent ink، and a translucent white `--a-soft`.
- Primary buttons, the topbar search submit, and the fourth metric card are solid green with dark text
  (`#0f130c`); the bar fill is a green gradient and `is-dark` reads on the accent surface instead of the
  old navy one.
- Rail, breadcrumb, table hover, detail cover shadow, and description colours were adjusted for the dark
  surface; the console still has no theme toggle and remains independent of `html.dark`.

## Known limitations

- The admin console is read-only; catalog CRUD waits for F-005.
- Users, loans, fines, and reports remain `به زودی` until F-003/F-007/F-008/F-013.
- The admin screens were verified by unit tests, type check, and build, not by a signed-in browser
  session (no `Admin` demo account was used in this pass).
