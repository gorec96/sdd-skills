---
feature: audit-billing
audited: 2026-01-15
head: 3f9c2e1a7d4b5c6e8f9012345678901234abcdef
domain: "billing: plans, invoices, payment webhooks"
---

# Audit — billing

## Scope

- Entry points: 9 HTTP routes, 2 inbound webhooks, 1 scheduled task, 3 queue jobs, 1 admin panel.
- Stores: `invoices`, `subscriptions` tables; payment provider (external); `billing` log channel.
- Enforcement: access — central default-deny (`src/app.ts:40`); tenancy — per-handler; webhook auth — per-route opt-in.
- Out of scope: the provider's dashboard (external) → its cells are `unverified`.

## Rules

| REQ | Rule | Source |
|---|---|---|
| REQ-1 | Every webhook rejects a request whose signature is missing or wrong, also when the secret is unset. | baseline: inbound machine-to-machine |
| REQ-2 | Every invoice read or write is scoped to the caller's tenant. | baseline: multi-tenancy |
| REQ-3 | A charge retried by the queue never charges twice. | baseline: money and metered cost |
| REQ-4 | A plan downgrade takes effect at the end of the paid period. | declared: `src/billing/plans.ts:12` |
| REQ-5 | Invoice PDFs are kept 10 years, then deleted. | user |

## Coverage

| Entry point | REQ-1 | REQ-2 | REQ-3 | REQ-4 | REQ-5 |
|---|---|---|---|---|---|
| `POST /webhooks/payment` (`src/routes.ts:88`) | violated | n/a | n/a | n/a | n/a |
| `GET /invoices/:id` (`src/routes.ts:31`) | n/a | violated | n/a | n/a | n/a |
| 6 routes behind `TenantGuard` + `scopedRepo` (`src/routes.ts:20-60`) | n/a | ok `src/repo.ts:14` | n/a | n/a | n/a |
| `ChargeJob` (`src/jobs/charge.ts`) | n/a | ok `src/jobs/charge.ts:9` | violated | n/a | n/a |
| `prune-invoices` schedule (`src/schedule.ts:5`) | n/a | n/a | n/a | n/a | unverified — retention runs on the storage provider |

Rows are grouped only when the code path is literally the same.

## Findings

Status: `to-fix` (in this SPEC) · `deferred (B-N)` · `accepted` · `open` (verified, scheduled nowhere).

### REQ-1 · must-fix · security · webhook passes when secret unset
- **Status**: to-fix
- **File**: `src/webhooks/verify.ts:18`
- **Issue**: the signature check compares against `process.env.WEBHOOK_SECRET`, and an undefined secret plus a missing header compare equal.
- **Scenario**: deploy without `WEBHOOK_SECRET`, send an unsigned `payment.succeeded` → the invoice is marked paid.
- **Change**: fail closed at boot when the secret is unset, and compare with a constant-time function as `src/auth/hmac.ts:7` does.

### REQ-3 · must-fix · correctness · retried charge charges twice
- **Status**: to-fix
- **File**: `src/jobs/charge.ts:31`
- **Issue**: the provider call carries no idempotency key, and the job retries 3 times on any error, timeouts included.
- **Scenario**: the provider charges, the response times out, the job retries → two charges.
- **Change**: pass the invoice id as the provider's idempotency key.

### REQ-2 · should-fix · security · invoice by id ignores tenant
- **Status**: deferred (B-14)
- **File**: `src/invoices/controller.ts:22`
- **Issue**: `findById(id)` skips the tenant clause the other six routes get from `scopedRepo`.
- **Scenario**: tenant A requests tenant B's invoice id → 200 with B's invoice.
- **Change**: use `scopedRepo.findById(tenantId, id)` as `src/invoices/controller.ts:40` does.

## Accepted trade-offs

- REQ-4 — a downgrade made in the last hour of the period applies one period late — accepted by the user, 2026-01-15.

## Unverified

- REQ-5 × `prune-invoices` — retention is enforced by the storage provider's lifecycle rule, not visible from the code.

## Discarded after verification

- "the admin panel logs the `Authorization` header" — disproved: the framework hides it by default (`node_modules/panel/src/config.js:12`).
