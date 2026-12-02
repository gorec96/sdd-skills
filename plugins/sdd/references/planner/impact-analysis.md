# Impact Analysis

**Consult this file when**: the triage of `planner.md` §6 marked at least one task high-risk. Low-risk tasks stop at the map.

The map answers *where the change goes*; this pass answers *what it can break*. Run it per high-risk task, on the real code path the task changes — not on representative files — and pin every answer to a line read in this run.

## Checklist — per high-risk task

Find code by identifier (symbol, table, column, route, event, config key) with Grep, never by folder.

1. **Flow** — read each touched path end to end: entry point → handler → service → store, plus what fires on the way: events and listeners, model hooks and observers, jobs, cache writes, notifications, logs.
2. **Callers** — every caller and consumer of each symbol, table, column, endpoint, event or config key the task changes, inside and outside this feature: other modules, front-end consumers, exports and reports, seeds, tests, other services. A changed signature, default, null-ability, ordering or meaning breaks whoever relied on the old one.
3. **Entry points** — a rule, validation or side effect the task adds must hold on every path that writes or reads that data: form, API, import, job, command, admin panel, seed. List them; one the task leaves out is a risk or a gap.
4. **Invariants** — what holds today that the change could break: uniqueness, non-null, referential integrity, ordering, allowed state transitions, ownership and tenant scoping, idempotency, transaction boundaries. Name the line that enforces each one today.
5. **Existing data and rollout** — stored records that do not fit the new shape or rule; backfill; migration vs code deploy order; caches, indexes, sessions or queued jobs still holding the old shape.
6. **Failure and concurrency** — a step failing after earlier ones committed; two requests on the same record; a retry repeating a side effect; an external call timing out.
7. **Framework behavior** — every assumption about a framework or library default (validation, casting, transactions, queue sync vs async, middleware order, serialization, cascades) is read in the installed source (`vendor/`, `node_modules/`, `site-packages/`) or the project config, never recalled.

A task in a domain listed in `{plugin}/references/auditor/domain-traits.md` § Traits → baseline rules (identity, access control, tenancy, webhooks, async work, personal data, money, files, LLM, derived copies): read only that domain's bullets — they are invariants item 4 must cover.

**Stop** when every item has an answer pinned to a `file:line`, or is stated as not verifiable from the code, with the reason. The cost is the reads that takes — there is no file cap on a high-risk task.

## Pre-mortem

Then ask, per high-risk task: *if the developer implements exactly this section and the task file, and nothing more, what bug ships?* Each answer becomes exactly one of:

- **A `Watch out for` bullet** — the task's behavior already covers the case; the developer needs the guard.
- **A gap** (`planner.md` §7, Gaps) — the code needs behavior the task file never states: an entry point the spec does not mention, stored data the new rule rejects, a current behavior a `REQ-N` contradicts.
- **Nothing** — an AC, an edge case or another bullet already covers it.

A suspicion the code disproves is dropped — it never becomes a bullet "just in case".

## Output shapes

- **Bullet** (≤ 40 words): `{what breaks, in which scenario} — path:line → {guard}; test: {the case that proves it}`. The path is the existing line that shows the risk, or the file the change lands in when the risk lives in new code. Drop `test:` only when no test can show it (deploy order, a config value).
- **Gap** (one line, in the closing message or the question of `planner.md` §7): the situation in behavior words, the `path:line` that shows it, the task it belongs to.
