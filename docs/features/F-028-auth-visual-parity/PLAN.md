# PLAN — F-028 reference auth visual parity

Linked specification: `docs/features/F-028-auth-visual-parity/SPEC.md`.

## Steps

1. Read the owner's sign-in and sign-up screenshots and inventory the differences from the local
   `/login` and `/signup`: page/card colours, top row, logo treatment, page switch, heading
   alignment, field surface, submit button, and quick role entry.
2. `AuthShell.vue`: wrap the card in one column, move the shared `BackLink` and the theme control
   into a top row, replace the horizontal brand with a centred green tile, and add the segmented
   «ورود / ثبت‌نام» control driven by the current route name.
3. `LoginView.vue`: keep both fields and the dev-only admin shortcut, adopt the reference heading,
   secondary line, and «ورود به حساب» submit label, and retitle the shortcut as quick role entry
   (same accessible name, same guard).
4. `SignupView.vue`: adopt «ایجاد حساب کاربری», the member secondary line, and «تکمیل ثبت نام»;
   keep email, password, confirmation, the member-only notice, and the same registration call.
5. Append the F-028 block to `frontend/src/styles/tokens.css`: the `#0d0d0d`/`#141414` column
   palette plus its light twin, the bordered `520px` column, the green tile, segmented tabs, centred
   heading, filled fields, full-width submit, outlined quick entry, and the 560 px collapse.
6. Deliberately omit the reference's password-reset link, publisher account type, and quick
   member/publisher sign-in: the product has no such capability (recorded in the SPEC non-goals).
7. Verify with the portable Node toolchain: `npm run typecheck`, `npm run test`, `npm run build`,
   then `npm run test:e2e`; update the guest journey's sign-in heading assertion and check the
   rendered `/login` and `/signup` in the browser.
8. Record the work in `Task-List.md` (row, ownership row, change log) and this folder.

## Files

- Added: this SPEC/PLAN.
- Updated: `frontend/src/components/auth/AuthShell.vue`, `frontend/src/views/LoginView.vue`,
  `frontend/src/views/SignupView.vue`, `frontend/src/styles/tokens.css` (appended F-028 block),
  `frontend/e2e/journeys/guest.spec.ts`, `Task-List.md`.
- Untouched: router, guards, auth store, validation, API client, data, backend.

## Risks

- The reference CSS is unreachable (`403`), so tokens are approximated from screenshots.
- The reference's sign-up adds a publisher account type and a password-reset link; copying them would
  advertise capabilities the product lacks, so they are documented as out of scope instead.
- `.field input`, `.primary`, `.notice`, and `.alert` are shared with other pages; every F-028 rule is
  scoped under `.auth-card`/`.auth-page` so no other surface changes.

## Completion notes

- `vue-tsc --noEmit` passed; all 45 unit tests (16 files) passed; `vite build` succeeded; all 17
  Playwright journeys (guest, member, admin) passed against the real FastAPI and Vue apps.
- `/login` and `/signup` were viewed in the dark theme at the panel width: both show the segmented
  tabs with the open page active, the green logo tile, the centred heading, the labelled theme pill
  (`حالت روشن`), and the green submit. The light column was not screenshotted.
- The logo tile first rendered flush to the right because the new `.auth-brand` element no longer
  matched the old `.brand` flex rule; the F-028 block now sets the flex column itself.
- A 1440 px screenshot capture came back blank in the preview panel, so the desktop layout was
  verified by measuring the rendered boxes instead: the 520 px column is centred (460–980), the tile
  centre matches the column centre, the theme label is visible, and the two tab columns are equal.
- Node/npm are not on `PATH`; the checks ran with the portable Node binary directly.
