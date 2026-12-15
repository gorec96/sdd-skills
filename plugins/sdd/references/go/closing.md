# Closing a feature

**Consult this file when**: go §7 — `{flow} step` printed `step: close`: the review approved the feature with every task done, at the current commit. Five steps, in order, after §0 when it applies; the agents' run files are read before the fourth one deletes them.

## 0. The umbrella's live check — before the last part closes

A `step: close` that also names an `agent:` (`sdd:integrator`) is the last part of work across projects: every part is closed but this one, so before it closes every part runs together for a live check of the contract between them. Launch it as go §5 says, with the step's `run file:` and `job:`, and relay its questions — whether to reopen the parts that break the contract is one, asked once; then `{flow} step` again: once its run file exists, with every part still on the commit the check ran on, it says `close` alone. Its run file is one of those §1–§3 read: each exchange's outcome goes in the report, each line of its `## Problems` under the part it names, its configuration fixes among the memory lines of §1, and its Not verified lines open §3's question.

**Reopening** — its Decisions open with `reopen: {part} · {feature}, …`: for each part named, the one closing now (`{root}`) last, write that part's lines of `## Problems` to `{its root}/.ai/.runs/{its feature}/reported.md` and launch go §3d's review there (`{flow} step --reported` with `--root {its root} --feature {its feature}`: a feature at its close takes the report too). Every review is back before the loop goes on, with `{root}`; each one's Outcome goes in the report under its part, and §3d's ending gives way to:

- **The part closing now** — `feature reopened`: same pointer, same branch, `{flow} step` goes on with its fixes, review and close. None holds: its close goes on at §1, its run files kept.
- **Another part** — `feature reopened`: its pointer and branch there as §3d says, its fixes taken up once `{root}` is closed, when `step` prints `umbrella: next`. None holds: its `.ai/.runs/{its feature}/` deleted, it stays closed.

When the last part to close gets there again with a part on a new commit, `step` launches the check again. `left closed: …` → nothing reopens: each problem stays in the report and in its last block, among what the user must judge (go §6).

## 1. The report

go §6's report on the whole feature, from the run files of `.ai/.runs/{feature}/` (all of them, not only the latest), opened by the feature's summary — what the whole feature did, for someone who reads it once. Sources only, nothing from memory of this session:

- `SPEC.md` — the `REQ-N` list, minus the ones a task's `## Notes from implementation` superseded (those as the notes settled them).
- The task files' notes — decisions agreed with the user, and the ones taken without them, marked.
- `.ai/BACKLOG.md` — the items whose `**From**` names this feature, and the SPEC's Out of Scope.

```
{feature}: what changes
- {what the user or the product can do now, one line per group of related REQ-N, at most 5}
```

Plain words: no paths, no symbols, no `REQ-N` or task numbers. Never quality adjectives (robust, clean, seamless, comprehensive, solid), how the work went (implemented, reviewed, tested, carefully), or a closing sentence.

Then the memory: `{flow} memory` prints, per area file, every memory line the feature added (`+`) or removed (`-`). These lines enter every later session of anyone on the project, and agents wrote them without a question, so the user sees them before the merge question: a heading in the user's language, then the lines in a code block exactly as printed — untranslated, unsummarized: a quote the plain-words rule allows (§5's commands and addresses are the other), since the user judges the text the agents will read. Show them, never edit them: a line you doubt goes under Not verified, and the merge question that follows keeps its shape. `no memory change` → nothing. `memory not tracked by git` or `memory changes unknown` → the entries the reviewer's run file lists under Decisions.

## 2. Backlog — once

Gather every `## Backlog candidates` bullet of the run files (the interview's `spec.md` included) and, for an audit-born feature, the AUDIT.md findings with `**Status**: open`. Drop duplicates, what this feature already did, and every candidate already in `.ai/BACKLOG.md` with this feature in its `**From**` (a close that ran before and failed at step 4). None → skip. Otherwise one `AskUserQuestion` call, `multiSelect`, `header: "Backlog"`, no `(Recommended)`, up to 4 candidates per question and 4 questions per call (past 16, the 16 that weigh most, and say how many were left out); each option's description is the `**What**` that gets saved. The question says nothing enters the backlog without the user's yes.

Append each selected one to `.ai/BACKLOG.md` per `{plugin}/_shared/backlog.md` (create it on the first write): `open`, `**From**: {feature} ({the run that found it}, {date})`, numbered after the highest `B-N`. A selected audit finding also turns its AUDIT.md status into `deferred (B-N)`.

## 3. Merge, pull request, or leave it — the last stop

Skip silently when `git branch --show-current` prints nothing (detached) or a long-lived branch (`{plugin}/_shared/git-conventions.md` § Long-lived branches) — work done straight on `dev` stays on `dev` —, or the project is not a git repository: step 4 commits the close on the current branch. Otherwise `{base}` is the current branch's base, as that section defines it.

Otherwise ask once (`header: "Integrate"`), the summary as the stakes. Each part of work across projects is asked at its own close, before `umbrella: next` leads to the next part (the last part after §0): never put off until every part is built. The question's own text opens with what never ran against the real thing, even when the report above already lists it: each Not verified line of the run files about the feature's own behavior — an exchange with another system tried only against a stand-in, a criterion never tried live —, one sentence each, so the user decides the integration knowing it; they also stand in the report's last block (go §6). A branch that also carries another feature not yet in `{base}` (`git diff --name-only {base}...HEAD -- .ai/features/` touches another feature's folder: it was forked from a branch left as a pull request or as it is) → the question says that feature comes along with a merge or a pull request, and names the pull requests the new one would replace (below):

