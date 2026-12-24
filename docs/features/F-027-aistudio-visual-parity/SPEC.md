# SPEC — F-027 AI Studio visual parity

## Goal

Bring the look of the catalog home in line with the owner's published AI Studio app
(`https://digital-library-9229.ai.studio`), using the owner's screenshots as the reference. Only
presentation changes: routes, data, counts, guards, and behaviour stay exactly as they are now, and
no capability shown in the reference that this product does not have (wallet, checkout, publisher
panel) is invented.

## Reference evidence

- Owner screenshot of the published app's catalog home (2026-12-05): flat near-black page
  `#131313`, cards `#1b1b1b`, solid green `#5e942b`, a top bar whose active entry carries a green
  underline, a single green «ورود / ثبت‌نام» pill on the inline-end side, and a hero card split into
  a copy column and a photographic panel of an open book under a desk lamp.
- The app's own CSS assets are not readable (the published origin answers `403 Forbidden`), so
  values are read from the screenshot and matched approximately, not pixel-exactly.

## Requirements

1. `.dash-page` dark palette moves to `#131313` page, `#1b1b1b` card, `#2b2b2b` line, `#5e942b`
   solid green button, `#86bd45` green text accent. The light palette is unchanged.
2. The brand wordmark renders in the foreground colour instead of the F-023 green gradient.
3. The active catalog nav entry is white with a 2 px green underline instead of a filled chip.
4. Guests see one green «ورود / ثبت‌نام» pill; both destinations stay separate links (`/login`,
   `/signup`) so neither entry point is removed.
5. The hero is a two-column card: copy (eyebrow, headline, lead, search form, statistics) on the
   inline-start side and a photographic panel on the inline-end side, with no extra inner padding
   on the image.
6. The hero headline and lead read «جست‌وجو، پیش‌نمایش و مطالعه در یک فضای یکپارچه» and a sentence
   about browsing, seeing full details, and building the personal library. The reference's wallet /
   purchase promise is deliberately not copied: the product has no wallet or checkout, so the copy
   must not advertise one.
7. Statistics stay a real `dl` of `BOOKS`-derived numbers (guest journey asserts the first one) and
   are rendered inline with `·` separators; a fourth real statistic (discounted titles) is added.
8. The search field in the hero keeps its submit button, clear control, and datalist suggestions;
   only its surface, radius, and icon side change.
9. The editorial row is titled «پیشنهاد ویژه تحریریه» with the hint «منتخب آثار پر مخاطب و جدید».
10. Below 900 px the hero collapses to one column with the image as a 16:9 banner above the copy.
11. `Task-List.md` gains this feature, its file-ownership row, and a change-log entry.

## Non-goals

- No wallet, cart, checkout, publisher panel, audio-book data, or fake counters.
- No route, API, auth, store, or data changes; no new dependency; no second typeface.
- Pixel-exact parity with the reference is explicitly out of scope.

## Acceptance criteria

- A guest opening `/dashboard` sees the hero image panel, the green eyebrow, the two-line headline,
  the inline statistics with a `·` separator, and the green «ورود / ثبت‌نام» pill in the header.
- The active nav entry shows the underline; the light theme still renders correctly.
- `npm run typecheck`, `npm run test`, and `npm run build` pass, and `npm run test:e2e` journeys stay
  green (the guest journey's `۵۰` statistic assertion still holds).
- No new promise about loans, purchases, or a wallet appears anywhere in the copy.
