# SPEC — F-018 Demo Catalog Browsing (ketabrah-sourced sample books)

> Status: **Approved by the owner on 2026-11-27** as a direct instruction («وقتی وارد می‌شوم مثل این
> سایت باشد… کتاب با جزییات؛ کتاب‌ها و جزییاتش را از ketabrah.com بردار»). Presentation-only demo:
> no catalog API, stock, or borrowing. F-017 R15 (account-summary dashboard) is superseded by the
> catalog landing described here.

## Problem

After sign-in the app showed an account summary with empty loan/reservation cards. The owner wants
the signed-in landing to look like the approved reference, `https://ketabrah.com/`: browsable books
with covers, prices, ratings, and a detail page per book. F-005 (catalog) and F-007 (borrowing) are
not implemented, so the application has no book data of its own; the owner explicitly directed that
the sample books and their details be taken from ketabrah.com.

## Actors

- **Member (عضو)** — lands on the catalog, searches/filters, opens a book's details.
- **Librarian / Administrator** — same read-only catalog; existing links to the admin panel remain.
- **Demo presenter** — shows the post-login experience during evaluation.

## Scope

1. `/dashboard` becomes a book-catalog home: shared top bar, a search-only band (no greeting or
   hero copy, by owner request 2026-11-27), category chips, and a responsive grid of book cards.
2. Twelve sample books with factual metadata from public ketabrah.com book pages (read 2026-11-27):
   title, author, publisher, category, ISBN, page count, published price (IRR), rating and rating
   count, publisher summary, and cover.
3. Cover files copied into `frontend/public/covers/` so the built app makes no runtime requests to
   the source site.
4. `/books/:id` detail page: breadcrumb, cover, metadata table, rating, summary, price, and an
   explicitly disabled «امانت کتاب» action with a note about F-005/F-007.
5. Shared `frontend/src/components/layout/CatalogHeader.vue` (brand, nav, account chip, logout) used
   by the catalog home and the detail page.
6. Client-side search (title/author/category/publisher) and category filtering, with an empty state
   and a reset action.

## Non-goals

- No backend catalog, `Book` table, copies, stock, borrow, reserve, purchase, cart, payment, or admin
  CRUD. F-005/F-007 remain the real features.
- No real availability or eligibility; no loan can be created from this UI.
- No scraper, scheduled sync, or runtime call to ketabrah.com: the data is a fixed snapshot stored in
  the repository.
- No new font, CDN, analytics, or third-party script; covers are local files.
- No claim that the demo metadata is the library's own catalog; both views state the source.

## User journey

1. A visitor opens `/` or a shared book link; the catalog (or that book's page) loads without a
   login, and the header offers «ورود» and «ثبت‌نام».
2. After signing in, the member lands on `/dashboard`; the catalog shows the twelve books and typing
   in search or picking a category narrows the grid.
3. Selecting a card opens `/books/<id>` with cover, publisher, page count, ISBN, rating, summary, and
   price; the borrow button is disabled and explains why.
4. The member returns via the breadcrumb or the header; «خروج» still revokes the session.

## Requirements

- **R1** — `/dashboard` is public and renders, RTL: search input, six category chips
  («همه» + five groups), a section heading with the result count, and the twelve book cards. Guests
  browse it without signing in; `/books/:id` is public too, and the shared header shows «ورود» and
  «ثبت‌نام» for guests (2026-11-27) instead of the account chip.
- **R2** — Each card links to `/books/:id` and shows cover (`alt="جلد <title>"`), title, author,
  gold-star rating in Persian digits, and price in Toman; it is keyboard focusable and shows a
  hover/focus state.
- **R3** — Search is a case-insensitive substring match over title, author, category, and publisher;
  chips filter by `group`; the two combine; zero results show an empty state with «پاک کردن فیلترها».
- **R4** — The detail page renders title, author, publisher, category, ISBN (LTR), page count in
  Persian digits, rating and rating count, summary, cover, price in Toman, a disabled
  «امانت کتاب» button, and a note that borrowing arrives with F-005/F-007.
- **R5** — An unknown id renders «کتاب پیدا نشد» with a link back to `/dashboard`; no exception.
- **R6** — Data lives in `frontend/src/data/books.ts`; covers live in `frontend/public/covers/` and
  are referenced as `/covers/<id>.jpg`; no runtime third-party request is made by these views.
- **R7** — Both views state that the sample data and covers come from کتابراه (ketabrah.com).
- **R8** — The shared header keeps the F-017 logout behaviour: `POST /api/v1/auth/logout` with the
  in-memory bearer token, local clear, redirect to `/login`.

## Business rules

- The catalog is presentation data only; nothing in it is authoritative for the library.
- Prices are copied as published in IRR and displayed in Toman; ratings and counts are as published.
- Borrowing is unavailable until F-007; the action must never appear to succeed.
- The landing remains member-gated by the F-017 route guard; returning visitors are asked to sign in
  again because the session is memory-only.

## API / UI behavior

| Route | Behavior |
|---|---|
| `/dashboard` | Catalog home: search band, group chips, fifty cards, source note. |
| `/books/:id` | Book detail with sourced metadata, disabled borrow action, source note; unknown id → not-found. |
| `/profile` | Unchanged F-017 account view; header links back. |
| `/admin` | Unchanged F-017 admin shell (Admin only). |

## Data impact

- `frontend/src/data/books.json` holds 50 records (expanded from 12 on 2026-11-27);
  `frontend/src/data/books.ts` types and exports it. 50 JPEG covers live in `public/covers/`
  (~6.3 MB total), all downloaded from the source and served locally.
- No database table, migration, API schema, or backend change.

## Security and privacy

- No secrets, tokens, passwords, or personal data in the catalog module or covers.
- Covers are local files; no hotlinking and no third-party script/font at runtime.
- Third-party titles and summaries are attributed in the UI; they are not presented as library stock.
- Client-side filtering is UX only; no authorization decision depends on it.

## Edge cases

- Search with no match, category with no match, and combined filters → empty state + reset.
- Unknown or malformed `/books/:id` → not-found state.
- Long titles/authors → title clamped to two lines, author truncated; grid must not overflow.
- Narrow viewport (≤760px) → two-column-or-less grid and single-column detail; no horizontal scroll.
- Missing cover file → the 2:3 cover box keeps its background as a placeholder.

## Acceptance criteria (testable)

1. `npm run typecheck`, `npm run test`, and `npm run build` pass.
2. Vitest covers: fifty cards and the search band render (no greeting); search and
   category filtering (including the two-book «کودک» group); detail metadata and the disabled
   reserve action; unknown-id state.
3. Browser (2026-11-27): after a real sign-in the catalog renders with local covers at 1280px and in a
   narrow panel; a card opens its detail page; no console errors; no runtime requests to
   ketabrah.com.
4. The built output references covers only through `/covers/...`.
