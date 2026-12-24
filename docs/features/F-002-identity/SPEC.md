# SPEC — F-002 Identity, Registration, Login, Sessions, Password Reset, Email Verification

> Status: **Approved with simplifications (2026-11-19)**. The six decisions were approved, with
> two deliberate academic-project changes recorded below. Implementation is authorized only for
> the scope defined here and in `PLAN.md`, after ADR-0002 and ADR-0003 are accepted.

## Problem

F-001 delivered an empty modular-monolith skeleton. No feature can safely be built on it until the
system can identify users, prove who they are, keep them signed in, recover lost credentials, and
prove control of an email address. This feature establishes the `identity` bounded context and the
authentication contracts that F-003 (roles), F-004 (members), F-007 (borrowing), and F-013 (panels)
will consume. It deliberately stops before authorization policy and member profiles.

## Decisions on the six open questions (proposed; approval required)

These answers resolve the questions previously open in `docs/SRS.md` and `Task-List.md`. Each is a
product decision, not an assumption, **once the user approves this document**.

| # | Question | Proposed decision | Rationale |
|---|---|---|---|
| 1 | Self-registration or librarian-only creation? | **Member self-registration is allowed** through `POST /api/v1/auth/register`. Registration can only create a `Member` account. Librarian and Admin accounts are **not** creatable through any F-002 HTTP endpoint; the first Admin is provisioned by an offline bootstrap command, and later staff accounts are provisioned by Admin role management in F-003. | Members need to browse and reserve without staff intervention; staff accounts must never be obtainable from a public endpoint. |
| 2 | Email verification mandatory? | **Optional in this academic project.** The verification flow and the `email_verified` flag exist and are demonstrated, but verification does **not** gate login, borrowing, reserving, renewing, or any F-002/F-003 action. Staff-account governance belongs to F-003. | Deliberate simplification for a demo without reliable email delivery; see “Deliberate academic simplifications” below. |
| 3 | Session lifetime and refresh strategy? | Access token: **1 hour** (JWT, `HS256`, with `jti`). Refresh token: **14 days idle**, **30 days absolute** from login; opaque 256-bit random value, stored only as a SHA-256 hash. `/auth/refresh` **rotates** the refresh token on every use with a **60-second reuse grace window**; reuse after grace revokes the whole session family. Logout revokes the current family. Password reset or administrator disable revokes **all** families for the user. | A 1-hour access token is acceptable for a short demo while remaining bounded; refresh rotation and reuse detection still limit long-lived exposure. |
| 4 | Roles in F-002 or F-003? | **F-002 defines only the stable role identifiers** (`Member`, `Librarian`, `Admin`) as an enum stored on the user and included as a token claim, and assigns `Member` on self-registration. F-002 implements **no permission matrix, role assignment endpoints, or privileged-route enforcement**. F-003 owns permissions, staff provisioning, and authorization checks. | Downstream features and tokens need a stable role vocabulary now; policy belongs in F-003. |
| 5 | Password policy? | **12–128 characters** after Unicode NFKC normalization; at least one letter and one digit; no mixed-case or symbol requirement; reject passwords from a local common-password deny-list; reject whitespace-only values. Argon2id with memory 64 MiB, 3 iterations, parallelism 1, random per-password salt. | Length plus a small deny-list gives better security than composition rules; Argon2id is the mandated hashing algorithm. |
| 6 | Password-reset token delivery and lifetime? | Delivered by **email through an `EmailSender` port** (SMTP adapter in F-002), as a link whose token is in the **URL fragment** (`#token=...`) so it is never sent in an HTTP request or Referer header. Single-use, **30-minute TTL**, stored only as SHA-256 hash; the frontend posts it in a JSON body. Unknown-email requests return the same generic `202` response as known emails. Success revokes all sessions. Email-verification tokens use the same mechanism with a **24-hour TTL**. | Fragments and hashed storage reduce leakage; uniform responses prevent account enumeration. |

## Deliberate academic simplifications (approved 2026-11-19)

1. **Email verification is optional.** The endpoints, token, and `email_verified` flag are
   implemented and testable, but no use case—including borrowing, reserving, and renewing—may
   reject a user solely because the address is unverified. This avoids blocking demo users when
   email delivery is unavailable. It is an explicit product decision, not a missing check. A
   production deployment must revisit it before enforcing the library's integrity rules.
2. **Access tokens live for 1 hour** instead of the originally proposed 15 minutes, for demo
   convenience (fewer refresh interruptions). Refresh tokens remain 14 days idle / 30 days
   absolute with rotation and reuse detection, so the overall session is still bounded.

