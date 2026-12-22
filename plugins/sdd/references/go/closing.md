# Closing a feature

**Consult this file when**: go §7 — `{flow} step` printed `step: close`: the review approved the feature with every task done, at the current commit. Five steps, in order — with §2b between the second and the third when the step printed a `record:` line —; the agents' run files are read before the fourth one deletes them.

## 1. Gather

Read every run file of `.ai/.runs/{feature}/`, not only the latest, and run `{flow} memory` (the other projects' lines included, under `project: {name}`): step 4 deletes the first and commits what the second prints. Write nothing in chat yet: the report is step 5. Then settle the feature's **summary** — what the whole feature did, for someone who reads it once. Sources only, nothing from memory of this session:

- `SPEC.md` — the `REQ-N` list, minus the ones a task's `## Notes from implementation` superseded (those as the notes settled them).
- The task files' notes — decisions agreed with the user, and the ones taken without them, marked.
- `.ai/BACKLOG.md` — the items whose `**From**` names this feature, and the SPEC's Out of Scope.

```
{feature}: what changes
- {what the user or the product can do now, one line per group of related REQ-N, at most 5}
```

Plain words: no paths, no symbols, no `REQ-N` or task numbers. Never quality adjectives (robust, clean, seamless, comprehensive, solid), how the work went (implemented, reviewed, tested, carefully), or a closing sentence.

## 2. Backlog — once

Gather every `## Backlog candidates` bullet of the run files (the interview's `spec.md` included) and, for an audit-born feature, the AUDIT.md findings with `**Status**: open`. Drop duplicates, what this feature already did, every candidate already in `.ai/BACKLOG.md` with this feature in its `**From**` (a close that ran before and failed at step 4), and every candidate that names a command or a test file already in an open item of `.ai/BACKLOG.md` (the same gate, already recorded). None → skip. Otherwise one `AskUserQuestion` call, `multiSelect`, `header: "Backlog"`, no `(Recommended)`, up to 4 candidates per question and 4 questions per call (past 16, the 16 that weigh most, and say how many were left out); each option's description is the `**What**` that gets saved. The question says nothing enters the backlog without the user's yes.

Append each selected one to `.ai/BACKLOG.md` per `{plugin}/_shared/backlog.md` (create it on the first write): `open`, `**From**: {feature} ({the run that found it}, {date})`, numbered after the highest `B-N`. A selected audit finding also turns its AUDIT.md status into `deferred (B-N)`.

## 2b. The other projects — records and commits

1. Write each `record:` line's file from `record-template.md` (beside this file), in the language the line names. No question: it comes from what is approved. `not on this computer` → `{flow} step` again, after asking where the project is.
2. `{flow} close --others {name}:{path} …` — one `{name}:{path}` for each file outside `.ai/` the reviewer's run file lists under another project as touched by `memory.py init`; `-m "{message}"` first as in §4. It commits each record and that project's memory on the feature's branch there, only those files. Run it with `timeout: 600000`.
3. `close: stop` → nothing further happens there until it is fixed: a missing record or lost `## Local changes` lines → write them; a path of this computer → in every file and line it names, `projects.txt` and REVIEW.md's `project-heads:` included, write the project's name plus the path inside its repository (a `**Repo**:` line: the name; a project not listed yet → `projects.py add` first); then run it again. A commit that did not go through → report git's message and stop: the feature stays open and `/sdd:go` resumes the close here.
4. Keep its lines: each `integrate:` line is a question of §3 and a branch of §4's integrations; a `record:` line saying something stayed local or uncommitted goes in §5's report.

## 3. Merge, pull request, or leave it — the last stop

For this project, skip silently when `git branch --show-current` prints nothing (detached) or a long-lived branch (`{plugin}/_shared/git-conventions.md` § Long-lived branches) — work done straight on `dev` stays on `dev` —, or the project is not a git repository: step 4 commits the close on the current branch. Otherwise `{base}` is the current branch's base, as that section defines it.

Each `integrate:` line of §2b is one more question, asked even when this project's is skipped: its project (or the projects sharing that repository) and branch named in the question's text, the same options, `{base}` the one the line gives, `gh` and `origin` checked in its folder; all in the same `AskUserQuestion` call, four at most per call. A line with `base unknown` (no main branch found there) never names it: its options are `Leave it as is (Recommended)` and `Merge into {branch}` for up to three other branches `git -C {folder} branch` lists (none → no question: left as it is, said in §5), and the chosen one is its `{base}`.

Otherwise ask once (`header: "Integrate"`). The question's own text holds what the user decides on: first whatever **weighs**, as a list, one fact per line (`- `), at most five lines, the heaviest first, never a run of sentences that open alike; then one sentence on what the branch brings. A fact weighs when someone who disagrees with it would hold the merge, or has something to do because of it: an exchange with another system, or a main path of the feature, never tried against the real thing (these come first); a decision an agent took alone that loses or ignores data, shuts someone out, changes what already worked, breaks with another project or fixes the release order. In doubt, it weighs; more than five → the text says how many more weigh, and that they are in the report. Everything else — an error text, a trim, an edge case covered by automated tests alone — stays out of the question, whose last line before the question itself counts it ("{N} minor choices and checks are in the report"), and goes in §5's report. A branch that also carries another feature not yet in `{base}` (`git diff --name-only {base}...HEAD -- .ai/features/` touches another feature's folder: it was forked from a branch left as a pull request or as it is) → the question says that feature comes along with a merge or a pull request, and names the pull requests the new one would replace: read `replaced-prs.md` (beside this file) now, before asking:

The labels below are templates (go §0): write them in the user's language, `(Recommended)` as it is.

- `Open a pull request (Recommended)` — offered only when `git remote` lists `origin` and `gh auth status` succeeds; otherwise `Merge into {base}` is the recommended one.
- `Merge into {base}` — locally; nothing is pushed.
- `Leave it as is` — the branch stays as it is.

## 4. Commit the close

`{flow} close {each file outside .ai/ the reviewer's run file lists as touched by memory.py init} {name}:{path} …` — the last ones §2b's —, with `-m "{message}"` first only when the project has a commit shape of its own (`{plugin}/_shared/git-conventions.md` § Commit messages): the default `chore({feature}): close after approved review` rewritten in it; without, the script writes that default — it sets SPEC.md `completed: true`, adds a local change's line to each record its `record:` names (a `record: … no line added` it prints goes in §5's report), commits it with the feature's folder, those records, the memory, the backlog and the run recipe, takes `.ai/.current-feature` out of git when it is still tracked (`.ai/.gitignore` keeps it out), and deletes `.ai/.runs/{feature}/`. Run it with the Bash tool's longest timeout (`timeout: 600000`): the commit waits for the project's pre-commit hooks. `close failed` and a non-zero exit — the commit did not go through (a hook refused, a merge in progress, a lock), SPEC.md is back as it was and nothing was deleted: report git's message as it is and stop, no push and no merge; once the cause is fixed `/sdd:go` runs this close again from step 1, and step 2 skips what the backlog already holds. Then `git status --porcelain` must be empty before an integration, in each repository being integrated — anything left is work no agent wrote: list it and let the user commit it. Integrate every project as its answer says, the one that provides data before the one that uses it; another project's commands are the ones below, run in its folder with its branch and `{base}`.

- **Pull request** — `git push -u origin {branch}`, then `gh pr create --base {base} --head {branch} --title "{feature}: {the summary's first bullet}" --body "{the summary}"`. Give the URL. Then close the pull requests it replaces: `replaced-prs.md` § After `gh pr create`. A push rejected or a pull request not created → never force, close none of those: §5, its Outcome giving the error as it is, then stop.
- **Merge** — `git checkout {base}` then `git merge --no-edit {branch}`. A conflict → `git merge --abort`, back to `{branch}`, report the conflicting files. The branch is not deleted: say it still exists.

Then §5, always, an integration that failed included: step 4 deleted the run files, so no later run can write it. Its Outcome says the feature is closed (and merged, or the pull request's URL, or what the integration failed on). A feature of an epic → go on with the next open feature of the plan (`epic.md` §7).

## 5. The report — the last message

go §6's report on the whole feature, from what step 1 read, opened by the summary. A feature with other projects also says, one line each: the branch left unmerged in each project that has one, and the order to release the projects in (who provides data before who uses it, from the tasks' `## Depends on` and the SPEC's Exchanges); its last block repeats, one `Judge:` line each, every fact that weighs (§3), those past the question's five included; the others go under **Not verified** (a check) or **Decisions** (a choice), none dropped, checks of one kind on one line. After it, in the same message:

**The memory** — what `{flow} memory` printed: every memory line the feature added (`+`) or removed (`-`). Agents wrote them without a question and every later session reads them: a heading in the user's language, then the lines in a code block exactly as printed — never translated, summarized or edited; a line you doubt goes under Not verified. `no memory change` → nothing. `memory not tracked by git` or `memory changes unknown` → the entries the reviewer's run file lists under Decisions.

**How to try it** — the user's next question after a close is how to see it working: when the project has a run recipe (`.claude/skills/verify/SKILL.md`), always close the message with a block they follow without asking, under a heading in the user's language, from the recipe, `SPEC.md` and the summary (the app is off: the live check stopped what it started):

1. **Start** — the recipe's Start steps in order, each command in its own code block as written; a fallback under its step.
2. **Open** — the recipe's address, then for each summary line the page where it shows: its full local address when the SPEC names the route, with an example value from the SPEC.
3. **Try** — one bullet per summary line: what to do and what must happen. What the report lists under Not verified is named as such, never promised. A page behind a login names the recipe's test user by role, never a password.

Commands and addresses as they are, the rest in plain words. No recipe → no block.
