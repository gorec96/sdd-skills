---
epic: epic-name
version: 1.0
status: draft # draft (parked interview) → approved (saved); done only by hand, to close an abandoned epic
---

# Epic: epic-name

## Vision

[1–2 paragraphs. The problem, the outcome once every feature has shipped, and who gains from it. No schemas, endpoints or class names.]

## Actors

- **[Actor / role]** — [what they do across the features].

## Boundaries

### In Scope

- [Outcome that belongs to this epic]

### Out of Scope

| Item | Rationale |
|------|-----------|
| [Excluded item] | [Why — later epic, another project, not needed now, …] |

## Shared Parts

[What several features use and nobody may redefine: shared data, rules, roles, screens, constraints. One line each, naming the features that use it. Omit the section when there is none.]

- **[Shared part]** — [what it is, the rule that holds everywhere]. Used by: `feature-a`, `feature-b`.

## Features

Ordered by dependency: a row depends only on rows above it. `Depends on` holds exact feature names from this table, comma-separated, or `none`.

| # | Feature | Mission | Depends on |
|---|---------|---------|------------|
| 1 | feature-a | [one sentence: what someone can do once it ships] | none |
| 2 | feature-b | [one sentence] | feature-a |
| 3 | feature-c | [one sentence] | feature-a, feature-b |

## Open Questions

- [Question] → the spec of `feature-b`
