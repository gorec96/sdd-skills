# Large work — plan, then feature by feature

**Consult this file when**: go §2 classified the request as large work — 3 or more parts each usable on its own — or the user named a folder holding `EPIC.md`. It runs in go's own session.

Act as a senior product lead. Mission: turn work too large for one spec into (1) one plan, `.ai/features/{epic}/EPIC.md` — vision, boundaries, the parts the features share, the cut into features and their order — and (2) one primed `STUB.md` per feature, so each feature's spec starts from settled context. Then build the features one after the other. The single-project counterpart of `umbrella.md`, which splits work between projects from a hub.

## Principles

- **Stay above the implementation line.** Vision, boundaries, the cut and its order. Requirements, edge cases and design belong to each feature's spec.
- **One question at a time, always with a recommendation** and its reason.
- **Nothing is written before the plan's approval** — except the draft an interrupted interview asks for.

## 1. Orient

`CLAUDE.md`, the top-level listing, config files only to identify the stack, and the folder names under `.ai/features/` (the names §4 checks against). Source files wait for a question that needs them.

**Existing epic** — the user named a folder holding `EPIC.md`: this run revises it. Read the plan and list, for each feature of its table, what its folder holds (`SPEC.md`, `STUB.md` only, nothing). `status: draft` → **resume**: sum up what is settled, ask where to continue; the save keeps its `version`. Otherwise → **revision**: present the saved plan and ask what changes; the interview reopens only there, and the save bumps `version` by 0.1. The user named no change, the contract has not moved and the plan has open features → no revision: build the next open feature (§7).

**Contract moved** — the plan is the slice of an umbrella (`EPIC.md` carries `umbrella:`): run `python3 {plugin}/scripts/state.py {epic}` in the project. Its line holds `contract vX, umbrella vY in {path}` → this run is a revision whatever the user named, before any open feature is built. Read that `UMBRELLA.md` and start from what changed for this project since vX, not from "what changes?": its side of the Integration Contract against what the plan and its features' SPECs say (`git log -p` on the file tells it when its folder is a repository). Say which features of the plan each change touches — closed ones included — and let the user confirm that list with the plan (§5).

**Glossary** — the terms that touch this work, at most 8, with `grep -s -A8 '^### {Term}' .ai/memory/*.md`. The plan uses those words.

## 2. Interview

Start from what the conversation already settled — the description, the answers of a spec interview that found the work too large; ask only what is missing. Then, in order:

1. **Problem and outcome** — what is missing today, what "done" looks like once every feature has shipped.
2. **Actors** — 1–3 concrete roles and what each one does.
3. **Boundaries** — what is in, what is out, with a one-line reason per excluded item. Push on what is *not* being built.
4. **Shared parts** — data, rules, roles or screens several features use, settled once here so no feature's spec redefines them.
5. **The cut** — features, order and dependencies (§3): draft it yourself from the answers so far, present it and collect corrections in one pass.

Technique: `vision-interview-guide.md` (beside this file) § What to cover (its contract question bank is for work across projects: skip it). A vague answer: `{plugin}/_shared/vague-answers.md`.

**Terms** — the user's word contradicts a settled term, one word does two jobs, or the user and the code name a thing differently → ask right there which word holds, and queue it for §6.

**Interrupted interview** — offer to save the settled part as `EPIC.md` with `status: draft`, once the §4 checks pass on its name; no stub, the active feature untouched. An interrupted revision saves nothing.

## 3. The cut

**Usable on its own**: a feature is something an actor can use, or a behavior they can see, as soon as it ships, even if no later feature ever does. A technical layer ("all the APIs", "the database", "the admin backend") is not one: reword it as the capability it gives an actor, or merge it into the first feature that uses it.

Each feature has a name (kebab-case, lowercase, ≤ 3 words), a mission (one sentence: what someone can do once it ships) and its `Depends on` (features of this plan that must ship first, or `none`).

**Fewer than 3 features** — ask once (`header: "Size"`), the fact first (a plan exists to order three or more features, this cut has {N}): one spec for the whole work (Recommended — one or two features fit a single spec, without a plan to keep in step: go §3 with what was said here), or keep the plan.

**Dependency check** — on the draft and on every revision, before each presentation: a cycle, or a dependency on a name outside the plan, blocks the save — name the rows and ask for the correction. A row depending on a row below it → reorder the table, and say so.

## 4. Name check

