# Decomposition Guide — cross-project slicing

How to slice a cross-system **umbrella** into one well-shaped **slice per target project** for go's cross-project planning (`umbrella.md`). Its §3 is authoritative; this guide is the heuristic backing.

> Unlike intra-project decomposition, you do **not** invent 3–10 features. The slice count is fixed: **exactly one slice per project that participates in the contract.** The work is deciding *which projects participate* and *which side of each contract row each one owns* — not how many features to cut.

## Golden rules

1. **Slice by system responsibility.** Each slice = everything one project must build to fulfill its side of the integration contract. Not "the backend layer", not "the API" — the project's whole contribution to the end-to-end flow.
2. **Every contract row has two owners.** For each exchange `A → B`, project A owns the producer slice and project B owns the consumer slice. A row with only one side staffed is a hole — fix the contract or add the missing project.
3. **Producers before consumers.** Order slices topologically: the side that exposes/emits comes before the side that calls/consumes, so the consumer's spec can rely on a defined producer.
4. **Minimal project set.** Involve the fewest projects that close the loop. If a project touches no contract row, it has no slice — drop it from the umbrella.
5. **Same slug everywhere.** The umbrella and all its slices share one kebab-case name (≤3 words). A slice's `umbrella:` equals its `feature:`.

## Sizing a slice

| Size | Heuristic | Action |
|------|-----------|--------|
| **S** | ≤5 REQ-N expected for this project's side | Keep as-is |
| **M** | 6–10 REQ-N, owns 1–2 contract rows | Keep — the sweet spot |
| **L** | >10 REQ-N or owns 3+ contract rows | Warn only: the project's spec covers it whole. Split it into more slices here if it must not ship as one |

Sizing is a *forecast* for the downstream spec, not a contract. When in doubt, leave it whole.

## Dependency rules (cross-project)

- The slice dependency graph must be a **DAG** — no cycles between projects. A cycle (A's slice needs B's, and B's needs A's) usually means the contract has a hidden ordering you haven't named.
- A bidirectional contract (`A → B` *and* `B → A`) does not necessarily create a slice cycle: stand up the first direction first, treat the return direction as a follow-up exchange within the consumer's slice.
- Record cross-project `Depends on` explicitly so each project's spec knows what must already exist.

## Anti-patterns

- **Layer-as-slice**: "the API slice", "the DB slice". A slice is a *project's* whole side, not a tier.
- **Orphan exchange**: a contract row whose consumer (or producer) maps to no slice. Close it before saving.
- **Plumbing-only slice**: a project pulled in purely to relay data with no contribution of its own. Reconsider whether it belongs in the umbrella.
- **Contract in the slice**: the agreement between systems belongs in `UMBRELLA.md`, never duplicated into a STUB. The STUB cites the umbrella and states only *this* project's obligations.
- **Slug drift**: giving each project a different feature name. Same umbrella ⇒ same slug everywhere; only the content differs.

## Closing checklist

Before showing the slice plan to the user, verify:

- One slice per participating project; each kebab-case, same slug as the umbrella.
- Every contract row has both a producer slice and a consumer slice.
- The cross-project dependency graph is a DAG; order is producers-before-consumers.
- Each slice has a one-sentence mission and names the contract rows it owns.
- The umbrella name collides with nothing under this project's `.ai/features/` or any target's `{ROOT}/.ai/features/`.
