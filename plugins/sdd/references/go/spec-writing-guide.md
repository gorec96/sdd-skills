# Specification Writing Guide

Guidance for producing clear, traceable, and implementable specifications.

## Writing Effective Requirements (REQ-N)

### Format

Each requirement follows the pattern:

```
- REQ-N: [Clear, specific, testable statement]
```

### Good vs Bad Requirements

| Bad | Good | Why |
|-----|------|-----|
| REQ-1: Handle user login | REQ-1: Authenticate users via email/password and return a JWT token with 24h expiry | Specific, testable, includes details |
| REQ-2: Be fast | REQ-2: API responses complete within 200ms for 95th percentile under normal load | Measurable, has threshold |
| REQ-3: Support file uploads | REQ-3: Accept file uploads up to 10MB in PDF, PNG, and JPG formats via multipart form data | Bounded, specific formats and limits |
| REQ-4: Show errors | REQ-4: Display validation errors inline next to the corresponding form field within 100ms of submission | Specific placement and timing |

### Principles

- **Testable**: Each requirement must be verifiable through a concrete test
- **Atomic**: One requirement = one behavior. Split compound requirements
- **Unambiguous**: Avoid "should", "might", "could" — use "must" or state the behavior directly
- **Short**: ≤ 25 words. One behavior fits in one sentence; a longer `REQ-N` is two requirements or carries a clause that belongs in the edge-case table
- **Traceable**: Edge cases reference back to REQ-N via the "Relates to" column

## Edge Case Mapping

### The Edge Case Table

```markdown
| Edge Case | Expected Behavior | Relates to |
|-----------|-------------------|------------|
| User submits empty form | Show validation errors for all required fields | REQ-3 |
| File exceeds 10MB limit | Reject with clear error message, do not start upload | REQ-5 |
| Concurrent edits on same record | Last-write-wins with conflict notification | REQ-7 |
```

### Finding Edge Cases

Walk every `REQ-N` against all six axes — do not pick and choose which to *consider*. The table then records a row for every axis that genuinely applies (the spec-ready bar is ≥ 2 axes per `REQ-N`), plus an `N/A — rationale` row wherever skipping the axis would otherwise read as an oversight. An axis that is plainly inapplicable needs no row.

1. **Boundary values**: What happens at min/max limits, at zero, at the exact threshold?
2. **Empty/null inputs**: What if required data is missing, an optional field is absent, a collection is empty?
3. **Concurrent access**: What if two users act simultaneously, or the same request fires twice?
4. **Permission boundaries**: What if the user lacks access, or loses access mid-flow?
5. **Network failures**: What if an external service times out, returns 5xx, or responds partially?
6. **Data integrity**: What if referenced data is deleted, corrupted, or violates an assumed invariant?

**Worked example — `REQ-5: User uploads a profile photo` (max 10MB, PNG/JPG):**

| Axis | Edge case row (or N/A rationale) |
|---|---|
| boundary | File exactly at 10MB → accept; file at 10MB + 1 byte → reject with clear error (REQ-5). |
| empty | User submits form with no file selected → "Please choose a file" inline, do not upload (REQ-5). |
| concurrent | Two uploads in quick succession from same user → second supersedes first; show "Replaced previous upload" toast (REQ-5). |
| permission | Suspended user attempts upload → 403, "Account suspended — contact support" (REQ-5). |
| network | Upload connection drops at 50% → resume on reconnect if same session, else show "Upload failed — retry" (REQ-5). |
| integrity | File reports as PNG but magic bytes are JPG → accept as JPG, log mismatch for audit; do not reject (REQ-5 — extension is a hint, not a contract). |

Notice: here every axis earned a row because uploads touch all six. When an axis truly does not apply *and a reader might wonder why* (e.g. an admin-only action that cannot have concurrent users), write `N/A — only one admin per workspace by REQ-2`; when it is plainly irrelevant, omit it.

## Structuring the Specification

### Requirement Categories

Group requirements by concern:

- **Functional**: What the system does (user-visible behavior).
- **Data & dependencies**: What information the feature must retain (by meaning and lifecycle, not schema) and which external capabilities it relies on (by capability, not package). Concrete storage shapes, classes, and wiring are the planner's job.
- **Non-functional**: Quality attributes (performance, security, validation) — stated as targets/contracts, not mechanisms.

### Out of Scope

Explicitly state what is NOT included. This prevents scope creep during implementation and sets clear boundaries for the PM when creating tasks.

Each item must carry a **rationale** so future readers (and the planner) understand *why* it was excluded — without it, the boundary erodes the first time someone asks "why don't we just…":

- `**SMS delivery** — email-only for v1; multi-channel blocked on SMS provider credentials.`
- `**Admin-initiated reset** — different threat model, handled in the admin console roadmap.`
- `**Mobile-specific layouts** — desktop only for now; mobile redesign is a separate initiative.`

Avoid bare items (`"SMS delivery"`) — they read as oversights rather than decisions.

**Excluded ≠ deferred.** An out-of-scope item that should happen later is *also* a backlog candidate (`spec.md` §2, Backlog candidates), proposed to the user once at the close (`closing.md` §2) — no later phase re-reads this spec; the backlog survives between features.

Frontmatter (keys, `status` flip, `version` bumps): fully normed in `spec.md` §5 and `spec-template.md` — not restated here.
