# Task List — Digital Library Management System

This file is the project-wide intake and delivery control. Every feature must be registered here before implementation. A task is not Ready until its `SPEC.md` and `PLAN.md` exist and are reviewed.

## Status definitions

- `Proposed` — captured, not yet specified.
- `Specifying` — SPEC/PLAN are being prepared.
- `Review` — awaiting product/architecture approval.
- `Ready` — approved and eligible for implementation.
- `In Progress` — implementation underway using TDD.
- `Blocked` — waiting for a dependency or decision.
- `In Review` — implementation complete, awaiting review/verification.
- `Done` — Definition of Done satisfied.
- `Deferred` — intentionally postponed with rationale.

## Priority definitions

- `P0` — release blocker, security, or core data integrity.
- `P1` — required for first usable release.
- `P2` — valuable, can follow initial release.
- `P3` — optional enhancement.

## Feature intake checklist

For every new feature:
- [ ] Assign a unique ID (`F-###`).
- [ ] Add the task below with priority, dependencies, status, and links.
- [ ] Create `docs/features/F-###-short-name/SPEC.md`.
- [ ] Create `docs/features/F-###-short-name/PLAN.md`.
- [ ] Define member/librarian/admin journey as applicable.
- [ ] Add testable acceptance criteria and edge cases.
- [ ] Identify data, API, authorization, privacy, and operational impact.
- [ ] Create required ADR(s), or document why no ADR is needed.
- [ ] Review and approve before implementation.
- [ ] Implement Red → Green → Refactor.
- [ ] Update this list and the feature PLAN at completion.

## Initial project backlog

| ID | Feature / Workstream | Priority | Status | Dependencies | Specification | Plan |
|---|---|---:|---|---|---|---|
| F-001 | Repository foundation, tooling, CI, configuration | P0 | Done | — | `docs/features/F-001-foundation/SPEC.md` | `docs/features/F-001-foundation/PLAN.md` |
| F-002 | Identity, registration, login, sessions, password reset, email verification | P0 | In Review | F-001 | `docs/features/F-002-identity/SPEC.md` | `docs/features/F-002-identity/PLAN.md` |
| F-003 | Role-based access control (Member, Librarian, Admin) | P0 | Proposed | F-002 | `docs/features/F-003-rbac/SPEC.md` | `docs/features/F-003-rbac/PLAN.md` |
| F-004 | Member management: registration, profile, membership status | P1 | Proposed | F-002, F-003 | `docs/features/F-004-members/SPEC.md` | `docs/features/F-004-members/PLAN.md` |
| F-005 | Book catalog management: CRUD for books, copies, categories | P1 | Proposed | F-003 | `docs/features/F-005-catalog/SPEC.md` | `docs/features/F-005-catalog/PLAN.md` |
| F-006 | Search engine: search by title, author, ISBN, category | P1 | Proposed | F-005 | `docs/features/F-006-search/SPEC.md` | `docs/features/F-006-search/PLAN.md` |
| F-007 | Borrowing core & double-borrow prevention | P0 | Proposed | F-004, F-005 | `docs/features/F-007-borrowing/SPEC.md` | `docs/features/F-007-borrowing/PLAN.md` |
| F-008 | Overdue fine calculation (timezone-aware) | P1 | Proposed | F-007 | `docs/features/F-008-fines/SPEC.md` | `docs/features/F-008-fines/PLAN.md` |
| F-009 | Reservation system: hold queue, availability notification | P1 | Proposed | F-007 | `docs/features/F-009-reservations/SPEC.md` | `docs/features/F-009-reservations/PLAN.md` |
| F-010 | Renewal and cancellation logic | P1 | Proposed | F-007, F-008 | `docs/features/F-010-renewal-cancel/SPEC.md` | `docs/features/F-010-renewal-cancel/PLAN.md` |
| F-011 | Notifications: due date reminders, reservation availability | P1 | Proposed | F-007, F-009 | `docs/features/F-011-notifications/SPEC.md` | `docs/features/F-011-notifications/PLAN.md` |
| F-012 | Member panel (customer-facing UI) | P1 | Proposed | F-006, F-007 | `docs/features/F-012-member-panel/SPEC.md` | `docs/features/F-012-member-panel/PLAN.md` |
| F-013 | Librarian panel and admin panel | P1 | Proposed | F-003, F-005, F-007 | `docs/features/F-013-admin-panels/SPEC.md` | `docs/features/F-013-admin-panels/PLAN.md` |
| F-014 | Reporting: borrowing stats, popular books | P2 | Proposed | F-007, F-013 | `docs/features/F-014-reporting/SPEC.md` | `docs/features/F-014-reporting/PLAN.md` |
| F-015 | Production hardening, backup/restore, security review | P0 | Proposed | F-001–F-013 | `docs/features/F-015-production-readiness/SPEC.md` | `docs/features/F-015-production-readiness/PLAN.md` |
| F-016 | Static authentication page (plain HTML/CSS/JS demo UI) | P1 | In Review | F-002 | `docs/features/F-016-static-auth-ui/SPEC.md` | `docs/features/F-016-static-auth-ui/PLAN.md` |

## Current sprint

No sprint has been committed yet. Select work only from tasks whose status is `Ready`.

## Change log

| Date | Change |
|---|---|
| 2026-11-19 | Initial backlog for Digital Library Management System created. |
| 2026-11-19 | F-001 SPEC/PLAN created; status set to In Progress; ADR-0001 accepted. |
| 2026-11-19 | F-001 implemented (skeleton, settings, DB, Alembic, health/readiness, error envelope, tooling, CI); 15 tests passing; status set to Done. |
| 2026-11-19 | F-002 SPEC/PLAN approved with two simplifications (optional email verification, 1-hour access tokens); ADR-0002 and ADR-0003 accepted; status set to In Progress; TDD Red phase started. |
| 2026-11-19 | F-002 Green phase completed (domain, settings/ports, migration, services, API); three flawed Red tests corrected with approval and documented in PLAN; 72 tests passing; status set to In Review pending human verification. |
| 2026-11-19 | F-016 SPEC/PLAN created for a self-contained static auth demo page (plain HTML/CSS/JS, no build step); status set to Review; awaiting approval before implementation. |
| 2026-11-19 | F-016 SPEC/PLAN approved; status set to In Progress; TDD Red phase started. |
| 2026-11-19 | F-016 Green phase complete: 347-line self-contained auth page, page router, and `/static` mount; 6 new integration tests plus 72 existing tests pass; ruff/mypy clean; browser flows verified; status set to In Review pending user visual sign-off. |