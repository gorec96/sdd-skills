# Satellite repos — a task implemented in another repository

A feature lives in one project, `{root}`, but some of its tasks can have their code in a sibling repository: the n8n agent a new endpoint calls, or the public form of a portal that consumes the API this feature changes. Such a repository is a **satellite**: its requirements are `REQ-N` of this SPEC, and it is built, reviewed and closed with this feature — the cycle's `.ai/` artifacts stay in `{root}`, while the code, its gates and its commits happen in the satellite; at the close the satellite gets a record of its part and its memory (`references/go/closing.md` §2b). A project followed by others is none: it gets no task and no file, only a request (`references/go/request-template.md`).

## The marker

A satellite task carries one line in its `## Context`, right after `**Satisfies**`:

```
**Repo**: careers-site
```

- The value is the project's **name**, as `python3 {plugin}/scripts/projects.py --root {root} list` prints it, never a path: every computer keeps that repository elsewhere, and only that script goes from a name to a folder. In the prose of every artifact too, a file there is the project's name plus its path inside that repository (`src/form.js` in `careers-site`).
- **One task, one project.** A task whose code spans two of them is two tasks. The other way round there is no limit: a satellite hosts as many tasks as its `REQ-N` need, cut by the planner's breakdown like any other, AC cap included.
- **Provider first.** A task that uses data produced in another project lists the task producing it in `## Depends on`. Two projects calling each other → the order follows the single tasks, not the projects.
- `{REPO}` below is the folder of that project on this computer (`projects.py --root {root} resolve {name}`). A value that is no listed name is a path relative to `{root}`, written by an earlier plan: it is `{REPO}`, and the plan stands. The label `**Repo**` stays English, like `**Satisfies**`.

## Planner

- Write the marker when a task's code lives outside `{root}`, once `projects.py … resolve {name}` prints its folder. `not listed` → ask the user where the repository is, then `projects.py --root {root} add {folder} --description "{one line}"`; `missing` or `ambiguous` → ask, then `projects.py --root {root} path {name} {folder}`. Never guess a folder.
- The codebase mapping (`agents/planner.md` §6) maps the satellite like any other layer: `{REPO}/CLAUDE.md` and 1–2 files there.
- The task's `ARCHITECTURE.md` section opens with the same `**Repo**:` line, and its file paths are relative to `{REPO}`.

## Developer

- `{REPO}` is the folder on your brief's `Repo:` line; a brief without one → resolve the marker yourself. Not on this machine → stop: `"Task NN lives in {name}, which isn't on this machine — clone it there or fix the **Repo** line."`.
- Code, conventions (`{REPO}/CLAUDE.md`, nested ones and its memory indexes included, read when your session did not load them), tests and gate commands all run in `{REPO}` (`cd {REPO} && …`). `.ai/` stays in `{root}`: progress.txt, the task file, the backlog.
- **Commit** (once every check is green): the code first, in `{REPO}` (`git -C {REPO}`, on the feature's branch go put there — name it in the closing message), with the task's message in that repository's shape (`git-conventions.md` § Commit messages), then commit `{root}` as usual. `{REPO}` not a git repository → no commit there, and the closing message says it.
- **Fix mode**, for findings carrying `**Repo**:` — their `File` paths are relative to `{REPO}`: fix them there, under its conventions and gates (a finding's `**Evidence**` command included), and commit them there; `REVIEW.md` is marked and committed in `{root}`.

## Reviewer

**Read when** `{flow} scope` prints a `project:` line, or a task or a finding carries a `**Repo**:` line. One review covers every project of the feature.

- **Scope** — `{flow} scope` reads each other project itself, from the commit the feature started from there (on a `DRAFT` pass, from the commit the last review saw): every `project: {name} · {REPO}` block is part of the scope, its paths relative to that repository. A block that says why it cannot tell (`no git repository`, `no start recorded`, a commit that does not resolve) → read the files the `### Task NN` sections of ARCHITECTURE.md name for the tasks it lists, and say so in the `**Scope**` line. `not on this computer` → Not verified. These files count as scope in the cascade of `reviewer.md` §2 too: a `{root}` list left empty is still usable when another project's is not.
- **REVIEW.md** — under `**Scope**`, one line per project of the feature, yours included (`this project:` names it): `- {name}: {its files}`. A finding in another project carries `**Repo**: {name}` right above `**File**`, whose paths are relative to that repository; one in `{root}` carries none. The folder `scope` prints is for reading alone: no path of this computer goes in REVIEW.md, the memory or your closing message.
- **Gates** (`reviewer.md` §3c) — run each other project's in its `{REPO}`: those its instructions named at its start commit (`projects.txt` in the feature's folder), read as `reviewer.md` §3c reads them at `base`, plus those the current ones add, its test suite included; without a start commit, the current ones. In REVIEW.md, a `**Gates**:` line with one line under it per project, yours included: its commands and their results. A red one is a finding of that project.
- **Scan** — a `sdd:scanner` group holds one project's files: give it that folder, and its start commit as `base`.
