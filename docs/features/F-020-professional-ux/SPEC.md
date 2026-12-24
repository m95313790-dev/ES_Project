# SPEC — F-020 Professional UX Pack (search, account, shelf, citation, theme, privacy)

> Status: **Approved by the owner on 2026-11-27** («همهٔ این نکات را اعمال کن»). This feature covers
> the parts that can be real without the catalog/borrowing backend (F-005/F-007); everything that
> needs those services is tracked in F-021 and is **not faked** here.

## Problem

The demo looked like a bookstore catalogue but lacked the professional surfaces the owner listed:
metadata-first search with suggestions and sorting, a personal account area, a saved-books shelf,
citation export, a real light/dark preference, privacy transparency, and accessibility affordances.

## Actors

- **Visitor** — searches/sorts the public catalogue, reads details, sees the theme switch.
- **Member** — additionally gets `/account` with account state, loan/hold states, the shelf, and
  group-based suggestions.
- **Demo presenter** — shows the UX story honestly.

## Scope (implemented)

1. **Smarter discovery**: `datalist` autosuggest while typing; search across title, author,
   publisher, category, and ISBN; category chips; «امتیاز ۴٫۵ به بالا» filter; sort by library
   recommendation, rating, cheapest, most expensive; live result count (`aria-live`).
2. **Account dashboard** `/account` (auth-only): account email/role/status/verification badges,
   honest empty states for loans and holds, device shelf, "پیشنهاد بر اساس قفسهٔ شما" (same group as
   saved books), privacy link.
3. **Personal shelf** (قفسهٔ من): add/remove from the book page, listed on `/account`; stored locally
   as book ids under `library.shelf.v1` (device-only, never sent to the server).
4. **Book detail extras**: shelf toggle (`aria-pressed`), «رزرو کتاب» — superseded by F-022, which
   turns the disabled button into a device-local reservation request with an honest note —
   and APA/MLA citation copy through the Clipboard API with a visible status message.
5. **Global theme**: dark default plus a light variant for every catalogue surface and the auth
   pages, toggled from the header/auth switch, persisted as `library.theme.v1`.
6. **Privacy page** `/privacy`: what is stored (account data, Argon2id hash, memory-only session,
   local shelf/theme) and what is not (no analytics, no trackers).
7. **Accessibility**: labelled controls, `aria-pressed` chips and shelf button, `aria-live` result
   count, focus-visible styles, honest empty states, no horizontal overflow at 430px.

## Non-goals (tracked in F-021, need backend/infra)

- Real borrowing, due dates, renewals, reservation queue position, fines.
- Push notifications or email/SMS reminders.
- Federated search across repositories and multilingual query translation.
- Reading-position sync between devices, offline downloads, highlights/notes, Zotero export.
- Real ticket/chat support.

These stay `Proposed`; the UI never pretends they work.

## User journey

1. Visitor types a title/author/ISBN; suggestions appear; they can combine chips, rating filter, and
   sorting; the count updates and is announced.
2. They open a book, toggle «افزودن به قفسهٔ من», and copy an APA or MLA citation.
3. After signing in, they visit «داشبورد من»: account badges, explicit "no loans/holds yet" states,
   their shelf, same-group suggestions, and the privacy link.
4. They switch to the light theme; the choice applies to catalogue, account, privacy, and auth pages
   and survives a reload.

## Requirements

- **R1** Search matches title/author/publisher/category/ISBN case-insensitively; suggestions are
  capped at 6 and available through a native `datalist`.
- **R2** Sorting and the rating filter combine with search and chips; the result count is announced
  politely and the empty state offers a reset.
- **R3** `/account` requires auth and shows email, role, status, email verification, loan and hold
  sections, shelf, suggestions, and a link to `/privacy`.
- **R4** The shelf stores only ids, persists across reloads, is device-local, and supports add,
  remove, and clear; it never contains tokens or personal data.
- **R5** The book page exposes a shelf toggle with `aria-pressed` and a disabled reserve action.
- **R6** Citation copy produces `Author. (n.d.). Title. Publisher.` (APA) and
  `Author. Title. Publisher, n.d.` (MLA); success/failure is announced via `role="status"`.
- **R7** Theme is dark by default, switches globally, persists, and both variants meet readable
  contrast for text and controls.
- **R8** `/privacy` is public and accurately describes storage; no analytics or third-party scripts.
- **R9** No secret, token, password, or personal data is written to `localStorage`; only shelf ids and
  the theme choice are stored.

## Business rules

- Fake data is never invented for loans, holds, queue positions, notifications, or availability.
- Prices, ratings, and summaries remain attributed to ketabrah.com sample data.
- The shelf is a UI preference, not an authoritative account record; clearing browser data clears it.

## API / UI behavior

| Route | Behavior |
|---|---|
| `/dashboard` | search band, chips, rating filter, sort, count, cards |
| `/books/:id` | details, shelf toggle, disabled reserve, citation copy, source note |
| `/account` | account badges, empty loan/hold states, shelf, suggestions, privacy link |
| `/privacy` | storage transparency |
| header | theme switch for guests and members; «داشبورد من» for members |

## Data impact

Frontend-only: new `stores/shelf.ts`, `stores/theme.ts`, `views/AccountView.vue`,
`views/PrivacyView.vue`; no schema, API, or migration change.

## Security and privacy

- Local storage holds only non-sensitive preferences (book ids, theme).
- Auth tokens remain memory-only; nothing new is sent to the server.
- No third-party requests are introduced.

## Edge cases

- Shelf empty → explicit empty state with a link to the catalogue.
- Clipboard denied → Persian explanation, no crash.
- No search result → reset action.
- Theme stored as invalid value → falls back to dark.
- Narrow viewport → header controls fit, account grid and detail actions stack.

## Acceptance criteria (testable)

1. `npm run typecheck`, `npm run test`, and `npm run build` pass (29 tests at delivery).
2. Vitest covers shelf persistence/clear, account states + suggestions + remove, detail shelf toggle
   and citation copy, header guest/member states, support entry, and catalogue filtering.
3. Browser: light/dark switch persists and repaints catalogue, detail, account, auth; shelf add shows
   on `/account`; no console errors or horizontal overflow at 1280px and ~430px.
4. A source scan shows no token/password written to storage; only `library.shelf.v1` and
   `library.theme.v1` are used.
