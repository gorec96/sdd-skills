# Project Backlog — `.ai/BACKLOG.md`

## Location & lifecycle

- One file per project: `.ai/BACKLOG.md` (next to `.ai/.current-feature`).
- **Nothing enters without the user's yes.** No agent appends a `B-N` on its own judgement: go's interview and every phase agent list their candidates (`## Backlog candidates` of their run file), and go proposes them all once, at the close (`references/go/closing.md` §2). Only the selected ones are appended, with exactly the `**What**` the user saw; the rest are written nowhere.
- Created on first append; its absence means no deferred work.
- Append-only for new items. An existing item changes **status only** — never delete, never renumber, never rewrite `**What**`.
- **Archive**: the backlog agent (go's maintenance) moves closed items (`picked-up`, `dropped`, `done`; a status outside the enum stays in the live file) to `.ai/BACKLOG-archive.md`, same format, ids preserved and never reused across the two files.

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
- **Status transitions** (the only legal edits to an existing item):
  - `open → picked-up`: add `- **Picked up by**: {feature} (YYYY-MM-DD)`.
  - `open → dropped`: add `- **Dropped** ({YYYY-MM-DD}): {one-line rationale}`.
  - `open → done`: add `- **Done** ({YYYY-MM-DD}): {one-line rationale}`. For work that got resolved without a feature of its own — fixed in passing, or covered incidentally by a later feature. `picked-up` says *a feature absorbed it*, `done` says *it is no longer missing*; keeping them apart is what lets the backlog agent tell a real closure from a claimed one.
