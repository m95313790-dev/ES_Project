# ADR-0002 — Sessions and Authentication Transport

## Status

Accepted — 2026-11-19. Includes the approved academic simplification of a 1-hour access token
(instead of 15 minutes).

## Context

F-001 established the modular monolith, settings, SQLAlchemy session factory, Alembic, and the
standard error envelope, but provided no authentication. F-002 must support two client types:
browsers, which need secure cookie-based sessions and CSRF protection, and non-browser API clients,
which need bearer tokens. `AGENTS.md` requires secure HttpOnly SameSite cookies where feasible,
CSRF protection for state-changing cookie-authenticated requests, no network calls inside a
transaction, and rate limiting of login and related endpoints.

An academic demo needs long enough token lifetimes that developers are not interrupted during a
short presentation, while still demonstrating rotation, reuse detection, and revocation.

## Decision

1. **Access token:** JWT signed with `HS256`, secret of at least 32 bytes supplied through
   environment/secret storage. Claims: `sub`, `jti`, `role`, `email_verified`, `iss`, `iat`, `exp`.
   Lifetime **1 hour**. Validation covers signature, issuer, audience, and expiry with 60 seconds
   of clock-skew leeway. Invalid/expired tokens yield `401 unauthorized`.
2. **Refresh token:** opaque 256-bit random value. Only its SHA-256 hash is persisted, together
   with a session family id, idle expiry of **14 days**, absolute expiry of **30 days** from login,
   and revocation metadata.
3. **Rotation:** `/auth/refresh` issues a new access token and a new refresh token on every call.
   A replay of the previous refresh token within a **60-second grace window** is idempotent; after
   the grace window it revokes the whole session family (all descendants included).
4. **Revocation:** logout revokes the current family; password reset or administrator disable
   revokes all families for the user. Access tokens are not server-side tracked, so a logged-out
   access token may remain usable until its 1-hour expiry. This residual window is accepted for
   this project and audited via `jti`.
5. **Transport:** browsers use `dl_access` (1 hour) and `dl_refresh` (14 days, `Path=/api/v1/auth`)
   cookies, both `HttpOnly`, `SameSite=Lax`, and `Secure` in production, plus a readable `dl_csrf`
   companion cookie. Non-browser clients send the access token as `Authorization: Bearer` and the
   refresh token in the request body.
6. **CSRF:** cookie-authenticated state-changing requests must send `X-CSRF-Token` equal to the
   `dl_csrf` cookie value; mismatch yields `403 csrf_failed`. Bearer-authenticated requests are
   exempt. Auth responses set `Cache-Control: no-store` and `Vary: Cookie`.
7. **Rate limits** and authentication audit events follow F-002 SPEC R12/R13; audit rows hold a
   `jti`, hashed IP, and event type, never a token or password.

## Consequences

- Developers can demo for an hour without refreshing manually; refresh rotation, family
  revocation, and reuse detection still provide meaningful security behavior to test.
- Two transport modes must be tested independently (cookies with CSRF, bearer without CSRF).
- The 1-hour logout window is a known limitation: a stolen access token remains valid until `exp`.
  Shortening the lifetime or adding a token deny-list is a future decision requiring an ADR update.
- Refresh-family bookkeeping adds tables and test complexity, but enables precise revocation on
  reset and on detected theft.

## Alternatives considered

- **15-minute access tokens:** better containment, but rejected for this academic demo at the
  user's explicit request (frequent refreshes disrupt presentations).
- **Pure server-side opaque sessions:** simpler revocation, but requires a DB lookup on every
  request and gives non-browser clients a less conventional contract.
- **Long-lived bearer tokens only:** rejected because it cannot satisfy secure browser-cookie and
  CSRF requirements.
- **No CSRF protection:** rejected; cookie-authenticated writes would be vulnerable.

## Links

- `docs/features/F-002-identity/SPEC.md` (decisions #3, R4–R7, R11–R13, R16)
- `docs/features/F-002-identity/PLAN.md`
- `docs/adr/ADR-0001-synchronous-sqlalchemy-sessions.md`
- `AGENTS.md` §6, §10
