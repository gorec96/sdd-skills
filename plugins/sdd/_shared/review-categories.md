# Finding categories

The six categories an `F-N` can carry, and what each one flags. One table, three readers: the reviewer scans with it (`agents/reviewer.md` §4), the `sdd:scanner` agents get it pasted into their prompt, and the developer runs it over its own diff before committing a task (`agents/developer.md` §3, self-review) — the same bar on both sides of the loop, so what the developer can see in its own diff never costs a review round.

| Category | What to flag |
|---|---|
| `bug` | Logic errors, race conditions, off-by-one, broken edge cases, incorrect error handling. Work that grows with the data where the task needs it bounded (a query per row, a full load or scan the data size makes slow). A change that breaks what is already in production: records in the old shape, a caller or client still sending the old field, a migration that fails on existing rows. A test that proves nothing (§ Tests that prove nothing). |
| `convention` | Violation of `CLAUDE.md` rules or established codebase patterns. A comment the diff left untrue. A workflow reference the diff adds — `REQ-N`, `Task NN`, `F-N`, `B-N`, a feature cited as a source — in code, comments or test names (migrations exempt: they are historical records); the ones already in untouched lines are not findings. |
| `security` | Unvalidated input, exposed secrets, unsafe defaults, injection vectors, missing authz. |
| `dup` | (a) **5+ contiguous lines** identical (whitespace ignored) in 2+ locations; (b) **3+ repetitions** of a structurally similar block; (c) **logic flow duplicated** across files; (d) a new helper, type, constant, component or i18n key where an equivalent already exists. |
| `dead` | Unused exports — an `export` nothing outside its file imports included, public API aside —, unreachable branches, never-called helpers, leftover scaffolding, and whatever this diff left without callers. |
| `simplify` | Wrapper-of-wrapper, single-use indirection, verbose code with idiomatic equivalent, premature/speculative abstraction (YAGNI) with no present caller in this diff. |

Skip generic observations: "consider adding tests", "could be more performant", "documentation could be improved", "consider refactoring this module". They cost a verification pass and never survive it. A cost or a break you can pin — this line, this input or data size, this result — is not generic: it is a `bug`.

## Weakened tests

A test that existed at `base` and the diff made weaker: an assertion loosened, expected values rewritten to match the new result, snapshots regenerated in bulk, a tolerance or timeout raised, a `skip`/`only` added, the test deleted (`{flow} scope` names deleted files on its `deleted:` line). Compare each touched test with its `base` version (`git show {base}:path`). It is justified only by a `REQ-N` or AC that changes the expected behavior, an agreed `## Notes from implementation` entry recording the change, or the code it tested removed by the same task. Otherwise → `must-fix` · `bug`, `File:` the line at `base` (`path:line`) when the test is gone, its current line otherwise; the **Why** line names what the test no longer proves. A test made stronger, moved or renamed with its assertions intact is not weakened.

## Tests that prove nothing

A test the diff added for an acceptance criterion that would still pass if the behavior broke: it asserts only that something was returned or did not throw, it compares the result with a value computed by the code under test, it mocks the very unit it claims to test, or its assertion does not reach what the criterion states (the criterion says sorted, the test checks the count). The check: name the smallest change to the code that breaks the criterion — a condition inverted, a write dropped, the old value returned — and read whether an assertion of the test fails on it. None does → `should-fix` · `bug`, `File:` the test, the **Issue** naming that change, the **Change** the assertion that would catch it. A criterion with such a test is satisfied but untested.

## Before the developer commits a diff

The actions that keep `dead`, `dup` and `convention` findings from reaching the reviewer:

- What the diff left without callers is deleted; a new export has an importer outside its file (public API the task names aside).
- A new helper, type, constant, component or i18n key is added only after a `grep` found no equivalent.
- Every comment on a line or symbol you touched is still true. A symbol renamed, removed or changed in behavior — or added beside siblings a comment elsewhere lists (guards, middleware, steps) → `grep -rn` the old name, or the siblings', across the repo — docs included, `.ai/` and migrations excluded (history) — and fix every stale hit.
- A new comment, beyond what `CLAUDE.md` mandates, says only what the code can't — an invariant, a constraint, a trap — about the code it sits on: no list of callers or of other files' order, no history (the commit carries it).
- No workflow reference added (the `convention` row): state the rule in words; the trace lives in the task file and the commit.
- No test that existed before the task is weakened, skipped or deleted to get green (§ Weakened tests): fix the code, or record the agreed change in the task notes.
- Every test you added for a criterion fails when that behavior breaks (§ Tests that prove nothing): test first showed it failing for the criterion's reason.

**Anchor**: a `convention` or `simplify` finding cites the existing file that is the target pattern (`see pattern in src/foo.ts:18`); without one it is dropped. A workflow reference and an untrue comment need none — the row above is their anchor.
