# SPEC — F-025 Explicit search button and discount shelf

> Status: **Implemented, In Review (2026-11-29)**. Requested by the owner on 2026-11-29:
> «کنار جست‌وجو کلید جست‌وجو بزار که وقتی کتابشو تایپ کرد بعد اونو بزنه تا جست و جو بشه کتاب
> تخفیفی هم بزار».

## Problem

The F-018/F-023 catalog filtered while typing and offered no search button, so a member who typed a
title had no visible action to run the search. The catalog also had prices but no promotions, and the
owner wants discounted books surfaced like a storefront.

## Actors

- **Member / guest** — browses the catalog, searches, opens a book, reads the discount shelf.
- **Administrator** — sees the same discount data in the F-024 console (book table column + deals).

## Scope

1. The catalog search becomes a form: the input holds a draft, and «جست‌وجو» (or Enter) commits it.
   Typing alone no longer changes the result list; it only feeds the suggestion list.
2. A visible clear control (`×`) resets the term, and the status line announces
   «N نتیجه برای «term»» with `role="status"`.
3. `Book.discountPercent` is added to the demo catalog for 12 titles; the current price stays in
   `price`, and the pre-discount price is derived (`price / (1 - pct/100)`).
4. A «تخفیف‌های ویژه» shelf shows the six highest percentages with a badge, struck-through original
   price and the current price. Discount badges also appear on catalog cards and on `/books/:id`.
5. A «بیشترین تخفیف» sort option is added.

## Non-goals

- No checkout, cart, coupon, or payment flow; the borrow action is still a device-local hold only.
- No invented stock, availability, or countdown timers.
- No server data: discounts are presentation data, labelled as such on the page and in the admin table.
- Discounts are not claimed to come from ketabrah: the source pages published prices but not
  promotions, so the note says the percentages belong to this demo data.

## User journey

1. A member types «کامو» into the catalog search. Nothing filters yet; suggestions may appear.
2. They press «جست‌وجو» (or Enter). The grid narrows to «کتاب بیگانه» and the status line reads
   «۱ نتیجه برای «کامو»». The spotlight and discount shelves hide while a search is active.
3. Pressing `×` clears the term and the full 50-title grid returns.
4. With no search or filter, «تخفیف‌های ویژه» shows the six biggest discounts: badge, old price
   struck through, current price.
5. Opening a discounted book shows the same badge and original price next to the price block.

## Requirements

- **R1** — `.catalog-search` is a `<form role="search">` containing the input, an optional clear
  button, and a submit button labelled «جست‌وجو».
- **R2** — Results depend only on the committed term; `draft !== query` until submit.
- **R3** — Enter in the input submits the form (native form behaviour, no extra handler).
- **R4** — While `query` is non-empty, the status line reports the count with `role="status"`.
- **R5** — `Book.discountPercent?: number` is optional; books without it render exactly as before
  (no badge, no struck-through price).
- **R6** — `formatPercent` renders Persian digits with «٪», and `originalPrice(price, pct)` is the
  single derivation used by the shelf, the cards, the detail page, and the console.
- **R7** — The discount shelf and the spotlight are hidden whenever a search term, a group filter, or
  the rating filter is active.
- **R8** — The page states that the discount percentages are part of the demo data.

## Data impact

- `frontend/src/data/books.json`: 12 titles gain `discountPercent` (10–35).
- No storage key, API, or migration change; `localStorage` stays at the three documented keys.

## Edge cases

- Clearing the draft keeps the previous committed results until `×` or a new submit; `×` clears both.
- A discount of 0/undefined is treated as no discount by `originalPrice`.
- Empty result keeps the existing «کتابی با این مشخصات پیدا نشد.» state plus a reset action.

## Acceptance criteria

1. Typing «کامو» leaves 50 `.book-card` elements; submitting leaves 1 and shows the status line.
2. Six `.deal-card` elements render by default, ordered by percentage (35٪ first), and disappear
   after a search.
3. Twelve catalog cards carry a discount badge and a struck-through original price.
4. `npm run test`, `npm run typecheck`, and `npm run build` pass.
