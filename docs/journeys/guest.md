# Journey — Guest (بازدیدکننده)

**Role:** anyone without a session. The catalog (`/dashboard`) and book detail (`/books/:id`) are
public; the account area and the admin console are not.

## Capability inventory

| Capability | Status | Owner |
|---|---|---|
| See and browse 50 demo titles, covers, prices, ratings, group chips | Available | F-018 |
| Search by title/author/publisher/category/ISBN, submit-only, with clear | Available | F-025 |
| Switch light/dark theme (persisted per browser) | Available | F-020 |
| See book detail, specifications, related books, citation copy | Available | F-018/F-020 |
| Add a book to the device shelf, keep it after reload | Available | F-020/F-022 |
| Record a device-local reservation request | Available | F-022 |
| Read the support FAQ and privacy note | Available | F-019/F-020 |
| Sign in or register | Available | F-002/F-017 |
| Borrow, reserve in an official queue, see availability/due dates/fines | Planned — F-007/F-008/F-009 | not implemented |
| Manage an account, loans, notifications | Planned — F-004/F-012 | not implemented |

## Journeys

### J-G1 — First visit to the catalog
1. Open `/dashboard`.
2. The hero headline appears; the grid contains exactly 50 titles.
3. Counters read real values (50 titles, 7 groups), not placeholders.
4. The header offers «ورود» and «ثبت‌نام» inside one green pill instead of an account chip.
**Expected:** a browsable catalog with no sign-in wall.
**Test:** `guest.spec.ts` › J-G1.

### J-G2 — Find one book
1. Type «مادرید» into the search field. The grid does not change yet (typing only feeds suggestions).
2. Press «جست‌وجو». The grid shows 1 result and the status line says `۱ نتیجه برای «مادرید»`.
3. Press the `×` clear control. The full grid returns.
**Expected:** search commits on submit only; clear restores browsing.
**Test:** `guest.spec.ts` › J-G2.

### J-G3 — Narrow by category
1. Press the «کودک» chip. The section heading becomes «کودک» and 2 titles remain.
2. Press «همه». All 50 titles return.
**Test:** `guest.spec.ts` › J-G3.

### J-G4 — Inspect and save a book
1. Open `/books/98834` directly (or click a card).
2. Title, author, publisher, rating, price, and the demo-discount note render.
3. Press «افزودن به قفسهٔ من» → the button becomes «در قفسهٔ من».
4. Press «رزرو کتاب» → the button becomes «رزرو ثبت شد» and a status note explains the request is
   device-local until the official queue exists.
**Expected:** the shelf and reservation are device-local preferences, and the page is honest that
borrowing is not live.
**Test:** `guest.spec.ts` › J-G4.

### J-G5 — Come back to the shelf
1. Save a book, then open `/shelf`.
2. The shelf grid lists it; the «رزروها» card lists it if a request was recorded.
3. Reload the page: the saved ids survive (localStorage `library.shelf.v1` / `library.holds.v1`).
4. Press «حذف از قفسه» → the empty state returns.
**Test:** `guest.spec.ts` › J-G5.

### J-G6 — Support is public, the account area is not
1. Open `/support`: five FAQ items, and no fake support address.
2. Open `/account` as a guest → redirected to `/login`.
**Test:** `guest.spec.ts` › J-G6.
