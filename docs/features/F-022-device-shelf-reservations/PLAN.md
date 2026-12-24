# F-022 — Implementation plan

## Ordered steps (TDD)

1. **Red — store test** (`frontend/src/stores/holds.test.ts`): request is recorded once, persists
   only the id, cancels, and clears.
2. **Red — page tests** (`frontend/src/views/ShelfView.test.ts`): empty states, listing, and both
   removal actions; `/books/:id` request test (toggle + `aria-pressed` + status text) and
   `/account` «رزروهای من» listing.
3. **Green — `frontend/src/stores/holds.ts`**: `library.holds.v1`, ids only, graceful when storage
   is unavailable (same shape as `stores/shelf.ts`).
4. **Green — `frontend/src/components/shelf/ShelfGrid.vue`**: the shelf card grid extracted from
   `AccountView` so `/account` and `/shelf` share one implementation.
5. **Green — `frontend/src/views/ShelfView.vue`** and the `/shelf` route (public, no `meta`).
6. **Green — `CatalogHeader.vue`**: «قفسهٔ من» link with a count badge, placed between «داشبورد من»
   and «پشتیبانی».
7. **Green — `BookDetailView.vue`**: enabled reserve button, `aria-pressed`, `role="status"` message,
   and updated honest note.
8. **Green — `AccountView.vue`**: device requests replace the always-empty hold state; loans stay an
   honest empty state.
9. **Green — `styles/tokens.css`**: `.holds-list`, `.hold-remove`, `.book-buy .dash-cta.is-on`.
10. **Docs** — this folder, `Task-List.md` (row, change log, tool coordination), `AGENTS.md` §19,
    `PrivacyView` disclosure.

## Tests to write first

- `stores/holds.test.ts` — persistence and de-duplication.
- `views/ShelfView.test.ts` — empty states, listing, removal.
- `views/BookDetailView.test.ts` — enabled action, toggle, storage write, status message.
- `views/AccountView.test.ts` — hold count and listing.
- `components/layout/CatalogHeader.test.ts` — `/shelf` navigation link.

## Migration and rollback

No database migration, no API change. Rollback is reverting the commit; stale
`library.holds.v1` values in a browser are ignored by any build that does not read the key.

## ADR

None required: no boundary, data-model, consistency, security, or dependency change. The feature is
a UI preference stored on the device, explicitly replacing nothing on the server.

## Completion checks

- `npm run typecheck`, `npm run test`, `npm run build` with the portable Node toolchain.
- Browser: guest `/shelf`, reserve/cancel on `/books/:id`, header link with count badge, `/account`
  hold list, light and dark themes.
