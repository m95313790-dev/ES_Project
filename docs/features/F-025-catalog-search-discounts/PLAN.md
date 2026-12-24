# PLAN — F-025 Explicit search button and discount shelf

## Linked documents

- `docs/features/F-025-catalog-search-discounts/SPEC.md`
- `docs/features/F-018-demo-catalog/SPEC.md` (catalog data and the search band)
- `docs/features/F-024-admin-console/SPEC.md` (the console that consumes the same discount data)
- `Task-List.md`, `AGENTS.md` §19

## Dependencies

- F-018 catalog data, F-020 autosuggest/sort controls, F-023 hero band.
- No backend or storage dependency, so no ADR: presentation-only data inside the existing
  `books.json` contract, with no new dependency, endpoint, or persistence.

## Ordered implementation steps

1. **Red:** update `DashboardView.test.ts` to assert that typing does not filter and that submitting
   the form does; add the discount-shelf assertions.
2. Data: add `discountPercent` to 12 titles in `books.json` (keys preserved, one line each) and the
   optional field to `Book` in `books.ts`.
3. Utilities: `originalPrice(price, discountPercent)` and `formatPercent(value)` in
   `utils/format.ts` as the single source of both derivations.
4. `DashboardView`: form + draft/committed query, clear button, submit button, discount shelf,
   card badges, struck-through original price, and the «بیشترین تخفیف» sort.
5. `BookDetailView`: discount badge and original price beside the price block.
6. Styles: `.catalog-search-field`, `.search-submit`, `.search-clear`, `.deal-badge`,
   `.deal-price`, `.book-price-old` in `tokens.css`.
7. Documentation and the full check run.

## Tests written (Red → Green)

- Typing «کامو» keeps 50 cards; submitting the form narrows to 1 and shows «۱ نتیجه برای «کامو»».
- `×` restores 50 cards; the «کودک» chip then shows 2.
- Six `.deal-card` rows ordered by percentage (35٪ first), 12 card badges, a struck-through price.
- The spotlight and deals hide once a search is committed.

## Migration and rollback

- No database, API, or `localStorage` change. Rollback: revert `books.json`/`books.ts`, restore the
  live-filtering `v-model` search and drop the shelf, badge, and helper utilities.

## Documentation changes

- `Task-List.md`: F-025 row, coordination row, change-log entry.
- `AGENTS.md` §19: F-025 ownership bullet.
- This PLAN with the completion report below.

## Completion report (2026-11-29)

- Search is now a `<form role="search">`: draft input + «جست‌وجو» submit button + `×` clear, with a
  `role="status"` result line; Enter submits natively.
- Discounts: 12 titles carry demo percentages (10–35); `originalPrice`/`formatPercent` derive the
  label and the pre-discount price everywhere (shelf, cards, detail page, admin table).
- «تخفیف‌های ویژه» shelf shows the top six; «بیشترین تخفیف» sorts the grid.
- The page note states the percentages are part of the demo data, not the source.
- Commands actually run (portable Node v22.23.5): `npm run test` → 45 tests passed in 16 files;
  `npm run typecheck` clean; `npm run build` succeeded.

## Known limitations

- Discounts are demo values; there is no pricing or promotion API.
- The layout was checked through unit tests and the production build, not through a visual browser
  pass in this change.
