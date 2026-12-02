---
feature: feature-name
spec-version: 1.0
status: draft
---

# Architecture Plan: Feature Name

## Technical Approach

### Overview

[3–5 sentences: the technical strategy for the entire feature, how it integrates with the existing architecture, and any feature-level key decision (e.g. a framework facility deliberately bypassed, no-new-packages). Pattern references live in the per-task sections and Shared Concerns — not here.]

### Shared Concerns

Patterns, utilities, or components that appear in **three or more** per-task sections. Define them once here so each per-task section can reference by name instead of repeating the same paragraph. If a pattern shows up in only one or two tasks, leave it inline in the task section — don't pre-emptively elevate.

Use this sub-template for each shared concern (one block per pattern):

```markdown
#### {Pattern name — e.g. "Validation pipeline"}

- **Appears in**: Task 01, Task 03, Task 05
- **Reference example**: `path/to/canonical-implementation.ext`
- **Rule**: [one sentence: what the pattern enforces, e.g. "All request validation passes through FormRequest classes — never inline in the controller."]
- **Watch out for**: [optional — a real, non-obvious gotcha. Omit this line entirely when there is no gotcha worth naming.]
```

When the per-task sections below reference a Shared Concern, they cite it by name (`Patterns to reuse: Validation pipeline (see Shared Concerns)`), not by repeating the description.

## Per-Task Technical Guidance

### Task 01: task-name

**Risk**: [`high — {the triage signals that apply}` or `low` — `planner.md` §6; go picks the task's model from this line, so `Risk`, `high` and `low` stay in English.]

[≤ 200 words for the whole section except `Watch out for`: paths and one-line reasons.]

**Files to modify:**
- `path/to/existing-file.ext` — [what needs to change and why, at a conceptual level]

**Files to create:**
- `path/to/new-file.ext` — [purpose; reference an existing file that follows the same pattern]

**Patterns to reuse:**
- [Reference to existing code that demonstrates the approach to follow, e.g., "Follow the same structure as `path/to/similar-file.ext`"]

**Key decisions:**
- [Architectural choice specific to this task — why this approach over alternatives]

**Watch out for:**
- [{what breaks, in which scenario} — `path:line` → {guard}; test: {the case that proves it}. ≤ 40 words, shape in `{plugin}/references/planner/impact-analysis.md` § Output shapes. Omit the block when there is no real risk; a `low` task may still carry one.]

---

### Task 02: task-name

[Same structure — repeat for each task]
