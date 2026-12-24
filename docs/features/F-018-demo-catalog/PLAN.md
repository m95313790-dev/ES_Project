# PLAN — F-018 Demo Catalog Browsing (ketabrah-sourced sample books)

## Linked documents

- `docs/features/F-018-demo-catalog/SPEC.md`
- `docs/features/F-017-vue-admin-shell/SPEC.md` (R14/R15: shared palette, header, logout)
- Source of the sample data (read-only, read 2026-11-27): `https://ketabrah.com/` and twelve public
  `/book/<id>-<slug>` pages. One-off fetch helper was kept outside the app and removed afterwards.

## Dependencies

- F-017 frontend (Vue 3 + TS + Vite, dark ketabrah palette, in-memory auth, logout) — complete.
- F-002 identity API for sign-in — complete.
- No new dependency. No database, migration, or backend change.

## ADR

**Not required.** This is presentation-only demo data inside the existing Vue app: no system
boundary, data model, consistency, security, deployment, or long-lived dependency changes. The static
snapshot and its attribution are recorded in the SPEC instead.

## Ordered implementation steps

1. Read the public ketabrah.com pages, take twelve textual books spanning several categories, and
   record their JSON-LD metadata (title, author, publisher, category, ISBN, pages, price, rating,
   rating count, summary, cover).
2. Copy the covers into `frontend/public/covers/<id>.jpg`; do not hotlink them.
3. **Red:** rewrite the dashboard test for the catalog (twelve cards, search, category filter) and add
   a detail test (metadata, disabled borrow action, unknown id). Observe the failures.
4. **Green:** add `src/data/books.ts`, `src/utils/format.ts` (Toman + Persian digits),
   `components/layout/CatalogHeader.vue`, rebuild `views/DashboardView.vue` as the catalog home, add
   `views/BookDetailView.vue` and the `/books/:id` route.
5. **Refactor:** move the shared top bar out of the dashboard, remove CSS for the retired account
   cards, and keep one palette block in `tokens.css`.
6. Run typecheck, tests, build; inspect the catalog and a detail page in the browser at desktop and
   narrow widths.
7. Update `Task-List.md`, this PLAN, the F-017 SPEC pointer, and `AGENTS.md` §19.

## Tests to write first (Red)

- `DashboardView.test.ts` — visitor sees «کتاب‌های تازه», «۵۰ کتاب», fifty `.book-card`s, a known
  title/author/price; search «کامو» → one card; category «کودک» → two cards.
- `BookDetailView.test.ts` — `/books/101519` shows title, author, publisher, ISBN, Persian page count,
  Toman price, source note, and a `disabled` «امانت کتاب»; `/books/000000` shows the not-found state.
- Existing F-017 tests (auth store, guards, admin placeholder, errors, validation) stay green.

## Manual checks

- `/dashboard` with fifty local covers at 1280px and in a ~430px panel; all 50 images load and no
  request goes to ketabrah.com.
- Open a card → detail page; breadcrumb returns to the catalog; no console errors.
- No network request to ketabrah.com while browsing (covers served from `/covers/`).

## Migration and rollback

- No migration. Rollback: delete `src/data/books.ts`, `src/utils/format.ts`,
  `src/components/layout/CatalogHeader.vue`, `src/views/BookDetailView.vue`, `public/covers/`, the
  `/books/:id` route and its test, restore the previous `DashboardView.vue` (available in git before
  this change) and revert the docs rows.

## Documentation changes

- `Task-List.md`: F-018 row, change log, tool-coordination ownership.
- `docs/features/F-017-vue-admin-shell/SPEC.md`: R15 and the `/dashboard` behavior row point to F-018.
- `AGENTS.md` §19: catalog data/cover ownership and the no-hotlink rule.

## Completion checks

- [x] Data and covers collected from public ketabrah.com pages (2026-11-27); covers stored locally.
- [x] Red tests written for the catalog and detail views, then made green.
- [x] `npm run typecheck`, `npm run test` (19 tests), and `npm run build` pass.
- [x] Browser check at 1280px and in a narrow panel: catalog with covers, detail page, no console
      errors.
- [ ] Not checked: real borrowing/purchase (out of scope), admin/librarian-specific catalog views.
- [x] `Task-List.md`, this PLAN, F-017 SPEC pointer, and `AGENTS.md` §19 updated.
