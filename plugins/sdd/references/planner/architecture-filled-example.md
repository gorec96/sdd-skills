---
feature: password-reset
spec-version: 1.0
status: approved
---

# Architecture Plan: Password Reset

Continues the chain from `{plugin}/references/go/spec-filled-example.md`. The four tasks in scope are `01-request-token`, `02-token-delivery`, `03-reset-flow`, `04-audit-and-rate-limit`.

## Technical Approach

### Overview

Four routes register under the `guest` middleware group — two `GET` for forms, two `POST` for actions — all on one new controller (`Auth/PasswordResetController` + two `FormRequest` siblings, pattern: `app/Http/Controllers/Auth/LoginController.php`) backed by a new `password_reset_tokens` table and one queued `PasswordResetMail` notification. Rate limits live as named limiters in `RouteServiceProvider::boot()` and attach via `throttle:name`; audit events route through the existing `Audit::log` facade. We deliberately bypass Laravel's bundled `Password::sendResetLink` flow — it stores raw tokens, incompatible with SPEC § Security — so the default `password_resets` migration is replaced, never reused. No new packages; mail rides the existing queued Postmark transport (`config/mail.php`).

### Shared Concerns

#### Audit envelope

- **Appears in**: Task 01, Task 02, Task 03, Task 04
- **Reference example**: any existing call site of the audit facade in `app/Http/Controllers/Auth/LoginController.php`
- **Rule**: append every audit event via the existing audit logger in `app/Support/Audit.php`, with the same per-request envelope (user reference, IP, user agent). Build the envelope once per request; only the event name varies.

## Per-Task Technical Guidance

### Task 01: request-token

**Risk**: high — touches auth; adds a rule to data more than one entry point writes.

**Files to modify:**
- `routes/web.php` — `GET` / `POST /password/forgot` in the `guest` group, next to the `LoginController` routes.
- `app/Providers/RouteServiceProvider.php::boot()` — named IP-level limiter (the email-level one is Task 04).

**Files to create:**
- `app/Http/Controllers/Auth/PasswordResetController.php` — pattern: `app/Http/Controllers/Auth/LoginController.php`.
- `app/Http/Requests/Auth/PasswordResetRequestRequest.php` — pattern: `app/Http/Requests/Auth/LoginRequest.php`.
- `app/Models/PasswordResetToken.php` — pattern: `app/Models/Session.php`.
- `database/migrations/{timestamp}_create_password_reset_tokens_table.php` — shape per SPEC § Data & Dependencies.
- `resources/views/auth/password-forgot.blade.php` — pattern: `resources/views/auth/login.blade.php`.

**Patterns to reuse:**
- SHA-256 helper in `app/Support/SignedUrls.php` — Task 03 must look tokens up with the identical hash.
- `App\Support\Audit::log` for `password_reset.requested`.

**Key decisions:**
- 256-bit random token, hex-encoded; the raw value leaves the controller only in the queued notification — never persisted, never logged.
- Prior tokens are soft-invalidated (consumed timestamp), not deleted, so audit rows stay joinable.
- Found / not-found share one private neutral-response helper — no-enumeration by construction. Task 04 reuses it.

**Watch out for:**
- Inline mail delivery makes the found branch slower than not-found, leaking account existence by timing — `config/queue.php:16` defaults to `sync` → dispatch on the `mail` connection explicitly; test: no mail is sent inside the request.
- Different flash or status per branch leaks account existence — `LoginController.php:41` flashes per branch → the one neutral-response helper; test: found and not-found return identical status, flash and body.

---

### Task 02: token-delivery

**Risk**: low

**Files to modify:**
- None outside the new files below.

**Files to create:**
- `app/Notifications/PasswordResetMail.php` — pattern reference: `app/Notifications/AccountActivationMail.php`.
- `resources/views/emails/password-reset.blade.php` — pattern reference: `resources/views/emails/account-activation.blade.php`.

**Patterns to reuse:**
- `MailMessage` builder pattern from `AccountActivationMail::toMail()`.
- URL generation via the named route registered in task 01.

**Key decisions:**
- Mail subject is fixed (no per-tenant branding in v1, per SPEC § Out of Scope).
- The link contains the raw token as a query string. Use the framework's `URL::route` to ensure HTTPS scheme is forced by existing middleware.

**Watch out for:**
- The reused header partial prints full name and email, beyond SPEC § Security's first-name-only rule — `resources/views/emails/partials/header.blade.php:8` → leave it out of this template; test: the rendered mail contains no email address.

---

### Task 03: reset-flow

**Risk**: high — touches auth; changes the shape of stored data.

**Files to modify:**
- `routes/web.php` — `GET` / `POST /password/reset`.
- `app/Http/Controllers/Auth/PasswordResetController.php` — add the consume path.

**Files to create:**
- `app/Http/Requests/Auth/PasswordResetConfirmRequest.php` — pattern: `app/Http/Requests/Auth/LoginRequest.php`.
- `resources/views/auth/password-reset.blade.php` — pattern: `resources/views/auth/login.blade.php`.

**Patterns to reuse:**
- `App\Rules\StrongPassword` in the FormRequest.
- SHA-256 helper in `app/Support/SignedUrls.php` — must mirror the hashing at issue time (Task 01).
- Per-user session-deletion query from `App\Console\Commands\PurgeAbandonedSessions` — reuse the query, not the command.

**Key decisions:**
- Validity check in one statement (`token_hash AND used_at IS NULL AND expires_at > now()`) — fetch-then-check races on the same token.
- Revocation is unconditional, the resetting device included.

**Watch out for:**
- Distinct pages for missing, expired and reused tokens reveal which tokens existed — `PasswordResetController.php` → one invalid-link view, the cause only in the audit log; test: all three render the same page.
- A rejected password that still consumes the token locks the user out of a valid link — `app/Rules/StrongPassword.php` fails after lookup → write `used_at` only after the password update; test: weak password, then the same link still works.

---

### Task 04: audit-and-rate-limit

**Risk**: high — touches auth; concurrent writes to the same record.

**Files to modify:**
- `app/Providers/RouteServiceProvider.php::boot()` — email-level limiter (3/hour) next to Task 01's IP limiter; both on the two `POST` routes via `throttle:`.
- `app/Http/Controllers/Auth/PasswordResetController.php` — emit `password_reset.requested`, `password_reset.completed`, `password_reset.expired` via `Audit::log`.

**Files to create:**
- None — wiring only.

**Patterns to reuse:**
- The existing `login` named limiter in `RouteServiceProvider::boot()`, including its custom response.
- `Audit::log` envelope in `App\Support\Audit`.

**Key decisions:**
- The 429 goes through Task 01's neutral-response helper — a throttled request is indistinguishable from a normal one.
- `password_reset.expired` fires on both the `GET /password/reset` lookup and the `POST /password/reset` consume when past `expires_at`: two sites, one helper.

**Watch out for:**
- Keyed on the resolved user, the limiter never trips for unknown addresses — `RouteServiceProvider.php:52` keys `login` by user → key on the submitted email, not logged; test: a fourth request for an unknown email is throttled.
