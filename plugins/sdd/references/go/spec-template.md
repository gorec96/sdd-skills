---
feature: feature-name
kind: feature
version: 1.0
status: draft
completed: false
---

# Feature Name

## Overview

[≤ 120 words: what the feature does and the problem it solves. Not how the problem was found, what was measured, or which alternatives were discarded.]

## Project Context

[≤ 8 bullets, one line each: constraints from the existing system that shape this feature — e.g. "must reuse the current session-based auth", "no new third-party packages", or the design given: "Design: {source of each screen and size} — {how to open it}". State the *constraint*, not the implementation that satisfies it: naming specific classes, files, or libraries is the planner's job.]

## Functional Requirements

### [Requirement Category]

- REQ-1: [Specific, testable behavior the user can observe]
- REQ-2: [Specific, testable behavior the user can observe]

## Data & Dependencies

### Information the feature must retain

[What the feature captures, stores, or exposes — described by *meaning* and *lifecycle* (created → changes → expires/consumed), not by storage schema. No column types, table names, or indexes — those are the planner's. Omit this subsection if the feature is stateless.]

- [Entity / piece of state] — [what it means, when it is created, when it stops being valid]

### External capabilities relied on

[Third-party or internal capabilities the feature needs, at the *capability* level — e.g. "delivers transactional email", "verifies a payment". Not packages, providers, SDKs, or client libraries. Omit if none.]

- [Capability] — [why the feature needs it]

## Non-Functional Requirements

[Bullet list; each a measurable target or contract the implementation must meet (`95th percentile < 200ms`) — never the mechanism that meets it. Prefix each bullet **Performance** / **Security** / **Validation**; omit groups with none.]

- **Performance** — [target with numbers]
- **Security** — [what must be true, not how to wire it]
- **Validation** — [input or business rule, expressed as observable behavior]

## Edge Cases & Error Handling

| Edge Case | Expected Behavior | Relates to |
|-----------|-------------------|------------|
| [Edge case description] | [Expected behavior] | REQ-N |

[Deliberately skipped `(REQ-N, axis)` pairs get an explicit `N/A` row in the same table, e.g. `| N/A — concurrent: only one admin per workspace | — | REQ-2 |` — never skip an axis silently.]

## Out of Scope

[Explicitly what we're NOT doing — each item with a one-line rationale. Items deferred to a future feature (not excluded outright) are also backlog candidates, proposed to the user before saving — see the spec-writing guide. The line carries no backlog marker: the proposal comes after approval, and `.ai/BACKLOG.md` alone records the answer.]

## Open Questions

[Unresolved items only, each with an owner (`(Owner: …)`). Omit the section entirely when empty.]
