# Exchanges between projects — what to settle

**Consult this file when**: the work makes two projects talk to each other — `spec.md` §1, before drafting `## Exchanges`.

Each exchange states four things: who calls whom, what data passes, when, and what happens if it fails. The points below are what those four can hide: settle each one that applies, in the draft or as a question on a row you cannot resolve. An answer that changes what someone can see or do becomes a `REQ-N` or an edge-case row.

- **Identity across the boundary** — how does system B know the request/event really comes from system A (shared service token, mTLS, signed payloads)? Whose user identity crosses, if any?
- **Delivery semantics** — at-least-once, at-most-once, exactly-once-by-idempotency? What is the idempotency key?
- **Ordering** — do events need to arrive in order? What happens on out-of-order delivery?
- **Retry & backoff** — who retries on failure, with what policy, and for how long before giving up?
- **Failure at the boundary** — timeout, rejection, partial data: what does each side do? Is there a dead-letter path?
- **Evolution** — how do the two sides evolve without lock-step deploys (additive-only fields, version header, dual-publish window)?
- **Source of truth & backfill** — which project owns the data at rest? On first rollout, does existing data need a backfill, and who runs it?
- **Observability of the flow** — where does someone look when an exchange silently stops (correlation id, cross-system trace, reconciliation report)?
- **Cutover** — for migrations: old, new, or dual-write during the transition; what triggers rollback and how fast does it execute?
