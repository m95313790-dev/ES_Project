# PLAN — F-021 Professional Services (proposed)

## Linked documents

- `docs/features/F-021-professional-services/SPEC.md`
- `docs/features/F-020-professional-ux/SPEC.md` (implemented UI surfaces and empty states)
- `docs/features/F-002-identity/SPEC.md` (outbox ready for notifications)
- `docs/features/F-005-catalog/SPEC.md`, `F-007-borrowing`, `F-009-reservations`, `F-011-notifications`

## Status

**Proposed.** No work started; nothing here is scheduled or approved for implementation.

## Prerequisites

- F-005 catalogue with real books/copies and metadata (replaces the ketabrah sample data).
- F-007 borrowing core (authoritative availability, idempotent commands).
- F-009 reservations (queue positions, pickup windows).
- F-011 notifications (outbox worker, push subscription storage).
- New ADR before federated search or multilingual translation (new external dependencies,
  privacy implications).
- Security review before offline content caching or annotation storage.

## Proposed steps (first slice only)

1. Replace the sample catalogue with F-005 data and keep F-020 search/filters against the API.
2. Add loan endpoints + tests (unit, integration, PostgreSQL concurrency) in F-007.
3. Replace `/account` loan empty state with real data: due dates, renew, cancel, errors.
4. Add reservation queue surface after F-009.
5. Add notification preferences and push/email reminders after F-011.
6. Only then consider reading progress, annotations, offline, citations export, federated search.

## Tests to plan

- Backend: eligibility, authorization, idempotency, concurrency (PostgreSQL), timezone due dates.
- Frontend: API-driven account states (loading/empty/error/success), optimistic renew failure.
- Security: object-level authorization for loans, holds, annotations, and progress.

## Rollback and migration

Not applicable yet; each slice must ship with its own Alembic migration and rollback notes.

## Completion checks

- [ ] None yet — feature is a proposal and must not be reported as delivered.