Propose the epic name: kebab-case, lowercase, ≤ 3 words. Refuse, with the reason, a category prefix (`backend/…` — an epic sits at the top of `.ai/features/`), a name starting with `audit-` (it marks audit features), or a name equal to a feature of its own plan. Folders are never overwritten — each collision is one question (`header: "Name"`), **Rename** or **Abort** (nothing written): `.ai/features/{epic}/` existing when this run did not open it as an existing epic and it is not the umbrella's stub (`STUB.md` with `umbrella:`) this work started from — the plan then keeps that folder's name, by which the hub finds the slice; `.ai/features/{feature}/` existing for a feature of the plan and holding no stub or SPEC with `epic: {epic}`. Run these checks before every presentation.

## 5. Approval — the plan stop

```
Epic: {name}

Vision
  {1–2 sentences}
Actors
  - {actor} — {what they do}
Boundaries
  In:  {bullets}
  Out: {bullets, each with its reason}
Shared parts
  - {part} — {rule}; used by {features}
Features ({N}, in dependency order)
  1. {feature} — {mission} (depends on: {features | none})
```

On a new plan, a `Branch:` line too (`{plugin}/_shared/git-conventions.md` § Feature branch). Ask whether it looks right, or what to add, remove, rename or reorder. Apply changes and present again until the user explicitly approves. On a resume or revision, add what the save does to each folder: stubs written or rewritten, stubs deleted because their feature left the plan, features with a SPEC left untouched — and, on a contract revision, the features sent back to their spec, named one by one: a closed one reopens. Under `decide`: present it and save.

## 6. Save

`{plugin}/_shared/active-feature.md` first (a pointer on a feature step 4 removes counts as broken). Then, in order:

0. The branch the approval confirmed: `git switch -c {name}`. The plan's features are built on it.
1. `mkdir -p .ai/features/{epic}/` and write `EPIC.md` per `epic-template.md` (beside this file): `status: approved`, `version: 1.0` — a revision the saved `version` plus 0.1, a resume the draft's own. The `## Features` table stays parseable: the four fixed columns, exact feature names, `none` for no dependency, no `|` inside a mission. A plan cut from an umbrella's stub, or revised because the contract moved, also carries `umbrella: {name}`, the stub's `umbrella-home` and `umbrella-version` = the umbrella's `version` as read now: from then on `EPIC.md` holds the contract version of the slice (the stub beside it stays as seeded), and only this save raises it.
2. Each feature, in table order: a folder holding `SPEC.md` is left untouched (check right before writing). Otherwise `mkdir -p .ai/features/{feature}/` and write (or rewrite) its `STUB.md` with the sections of `stub-example.md` (beside this file), changed as follows: frontmatter `epic: {epic}`, `epic-version: {version}`, `feature: {feature}`, `status: stub` (no `project` key); no `Owns` section; `Depends on` lists the features of this plan the row needs, or none; Inherited Context points to `.ai/features/{epic}/EPIC.md` and sums up what the feature inherits (vision, actors, boundaries, the shared parts it uses); the notes say the plan is settled and a decision crossing the epic's boundaries or taking over another row is tagged `[EPIC-DRIFT]`.
   **Contract revision** — each feature the approval confirmed as touched that holds a `SPEC.md`, closed or not: set `status: draft` and `completed: false` in its frontmatter, nothing else in the file (`epic-version` too stays: its spec interview raises it once the change is absorbed) — its approval no longer holds. `flow.py step` then answers `spec` for it and `/sdd:status` lists it as open, so no later session has to remember it: §7 takes it in table order. What changed for each one goes under the plan's `## Open Questions`, as `{the change} → the spec of {feature}`.
3. Each feature that left the plan: no `SPEC.md` (checked right before) → `rm` its `STUB.md`, then `rmdir` the folder (fails harmlessly when files remain). With a SPEC → untouched, named in the report.
4. `.ai/.current-feature` = the first feature of the table whose SPEC is not `completed: true` (unless the active-feature answer was "Leave it").
5. Terms per `{plugin}/_shared/memory.md`: `python3 {plugin}/scripts/memory.py init .`, one `### {Term}` per term in its area file, then `python3 {plugin}/scripts/memory.py index .ai/memory`.
6. Commit when the project is a git repository and git does not ignore `.ai/features` (`git check-ignore -q .ai/features` fails): `git add` then `git commit -m "chore({epic}): plan the epic" -- {paths}`, in the project's shape (`git-conventions.md` § Commit messages) — `EPIC.md`, the stubs written, the SPECs sent back, the deleted stubs git tracks. Otherwise one line saying why nothing is committed.

## 7. Feature by feature

Report the plan saved (go §6 shape, briefly), then take the first open feature of the table, in order: go §3 from its stub, or on the SPEC a contract revision sent back (`stub-priming.md`) — its spec approval is a stop —, then go §4 until it closes (go §7). Then the next open feature, until every feature of the plan is closed or the user stops. A feature whose `Depends on` is not closed yet waits: take the next one that can start, or stop and say what blocks the rest.
