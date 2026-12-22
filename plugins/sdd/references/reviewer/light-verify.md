# Light verification (`Light verification of review pass {P}.`)

**Consult this file when**: the brief's job is `Light verification of review pass {P}.` — review {P} left only nits, the developer fixed them or disputed some, and nothing beyond their files changed since (`flow.py step` checked it before the launch). It replaces `reviewer.md` §1–§5 and the memory of §6: no SPEC or task reads, no live check, no full suite, no project-wide gates.

## 1. Scope

`{flow} scope` prints the delta since `REVIEW.md`'s `head:`, plus the file of every `[ADDRESSED]` or `[DISPUTED]` finding; a `project:` block is another project's (`{plugin}/_shared/satellite-repos.md` § Reviewer). A `full pass:` line, a block that cannot tell, or a file in its `files:` list or a block that no addressed or disputed finding of that project names (something changed after go's step), makes this no light pass: follow `{plugin}/references/reviewer/reverify-pass.md` instead, and say why in the Outcome.

## 2. Each fix, each dispute

Read `{root}/CLAUDE.md`, the scope files and their diff since `head:` (`git -C {root} diff {head} -- {file}`). Then each previous finding by the rules of `{plugin}/references/reviewer/reverify-pass.md` § 4, bullet *The previous findings*: an `[ADDRESSED]` one judged on its **Issue**, a `[DISPUTED]` one settled on its evidence (`[WITHDRAWN]`, or a `**Reply**`).

A fix is new code: hold its diff to `{plugin}/_shared/review-categories.md`. Anything it gets wrong, a nit included, is a new finding, numbered on from the previous maximum.

## 3. Checks of the touched files

Of the gate commands `CLAUDE.md` names (`reviewer.md` §3c), run in `{root}` — and in each other project of the scope, its own — only their forms scoped to files:

- lint and typecheck on the scope files;
- the tests of the scope files, plus the tests of the code that uses them: the files that import or call a changed file (search for its module name), and their tests.

Never the whole test suite, never the live check (`reviewer.md` §3b). A test command that cannot run a single file: lint and typecheck alone, and one line under Not verified saying the tests did not run and why. A red result is a finding as `reviewer.md` §3c says.

## 4. Verdict and closing message

Write `REVIEW.md` as `reverify-pass.md` § 4 reconciles it, then `{flow} verdict` (`reviewer.md` §6), never its memory: the full review before this pass recorded it. The verdict knows this pass was light: whatever stays open — a reopened fix, a confirmed dispute, a new finding — goes back to the fixes and then a full review.

Closing message: `reviewer.md` §7, its Outcome opened with `Light verification {P}:` in place of `Review {P}:`. Verified: each command with the files it ran on.
