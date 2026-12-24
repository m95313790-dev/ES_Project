# Role journeys — the capability map behind the browser tests

These documents answer three questions for every role in the system:

1. **What can this role actually do today?** Only capabilities that exist in this repository count.
   Anything waiting on a later feature is listed as `Planned` with its blocker, never shown as working.
2. **What is the journey?** An ordered, observable path through the UI (`J-<role><n>`), with the
   expected result of each step.
3. **Which test proves it?** Every implemented journey maps to a Playwright test in
   `frontend/e2e/journeys/`. The test title starts with the journey id, so a failing test tells you
   which journey regressed.

| Role | Journey document | Playwright spec | Status |
|---|---|---|---|
| Guest (بازدیدکننده) | [`guest.md`](./guest.md) | `frontend/e2e/journeys/guest.spec.ts` | Implemented |
| Member (عضو کتابخانه) | [`member.md`](./member.md) | `frontend/e2e/journeys/member.spec.ts` | Implemented |
| Librarian (کتابدار) | [`librarian.md`](./librarian.md) | — (no librarian surface exists) | Planned |
| Administrator (مدیر سامانه) | [`admin.md`](./admin.md) | `frontend/e2e/journeys/admin.spec.ts` | Implemented |

## Rules

- A journey is written from the role's visible behaviour, not from the component tree. Assertions use
  what a person sees: headings, counts, labels, URLs.
- The tests run against the real Vue app and the real FastAPI app, so an E2E test may only assert data
  the product itself can show (catalog data, account profile, device-local shelf/holds). Never invent
  loans, fines, queues, or reports to make a test pass.
- When a feature lands, update the role's journey document (`Planned` → `Implemented`), add the test,
  and update `Task-List.md` in the same change.
- Run the suite with `cd frontend && npm run test:e2e` (see `AGENTS.md` §20).

## Journey inventory

### Guest — 6 journeys

`J-G1` catalog with real counts · `J-G2` submit-only search + clear · `J-G3` category filter ·
`J-G4` book detail + device shelf/reservation request · `J-G5` shelf page persistence ·
`J-G6` public support vs. guarded account area.

### Member — 6 journeys

`J-M1` sign-in and role-aware header · `J-M2` honest member dashboard · `J-M3` shelf/hold round trip ·
`J-M4` admin boundary → `/forbidden` · `J-M5` logout and guard re-entry · `J-M6` registration.

### Librarian — 5 journeys, all planned

`J-L1` catalog CRUD · `J-L2` borrow/return processing · `J-L3` reservation queue ·
`J-L4` member accounts · `J-L5` librarian console access. No UI or API exists, so no test is generated;
see `librarian.md` for the blockers.

### Administrator — 5 journeys

`J-A1` overview metrics · `J-A2` catalog table + filter · `J-A3` topbar search via URL ·
`J-A4` read-only admin detail · `J-A5` admin entry points, logout, and guard.
