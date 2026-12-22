---
name: status
description: Read-only orientation. Shows the active feature, phase, REQ-N coverage, task progress, review status, and suggests the next command. Run whenever you need to answer "where am I in the workflow?".
argument-hint: "[project] [feature-name] [--all]"
disable-model-invocation: true
allowed-tools: Bash(python3 *) Bash(cat *) Bash(ls *)
metadata:
  author: Salvatore Greco
---

# Status — Workflow Orientation

Mission: in one tight report, tell the user **where they are** in the feature cycle — spec, plan, tasks, review, close, all driven by `/sdd:go` — and **what to run next**. Read-only. A feature across projects is one feature, reported in the project it started from; a project that lists its neighbours (`.ai/projects.yml`) and has nothing of its own open gets the overview of all of them.

The report is computed by a script, not by you: every number comes from a file the script read, so nothing is fabricated and nothing needs re-deriving.

## Process

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"` from the current directory, appending the invocation arguments verbatim (`/sdd:status shop-backend --all` → `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" shop-backend --all`). The script detects the mode itself: no `.ai/projects.yml` in cwd → single-project report on `[feature-name]` or the active feature (`--all` lists every feature); `.ai/projects.yml` present → the same report, the overview of every listed project when nothing is active here, or `[project]` for that project's report.

2. Print the output **verbatim**, including the `Next:` line. Do not recompute, reorder, or add lines. The only edit allowed: when the reported project's `.ai/.language` exists and is not `en`, translate the free prose after the command on the `Next:` line — labels, enums, paths and commands stay English.

3. Stop. One report per invocation, no questions: something missing is reported and the run ends.
## What the report means

The phase is the move `/sdd:go` would take next, computed by the same function go's loop uses: `spec` (a stub to turn into a spec, or a SPEC not yet approved) · `plan` · `dev NN-slug` · `fix` (open review findings, fixed before any task) · `verify` (a light check of the fixes of a review that left only nits, instead of another review) · `review` · `close` (the review approved every task at the current commit; go's close — report, backlog, commit — has not run) · `done` (`completed: true`) · `stop` (a task waits on one that is not done) · `record` (this project's part of a feature specified in another one, named after the dash; nothing to specify or finish here). The text after the dash says why, and the `Next:` line names the command, with the feature when a bare `/sdd:go` would start new work.

Lines the script may add, and what they mean — report them, never fix them; the user picks the remediation:

- `Arch: … (stale: spec vX vs arc vY)` — ARCHITECTURE.md predates the last spec change; go's planner refreshes it.
- `Warning: tasks/ and progress.txt diverge` — the developer only drives from progress.txt, so an unmatched task file is never implemented; go's planner realigns.
- `Projects: api (feat/x), web (not found on this computer)` — the other projects the feature works in, each with the feature's branch there; on an overview line the same list follows `with`. A listed project whose folder is not on this computer says so.
- `Epics (N open):` — one line per open epic of the project (`EPIC.md`), before `Next:`: features closed out of the plan's total, the next one, then any anomaly. `missing` is a feature of the plan without a directory, `name-collision` a directory whose SPEC or stub belongs to another epic or to none, `features: unknown` a plan without its `## Features` table, `plan vX, epic vY` a feature not closed yet that was specified on an older version of the plan (`/sdd:go {feature}` absorbs the revision). An epic whose features are all `completed: true`, or marked `status: done`, is not listed. `/sdd:status {epic}` prints that epic's line in place of a phase.

## Boundaries

- **Reports drift, leaves it in place.** Every artifact comes out of a run byte-identical.
- **Counts, doesn't judge.** `REQ-N` are counted format-independently; whether they are well-formed is the spec's job (go's interview).
- **Suggests in text.** The next-command line is prose for the user to run, not an invocation.

## Resources

- `${CLAUDE_PLUGIN_ROOT}/scripts/state.py` — the whole computation: the next move, report shapes, the overview across projects, the epic rollup. `state.py --selftest` runs it against this skill's `evals/files`. When a rule changes, edit the script, not this file.
