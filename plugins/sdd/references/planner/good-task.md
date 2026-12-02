# Task 03: reset-flow

## Objective

Users who open a valid reset link can set a new password and are signed out everywhere; invalid, expired, or reused links show a generic error page.

## Context

**Satisfies**: REQ-5, REQ-6, REQ-7

The reset link delivered in Task 02 must land somewhere: this task closes the loop from "link in inbox" to "new password works". It completes the user-visible core of the feature; auditing and throttling arrive in Task 04.

## Depends on

- Task 02

## Expected Behavior

- Opening the link with a missing, expired, or already-used token shows a generic "invalid or expired link" page — the same page for every failure cause.
- Opening the link with a valid token shows a form with `password` and `password_confirmation` fields.
- Submitting a password that fails the strong-password policy re-renders the form with field-level errors and leaves the token usable.
- Submitting a valid password sets it, marks the token consumed, revokes every active session for the user, and redirects to the login page with a success message.

## Acceptance Criteria

- A valid token renders the reset form; viewing it does not consume the token (REQ-6)
- A missing, expired, or reused token shows the generic invalid-link page (REQ-5)
- A policy-failing password re-renders the form with field errors and does not consume the token (REQ-7)
- A successful reset updates the password, consumes the token, and redirects to login with a success message (REQ-7)
- After a successful reset, every session of the user is revoked — including other devices (REQ-7)

## Edge Cases

- Token used twice → the second attempt shows the generic invalid-link page (REQ-5 from the spec edge-case table)
- Valid link opened on two devices at once → the first completed submission consumes the token; the second gets the invalid-link page (REQ-6, REQ-5)
- Reset form abandoned and reopened within the 60-minute window → the form renders again; viewing never consumes the token (REQ-6)
- Email address changed after the token was issued → the token stays valid until expiry; it binds to the user, not the email (REQ-5)

---

*Everything above is what the planner writes — note the size: Objective 1–2 sentences, Context ≤ 80 words after the Satisfies line. The section below is appended later by the developer, one bullet per spec-breaking discovery — never emit it when planning, and carry it over verbatim on re-runs (`planner.md` §3, Re-run over an existing plan).*

## Notes from implementation

- **REQ-7 / AC 5 — divergence**: the spec assumes sessions are DB-backed and revocable per user; they are Redis-backed with no per-user index. Implemented by bumping a `session_epoch` on the user, which the session middleware checks. Agreed with the user, 2026-06-14.
- **Known limitation**: AC 5 holds for sessions opened after this change; tokens issued earlier stay valid until their natural expiry (max 2h). Accepted instead of flushing the whole Redis keyspace. Developer, 2026-06-14.
- **Impacts Task 05**: the audit log must record `session_epoch` bumps, not individual session deletions.
