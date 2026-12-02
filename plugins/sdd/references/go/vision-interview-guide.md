# Vision Interview Guide

Question banks and techniques for the umbrella interview — vision **and** the integration contract between systems. Stay strictly above the implementation line; per-project requirements and edge cases belong to each project's spec.

## What to cover, always

Regardless of domain, every umbrella needs answers to:

1. **Problem & outcome** — what cross-system capability is missing, what success looks like end-to-end.
2. **Boundaries** — IN scope vs OUT of scope, with one-line rationale for each OUT item.
3. **Personas / actors** — 1–3 concrete archetypes who trigger the end-to-end flow (not "users" in the abstract).
4. **User journey** — high-level steps that connect actors to outcomes, across the systems.
5. **Constraints** — deadlines, budget, mandated tech, compliance.
6. **Cross-cutting concerns** — auth across the boundary, idempotency, contract versioning, observability of the cross-system flow.

**The load-bearing addition for an umbrella — the integration contract.** Beyond the above, pin down every exchange between the systems: what crosses, which project produces and which consumes, sync vs async and what triggers it, the failure behavior at the boundary, and which project owns the source of truth. Every per-project spec inherits this; if it's vague, the slices won't fit together.

The "Out of Scope" pass is the highest-leverage part of the interview. Push the user to name **specific** exclusions and **why** — vague umbrellas are usually scoped too loosely.

## Question bank — the integration contract

The umbrella-specific bank. For each exchange between two systems, walk these until every attribute is pinned (product-domain questions — pricing, onboarding, engagement — belong to each project's spec, not here):

- **Identity across the boundary** — how does system B know the request/event really comes from system A (shared service token, mTLS, signed payloads)? Whose user identity crosses, if any?
- **Delivery semantics** — at-least-once, at-most-once, exactly-once-by-idempotency? What is the idempotency key?
- **Ordering** — do events need to arrive in order? What happens on out-of-order delivery?
- **Retry & backoff** — who retries on failure, with what policy, and for how long before giving up?
- **Failure at the boundary** — timeout, rejection, partial data: what does each side do? Is there a dead-letter path?
- **Contract versioning** — how do the two sides evolve without lock-step deploys (additive-only fields, version header, dual-publish window)?
- **Source of truth & backfill** — which project owns the data at rest? On first rollout, does existing data need a backfill, and who runs it?
- **Observability of the flow** — where does someone look when an exchange silently stops (correlation id, cross-system trace, reconciliation report)?
- **Cutover** — for migrations: old, new, or dual-write during the transition; what triggers rollback and how fast does it execute?

## Handling vague answers

Four techniques in `../../_shared/vague-answers.md` — reframe with examples, offer options, reference something the user knows, ask for the negative. Umbrella-specific fifth: **surface a hidden persona** — "Who else interacts with this even if they're not the main user?"

## When to defer to the project's spec

Some questions feel important but belong in a project's spec, not the umbrella. Defer (and note in UMBRELLA.md → Open Questions) when:

- The answer is slice-specific (e.g. "should the upload show a progress bar?" → defer to that project's spec).
- The decision can change inside one project without altering the contract (validation thresholds, local UX flows, storage details).
- The user is guessing — push back: "Let's resolve this in that project's spec, when we have its slice in front of us."

## When to defer to a follow-up umbrella

Some things are too big for *this* umbrella. When that happens, drop them into Out of Scope with a one-liner referencing a future initiative — never silently absorb them.

## Anti-patterns

- **Asking everything at once.** One question at a time for discovery. (Exception: the drafted Integration Contract table is presented and confirmed in one pass — `umbrella.md` §2.)
- **Asking what the codebase already answers.** Read `CLAUDE.md` and the manifests first.
- **Designing the UI in the umbrella.** "Where does the button go" is territory of the project's spec or plan.
- **Sketching the data model.** No tables, no fields, no API shapes here.
- **Skipping Out of Scope.** An umbrella without explicit exclusions is one whose scope will balloon during each project's interview.
- **Inventing slices nobody owns.** One slice per participating project — no more (see `decomposition-guide.md`).
- **Designing the contract as payloads.** The contract is *what crosses and who owns it*, not field-level schemas — those belong to each project's spec.

## Closing checklist

Before moving to decomposition, confirm:

- Problem and outcome are statable in two sentences without jargon.
- At least one persona is concrete enough to name.
- Out-of-Scope has 3+ items with rationale.
- Cross-cutting concerns are explicit (don't let auth/observability hide).
- Constraints are surfaced (timeline / budget / mandated tech).
