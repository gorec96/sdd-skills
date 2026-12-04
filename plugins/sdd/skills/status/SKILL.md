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

Mission: in one tight report, tell the user **where they are** in the feature cycle — spec, plan, tasks, review, close, all driven by `/sdd:go` — and **what to run next**. Read-only. From a hub (`.ai/projects.yml` present) it reports across all registered projects; cross-project features are planned there with `/sdd:go`.

The report is computed by a script, not by you: every number comes from a file the script read, so nothing is fabricated and nothing needs re-deriving.

## Process

1. Run `python3 {skill-dir}/scripts/state.py` from the current directory, appending the invocation arguments verbatim (`/sdd:status shop-backend --all` → `python3 {skill-dir}/scripts/state.py shop-backend --all`). `{skill-dir}` is this skill's own directory (absolute path — `${CLAUDE_SKILL_DIR}` when the runtime sets it). The script detects the mode itself: no `.ai/projects.yml` in cwd → single-project report on `[feature-name]` or the active feature (`--all` lists every feature); `.ai/projects.yml` present → cross-project overview with the umbrella rollup, or `[project]` for that project's report. It never asks and never writes.

2. Print the output **verbatim**, including the `Next:` line. Do not recompute, reorder, or add lines. The only edit allowed: when the reported project's `.ai/.language` exists and is not `en`, translate the free prose after the command on the `Next:` line — labels, enums, paths and commands stay English.

3. Stop. One report per invocation, no questions: something missing is reported and the run ends. From a hub never write `.ai/.current-project`, not even on argument override.

## What the report means

Phase is the highest one whose precondition holds; `done` (`completed: true` in SPEC.md, whatever its `status`) is terminal and wins over everything else; a SPEC neither `approved` nor `completed: true` is `spec-draft` whatever was built, as for go (an interrupted interview, or a feature a contract revision sent back with `completed: false`) — `closing` while `.ai/.runs/{feature}/` is still there: the review approved, go's close (report, backlog, commit) has not run. A review verdict wins over task progress only when it is `NEEDS-CHANGES`, or `APPROVED-WITH-NITS` with findings still to fix (not disputed): `review-nits`, as go fixes them before the next task; any other verdict with tasks still `TODO`/`IN_PROGRESS` predates them, and the phase is `dev-in-flight`:

Every phase suggests `/sdd:go`, which picks the step itself; the parenthesis says what it will do: `stub` → writes the spec from the stub · `spec-draft` → resumes the interview · `spec-approved` → plans the tasks, then builds and reviews them · `tasks-ready` / `arch-approved` / `dev-in-flight` → builds the next task · `dev-complete` → reviews the feature · `review-needed` → fixes the open findings first, named by id · `review-nits` → fixes the open nits · `review-nits-clear` → re-reviews the fixes · `review-draft` → re-reviews what changed since the review · `approved` → a review of the finished tasks closes the feature · `closing` → closes the feature · `done` → describe the next feature (`/sdd:go {next feature}` while the feature's epic has one open). On `stub` and `spec-draft` the feature name follows `/sdd:go`.

Lines the script may add, and what they mean — report them, never fix them; the user picks the remediation:

- `Arch: … (stale: spec vX vs arc vY)` — ARCHITECTURE.md predates the last spec change; go's planner refreshes it.
- `Warning: tasks/ and progress.txt diverge` — the developer only drives from progress.txt, so an unmatched task file is never implemented; go's planner realigns.
- `waiting: {project}` on an overview line — that slice's cross-project dependency is not dev-complete yet.
- `contract vX, umbrella vY` — on an umbrella line of the hub overview, or as an `Umbrella:` line inside the project — that slice was specified on an older version of the umbrella; the `/sdd:go` the line names absorbs the changes. A slice planned as an epic keeps its contract version in `EPIC.md`: the line then shows on the epic and on every feature of its plan, closed ones included, and names `/sdd:go {epic}`; in the hub overview that slice reads `(epic)` until its plan closes. An umbrella whose slices are all `completed: true` on its current version is done and not listed.
- `unregistered` / `missing` / `name-collision` on an umbrella line — the Slices table names a project the registry doesn't know, a slice directory that doesn't exist, or a folder that belongs to another feature.
- `Epics (N open):` — one line per open epic of the project (`EPIC.md`), before `Next:`: features closed out of the plan's total, the next one, then any anomaly. `missing` is a feature of the plan without a directory, `name-collision` a directory whose SPEC or stub belongs to another epic or to none, `features: unknown` a plan without its `## Features` table, `plan vX, epic vY` a feature not closed yet that was specified on an older version of the plan (`/sdd:go {feature}` absorbs the revision). An epic whose features are all `completed: true` (unless a `contract vX, umbrella vY` note says its plan still owes the hub's contract), or marked `status: done`, is not listed. `/sdd:status {epic}` prints that epic's line in place of a phase.

## Boundaries

- **Reports drift, leaves it in place.** Every artifact comes out of a run byte-identical.
- **Counts, doesn't judge.** `REQ-N` are counted format-independently; whether they are well-formed is the spec's job (go's interview).
- **Suggests in text.** The next-command line is prose for the user to run, not an invocation.

## Resources

- `scripts/state.py` — the whole computation: phase table, report shapes, hub overview, umbrella and epic rollup. `python3 scripts/state.py --selftest` runs it against `evals/files`. When a rule changes, edit the script, not this file.
