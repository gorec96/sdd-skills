# Satellite repos — a task implemented in another repository

A feature lives in one project, `{root}`, but some of its tasks can have their code in a sibling repository: the n8n agent a new endpoint calls, or the public form of a portal that consumes the API this feature changes. When that repository has **no feature of its own** — its requirements are `REQ-N` of this SPEC, and it is built, reviewed and closed with this feature — it is a **satellite**: every `.ai/` artifact stays in `{root}`, while the code, its gates and its commits happen in the satellite. A repository that needs a SPEC of its own (its own discovery, review and `completed:`) is not a satellite but a slice of work across projects (`references/go/umbrella.md`).

## The marker

A satellite task carries one line in its `## Context`, right after `**Satisfies**`:

```
**Repo**: ../careers-site
```

- The path is **relative to `{root}`**, never absolute: the same checkout layout then works on every machine, while `/home/…` breaks on the next one.
- **One task, one repo.** A task whose code spans `{root}` and a satellite is two tasks. The other way round there is no limit: a satellite hosts as many tasks as its `REQ-N` need, cut by the planner's breakdown like any other, AC cap included.
- `{REPO}` below is `{root}` joined with that path, normalized to absolute. The labels `**Repo**` and `**Repo commit**` stay English, like `**Satisfies**`.

## Planner

- Write the marker when a task's code lives outside `{root}`. Confirm the path exists (`ls {REPO}`); if it doesn't, ask the user where the repository is — never guess one.
- The codebase mapping (`agents/planner.md` §6) maps the satellite like any other layer: `{REPO}/CLAUDE.md` and 1–2 files there.
- The task's `ARCHITECTURE.md` section opens with the same `**Repo**:` line, and its file paths are relative to `{REPO}`.

## Developer

- `{REPO}` missing → stop: `"Task NN lives in {path}, which isn't on this machine — clone it there or fix the **Repo** line."` (a safety gate under `Mode: decide` too).
- Code, conventions (`{REPO}/CLAUDE.md`, nested ones included), tests and gate commands all run in `{REPO}` (`cd {REPO} && …`). `.ai/` stays in `{root}`: progress.txt, the task file, the backlog.
- **Commit** (once every check is green): the code first, in `{REPO}` (`git -C {REPO}`, on the branch it is on — name it in the closing message), with the task's message in that repository's shape (`git-conventions.md` § Commit messages). Then append to the task's `## Notes from implementation` the line the reviewer scopes from, and commit `{root}` as usual:

  ```
  - **Repo commit**: `{short-sha}` in `{path}` — Developer, YYYY-MM-DD.
  ```

- **Fix mode**, for a finding whose `File` sits under `{path}/`: the same — the fix is committed in `{REPO}`, and its `**Repo commit**` line goes into the satellite task's notes.
- No commit in `{REPO}` (it is not a git repository) → no line; the reviewer then reads the satellite's uncommitted changes instead.

## Reviewer

- **Scope** — for every satellite task, add the files of each `**Repo commit**` in its notes (`git -C {REPO} show --name-only --format= {sha}`); a satellite task that records none contributes `git -C {REPO} diff --name-only HEAD`, its uncommitted work. These files enter the scope as `{path}/file`, relative to `{root}`, and findings cite them that way — the developer resolves them from there. Announce them apart: `"+ 3 files in ../careers-site (2 commits)"`. The satellite share counts toward the scope cascade: a `{root}` source left empty by the artifact filter is still a usable scope when the satellite share isn't — no fall-through and no ask, since a feature whose only code sits in a satellite is exactly that case.
- **`DRAFT` pass** — only the `**Repo commit**` lines added since `head:` (`git -C {root} diff {head} -- .ai/features/{feature}/tasks/`), plus the files of the `[ADDRESSED]` findings, exactly as for `{root}`.
- **Gates** (`agents/reviewer.md` §3c) — also run, in `{REPO}`, the gate commands its current `CLAUDE.md` names (`base` is a commit of `{root}`, not of `{REPO}`), its test suite included.
