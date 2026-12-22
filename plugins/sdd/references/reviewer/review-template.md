---
feature: feature-name
status: NEEDS-CHANGES   # NEEDS-CHANGES | APPROVED-WITH-NITS | APPROVED | DRAFT
reviewed: YYYY-MM-DD
head: 8bd6039f2c1e4a7b9d0e3f5a6b7c8d9e0f1a2b3c   # git rev-parse HEAD when this file was written; the next DRAFT pass diffs against it
---
<!-- Prose in the .ai/.language language: titles, Scope/Findings line words, Issue, Change, Why, Runtime observations. Ids, enums, bold labels, headings, paths and code stay as written here. -->
<!-- A feature with other projects adds the lines of `{plugin}/_shared/satellite-repos.md` § Reviewer: the files of each project under Scope, **Gates** per project, **Repo** on a finding. With `## Exchanges` in the SPEC, an `**Exchanges**:` line goes under **Runtime** (`live-exchanges.md` §6). `flow.py verdict` adds `project-heads:` beside `head:`: never write it. -->

# Review — feature-name

**Scope**: 12 files (primary — diff since base `8bd6039f`; 40 workflow artifacts under `.ai/` excluded)
**Runtime**: Live check: 5 criteria tried (browser, call) · 1 finding · 1 not verified: the export sends a real email   <!-- the live check's closing line, or `Live check skipped: {reason}.` -->
**Findings**: 3 must-fix · 3 should-fix · 1 nit

## Findings

### F-1 · must-fix · bug · localStorage write is not atomic with state
**File**: `src/theme/toggle.ts:42`
**Issue**: localStorage write is not atomic with the React state update; a refresh during toggle loses the persisted theme.
**Change**: Persist before calling `setState`, following the pattern in `src/store/persist.ts:18`.
**Why**: Same race was reported in REQ-3 of the spec — must round-trip across refresh.

### F-2 · must-fix · convention · endpoint skips the shared validator
**File**: `src/api/users.ts:88`
**Issue**: Endpoint doesn't run input through the shared validator, contradicting CLAUDE.md "all inbound payloads validated at the boundary".
**Change**: Wrap with `validateBody(userSchema)` as in `src/api/teams.ts:34`.

### F-3 · should-fix · dup · palette shape duplicated across two files
**File**: `src/theme/colors.ts:8-30`, `src/theme/dark-colors.ts:5-27`
**Issue**: 22 duplicated lines defining the same palette shape with different values.
**Change**: Extract a `Palette` type + factory in `src/theme/palette-base.ts`, following the pattern of `src/shared/factory.ts`.

### F-4 · should-fix · dead · old toggle file no longer imported
**File**: `src/legacy/old-toggle.ts`
**Issue**: File is no longer imported anywhere after the migration in F-1's task.
**Change**: Delete the file.

### F-5 · should-fix · security · admin route checks a header, not the role
**File**: `src/api/admin.ts:21`
**Issue**: Admin endpoint relies on a header check instead of the shared `requireRole('admin')` middleware used elsewhere.
**Change**: Replace the manual check with `requireRole('admin')` as in `src/api/billing.ts:12`.

### F-6 · nit · simplify · one-line wrapper around useContext
**File**: `src/hooks/useTheme.ts:14`
**Issue**: One-line wrapper around `useContext(ThemeCtx)` with no added behavior.
**Change**: Inline at call sites and remove the wrapper file.

### F-7 · must-fix · bug · users list 500s without a role param
**File**: `src/api/users.ts:52`
**Issue**: The users list request answers 500 when the `role` query param is absent — the handler indexes the filter map without a default.
**Change**: Default `role` to `all` before the lookup, as `src/api/teams.ts:41` does.
**Why**: REQ-4 requires the list to load unfiltered on first visit.
**Evidence**: `call: GET /api/users (first visit, no filter) — expected 200 with every user, saw 500`

## Runtime observations
<!-- only when the live check, or a gate already red on base, produced something; no F-N, no severity, nothing for the developer -->

- `browser: /dashboard, first paint — expected no console error, saw "Cannot read properties of undefined (reading 'total')"`: the code is outside the scope and untouched since base.
- REQ-5 (CSV export) — not verified: it mails the file, and the recipe declares no fake mail service.
