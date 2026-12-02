---
umbrella: umbrella-name
version: 1.0
status: draft # draft (parked interview) → approved (seeded); /status derives done once every slice is completed on this version
---

# Umbrella Name

## Vision

[1–2 paragraphs. The cross-system capability this delivers, the end-to-end outcome, and the shape of the world once the systems talk to each other. No schemas, endpoints, or class names.]

## Actors

- **[Actor / role]** — [what they trigger in the end-to-end flow].

## Systems

| Project | Role | Owns |
|---------|------|------|
| `project-a` | producer | [the source-of-truth data / event it emits] |
| `project-b` | consumer | [what it does with what it receives] |

## Integration Contract

The agreement between the systems. One row per exchange. This is the load-bearing section — every per-project slice fulfills its side of these rows.

| # | Producer → Consumer | What crosses | Trigger & timing | On failure |
|---|---------------------|--------------|------------------|------------|
| C1 | `project-a` → `project-b` | [data/event/call, contract-level] | [sync request / async event / batch; what initiates it] | [what each side does on timeout / rejection / partial] |
| C2 | `project-b` → `project-a` | … | … | … |

**Source of truth**: [which project owns which data, so nobody duplicates ownership.]

## Boundaries

### In Scope

- [Cross-system outcome that belongs to this umbrella]

### Out of Scope

| Item | Rationale |
|------|-----------|
| [Excluded item] | [Why — future phase, single-project concern, different umbrella, …] |

## Cross-cutting Concerns

[Concerns spanning the whole cross-system flow. Each project's spec inherits these. Omit lines that don't apply.]

- **Auth / identity across the boundary**: [how a request is trusted between systems]
- **Idempotency / retries**: [exactly-once? at-least-once? dedup key?]
- **Contract versioning**: [how the contract evolves without breaking a side]
- **Observability**: [how the end-to-end flow is traced across systems]

## Slices

Topologically ordered — producers before consumers.

| # | Project | Slice mission | Owns (contract side) | Depends on | Size |
|---|---------|---------------|----------------------|-----------|------|
| 01 | `project-a` | [one sentence] | C1 producer | None | S/M/L |
| 02 | `project-b` | [one sentence] | C1 consumer, C2 producer | `project-a` slice | S/M/L |

## Open Questions

- [Question] → defer to the spec of the `{project}` slice
- [Question] → needs a decision before kickoff

## Glossary

[Cross-system terms worth pinning. Skip the section if there are none.]

- **Term** — definition.
