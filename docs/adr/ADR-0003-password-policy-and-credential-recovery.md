# ADR-0003 — Password Policy and Credential Recovery

## Status

Accepted — 2026-11-19. Includes the approved academic simplification that email verification is
optional and must not gate any use case.

## Context

`AGENTS.md` mandates Argon2id for password hashing, short-lived single-use password-reset tokens,
secrets out of source control, and no email sent before the database transaction commits. F-002
needs a password policy that is testable and understandable, plus verification and reset flows that
do not leak account existence or tokens. In the academic demo, SMTP delivery may be unavailable,
so account creation and login must never depend on a successful email send.

## Decision

1. **Password policy:** normalize with Unicode NFKC, then require 12–128 characters, at least one
   letter and one digit, no whitespace-only values, and no match against a local common-password
   deny-list. No mixed-case or symbol composition rule.
2. **Hashing:** Argon2id with 64 MiB memory, 3 iterations, parallelism 1, and a random per-password
   salt. Verify with Argon2's constant-time verify; rehash on successful login if parameters
   change. Plaintext passwords are never logged, returned, or persisted.
3. **Verification and reset tokens:** 256-bit cryptographically random values; only their SHA-256
   hashes are stored, bound to one user and one purpose (`verify_email` or `reset_password`). They
   are single-use. Verification tokens live 24 hours; reset tokens live 30 minutes. Expired,
   consumed, malformed, and wrong-purpose tokens all return the same `400 invalid_token`.
4. **Delivery:** an `EmailSender` port with an SMTP adapter. Links place the token in the URL
   fragment (`#token=...`), so it is never sent in an HTTP request or Referer header; the frontend
   reads the fragment and POSTs the token in a JSON body. `POST /auth/password/forgot` and
   `/auth/resend-verification` return the same `202` for known and unknown emails.
5. **Commit discipline:** email dispatch happens only after the originating transaction commits.
   Failures are recorded in an outbox with at most 3 exponential-backoff attempts and never roll
   back the account change. A full outbox worker is deferred to F-011/F-015.
6. **Recovery effects:** a successful reset changes the password hash, revokes all session
   families, and invalidates other outstanding tokens for that user.
7. **Bootstrap:** the first Admin is created by an offline command using an out-of-band password;
   no public HTTP endpoint can create a privileged account.
8. **Email verification is optional (approved simplification):** the flow and `email_verified`
   flag are implemented and testable, but no F-002/F-003 use case may reject a user solely because
   the address is unverified. This is a deliberate academic-project decision, not a missing check;
   a production deployment must revisit it.

## Consequences

- Length plus a deny-list gives stronger protection than arbitrary symbol rules while remaining
  easy to explain in a demo.
- Argon2id at 64 MiB/3/1 is memory-intensive; login tests must use the real algorithm but keep the
  number of hash operations small.
- Hashed, purpose-bound, single-use tokens limit damage from database or log leakage; the URL
  fragment keeps tokens out of server request logs.
- Optional verification means the demo works without SMTP. The trade-off is that email ownership
  is never proven; downstream library-safety rules must not rely on this flag until the decision
  is formally reversed.
- A local deny-list needs maintenance and can be replaced by a breached-password service only with
  a new ADR (it would introduce an external network call).

## Alternatives considered

- **bcrypt/scrypt:** bcrypt truncates long passwords; scrypt needs careful parameter selection.
  Argon2id is the algorithm required by `AGENTS.md`.
- **Composition rules (uppercase + symbol):** rejected in favor of length and deny-list checks.
- **Tokens in query strings or response bodies:** rejected due to logging and Referer leakage.
- **Mandatory verification before login or borrowing:** rejected for this academic demo; email
  delivery cannot be assumed. Recorded as an explicit simplification, not an omission.
- **External breached-password API:** deferred; would add a network dependency and privacy impact.

## Links

- `docs/features/F-002-identity/SPEC.md` (decisions #5, #6, R3, R8–R10, R15, R16)
- `docs/features/F-002-identity/PLAN.md`
- `docs/adr/ADR-0002-sessions-and-authentication-transport.md`
- `AGENTS.md` §10, §12
