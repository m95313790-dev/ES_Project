# F-023 — Implementation plan

## Ordered steps

1. Bundle Vazirmatn (400/500/700/800) under `frontend/public/fonts/` with its OFL licence, add
   `@font-face` and set the root font family in `frontend/src/styles/tokens.css`.
2. Refresh the dark palette variables on `.dash-page`, add the ambient backdrop, and turn the header
   into a blurred translucent bar (with a light-theme variant).
3. Rebuild the `/dashboard` band as a hero: eyebrow, headline, honest count line, search, and three
   statistics computed from `BOOKS` (`groupCount`, `topRatedCount`).
4. Add the «پیشنهاد ویژه» spotlight row (`showSpotlight` false while searching/filtering) with its
   own card class so the existing `.book-card` count assertions stay valid.
5. Polish `.book-card` (lift, cover zoom, cover shadow) and add the blurred cover glow plus
   «کتابهای مشابه» to `/books/:id`.
6. Add `components/layout/SiteFooter.vue` and render it inside the six catalog pages.
7. Respect `prefers-reduced-motion`; verify light/dark and 1280px/430px without horizontal overflow.
8. Update `Task-List.md` (row, change log, ownership) and `AGENTS.md` §19.

## Tests

No new behavioural tests: the change is CSS plus data-derived display that the existing suite already
covers (50 cards, search, filters, detail, shelf, citations, back link). Verification is
`npm run test`, `npm run typecheck`, `npm run build`, plus a browser pass at 1280px and 430px.

## Migration and rollback

No migration. Rollback reverts the commit; the bundled fonts are inert if unused.

## ADR

Not required: no boundary, data model, security, or dependency change. The font is a bundled asset
under the SIL Open Font License, not a runtime third-party service.

## Completion checks

- `npm run typecheck` clean, `npm run test` green (38), `npm run build` green.
- Dashboard: hero + 4 spotlight cards + 50 book cards + footer, no horizontal overflow.
- Detail: cover glow, 4 similar books, citations, reservation note.
- Theme toggle covers every new surface in both palettes.
