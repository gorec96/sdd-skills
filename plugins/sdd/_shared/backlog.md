# Project Backlog — `.ai/BACKLOG.md`

Cross-feature memory for deferred work. When a skill discovers work that belongs to a *future* feature ("the logical next step is X"), recording it only in the current SPEC's Out of Scope or Notes loses it — no downstream phase ever re-reads previous specs. The backlog is the single project-level file where deferred work survives between features.

## Location & lifecycle

- One file per project: `.ai/BACKLOG.md` (next to `.ai/.current-feature`).
- **Nothing enters without the user's yes.** No agent appends a `B-N` on its own judgement: go's interview and every phase agent list their candidates (`## Backlog candidates` of their run file), and go proposes them all once, at the close, in `AskUserQuestion` (`multiSelect: true`, `header: "Backlog"`, one option per candidate: `label` ≤ 5 words, `description` = the `**What**` it will be saved with plus why it was deferred, **no `(Recommended)`** — whether a follow-up is worth tracking is the user's call; `references/go/closing.md` §2). Only the selected ones are appended, with exactly that `**What**`; the rest are written nowhere.
- Created on first append. Its absence is normal and means "no deferred work" — every skill must behave exactly as before when the file is missing (additive, backward compatible).
- Append-only for new items. An existing item changes **status only**, or gains a `- **Note** (YYYY-MM-DD): …` line (see § Gate items) — never delete, never renumber, never rewrite `**What**`.
- **Archive**: the backlog agent (go's maintenance) moves closed items (`picked-up`, `dropped`, `done`; a status outside the enum stays in the live file) to `.ai/BACKLOG-archive.md`, same format, ids preserved and never reused across the two files. A closed item is audit trail, not a decision surface. Readers that only need open items (go's interview, `/sdd:status`) grep `· open` and are unaffected by the split; nothing else reads the archive.

## Format

```markdown
# Backlog

### B-1 · open
- **What**: Send a weekly digest email summarizing account activity.
- **From**: user-auth (interview, 2026-06-10)

### B-2 · picked-up
- **What**: Rate-limit login attempts per IP.
- **From**: user-auth (interview, 2026-06-10)
- **Picked up by**: login-rate-limit (2026-06-12)

### B-3 · dropped
- **What**: Native mobile push notifications.
- **From**: notifications (interview, 2026-05-30)
- **Dropped**: web-only product decision confirmed during the login-rate-limit interview.

### B-4 · done
- **What**: Reset the rate-limit counter on a successful login.
- **From**: login-rate-limit (dev task 02, 2026-06-12)
- **Done** (2026-06-20): fixed directly in `auth.service.ts:74`, no feature of its own.
```

## Rules

- **`**What**` is at most 2 sentences** — the text the user approved in the proposal. Measurements, file lists and analysis belong in the feature's artifacts, not in the item.
- **Heading is canonical and parse-stable**: `### B-N · {status}` with status one of `open` / `picked-up` / `dropped` / `done`. Labels and statuses stay English (like `REQ-N` / `F-N`); the `**What**` prose follows `.ai/.language`.
- **`B-N` is sequential and never reused**, even after a drop **or an archive**. Take the next id from both files, never from the tail of the live one — archiving the highest-numbered item lowers `BACKLOG.md`'s max and the next append would silently reuse an id that already exists in the archive:

  ```bash
  grep -ohE '^### B-[0-9]+' {root}/.ai/BACKLOG.md {root}/.ai/BACKLOG-archive.md 2>/dev/null | grep -oE '[0-9]+' | sort -n | tail -1
  ```

  No archive file → the command behaves exactly as reading the live file alone.
- **`**From**`** records the originating feature and where the item surfaced, plus the date: `interview` for go's interview, `dev task NN` for the developer, `audit` for the auditor, otherwise the run that found it (`references/go/closing.md` §2) (e.g. `- **From**: user-auth (dev task 03, 2026-06-14)`).
- **Status transitions** (with the `**Note**` line on gate items, the only legal edits to an existing item):
  - `open → picked-up`: add `- **Picked up by**: {feature} (YYYY-MM-DD)`.
  - `open → dropped`: add `- **Dropped** ({YYYY-MM-DD}): {one-line rationale}`.
  - `open → done`: add `- **Done** ({YYYY-MM-DD}): {one-line rationale}`. For work that got resolved without a feature of its own — fixed in passing, or covered incidentally by a later feature. `picked-up` says *a feature absorbed it*, `done` says *it is no longer missing*; keeping them apart is what lets the backlog agent tell a real closure from a claimed one.
- **Counting open items** (used by `/sdd:status`): `grep -E '^### B-[0-9]+ · open' .ai/BACKLOG.md | wc -l`.

## Gate items

An item whose `**What**` names a runnable gate (a lint / typecheck / format check / test / `i18n:check` command, or a test file) is a recurring symptom, not a new discovery: the same red gate surfaces in every feature that touches the package until one fix closes it. Before appending one, search the file for an `open` item naming the same command or test file:

```bash
grep -nE '^### B-[0-9]+ · |{token}' {root}/.ai/BACKLOG.md
```

Headings interleave with the hits, so the heading above a hit gives its status (closed items may still sit in the live file until the backlog agent archives them). `{token}` is the most specific string available — the test file path, or the package filter plus script (`--filter @acme/web i18n:check`) — falling back to the bare script name.

- **Match on an `open` item** → append `- **Note** ({YYYY-MM-DD}): {feature} (dev task NN) — {one line}` to it. No new `B-N`. The recurrence count is the signal the backlog agent needs to rank the fix.
- **No match** (or only closed matches) → a new candidate in the closing message, proposed at the close like any other.
- A `**Note**` line or a `done` flip adds no item, so neither needs a proposal.
- **The gate is now green** → flip that item to `done` with its `**Done**` line. Checked after the suite passes for every gate in a package the task touched, not only when a red gate was just found, rationale = the command re-run and its outcome (e.g. `pnpm --filter @acme/web i18n:check passes as of task 04 of contact-form`). Work done incidentally otherwise leaves the item open forever.

## Who reads / writes

| Who | Role |
|---|---|
| go's interview (`references/go/spec.md`) | **Reads** at orient: greps the `open` items (never the whole file), picks the ≤ 4 relevant to the feature and asks whether it absorbs them. **Lists** the follow-ups the interview deferred as candidates. **Writes** at save: flips absorbed items to `picked-up` and discarded ones to `dropped`; appends nothing. |
| go's close (`references/go/closing.md`) | **Proposes** every candidate of the feature's run files once, and appends the selected ones as `open`; a selected audit finding becomes `deferred (B-N)` in AUDIT.md. The only place a new `B-N` is written. |
| the developer | **Lists** work discovered in the code that falls outside the current feature's scope as candidates in its closing message; never implements it, never appends it. On **gate items** only (§ Gate items) it appends a `**Note**` line to an existing `open` item instead of a new candidate, and flips one to `done` when it verified the named gate now passes. Every other item it leaves untouched — deciding what to absorb belongs to the next spec. |
| the auditor | **Lists** the verified findings the user chose not to fix now as candidates (`**From**: {feature} (audit, YYYY-MM-DD)`); touches no existing item. |
| `/sdd:status` | **Reads only**: prints the count of `open` items. |
| the backlog agent (go's maintenance) | **Hygiene**: archives closed items to `.ai/BACKLOG-archive.md`, then proposes closures for the open ones — duplicates, superseded, and gaps the code already fills (each verified against the code). Flips statuses and appends the closing line; never rewrites prose, never renumbers. The only one that *drains* the file. |

The planner, the reviewer, go's cross-project and large-work planning and the docs agent ignore the file.
