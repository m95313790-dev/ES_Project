# PLAN — F-027 AI Studio visual parity

Linked specification: `docs/features/F-027-aistudio-visual-parity/SPEC.md`.

## Steps

1. Read the owner's catalog screenshot and inventory the differences from the local `/dashboard`:
   page/card colours, header treatment, guest call to action, hero composition, search field, and the
   editorial section title.
2. Add the hero photograph to `frontend/public/images/catalog-hero.jpg` (a local asset, no
   hotlinking) and reference it from `DashboardView.vue`.
3. Restructure the hero in `DashboardView.vue`: `.hero-copy` wraps eyebrow, headline, lead, search
   form, and the `dl.hero-stats`; `.hero-media` follows as the second grid child so RTL places the
   panel on the inline-end side. Add the real `discountedCount` statistic.
4. Restyle in the F-027 block appended to `frontend/src/styles/tokens.css`: `.dash-page` palette,
   brand colour, underlined active nav, `.dash-auth-pill`, the two-column hero, the flat search
   field with the icon on the inline-end side, inline dotted statistics, and the 900 px collapse.
5. `CatalogHeader.vue`: replace the two guest links with one `.dash-auth-pill` that still contains a
   `/login` link and a `/signup` link, so no destination is lost.
6. Verify with the portable Node toolchain: `npm run typecheck`, `npm run test`, `npm run build`,
   then `npm run test:e2e`; check the rendered page in the browser preview.
7. Record the work in `Task-List.md` (row, ownership row, change log) and this folder.

## Files

- Added: `frontend/public/images/catalog-hero.jpg`, this SPEC/PLAN.
- Updated: `frontend/src/views/DashboardView.vue`, `frontend/src/components/layout/CatalogHeader.vue`,
  `frontend/src/styles/tokens.css` (appended F-027 block), `Task-List.md`.
- Updated test hooks: `frontend/src/components/layout/CatalogHeader.test.ts` and
  `frontend/e2e/journeys/guest.spec.ts` now select the `.dash-auth-pill` markup and the new hero
  headline; the same capabilities are still asserted (both guest destinations exist, and a signed-in
  user sees no guest call to action).
- Untouched: router, stores, API client, data, backend.

## Risks

- The reference CSS is unreachable (`403`), so tokens are approximated from a screenshot; a later
  pass with the real export would refine them.
- The reference sells books and shows a wallet; copying that copy would misrepresent this demo, so
  the headline is kept and the wallet/purchase promise is reworded (documented in the SPEC).
- `.hero-stats dd` is asserted by the guest journey; the `dl`/`dd` structure is preserved.

## Completion notes

- The hero now matches the reference composition; all statistics remain derived from `BOOKS`.
- `vue-tsc --noEmit` passed; all 45 unit tests (16 files) passed; `vite build` succeeded.
- All 17 Playwright journeys (guest, member, admin) passed against the real FastAPI and Vue apps.
- The rendered `/dashboard` was checked in the browser: flat `#131313` page, `#1b1b1b` cards, green
  guest pill, underlined active nav, split hero with the local photo panel, and inline `·` statistics.
- Node/npm are not on `PATH`, so the checks ran with the portable Node binary directly
  (`node node_modules/vue-tsc/bin/vue-tsc.js`, `vitest.mjs`, `vite.js`, `@playwright/test/cli.js`).
