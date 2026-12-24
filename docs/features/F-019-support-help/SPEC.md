# SPEC — F-019 Floating Support Entry and Help Page

> Status: **Approved by the owner on 2026-11-27** («پایین هر صفحه یک علامت … نوشته سوالی دارین … بره
> صفحه پشتیبانی»). Presentation-only help surface; no ticket system or chat backend.

## Problem

The owner wants the support entry that the approved reference shows at the bottom of its pages
(ketabrah.com renders a fixed `.fixed-support-button` with «👋 سوالی دارید؟» linking to
`/page/help`). The library frontend has no support entry at all, so a member with a question about
sign-in, sessions, or unavailable borrowing has nowhere to go.

## Actors

- **Visitor / Member** — sees the fixed support control while browsing and opens the help page.
- **Administrator** — unchanged; the page is informational for every role.

## Scope

1. A fixed pill button at the bottom-left of every browsing page reading «سوالی دارید؟» with a
   headset icon, linking to `/support`.
2. The control is hidden on `/login`, `/signup`, and `/support` itself (matching the reference, which
   does not show it on the sign-in page, and avoiding a link to the current page).
3. A public `/support` page with the shared catalog header, a short intro, five expandable FAQ items,
   and a contact card that is explicit about the ticket/chat channel not being live yet.
4. The page links back to the catalog.

## Non-goals

- No ticket model, chat, live agent, contact form submission, email or SMS sending, or admin inbox.
- No placeholder phone numbers or support email addresses that do not exist.
- No change to authentication, catalog data, or the F-002 API.

## User journey

1. A visitor scrolls any catalog or book page; the green «سوالی دارید؟» pill stays at the bottom-left.
2. Clicking it opens `/support`, which answers account, session, borrowing, verification, and data
   source questions.
3. «بازگشت به کتاب‌ها» or the header returns to the catalog; the pill is absent on the support page.

## Requirements

- **R1** — `SupportWidget` renders an accessible link (`aria-label`) to `/support` with the visible
  text «سوالی دارید؟» and a headset icon; it is `position: fixed` at the bottom-left.
- **R2** — It is mounted once for the whole app and hidden on the `login`, `signup`, and `support`
  routes.
- **R3** — `/support` is public, uses the shared `CatalogHeader`, and shows the FAQ (5 items) plus a
  contact card that states support chat/ticketing is not active yet.
- **R4** — The FAQ content must stay truthful: memory-only sessions, borrowing disabled until
  F-005/F-007, optional email verification, and ketabrah-sourced sample data.
- **R5** — Layout works at 1280px and ~430px without horizontal overflow; the pill stays inside the
  viewport and does not cover primary actions on first paint.

## Business rules

- Support content describes the demo honestly; no promise of a response channel that does not exist.
- The pill is navigation only; it never opens a chat or submits data.

## API / UI behavior

| Route | Behavior |
|---|---|
| any browsing page | fixed «سوالی دارید؟» pill → `/support` |
| `/login`, `/signup` | no pill |
| `/support` | intro, 5 FAQ `<details>`, contact card, back link; no pill |

## Data impact

None: static copy and one public route. No database, API, or asset changes.

## Security and privacy

- No personal data, tokens, or messages are collected or stored.
- No third-party widget, script, or iframe is loaded.

## Edge cases

- Direct visit to `/support` → pill hidden, page still renders for guests.
- Narrow viewport → the pill shrinks and stays at 14px from the bottom-left.
- Keyboard focus reaches the pill and the FAQ summaries.

## Acceptance criteria (testable)

1. `npm run typecheck`, `npm run test`, and `npm run build` pass.
2. Vitest: the widget links to `/support` on `/dashboard`, disappears on `/support`, and the support
   page renders five FAQ items and the contact card.
3. Browser (2026-11-27): the pill is visible bottom-left on `/dashboard` and `/books/:id`, clicking it
   opens `/support`, and it is absent there; no console errors and no horizontal overflow at ~430px.
