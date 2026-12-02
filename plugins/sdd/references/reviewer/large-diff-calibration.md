# Reading order on large diffs

**Consult this file when**: the review scope of `reviewer.md` §2 exceeds **30 files** (the filtered list, not raw `git diff --name-only | wc -l`). At or under 30, read the whole scope in any order and skip this file. A scope above ~150 files never reaches this file — `reviewer.md` §2 switches to a fallback source instead.

Every file in scope is reviewed in this pass — nothing is deferred to a later run, nothing is left for the user to remember. The order below only decides where attention goes first and how deep each file is read.

## Priority order within scope

1. **New files** — `git diff --diff-filter=A --name-only <base>...HEAD`.
2. **Security / persistence / auth surface** — paths matching `auth|security|migration|seed|password|token|secret|credential|session` (extend the regex if the project uses other conventions; cite the addition).
3. **Largest deltas** — `git diff --stat <base>...HEAD | sort -k3 -nr` (top by line count).
4. **Everything else** — remaining files in path order.

Tiers 1–3 are read as whole files. Tier 4 is read as diff hunks (`git diff <base>...HEAD -- <file>`), opening the whole file only when a hunk needs its surroundings to be judged.