All other decisions from the table remain exactly as proposed and approved.

## Actors

- **Applicant / Member (عضو)** — registers, verifies email, signs in, refreshes, resets password.
- **Librarian (کتابدار)** and **Administrator (مدیر)** — accounts governed by F-003; in F-002 they
  only appear as role identifiers and as subjects of authentication.
- **System** — sends emails, records audit events, enforces rate limits.
- **Unauthenticated client / attacker** — attempts credential stuffing, token replay, or account
  enumeration; must be denied without information leakage.

## Scope

1. `identity` module inside the existing modular monolith: domain rules, application services,
   SQLAlchemy repositories, API router, and notification port.
2. Alembic migration `0002_identity` creating account, session, token, outbox, and rate-limit tables.
3. HTTP endpoints:
   - `POST /api/v1/auth/register` (public, creates `Member` only)
   - `POST /api/v1/auth/verify-email`
   - `POST /api/v1/auth/resend-verification`
   - `POST /api/v1/auth/login`
   - `POST /api/v1/auth/refresh`
   - `POST /api/v1/auth/logout`
   - `GET /api/v1/auth/me`
   - `POST /api/v1/auth/password/forgot`
   - `POST /api/v1/auth/password/reset`
4. Offline bootstrap command for the first Admin account (no HTTP privilege escalation).
5. Cookie-based browser sessions (Secure, HttpOnly, SameSite=Lax) plus bearer-token support for
   non-browser API clients; CSRF double-submit protection for cookie-authenticated writes.
6. `EmailSender` interface with an SMTP adapter; no network I/O inside a database transaction.
7. Rate limiting, authentication audit events, and stable error codes using the F-001 envelope.
8. Settings additions for JWT secret, token lifetimes, SMTP, frontend URL, and rate limits.

## Non-goals

- No permission matrix, role assignment, or staff-management endpoints (F-003).
- No member profiles, membership status, or eligibility (F-004).
- No borrow, reservation, fine, or notification- reminder logic (F-007..F-011).
- No frontend, Vue components, or social/enterprise login (SSO, MFA, passkeys).
- No account deletion, email change, or two-factor recovery.
- No Redis-backed distributed rate limiting or dedicated outbox worker (F-011/F-015).
- No change to F-001's health/readiness/error-envelope contracts.

## User journey

1. Applicant submits email + password → account created with role `Member`, verification email sent
   after commit → `201` with a generic “check your email” response (no token).
2. Applicant opens the emailed link → frontend extracts the fragment token and calls
   `POST /auth/verify-email` → account marked verified, token single-use consumed.
3. Member calls `POST /auth/login` → receives an access token and a rotating refresh token
   (cookies for browsers; JSON body for API clients) → `GET /auth/me` reflects the role and
   `email_verified` state.
4. Access token expires after 1 hour → client calls `/auth/refresh` → new access token and
   rotated refresh token; reuse after grace revokes the session family.
5. Member forgets password → `/auth/password/forgot` sends a 30-minute token →
   `/auth/password/reset` consumes it, changes the hash, and revokes all sessions → re-login required.

## Requirements

- **R1** — Registration accepts a valid, normalized email and a password satisfying the policy; it
  creates exactly one `Member` account and rejects any attempt to choose a role.
- **R2** — Email addresses are unique case-insensitively; a database unique constraint on the
  normalized email is the final authority, and a racing duplicate yields a clean `409`, not a 500.
- **R3** — Passwords are hashed with Argon2id using the parameters in decision #5; plaintext
  passwords and derived secrets never appear in logs, responses, or error details.
- **R4** — Login verifies the hash in constant time (Argon2 verify), issues a 1-hour access JWT
  with `sub`, `jti`, `role`, `email_verified`, `iat`, `exp`, and a rotating refresh token; disabled
  accounts cannot log in.
- **R5** — Access JWTs are signed with a configured secret (minimum 32 bytes) and validated for
  signature, expiry, issuer, and audience; invalid or expired tokens yield `401 unauthorized`.
- **R6** — Refresh tokens are opaque 256-bit values stored only as SHA-256 hashes with idle/absolute
  expiry, family id, and revocation metadata; rotation follows decision #3.
- **R7** — `GET /auth/me` returns id, normalized email, role, `email_verified`, and status; it never
  returns a password hash, token hash, or internal flags beyond these fields.
- **R8** — Verification and reset tokens are random 256-bit values stored only as SHA-256 hashes,
  bound to one purpose and one user, single-use, and expire per decision #6.
- **R9** — Emails are sent only after the originating transaction commits; failures are recorded in
  an outbox with bounded retry (3 attempts, exponential backoff) and never roll back the account
  change.
