# Journey — Librarian (کتابدار) — PLANNED

**Role:** `Librarian`. The role exists in the RBAC vocabulary (labels in `AdminShell`/`AccountView`
and the `Profile` type), but **no librarian surface, endpoint, or account exists yet**. There is no
`/librarian` route and no seed account, so this file records the intended journeys without generating
tests that would only assert absence.

## Capability inventory

| Capability | Status | Blocker |
|---|---|---|
| Register/edit books and physical copies | Planned | F-005 catalog CRUD |
| Process borrow and return for a copy without double-borrowing | Planned | F-007 |
| Manage the reservation queue and pickup window | Planned | F-009 |
| Renew or cancel a loan, apply the fine policy | Planned | F-008/F-010 |
| Manage member accounts and membership status | Planned | F-004 |
| A librarian console (own navigation, not the admin console) | Planned | F-013 |
| Access the platform administrator's console | Not granted — `requiresAdmin` is Admin-only | F-003/F-024 |

## Planned journeys (to be converted into Playwright tests when the blockers land)

### J-L1 — Add a title and a copy
Librarian signs in → opens the librarian catalog → creates a book → adds a copy → the copy appears as
available in the admin/librarian table. **Blocked by:** F-005.

### J-L2 — Process a borrow and a return
Librarian scans/selects a member and a copy → records a borrow (the copy becomes unavailable) → a
second borrow of the same copy is refused with a stable error code → records the return (the copy
becomes available again). **Blocked by:** F-007; the double-borrow assertion must run against
PostgreSQL, not only SQLite.

### J-L3 — Serve the reservation queue
Librarian opens the hold queue for a returned copy → sees the ordered requests → marks a pickup ready
and later completes or expires it. **Blocked by:** F-009.

### J-L4 — Manage a member
Librarian finds a member → updates membership status → the member's next sign-in reflects the new
status. **Blocked by:** F-004.

### J-L5 — Role separation
A Librarian signing in reaches the librarian surface but is redirected from `/admin` to `/forbidden`;
a Member is refused both. **Blocked by:** F-003 (server-side RBAC) and F-013 (librarian routes).

## What exists today instead

The `AdminShell` lists «مدیریت کاربران», «امانت‌ها و جریمه‌ها», and «گزارش‌ها» as `به زودی`
items, and the Admin overview footnote names the same blockers. That is the honest current state:
librarian work is not simulated.
