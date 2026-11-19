# Roadmap — Digital Library Management System

## Phase 1 — Foundation (F-001)
Project skeleton, configuration, DB setup, Alembic, pytest, CI, modular monolith layout.

## Phase 2 — Identity and Roles (F-002, F-003)
Registration, login, sessions, password reset, email verification, role-based access control.

## Phase 3 — Catalog and Members (F-004, F-005)
Member profiles and membership status. Book and copy registration, categories, authors.

## Phase 4 — Search (F-006)
Search and filtering over the catalog.

## Phase 5 — Borrowing Core (F-007)
Borrow, return, double-borrow prevention, PostgreSQL concurrency tests.

## Phase 6 — Fines and Renewal (F-008, F-010)
Overdue fine calculation, fine policy, renewal rules, cancellation.

## Phase 7 — Reservations and Notifications (F-009, F-011)
FIFO reservation queue, pickup window, due date reminders, availability notifications.

## Phase 8 — Panels (F-012, F-013)
Member panel, librarian panel, admin panel.

## Phase 9 — Reporting (F-014)
Borrowing stats, popular books, overdue summary.

## Phase 10 — Production Readiness (F-015)
Backup/restore, observability, security review, migration validation.

## Release gates

- Phase 5 cannot ship without PostgreSQL concurrency tests proving no double borrowing.
- Phase 10 cannot ship without a documented backup/restore test and security review.