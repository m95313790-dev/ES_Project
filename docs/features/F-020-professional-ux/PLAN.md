# PLAN — F-020 Professional UX Pack

## Linked documents

- `docs/features/F-020-professional-ux/SPEC.md`
- `docs/features/F-018-demo-catalog/SPEC.md` (catalogue data and detail page)
- `docs/features/F-017-vue-admin-shell/SPEC.md` (auth, guards, palette)
- `docs/features/F-021-professional-services/SPEC.md` (what still needs backend/infra)

## Dependencies

- F-017/F-018/F-019 frontend — complete.
- No new dependency; no backend, database, or migration change.

## ADR

**Not required.** All changes stay inside the Vue app: local UI preferences, a new account/privacy
view, and presentation logic. No system boundary, data model, security contract, or deployment
change. The deliberate use of `localStorage` for non-sensitive preferences is recorded in the SPEC
(R9) and in F-017's storage criterion.

## Ordered implementation steps

1. **Red:** tests for the shelf store, the account dashboard, and detail-page shelf + citation;
   update header tests for the account link and theme control.
2. **Green:** `stores/shelf.ts`, `stores/theme.ts`, `views/AccountView.vue`,
   `views/PrivacyView.vue`, `/account` + `/privacy` routes, and header/theme wiring.
3. Extend the catalogue with autosuggest, ISBN search, rating filter, and sorting.
4. Add the shelf toggle, citation copy, and honest reserve action to the detail page.
5. Style the light palette for every catalogue surface, the account/privacy layouts, and narrow
   viewports.
6. Run typecheck/tests/build, then verify in the browser at 1280px and ~430px in both themes.
7. Update `Task-List.md`, this PLAN, the F-017 storage criterion, and `AGENTS.md` §19.

## Tests written (Red → Green)

- `stores/shelf.test.ts` — toggle/add/clear and storage payload.
- `views/AccountView.test.ts` — account badges, honest empty states, shelf list, same-group
  suggestions, remove action, privacy link.
- `views/BookDetailView.test.ts` — shelf toggle + `aria-pressed`, citation copy payload/status,
  disabled reserve action.
- `components/layout/CatalogHeader.test.ts` — guest «ورود/ثبت‌نام» vs member «داشبورد من» + logout.

## Manual checks

- Theme switch on `/dashboard` flips `html.dark` + `.dash-page.is-light`, persists after reload, and
  the auth page honours the same preference.
- Shelf add on `/books/101519` appears on `/account`, suggestions show same-group books, remove works.
- `/privacy` renders; support pill still present on browsing pages.
- 1280px and 430px: no horizontal overflow; account grid and detail actions stack.

## Migration and rollback

No migration. Rollback: delete the two stores, `AccountView`, `PrivacyView`, their tests and routes;
revert the catalogue/detail/header changes and remove the light-palette CSS block.

## Documentation changes

- `Task-List.md`: F-020 row, change log, coordination entries; F-021 roadmap row.
- `AGENTS.md` §19: theme, shelf, and account ownership; no tokens in storage.
- F-017 acceptance criterion 7 rewritten: local storage may hold non-sensitive UI preferences only.

## Completion checks

- [x] Typecheck, 29 Vitest tests, and production build pass.
- [x] Browser: light/dark persisted, account/shelf/suggestions, citation buttons, no overflow.
- [ ] Real loans/renewals/holds/notifications/offline/federated search — intentionally not
      implemented; tracked in F-021.
- [x] Docs updated.