- **R10** — `/auth/password/forgot` returns the same `202` body for known and unknown emails and
  never reveals whether an account exists.
- **R11** — Cookie-authenticated state-changing requests require an `X-CSRF-Token` header matching
  the readable `dl_csrf` cookie; bearer-authenticated requests are exempt.
- **R12** — Rate limits: login 5 failed attempts / 15 minutes per (email, IP-hash); forgot-password
  3 requests / hour per email; resend-verification 2 requests / hour per email; refresh 60 requests
  / hour per family. Exceeded limits return `429` with code `rate_limited`.
- **R13** — Authentication events (registered, login success/failure, logout, verification,
  resend, reset requested/completed, session revoked, rate-limit hit) are written to an audit table
  with correlation id and hashed IP; no credentials or tokens are stored.
- **R14** — `email_verified: false` is exposed in tokens and `/auth/me` for demonstration. Per the
  approved simplification, F-002 imposes **no verification gate**, and later features must not
  reject a user solely on this flag unless the decision is formally revisited.
- **R15** — The bootstrap command creates or updates the designated Admin email with a password
  supplied out of band, refuses to run against `production` without an explicit flag, and prints
  no secrets.
- **R16** — All F-002 endpoints use Pydantic request/response schemas and the F-001 error envelope;
  stable codes include `validation_error`, `invalid_credentials`, `email_already_registered`,
  `invalid_token`, `token_expired`, `rate_limited`, `email_not_verified` (reserved for F-007),
  `account_disabled`, and `csrf_failed`.

## Business rules

- Self-registration always produces role `Member` and status `active`; verification state is a
  separate `email_verified_at` timestamp.
- Verification is informational in this academic project. No feature may block borrowing,
  reserving, or renewing solely because `email_verified` is false (approved simplification).
- Staff accounts are never created via public endpoints; role assignment is F-003.
- A used verification/reset token, an expired token, or a token of the wrong purpose are all
  indistinguishable to the caller: `400 invalid_token`.
- A successful password reset revokes every session family for that user and invalidates all other
  outstanding verification/reset tokens.
- Refresh-token reuse after the grace window revokes the entire family and all its descendants.
- Email normalization: strip surrounding whitespace, Unicode NFC, lowercase the address. IDN
  domains are accepted in Unicode form; no allow-list of domains.
- Registration with an existing email returns `409 email_already_registered` (intentional
  disclosure trade-off for usable signup); password-reset requests do not disclose existence.

## API / UI behavior

| Endpoint | Auth | Success | Notes |
|---|---|---|---|
| `POST /auth/register` | none | `201` | Body `{email, password}`; response `{id, email, role, email_verified}`. |
| `POST /auth/verify-email` | none | `204` | Body `{token}`. |
| `POST /auth/resend-verification` | none | `202` | Body `{email}`; uniform response. |
| `POST /auth/login` | none | `200` | Body `{email, password}`; JSON for API clients or cookies for browsers. |
| `POST /auth/refresh` | refresh token | `200` | Rotates; body empty or `{refresh_token}` for API clients. |
| `POST /auth/logout` | access token | `204` | Revokes current family; clears cookies. |
| `GET /auth/me` | access token | `200` | Returns public account fields only. |
| `POST /auth/password/forgot` | none | `202` | Body `{email}`; uniform response. |
| `POST /auth/password/reset` | none | `204` | Body `{token, new_password}`. |

- Cookies: `dl_access` (1 hour), `dl_refresh` (14 days, `Path=/api/v1/auth`), both `HttpOnly`
  and `SameSite=Lax`; `Secure` in production; `dl_csrf` readable companion cookie.
- No browser UI is delivered by this feature; the frontend contract (fragment-token handling) is
  documented for F-012/F-013.

## Data impact

New Alembic revision `0002_identity` with tables (typed IDs, UTC timestamps):

- `identity_user`: `id`, `email` (unique, normalized), `password_hash`, `role`, `status`,
  `email_verified_at`, `created_at`, `updated_at`.
- `identity_session`: `id`, `user_id` (FK), `family_id`, `refresh_token_hash` (unique),
  `expires_at`, `absolute_expires_at`, `revoked_at`, `last_used_at`, `created_at`,
  `user_agent_hash`, `ip_hash`.
- `identity_token`: `id`, `user_id` (FK), `purpose` (`verify_email` | `reset_password`),
  `token_hash` (unique), `expires_at`, `consumed_at`, `created_at`.
