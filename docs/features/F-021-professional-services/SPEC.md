# SPEC — F-021 Professional Services (proposed, backend-dependent)

> Status: **Proposed (2026-11-27)**. Not implemented. These items from the owner's professional-UX
> checklist need the catalogue (F-005), borrowing (F-007), reservations (F-009), notifications
> (F-011), and infrastructure that does not exist yet. The UI must not simulate them.

## Why this is separate

F-020 delivered everything that can be real in the current presentation-only frontend. The items
below need authoritative data, background jobs, or browser infrastructure; faking them would break
the project's honesty rule.

## Items and blockers

| Item | Needs | Blocked by |
|---|---|---|
| Loan list with due dates, renewals, and cancellation | Loan table, eligibility rules, idempotent commands | F-007, F-010 |
| Reservation queue with position and pickup window | Holds table, half-open interval policy, availability | F-009 |
| Push/email/SMS reminders for due dates, holds, fines | Notification outbox + push subscription storage | F-011 |
| Federated search across repositories | Connector layer, query translation, result ranking | new ADR + F-006 |
| Multilingual query translation | Translation service + caching, privacy review | new ADR |
| Reading-position sync across devices | Reading-progress table + auth-scoped API | F-012 |
| Offline downloads / service worker | Licensed content delivery, cache policy | F-005 + security review |
| Highlights and notes | Annotation tables, ownership checks | F-012 |
| Zotero / reference-manager export | Public metadata endpoint or RIS/BibTeX export | F-006 |
| Real support tickets/chat | Ticket model, agents, privacy policy | F-019 follow-up |

## Suggested order

1. F-005 catalogue (real books/copies) — everything else depends on it.
2. F-007 borrowing + F-010 renewal, then the `/account` loan surface (replace F-020 empty states).
3. F-009 reservations and queue position.
4. F-011 notifications (outbox already exists in F-002).
5. Reading progress and annotations (F-012), then offline/citation integrations.

## Acceptance for the first slice (loans)

When F-007 exists, `/account` must show real loans, due dates in `Asia/Tehran`, a renew action with
backend eligibility, and honest error states. No client-side copy of borrowing rules.

## Non-goals now

No implementation, no schema, no UI changes in this feature; it exists so the backlog is explicit.