- `Open a pull request (Recommended)` — offered only when `git remote` lists `origin` and `gh auth status` succeeds; otherwise `Merge into {base}` is the recommended one.
- `Merge into {base}` — locally; nothing is pushed.
- `Leave it as is` — the branch stays as it is.

**Pull requests replaced** — only when `git remote` lists `origin` and `gh auth status` succeeds (otherwise no search: the question says only that the other feature comes along). `git fetch origin`, then for each carried feature the open pull requests that touch its folder: `gh pr list --state open --limit 1000 --json number,url,headRefOid,files`, keeping those whose files include `.ai/features/{other}/`. A merged or closed one is not listed. For each, fetch its head (`git fetch origin pull/{N}/head`) and test `git merge-base --is-ancestor {headRefOid} HEAD`; a fetch or test that fails for any reason counts as not contained. Contained → the question names the pull request (number, URL) and says the new one replaces it: with a pull request it is closed after the new one is open, with `Merge` or `Leave` it is not touched. Not contained → the question says it has commits this branch lacks, so it is not replaced and the two stay separate. Several carried features → every such pull request named.

## 4. Commit the close

`{flow} close {each file outside .ai/ the reviewer's run file lists as touched by memory.py init}` — with `-m "{message}"` first only when the project has a commit shape of its own (`{plugin}/_shared/git-conventions.md` § Commit messages): the default `chore({feature}): close after approved review` rewritten in it; without, the script writes that default — it sets SPEC.md `completed: true`, commits it with the feature's folder, the memory, the backlog and the run recipe, takes `.ai/.current-feature` out of git when it is still tracked (`.ai/.gitignore` keeps it out), and deletes `.ai/.runs/{feature}/`. Run it with the Bash tool's longest timeout (`timeout: 600000`): the commit waits for the project's pre-commit hooks. `close failed` and a non-zero exit — the commit did not go through (a hook refused, a merge in progress, a lock), SPEC.md is back as it was and nothing was deleted: report git's message as it is and stop, no push and no merge; once the cause is fixed `/sdd:go` runs this close again from step 1, and step 2 skips what the backlog already holds. Then `git status --porcelain` must be empty before an integration — anything left is work no agent wrote: list it and let the user commit it.

- **Pull request** — `git push -u origin {branch}`, then `gh pr create --base {base} --head {branch} --title "{feature}: {the summary's first bullet}" --body "{the summary}"`. Give the URL. A push rejected → report it and stop: never force. Then each pull request §3 named as replaced, once the new one exists: fetch its head again (`git fetch origin pull/{N}/head`) and repeat the ancestry test against `HEAD`; contained → `gh pr close {N} --comment "Replaced by {new URL}, which carries both features."`. No longer contained or the check fails → leave it open and say so. The close fails (permissions) → the new pull request stays, and the report asks the user to close the old one by hand, with its link. Only the pull request choice closes anything.
- **Merge** — `git checkout {base}` then `git merge --no-edit {branch}`. A conflict → `git merge --abort`, back to `{branch}`, report the conflicting files. The branch is not deleted: say it still exists.

End with one line: the feature is closed (and merged, or the pull request's URL), then §5 in the same message. A feature of an epic → go on with the next open feature of the plan (`epic.md` §7).

## 5. How to try it — the end of the last message

The user's next question after a close is how to see the feature working, and the report is far above by then. When the project has a run recipe (`.claude/skills/verify/SKILL.md`, the one the reviewer's live check uses), close the last message with a block the user follows without asking, under a heading in their language. Sources: the recipe, `SPEC.md`, the summary of §1. The live check stops what it started, so the app is off unless the user runs it.

1. **Start** — the recipe's Start steps in order, each command in its own code block as the recipe writes it; a fallback the recipe gives for a step goes under that step.
2. **Open** — the recipe's address, then for each line of the summary the page or screen where it shows: its full local address when the SPEC names the route, with an example value the SPEC or its edge-case table gives.
3. **Try** — one bullet per summary line: what to do and what must happen, from the REQ-N and the edge cases. What the report lists under Not verified is named as such, never promised. A page behind a login names the recipe's test user by role, never a password.

Commands and addresses are quoted as they are, the rest in plain words. No recipe (nothing in the project starts an app) → no block.
