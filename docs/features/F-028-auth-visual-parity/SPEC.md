# SPEC — F-028 reference auth visual parity

## Goal

Bring `/login` and `/signup` in line with the owner's published app (the screenshots supplied on
2026-12-06). Only presentation changes: routes, validation, the member-only registration rule, the
auth store, guards, and the development-only admin shortcut stay exactly as they are, and nothing the
reference shows but this product lacks (publisher accounts, password reset, quick member/publisher
sign-in) is invented.

## Reference evidence

- Owner screenshots of the published app's sign-in page (dark) and sign-up page (light):
  - Sign-in: near-black page around `#0d0d0d`, a centred card column around `#141414` with vertical
    borders, top row «بازگشت به کاتالوگ» (inline-start) and a «حالت روشن» pill with a sun icon
    (inline-end), a centred green square logo tile with a white book icon, the heading «ورود به
    کتابخانه دیجیتال», a segmented «ورود / ثبت‌نام» control with the current page on the filled
    surface, filled `#232323` fields with `10px` radius, a full-width green «ورود به حساب» button,
    and a captioned row of outlined quick role buttons.
  - Sign-up: the same composition in the light palette, a «ایجاد حساب کاربری» heading, the
    segmented control with «ثبت‌نام» active, extra name/account-type fields and a «تکمیل ثبت‌نام»
    button.
- The published origin answers `403 Forbidden` to asset requests, so values are read from the
  screenshots and matched approximately, not pixel-exactly.

## Requirements

1. `.auth-page` dark palette moves to a `#0d0d0d` page with a `#141414` card column, `#1c1c1c`
   raised surface, `#232323` fields, and a `#2a2a2a` line; the light palette is the equivalent
   light column (`#ffffff` card on `#eef0ec`). The green accent stays `#5e942b`.
2. `AuthShell` becomes one bordered `520px` column: top row (shared back control + labelled theme
   pill), centred green square logo tile, segmented tabs, centred heading, form, footer.
3. The shared theme control gains a text label («حالت روشن» / «حالت تاریک») and keeps its
   `aria-label`; the shared `BackLink` stays the single back control.
4. A segmented «ورود / ثبت‌نام» control links `/login` and `/signup`, marks the open page with
   `aria-current="page"` and a filled surface, and adds no new route or state store.
5. `/login` reads «ورود به کتابخانه دیجیتال» with the secondary line «به کتابخانهٔ شخصی،
   نشان‌شده‌ها و قفسهٔ خود وارد شوید.» and the submit label «ورود به حساب».
6. `/signup` reads «ایجاد حساب کاربری» with the secondary line «به عنوان عضو کتابخانه ثبت‌نام کنید
   و به قفسهٔ خود دسترسی بگیرید.» and the submit label «تکمیل ثبت نام»; the fields (email,
   password, confirmation) and the honest «ثبت نام تنها برای اعضای کتابخانه است.» notice stay.
7. The development-only admin shortcut becomes an outlined quick-entry button under the caption «ورود
   سریع برای بررسی نقش‌های سیستم:»; it keeps its accessible name «ورود به پنل مدیریت», the
   `import.meta.env.DEV` guard, and the note that it is absent from production builds.
8. Below 560 px the column loses its side borders and the theme pill collapses to its icon.
9. `Task-List.md` gains this feature, its file ownership row, and a change-log entry.

## Non-goals

- No password-reset page or link, no publisher/author account type, and no quick member/publisher
  sign-in: the product has none of those capabilities, so copying the reference's controls would
  promise behaviour that does not exist.
- No route, guard, validation, store, API, or data change; no new dependency; no second typeface.
- Pixel-exact parity is explicitly out of scope.

## Acceptance criteria

- A guest opening `/login` sees the bordered column, the green logo tile, the segmented control with
  «ورود» active, the centred «ورود به کتابخانه دیجیتال» heading, and the labelled theme pill; both
  guest entries (`/login` and `/signup`) stay reachable from the catalog header.
- `/signup` shows «ثبت‌نام» active, the member-only notice, and all three fields; registration still
  creates a member session and lands on `/dashboard`.
- The light theme renders the equivalent light column, and the theme choice still persists.
- `npm run typecheck`, `npm run test`, and `npm run build` pass and all Playwright journeys stay
  green (the guest journey now asserts the new sign-in heading).
