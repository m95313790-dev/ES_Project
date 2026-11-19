# Software Requirements Specification — Digital Library Management System

## Actors

1. **Member** — library member.
2. **Librarian** — library staff.
3. **Administrator** — platform administrator.

## Functional requirements (baseline)

### FR-1 Book registration (Librarian, Admin)
- Register a book with metadata: title, author(s), ISBN, category, publisher, publication year.
- Register one or more physical copies for a book.
- Edit and archive books and copies.

### FR-2 Search (Member, Librarian, Admin)
- Search by title, author, ISBN, category.
- Show availability status per book and per copy.

### FR-3 Borrowing (Member via Librarian, Librarian)
- Borrow a specific available copy.
- Enforce no double borrowing of the same copy.
- Default borrowing duration is configurable.
- Record borrow start, due date, and return.

### FR-4 Renewal (Member, Librarian)
- Renew an active borrow if policy allows (max renewals, no pending reservation by another member).
- Extend the due date according to policy.

### FR-5 Reservation (Member)
- Reserve a book when all copies are borrowed.
- FIFO reservation queue.
- Notify the first member in queue when a copy becomes available.
- Pickup window is configurable; expired reservations move to the next member.

### FR-6 Member management (Librarian, Admin)
- Register members, update profiles, activate/suspend membership.
- View borrowing history and outstanding fines.

### FR-7 Overdue fines (System, Admin policy)
- Calculate fines per day after the due date.
- Fine rate, grace period, and cap are configurable by Admin.
- Members with unpaid fines above a threshold are blocked from borrowing.

### FR-8 Notifications (System)
- Due date reminders.
- Reservation availability notifications.

### FR-9 Administration (Admin)
- Configure fine policy, borrowing duration, max renewals, pickup window.
- Manage user roles.
- View reports: borrowing stats, popular books, overdue summary.

## Non-functional requirements

- Timezone-aware due date and fine calculations.
- Idempotent borrow, renewal, and return commands.
- Audit log for privileged actions and borrow state transitions.
- Server-side authorization on every protected operation.
- PostgreSQL integration tests for borrow concurrency.

## Open decisions

- Exact fine rate, grace period, and cap values.
- Whether members can borrow directly (self-service) or only through a librarian.
- Reservation pickup window duration.
- Whether online fine payment is in scope for the first release.