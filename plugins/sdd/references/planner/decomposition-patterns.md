# Task decomposition patterns

This guide complements `task-writing-guide.md`. That file tells you whether an *individual* task is well-formed; this one tells you how to **carve a feature into the right set of tasks** in the first place.

> Scope: tasks within a single feature (one SPEC.md → N task files).
> Sibling document at umbrella level: `{plugin}/references/go/decomposition-guide.md` covers cross-project umbrella → per-project slice decomposition. Don't confuse the two.

## When to use which pattern

Most features end up combining 2–3 of the patterns below. Recognize which ones apply, then sequence accordingly. There is no canonical order — the dependency graph dictates the numbering.

| Pattern | Trigger | Typical place in the order |
|---|---|---|
| Identity-first | Feature involves any user-specific behavior (accounts, sessions, permissions) | First task — nothing else can be demoed without an authenticated actor |
| Vertical slice | Feature centers on creating/reading/updating a domain entity | Body of the breakdown — one slice per entity surface |
| Workflow stages | Feature is a multi-step process (wizard, checkout, onboarding) | Sequence of mid-body tasks, often with a final "orchestration" task |
| Cross-cutting at the end | Feature requires audit, rate-limit, observability, or hardening that touches multiple earlier tasks | Last functional task — isolated so earlier slices stay demoable |
| Admin / governance separate | Feature has end-user screens **and** admin/back-office screens | Late task, never mixed with the user-facing slice that produces the data |

## Pattern details

### Identity-first

If the feature needs to know *who* is acting, the first task creates the minimum identity surface — login, signup, or session bootstrap. Even when authentication exists in the codebase, this is where you reconcile the feature's actor model with what's already there.

**Smells you skipped it:**

- Task 02 introduces "current user" but no earlier task established how that user appears.
- The first task is "create the entity" but the entity has an `owner_id` and nobody asked where it comes from.

### Vertical entity slice

Each task delivers one entity's surface end-to-end: create, list, edit, delete — UI + API + persistence in the same task. This keeps every task demoable on its own and avoids the trap of "all backends first, all frontends second".

**Two valid sub-shapes:**

- **One entity per task** when each entity is rich (≥4 acceptance criteria on its own): `01-orders`, `02-line-items`, `03-shipping-addresses`.
- **Multiple thin entities in one task** when each is trivial (1–2 fields, no own UI): `01-tags-and-categories`.

**Smells you mis-sliced:**

- "Backend for X" and "Frontend for X" as two separate tasks — collapse them; nobody demos a feature by hitting the API in Postman.
- Save and delete split across two tasks for the same entity — collapse them; the user perceives them as one capability.

### Workflow stages

For multi-step processes (wizard, checkout, ticket flow), each task delivers one stage end-to-end. Then a final task wires the stages together (transitions, state machine, redirect rules).

**Typical shape:**

```
01-step-one         # users can do step 1 alone, see a "next" CTA that is disabled
02-step-two         # users can do step 2 in isolation (with seed data)
03-step-three       # same — each step ships its own happy path + edge cases
04-stage-orchestration  # transitions, persistence between stages, abandoned-flow recovery
```

**Smells you mis-staged:**

- The orchestration task ends up doing real UX work (forms, validation) that should have lived in a stage task.
- A stage task has acceptance criteria like "user is redirected to the next stage" — that belongs in orchestration.

### Cross-cutting at the end

Audit logging, rate limiting, observability hooks, security hardening — anything that has to live alongside *all* the earlier task code. Pull these out into a final task so earlier tasks stay demoable (the demo doesn't depend on rate-limit middleware being in place).

**Why not first:** the earlier slices keep moving and you'd have to retrofit the cross-cutting concern every time a new file appears. Doing it at the end means you touch each file once, with full knowledge of where it lives.

**Smells you mis-placed it:**

- Task 01 already adds audit-log calls — every subsequent task has to remember the same pattern, and any task that forgets ships with a gap.
- A cross-cutting concern is in an earlier task because "it's a small change" — small changes compound and the final-task pattern is what keeps the breakdown legible.

### Admin / governance separate

User-facing flows and admin/back-office flows almost never share UI, permissions, or pacing. Keep them in separate tasks even when they touch the same entities.

**Typical shape:**

```
01-user-can-submit-X
02-user-can-track-X
03-admin-can-review-and-approve-X   # different actor, different surface, different demo
```

**Smells you mixed them:**

- A single task delivers both "user submits" and "admin reviews" — two different personas, two different demos, two different approval gates. Split.
- Admin actions appear as a bullet inside a user-facing task's "Expected Behavior" — promote them to their own task.

## Combining patterns

A typical mid-size feature might land on:

```
01-identity-and-actors            (Identity-first)
02-orders-entity                  (Vertical slice)
03-line-items                     (Vertical slice)
04-checkout-wizard                (Workflow stages — single task because each stage is thin)
05-admin-order-review             (Admin / governance separate)
06-audit-rate-limit-observability (Cross-cutting at the end)
```

Six tasks, every one demoable, dependencies linear, no horizontal "all backends then all frontends" anti-pattern.

## When in doubt

- **Too many tasks?** You probably split a vertical slice into backend/frontend halves, or made each stage its own micro-task. Merge.
- **Too few tasks?** You probably packed identity + entity + workflow into one. Split by pattern boundary.
- **A task has no clear pattern fit?** It's likely a leakage from elsewhere — an admin action inside a user flow, or a cross-cutting concern smuggled into an entity task. Move it.
