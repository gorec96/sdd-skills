# Integration contract — questions per exchange

**Consult this file when**: `umbrella.md` §2 — before drafting the Integration Contract table: what each exchange must settle, in the draft or as a question on a row you cannot resolve. Product questions belong to each project's spec.

- **Identity across the boundary** — how does system B know the request/event really comes from system A (shared service token, mTLS, signed payloads)? Whose user identity crosses, if any?
- **Delivery semantics** — at-least-once, at-most-once, exactly-once-by-idempotency? What is the idempotency key?
- **Ordering** — do events need to arrive in order? What happens on out-of-order delivery?
- **Retry & backoff** — who retries on failure, with what policy, and for how long before giving up?
- **Failure at the boundary** — timeout, rejection, partial data: what does each side do? Is there a dead-letter path?
- **Contract versioning** — how do the two sides evolve without lock-step deploys (additive-only fields, version header, dual-publish window)?
- **Source of truth & backfill** — which project owns the data at rest? On first rollout, does existing data need a backfill, and who runs it?
- **Observability of the flow** — where does someone look when an exchange silently stops (correlation id, cross-system trace, reconciliation report)?
- **Cutover** — for migrations: old, new, or dual-write during the transition; what triggers rollback and how fast does it execute?
