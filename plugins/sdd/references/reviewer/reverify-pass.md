# Re-verification pass (`REVIEW.md` in `DRAFT`)

**Consult this file when**: the reviewer finds `REVIEW.md` with `status: DRAFT` (`reviewer.md` §1) — the developer's Fix mode left nothing to fix (every finding addressed, or disputed) and handed back. It checks what changed since the previous verdict with the same bar as a first review: the fixes, any other file they touched, and every task finished in the meantime (go runs the fixes, then any task still `TODO`, before the next review). Files the verdict already covered and nothing has touched since are not read again.

## 1. Anchor and scope

The anchor is `head:` in the frontmatter of `REVIEW.md` — the commit the previous review saw.

- **Default** — `{flow} scope` (`reviewer.md` §2) prints it: the files changed since `head:` (uncommitted work included, `.ai/` dropped) **plus** the file of every `[ADDRESSED]` or `[DISPUTED]` finding not already in it — a fix never applied leaves its file unchanged, and that file is where the reopen is found — and the satellite tasks whose share to add. The list is the delta, so no usability check and no calibration file apply.
- **Full** — the script printed `full pass:` (`head:` missing — a REVIEW.md written before the key existed — or not resolving: rebased, squashed, another clone) and fell back to the first-review scope → `reviewer.md` §1 loads, its §3b runs on every `DONE` task, then continue at §4 below. Say why in the announcement: without the anchor nothing tells what changed since the verdict.

Announce: `"Re-verifying {N} files changed since the review of {head, 8 chars} — {K} addressed findings to check{, D disputed}."`

## 2. Reads

`{root}/CLAUDE.md` and the scope files. SPEC.md, task files and ARCHITECTURE.md are read only for the new work of §3 — the verdict being checked already used them.

## 3. Tasks finished since the verdict

The script's `tasks finished since:` line names every task finished after the review; their code is already in the §1 scope. For those tasks only, read SPEC.md, their task files (`## Notes from implementation` included) and their `### Task NN` sections of ARCHITECTURE.md, then run `reviewer.md` §3 on their `REQ-N` and acceptance criteria, and its §3b on them plus the fixed live findings (`live-verification.md` §1). `none` → skip §3 (`reviewer.md` §3b still tries the fixed live findings). `progress.txt not tracked by git` (a project that ignores `.ai/`) → the diff can't tell, so run §3 for every `DONE` task.

## 4. Gates, scan, findings

- **`reviewer.md` §3c runs in full**, project-wide as on a first review, its command list read from the SPEC's `base:` (`grep -m1 '^base:'` on SPEC.md) as then: the fixes have never been gated project-wide, and this pass can approve the feature. Also re-run the `**Evidence**` command of any `[ADDRESSED]` gate finding that the `reviewer.md` §3c list doesn't already cover — re-running it *is* its verification.
- **`reviewer.md` §4 and §4b** on the scope files, its scanner fan-out above 1,500 changed lines included: a fix is new code, and its own way to fail.
- **The previous findings**, reconciled in the new file:
  - `[ADDRESSED]` — judge the **Issue**, not the **Change**: follow the case the Issue describes through the code as it is now (and re-run its **Evidence**, if any). A different change from the one prescribed that removes it is a fix. Your own prescription applied is no proof either: it may miss the case, or move the defect next door.
  - The Issue no longer holds → kept verbatim, marker included: closed, not counted by the verdict (`reviewer.md` §6).
  - The Issue still holds — never applied, regressed, or the prescribed Change applied without removing it → reopened: same `F-N`, marker removed, its **File** line moved to where the issue is now, its **Issue** and **Change** rewritten to what the code shows now when they no longer fit (the old example now passes, the prescription fell short).
  - `[DISPUTED]` — the developer refused it with the `**Dispute**` line's evidence. Check that evidence in the code yourself. It holds → `[WITHDRAWN]` replaces the marker: closed, not counted. It doesn't → marker removed and a `**Reply**` line added — what the code shows, `file:line` — and the **File** line moved to that `file:line`, so the developer applies it; that finding cannot be disputed again.
  - Not addressed (a `should-fix` or `nit` left open) → carried over verbatim and still counted. When its file is in scope and the issue is gone from the code, close it like an addressed one (append `[ADDRESSED]`).
- **New findings** continue the numbering from the previous maximum.

Then `reviewer.md` §6 and §8 as usual — the new `head:` included. Open the closing message's Outcome with `"Verified {K} addressed, reopened {J}, {N} new"` (plus `", {W} withdrawn, {C} confirmed after a dispute"` when any `[DISPUTED]` was settled), adding `", {T} tasks finished since the previous review checked"` when §3 ran.
