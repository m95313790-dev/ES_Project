# Journey — Member (عضو کتابخانه)

**Role:** a signed-in account with `role = Member`. The session lives in memory only, so a reload or
a new tab means signing in again — the tests account for that.

## Capability inventory

| Capability | Status | Owner |
|---|---|---|
| Register with email + password (≥12 chars, letter and digit) and land signed in | Available | F-002/F-017 |
| Sign in / sign out against the real API (`/api/v1/auth/login`, `/auth/logout`) | Available | F-002 |
| Browse and search the catalog, open book detail | Available | F-018/F-025 |
| Open «داشبورد من» (`/account`) with role, verification, and status badges | Available | F-020 |
| Keep a device shelf and reservation requests; see them on `/account` and `/shelf` | Available | F-020/F-022 |
| Receive an honest empty state for loans and holds | Available | F-020 |
| Be refused the admin console (`/forbidden`) | Available | F-017/F-024 |
| Borrow/renew books, see due dates, fines, queue position, notifications | Planned — F-007/F-008/F-009/F-010/F-011 | not implemented |
| Edit the profile / membership status | Planned — F-004 | not implemented |

## Journeys

### J-M1 — Sign in
1. Open `/login`, enter the member email and password, press «ورود».
2. The catalog opens; the header shows the account chip, the email, and «خروج»; «داشبورد من» appears.
3. No «پنل مدیر» link is rendered.
**Test:** `member.spec.ts` › J-M1.

### J-M2 — Read the member dashboard
1. Open `/account`.
2. The heading is the signed-in email; the role chip reads «عضو کتابخانه».
3. «امانت‌های من» says «هنوز کتابی امانت نگرفته‌اید.» and «رزروهای من» says «هنوز رزروی ثبت
   نکرده‌اید.» — no invented counts or due dates.
4. No admin entry is offered.
**Test:** `member.spec.ts` › J-M2.

### J-M3 — Shelf and reservation round trip
1. From `/books/98834`, add the book to the shelf and record a reservation request.
2. `/account` lists the book in «قفسهٔ من» and «رزروهای من».
3. «لغو رزرو» on `/account` removes the request and restores the empty state.
**Test:** `member.spec.ts` › J-M3.

### J-M4 — The admin boundary
1. Navigate to `/admin` inside the running app (no document reload) as a member.
2. The router guard sends the member to `/forbidden` («دسترسی مجاز نیست»).
**Note:** the session is in memory only, so typing `/admin` into the address bar reloads the app and
lands on `/login` first — the header simply has no «پنل مدیر» link for a member. The guard's
`/forbidden` branch is therefore exercised in-app by the E2E test, and this is UX only: backend RBAC
remains authoritative once F-003 lands.
**Test:** `member.spec.ts` › J-M4.

### J-M5 — Sign out
1. Press «خروج» in the catalog header.
2. `/login` opens and the account chip is gone.
3. Opening `/account` again redirects to `/login`.
**Test:** `member.spec.ts` › J-M5.

### J-M6 — Register
1. Open `/signup`, enter a fresh email and a valid password twice.
2. Submit: the app registers through the API, signs in automatically, and opens `/dashboard` with the
   new email in the header.
**Test:** `member.spec.ts` › J-M6 (creates a unique `e2e.signup.<timestamp>@library.local` account).
