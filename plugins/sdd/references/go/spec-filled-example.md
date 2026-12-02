---
feature: password-reset
kind: feature
version: 1.0
status: approved
completed: false
---

# Password Reset

## Overview

Allow users to reset a forgotten password through a time-limited, single-use token delivered by email. Replaces the existing "contact support" workflow.

## Project Context

The product already has password-based accounts and an existing transactional-email capability. This feature must reuse the current authentication model and email delivery — it may not introduce new third-party services or change how existing credentials are stored. (Which classes, tables, and providers satisfy these constraints is decided by the planner.)

## Functional Requirements

### Request flow

- REQ-1: Render a public `GET /password/forgot` page with a single email field.
- REQ-2: On `POST /password/forgot`, always return the same neutral confirmation message regardless of whether the email matches a user — no account-existence leak.
- REQ-3: If the email matches a user, issue a single-use reset token valid for 60 minutes from issue, bound to that user, and send an email containing the reset link `GET /password/reset?token={token}`.
- REQ-4: Issuing a new token invalidates any prior unused token for the same user — only the latest link works.

### Reset flow

- REQ-5: On `GET /password/reset?token=…`, if the token is missing, expired, or already used, render a generic "invalid or expired link" page.
- REQ-6: If the token is valid, render a form with `password` and `password_confirmation` fields.
- REQ-7: On `POST /password/reset` with a valid token, validate the new password against the standard policy (min 12 chars, ≥1 uppercase, ≥1 digit, ≥1 symbol), set the new password, mark the token consumed, revoke all of the user's active sessions, and redirect to the login page with a success message.

### Audit & abuse prevention

- REQ-8: Record a `password_reset.requested` event on every request (with a non-identifying email reference, IP, and user-agent) and a `password_reset.completed` event on every successful reset.
- REQ-9: Rate-limit `POST /password/forgot` to 5 requests per IP per 15 minutes and 3 per email per hour. Exceeding either limit returns the same neutral confirmation message (still no enumeration leak).

## Data & Dependencies

### Information the feature must retain

- **Reset token** — issued when a user requests a reset. Bound to one user, single-use, and valid for 60 minutes from issue; once consumed or expired it can never authorize a reset again. The raw token is never retained — only a non-reversible form of it (see § Security).
- **Reset audit trail** — each request and each completion, with enough context to detect abuse (who/what/when), and never anything that reveals whether an email belongs to an account.

### External capabilities relied on

- **Transactional email delivery** — carries the reset link to the user's inbox. Delivery is asynchronous; a request must not block on it. Uses the existing email capability — no new provider.

## Non-Functional Requirements

- **Performance** — `POST /password/forgot` responds within 200 ms p95 (email delivery happens out of band).
- **Performance** — Token lookup stays effectively constant-time as the token store grows (target: O(1) at 1M tokens).
- **Security** — Tokens are stored only in a non-reversible form; the raw token is never persisted or written to logs.
- **Security** — The reset link is served over HTTPS only.
- **Security** — A successful reset revokes every active session for the user — including the device performing the reset.
- **Security** — The reset email contains no personal data beyond the user's first name and the reset link.
- **Validation** — Email field: required, valid RFC 5322 format, max 254 chars.
- **Validation** — New password: meets the strong-password policy above and matches its confirmation field.

## Edge Cases & Error Handling

| Edge Case | Expected Behavior | Relates to |
|-----------|-------------------|------------|
| Email not associated with any user | Show neutral confirmation; send no mail; still record `password_reset.requested` with no user reference | REQ-2, REQ-8 |
| User requests multiple resets in quick succession | Each new request invalidates prior tokens; only the latest link works | REQ-4 |
| Token used twice | Second attempt shows the generic invalid-link page | REQ-5 |
| Token used after expiry (>60 min) | Generic invalid-link page; record `password_reset.expired` | REQ-5, REQ-8 |
| New password fails policy | Re-render the form with field-level errors; do not consume the token | REQ-7 |
| Reset completes for a user with active sessions on other devices | All sessions end; users on other devices see the login screen on their next request | REQ-7 |
| Mail delivery fails (bounce, provider down) | Retried out of band; the user sees the same neutral confirmation regardless | REQ-3 |
| Rate-limit triggered | Return the neutral confirmation body — do not surface the limit, do not leak enumeration | REQ-9 |
| Email address changed after token issued | Token stays valid until expiry — it binds to the user, not the email | REQ-3, REQ-5 |
| Email field empty, malformed, or over 254 chars | Re-render the form with a field-level error; no token issued, no email sent, no audit event | REQ-2 |
| `GET /password/forgot` opened by an already-authenticated user | Page renders normally — requesting a reset while logged in is allowed | REQ-1 |
| N/A — concurrent: `GET /password/forgot` is a static, read-only page; simultaneous loads cannot conflict | — | REQ-1 |
| Two reset requests for the same user race each other | Exactly one token survives — the later issue wins, the earlier is invalidated | REQ-4 |
| Valid reset link opened on two devices at once | Both render the form; the first completed submission consumes the token, the second gets the invalid-link page | REQ-6, REQ-5 |
| Reset form abandoned and reopened within the 60-minute window | Form renders again — viewing the form does not consume the token | REQ-6 |
| Exactly the 5th request from one IP within 15 minutes | Processed normally — the limit trips only on the 6th | REQ-9 |

## Out of Scope

- **SMS or push delivery of the reset link.** Email-only for now; multi-channel is a separate feature blocked on adding SMS provider credentials.
- **Forced rotation of API tokens / personal access tokens** when the password changes. Tracked separately because it touches the API auth layer.
- **Admin-initiated password reset** (operator on behalf of a user). Different threat model — handled in the admin console roadmap.
- **Localization of the email body.** English-only at v1; the project has no i18n infrastructure yet.

## Open Questions

- Confirm before launch that the 60-minute token lifetime still matches current security policy. (Owner: Security)
