# Domain traits → baseline rules

**Consult this file when**: the auditor builds the rule list (`auditor.md` §3). Its §2 uses the enforcement-model table; its §4 uses the surfaces and lenses.

The rules below are written stack-neutral on purpose: they hold for a NestJS API, a Laravel service, a Django monolith or a Go worker alike. Rewrite each in the project's terms before numbering it. The list is a floor, not a ceiling — and never a reason to skip a check because the project "looks fine".

## Surfaces — checked on every audit

1. **Rule consistency across entry points** — the same rule enforced everywhere, the same way. The check a diff review cannot do.
2. **Trust boundaries** — what comes in (validation, parsing, injection), what goes out (fields exposed, error messages, outbound destinations).
3. **State lifecycle** — create → change → revoke/delete propagates to every copy: sessions, tokens, caches, indexes, files, third parties.
4. **Concurrency and partial failure** — races, retries, half-done work, timeouts, results that look complete but are not.
5. **Critical-path tests** — the deny path and the failure path are tested, not only the happy one.

## Lenses — applied to every cell

| Lens | Question |
|---|---|
| `correctness` | Does the code do what the rule says on every input, including empty, duplicate, concurrent and failing ones? |
| `security` | Can someone the rule excludes get in, see, change or exfiltrate something? |
| `performance` | Does the path scale with the data it touches (N+1, unbounded scans, missing batching, missing timeouts)? |
| `practice` | Does it follow the project's own conventions and the framework's intended mechanism, or hand-roll a weaker one? |

## Enforcement models

| Model | What it looks like | Where the risk sits |
|---|---|---|
| Central default-deny | global guard/middleware blocks unless a handler opts out | the opt-outs: every one needs an alternative control or a stated reason — still check every entry point |
| Central opt-in | shared mechanism exists, each handler must attach it | every handler: one forgotten attachment is an open door |
| Per-handler | each handler checks inline | every handler, plus coherence: N copies of a rule drift |
| Absent | nothing enforces the concern | the model itself is a structural finding |

## Traits → baseline rules

Mark every trait the scope has. Each bullet is a rule candidate.

**Identity and sessions** (login, tokens, sessions)
- Credentials are stored with a slow hash and compared in constant time.
- Authentication fails closed when its configuration (secret, credentials, key) is missing.
- Tokens and sessions expire; logout, password change, disable and delete revoke what can be revoked, and any remaining staleness window is stated.
- Credential endpoints are rate-limited and their errors do not reveal whether an account exists.
- Cookie-authenticated state-changing endpoints are CSRF-protected; auth cookies are `httpOnly`, `secure`, `SameSite`.

**Access control** (roles, permissions, ownership)
- Every entry point enforces access; the default is deny.
- Every by-id read or write checks the caller may touch *that* record (no IDOR).
- A role or permission change takes effect within a stated window.
- Admin, debug and framework dashboards are protected outside local development, with no default credentials.
- A client-side check is never the only check.

**Multi-tenancy**
- Every read and write is scoped to the caller's tenant at the data layer, not only at the route.
- Identifiers and storage keys cannot collide across tenants.
- Background work carries and applies the tenant it was started for.
- A cross-tenant request is indistinguishable from a request for something that does not exist.

**Inbound machine-to-machine** (webhooks, callbacks, service APIs)
- Every endpoint is authenticated, fails closed when its secret is unset, and compares secrets in constant time.
- Non-idempotent actions are protected against replay.
- Outbound destinations are not chosen by the input (SSRF, credentials sent to a caller-chosen host).
- Every outbound call has a timeout.

**Async work** (queues, jobs, schedulers)
- A retry is idempotent and does not repeat paid or side-effecting steps already done.
- A failure ends in a visible terminal state — nothing is lost silently.
- Overlapping runs of the same scheduled work are prevented.
- A partial result is never reported as complete.

**Personal data**
- Deletion removes the data from every store (DB, indexes, caches, files, logs/telemetry, third parties) or fails visibly so the caller can retry.
- Deleted data is not reintroduced by work already queued or in flight.
- Logs and telemetry carry the minimum, and retention is bounded.
- Exports and reads expose only the fields the caller is entitled to.

**Money and metered cost** (payments, credits, paid APIs)
- Amounts use exact arithmetic and an explicit currency.
- Charges and credits are idempotent (idempotency keys or equivalent).
- Spend limits stop the spend before the limit, or the overshoot window is stated.
- External state (payment provider, invoice) is reconciled, not assumed.

**Files and uploads**
- Type and size are validated server-side.
- The storage path is never built from raw user input.
- Downloads are access-checked and served with a safe content type.

**External AI / LLM**
- Model output is untrusted input: validated, bounded, never executed.
- User-supplied content in a prompt cannot change instructions that drive a decision (prompt injection).
- A model failure is distinguished from an empty result.
- Cost per request and per period is bounded.

**Derived copies** (search indexes, caches, read models)
- The copy follows the source on update and delete.
- A partial write to the copy is surfaced, not only logged.
- A rebuild path exists.

**A trait not listed** — ask of it: *what must always hold, who must never get what, and what happens when a step fails halfway?* Each answer is a rule.

## Where entry points hide

Find them through registration, never by folder:

- **Routes** — router files (`routes/*.php`, `urls.py`, `config/routes.rb`), decorators (`@Controller`/`@Get`, `@app.route`, `@RequestMapping`), mux registrations; GraphQL resolvers; client routes (file-based routing directories, router config).
- **Scheduled** — `cron` entries, framework schedulers (`Schedule::`, `@Cron`, Celery beat, `whenever`).
- **Async** — job/consumer classes and queue config (Laravel jobs, Bull processors, Celery tasks, Sidekiq workers), event listeners and subscribers.
- **Commands** — console/CLI commands, management commands, seed and migration scripts that write domain data.
- **Panels** — framework dashboards and admin UIs (Telescope, Horizon, Django admin, Bull Board, Swagger with try-it-out) and their auth middleware.

Framework behavior (default hidden headers, guard order, validation defaults) is read from the installed source, never from memory.
