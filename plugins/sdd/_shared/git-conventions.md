# Git conventions — branch names and commit messages

**Consult this file when**: go is about to save a new feature's first SPEC (`references/go/spec.md`) or the auditor has written one (go §3b), go checks the base branch at the close (`references/go/closing.md` §3), `{flow} step` says `step: branch` for another project (`across-projects.md`), or any agent writes a commit message. The project's way wins; the defaults below are for a project that has none.

## Long-lived branches

The one `git symbolic-ref --short refs/remotes/origin/HEAD` names (without `origin/`), plus whichever of `main`, `master`, `develop`, `dev` exist. A feature branch's **base** is the long-lived branch it forked from: the one with the fewest commits in `git rev-list --count {long-lived}..HEAD`.

## Finding the project's way

In this order, the first that settles it wins:

1. **Stated** — `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING*`, a commitlint config (`commitlint.config.*`, `.commitlintrc*`, `commitlint` in `package.json`), a `commit-msg` hook (`.husky/commit-msg`, `.githooks/`), `.gitmessage`.
2. **History** — branch names: `git branch -a --format='%(refname:short)'` and the merge subjects, which outlive deleted branches (`git log --merges --format=%s -50`: `Merge branch 'feature/x'`, `Merge pull request #12 from owner/feature/x`). Commit messages: `git log --no-merges --format=%s -20`. A shape counts only when at least 3 branch names, or 5 commit subjects and more than half of the 20, share it: prefix and separator, a ticket id (`ABC-123`), the type words, scope or not, case, emoji, language.
3. **None** — fewer than that, or no shared shape: the defaults.

A commit on a branch that already holds a commit of this feature copies that commit's shape: one feature, one shape.

## Kind of work

SPEC.md's `kind:` (`grep -m1 '^kind:'`) is `feature`, `bug` or `audit`; missing → `feature`. Its **type** is `fix` for `bug` and `audit`, `feat` for `feature`: a feature branch's default prefix and a task's commit both take it.

Who writes it: go at every spec save — `bug` when `references/go/bug-intake.md` ran in this interview; otherwise `feature` on a save that starts a cycle (a first save, or one that reopens a `completed: true` SPEC); otherwise left as it is (an Update of open work, a Restart, which carries it over). The auditor writes `audit`.

## Feature branch

**When** — on a spec save that starts a cycle (a first save, or one that reopens a `completed: true` SPEC), or a new large-work plan's first save (`references/go/epic.md`: its features are then built on that branch), or a review of reported problems that reopened a closed feature (go §3d) — never on a save inside an open cycle (an Update of open work, a Restart of it, a plan revision): its branch was settled then — in a git repository, when the current branch is long-lived, or when it already holds a closed feature (`git diff --name-only {base}...HEAD -- .ai/features/` touches a folder whose `SPEC.md` has `completed: true`, the one being reopened included: a feature left open as a pull request or as it is). Otherwise — a branch of the user's own, detached HEAD, no git — the work stays where it is, and nothing is said.

**Name** — the project's shape, with the prefix it uses for that kind of work (a bug's, a feature's), the feature's (or the plan's) slug in it. Default: `{type}/{slug}`, the type of § Kind of work (a plan's: `feat`); a category prefix joins with a dash (`backend/user-auth` → `feat/backend-user-auth`). A part go cannot know (a ticket id) is asked in the same place. A name already taken gets `-2`, `-3`; a branch named like the prefix itself (`feat`) blocks `feat/…`: join with a dash (`feat-{slug}`).

**Where it is asked** — a line of the draft (the spec's or the plan's), as the feature name: `Branch: {name}, new, from {current branch}`, the approval confirms it and the user may rename it or say no. An audit's branch is created once the auditor has written the SPEC, named after its feature, and said in the next report. A feature reopened by reported problems gets its branch before the first fix, type `fix`, said in the next report.

**Creating it** — `git switch -c {name}` right before the first file is written: uncommitted work comes along, `base:` (`git rev-parse HEAD`) is the same commit.

**In another project** (a task whose code lives there) — before the first task there, through `{flow} branch` alone, never a `git switch` of yours: uncommitted changes there never come along. The name takes **that** project's way (§ Finding the project's way, read in its folder), never `{root}`'s. A branch of that name already there is the feature's: reused, never `-2` — except, for a reopened feature, the branch its close concluded once merged: a new name. Branch and starting commit are kept in the feature's `projects.txt`, not in `base:`.

## Commit messages

Every commit's instructions give its default message, in Conventional Commits; a task's `{type}` is § Kind of work's. A project with no shape of its own gets that default word for word, never a paraphrase. Otherwise the default is rewritten in the project's shape: its type, the feature as scope, the subject in the shape's language; a ticket id comes from the branch name, and with none in it is left out. Which shape a commit takes, the project's or the default, is no decision: it is never listed under Decisions.

A satellite repository (`satellite-repos.md`) follows its own history, not `{root}`'s.
