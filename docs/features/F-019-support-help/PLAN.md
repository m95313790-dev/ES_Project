# PLAN — F-019 Floating Support Entry and Help Page

## Linked documents

- `docs/features/F-019-support-help/SPEC.md`
- `docs/features/F-017-vue-admin-shell/SPEC.md` (shared header/palette, public catalog routes)
- Reference (read 2026-11-27): `https://ketabrah.com/` — `div#divFixedSupport` with
  `.fixed-support-button` (headset icon) and `.fixed-support-message` «👋 سوالی دارید؟» linking to
  `/page/help`.

## Dependencies

- F-017/F-018 frontend routes, palette, and `CatalogHeader` — complete.
- No new dependency, no backend change, no migration.

## ADR

**Not required.** A static help page and one fixed link inside the existing Vue app change no system
boundary, data model, security posture, deployment, or dependency.

## Ordered implementation steps

1. **Red:** add widget and support-page tests (link on `/dashboard`, hidden on `/support`, five FAQ
   items, contact card). Observe them fail.
2. **Green:** add `components/layout/SupportWidget.vue`, `views/SupportView.vue`, the public
   `/support` route, and mount the widget once in `App.vue`.
3. Add `.support-*` / `.faq-item` styles to `tokens.css`, including the narrow-viewport case.
4. Run typecheck, tests, and build; verify the pill and page in the browser at desktop and ~430px.
5. Update `Task-List.md`, this PLAN, and the frontend ownership notes.

## Tests to write first (Red)

- `SupportWidget.test.ts` — renders a link to `/support` with «سوالی دارید؟» on `/dashboard`; renders
  nothing on `/support`.
- `SupportView.test.ts` — the page shows the intro, five `<details>` FAQ items, and the contact card.
- Existing 21 tests stay green.

## Manual checks

- `/dashboard` and `/books/:id`: pill at 14–22px from the bottom-left, above content, no overlap with
  the header; click → `/support`.
- `/support`: pill hidden; FAQ expands; back link works; at 430px the layout stacks.
- `/login` and `/signup`: no pill.

## Migration and rollback

- No migration. Rollback: delete `SupportWidget.vue`, `SupportView.vue`, their tests, the `/support`
  route and mount in `App.vue`, remove the `.support-*`/`.faq-item` CSS, and revert the doc rows.

## Documentation changes

- `Task-List.md`: F-019 row, change log, frontend ownership.
- `AGENTS.md` §19: support page/widget ownership and the no-fake-channel rule.

## Completion checks

- [x] Red tests for widget visibility and page content, then green.
- [x] `npm run typecheck`, `npm run test` (24 tests), and `npm run build` pass.
- [x] Browser: pill on `/dashboard`, click opens `/support`, pill absent there, 5 FAQ items, no
      horizontal overflow at ~430px.
- [ ] Not implemented by design: live chat, ticket submission, or contact form.
- [x] `Task-List.md`, this PLAN, and `AGENTS.md` §19 updated.
