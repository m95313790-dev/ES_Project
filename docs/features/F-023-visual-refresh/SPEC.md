# F-023 — Visual refresh: typography, glass header, hero, spotlight shelf, footer

Status: In Review (owner-requested polish, presentation only)
Owner: frontend (Vue 3 + TypeScript, hand-written CSS tokens)
Dependencies: F-018 (catalog), F-019 (support), F-020 (shelf/citations), F-022 (shelf page)

## 1. Problem

The catalog works but looked like a functional prototype: browser-default Persian fallback font,
flat header, a search-only band, uniform cards, and no page footer. The owner asked for a site that
looks and feels like a polished, popular product without inventing features.

## 2. Scope

In scope (presentation only):

- **Typography**: Vazirmatn 400/500/700/800 bundled locally (`frontend/public/fonts/`, SIL Open Font
  License) and set as the app font; no runtime font CDN request.
- **Palette depth**: refined dark tokens (`#101211` background, brighter accent, softened lines), an
  ambient radial backdrop behind catalog pages, and a translucent glass header with blur.
- **Hero band** on `/dashboard`: eyebrow, headline, honest count summary, full-width search, and
  three real statistics (titles, groups, books rated 4.5+).
- **Spotlight shelf**: «پیشنهاد ویژه» — the four highest-rated catalog books, hidden while a search,
  group, or rating filter is active so it never contradicts the result list.
- **Cards and detail**: cover zoom and lift on hover, cover shadow, immersive blurred cover glow on
  `/books/:id`, and a «کتابهای مشابه» row from the same display group (real catalog data).
- **Footer**: shared `components/layout/SiteFooter.vue` with brand, navigation, and the honest note
  that loans and the reservation queue are not live.
- **Motion and access**: transitions respect `prefers-reduced-motion`; focus styles unchanged.

Out of scope: new data, new APIs, accounts, analytics, tracking, third-party assets other than the
bundled OFL font, and any claim that borrowing or queueing is live.

## 3. Requirements

- **R1** All fonts load from `/fonts/*.woff2`; no request to a font CDN.
- **R2** The hero headline is an `h1`; the search field keeps `type="search"` and its `aria-label`,
  and the hero statistics are derived from `BOOKS` (no hard-coded numbers).
- **R3** The spotlight is derived from `BOOKS` (top rating, four items) and is hidden whenever a
  filter or query is active.
- **R4** «کتابهای مشابه» lists up to four books from the same group, excluding the current book.
- **R5** The footer links to books, shelf, account, support, and privacy, and repeats that official
  loans and reservations are not live.
- **R6** No horizontal overflow at 1280px and 430px; light and dark themes both stay readable.
- **R7** Existing behaviours (filters, sorting, shelf, reservations, citations, back link) are
  unchanged; the catalog still renders 50 `.book-card` entries.

## 4. Acceptance criteria

1. `npm run typecheck`, `npm run test` (38 tests), and `npm run build` pass.
2. Dashboard at 1280px: hero (title, search, three real stats), four spotlight cards, 50 book cards,
   footer with five links, no horizontal scroll.
3. `/books/:id` shows the blurred cover glow, the «کتابهای مشابه» row, citations, and the honest
   reservation note.
4. Theme toggle switches the whole page (hero, header, cards, footer) without a reload.

## 5. Follow-up

Real cover art licensing, an editorial home page (curated collections), and reading lists depend on
F-005/F-006; they stay out of this presentation-only feature.