- `identity_email_outbox`: `id`, `recipient`, `template`, `payload_json`, `attempts`,
  `next_attempt_at`, `sent_at`, `last_error_code`, `created_at`.
- `identity_rate_limit`: `key`, `window_start`, `count`, `updated_at` (indexed).
- `identity_auth_event`: `id`, `user_id` (nullable), `event_type`, `correlation_id`, `ip_hash`,
  `user_agent_hash`, `created_at`, `metadata_json` (no secrets).

All instants are UTC; the library IANA timezone from F-001 is not used for token expiry.

## Security and privacy

- Argon2id parameters per decision #5; rehash on login if parameters change.
- JWT secret, SMTP credentials, and bootstrap Admin password come from environment/secret storage,
  never source control; `.env.example` documents names without real values.
- Tokens travel in URL fragments (email links) or JSON bodies/post bodies, never query strings or
  logs; responses never echo a full token after creation.
- Rate-limit and audit records store salted hashes of IP and user agent, not raw values.
- Deny by default: every protected endpoint requires a valid principal; no authorization decision
  is made in the browser.
- CSRF protection per R11; `Vary: Cookie` and `Cache-Control: no-store` on auth responses.
- Email addresses are personal data: access is limited to the account owner and privileged staff in
  later features; retention/export/deletion policy is F-015. No legal compliance claim is made here.

## Edge cases

- Duplicate registration racing two requests → unique constraint violation mapped to `409`.
- Expired, consumed, wrong-purpose, or malformed tokens → identical `400 invalid_token`.
- Refresh token replay within the 60-second grace returns the same session (idempotent); after
  grace it revokes the family.
- SMTP unavailable → account/change still commits; outbox records failure for retry. Exhausted or
  backed-off messages are not retried on later requests (fix 2026-11-27).
- Unknown email on forgot/resend → identical `202` response and no email sent.
- Password with Unicode normalization ambiguity → NFKC-normalized before policy check and hashing;
  identical normalized passwords must verify.
- Disabled account with an unexpired access token → `/auth/me` reflects disabled status; use cases
  must reject it (enforcement in F-003+).
- Clock skew: 60 seconds leeway on JWT `exp`/`iat`; token expiry always compared in UTC.
- Login attempts for non-existent emails run a dummy Argon2 verification to avoid timing oracle.

## Acceptance criteria (testable)

1. `pytest` passes with new unit, integration, security, and migration tests; no external SMTP or
   Redis required (fake `EmailSender`, SQLite for fast tests).
2. Registration creates a `Member`, hashes the password with Argon2id, and sends verification only
   after commit.
3. Registration with duplicate casing (`User@Example.com` vs `user@example.com`) returns `409`.
4. Each password-policy violation is rejected with a field-level `validation_error` detail.
5. Login succeeds with correct credentials, fails with `401 invalid_credentials` otherwise, and
   issues tokens matching decision #3.
6. Unverified users can log in, call `/auth/me`, and see `email_verified: false`; no F-002
   endpoint rejects them solely for being unverified (approved simplification).
7. Verification consumes its token once; replay yields `400 invalid_token`.
8. Forgot-password responses are byte-identical for known and unknown emails.
9. Reset consumes its token once, changes the password hash, and revokes all sessions; old access
   refresh fails.
10. Refresh rotation, 60-second grace replay, and post-grace family revocation are all tested.
11. CSRF header mismatch on a cookie-authenticated POST returns `403 csrf_failed`; bearer requests
    are unaffected.
12. Rate limits return `429 rate_limited` at the documented thresholds and reset after the window.
13. No token, password, or password hash appears in responses, logs captured by tests, or audit rows.
14. `alembic upgrade head` reaches `0002_identity`; `downgrade 0001` succeeds without data loss for
    existing F-001 schema.
15. The bootstrap command refuses unsafe production use and creates only the designated Admin.
16. `ruff check .`, `ruff format --check .`, and `mypy app` pass.
17. A test asserts the access token's `exp - iat` is 3600 seconds and that an unverified account is
    not rejected solely for verification state (approved simplifications).

## Open questions (remaining after approval of the six decisions)

- At what point before a production deployment should email verification become mandatory for
  borrowing? (Currently an approved deliberate simplification.)
- Which SMTP provider and sender address will be used in each environment? (Configuration only;
  adapter is provider-agnostic.)
- What is the canonical frontend base URL for verification/reset links per environment?
- How will the first Admin's bootstrap password be delivered and rotated operationally? (F-015.)
- Should the local common-password deny-list be replaced by a breached-password service? Would
  require an external network call and an ADR.
- Should refresh rotation use a grace period longer than 60 seconds after real client telemetry?
