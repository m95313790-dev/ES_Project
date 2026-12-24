# F-022 — Device shelf page and reservation requests (presentation only)

Status: In Review (owner-requested UI change, no backend contract change)
Owner: frontend (Vue 3 + TypeScript)
Dependencies: F-018 (demo catalog), F-020 (device shelf, account dashboard)
Related: F-009 (reservation system), F-021 (professional services roadmap)

## 1. Problem

The F-020 pack put the device shelf on `/account`, which is guarded, and left «رزرو کتاب» disabled
with a note that borrowing is not live. The owner asked for two things:

1. A «قفسهٔ من» entry in the top navigation, next to «پشتیبانی», reachable by guests.
2. A working reservation action on the book detail page.

There is still no catalog, copy, loan, or hold API in this repository (F-005/F-007/F-009 are
`Proposed`), so a real server-side reservation cannot be implemented without inventing data
(availability, queue position, pickup window). This feature therefore delivers a **device-local
reservation request**: the intent is recorded honestly on the browser that created it and is
labelled as not yet submitted to the library.

## 2. Actors

- **Guest / member** — browses the catalog, saves books to the device shelf, records or cancels a
  reservation request.

## 3. Scope

In scope:

- Public route `/shelf` («قفسهٔ من») listing the device shelf and the device reservation requests.
- Navigation entry «قفسهٔ من» between «داشبورد من» and «پشتیبانی» in `CatalogHeader`, with a count
  badge when the shelf is not empty.
- Enabled «رزرو کتاب» action on `/books/:id` that toggles a device-local request.
- `/account` «رزروهای من» section now lists the device requests instead of an always-empty state;
  the loan section stays an honest empty state.
- Shared `ShelfGrid` component reused by `/account` and `/shelf`.
- Privacy page documents the new storage key.

Out of scope (tracked in F-021):

- Server-side holds, availability checks, queue position, pickup window, notifications, and any
  database migration.
- Sending the request to the library, or attributing it to the signed-in account.

## 4. Requirements

- **R1** `localStorage` key `library.holds.v1` holds an array of book ids only — no timestamps,
  tokens, email, or identifiers of a person. The store is `frontend/src/stores/holds.ts`.
- **R2** The catalog and the shelf page remain public; a guest can use both.
- **R3** `/books/:id` «رزرو کتاب» is enabled, toggles the request, exposes `aria-pressed`, and shows a
  `role="status"` message when the request is recorded or cancelled.
- **R4** The page states clearly that the request is stored on this browser and that the official
  reservation queue is not live yet. No availability, queue position, or pickup date is shown.
- **R5** `/shelf` shows both lists with per-row removal («حذف از قفسه»، «لغو رزرو») and honest empty
  states that link back to the catalog.
- **R6** `/account` keeps the same loan empty state (until F-007) and shows the device requests.
- **R7** No new dependency, no API call, no backend change; storage failures (private mode) degrade
  gracefully without breaking the page.

## 5. Acceptance criteria

1. With an empty shelf and no requests, `/shelf` shows «قفسهٔ شما خالی است» and «هنوز رزروی ثبت
   نکرده‌اید», and the header shows the «قفسهٔ من» link to `/shelf` next to «پشتیبانی».
2. Clicking «رزرو کتاب» on `/books/101519` writes `["101519"]` to `library.holds.v1`, the button
   reads «رزرو ثبت شد» with `aria-pressed="true"`, and the status text explains it is browser-local.
3. Clicking again cancels the request and removes the id from storage.
4. `/shelf` and `/account` list the requested book and cancel it with «لغو رزرو».
5. `npm run typecheck`, `npm run test`, and `npm run build` pass.

## 6. Security and privacy

- Storage contains book ids only; nothing is transmitted, so there is no authorization surface.
- No personal data, tokens, or browsing history is stored.
- `/privacy` lists the new key so the disclosure stays accurate.

## 7. Follow-up

Real holds (F-009) must replace the device request with an authenticated server command that
re-validates availability inside the transaction, returns a queue position, and emits the
availability notification (F-011). This SPEC does not claim that behaviour.
