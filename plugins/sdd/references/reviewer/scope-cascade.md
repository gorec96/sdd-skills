# Scope cascade

**Consult this file when**: `reviewer.md` §2's `{flow} scope` printed `source: none from git`, or a list you judge unusable. The script already tried the two git sources in order — the diff since the SPEC's `base:` (branch diff vs `main`/`master`/`develop` when absent), then the feature-window commits — and rejects one with no file here and no `project:` line, or with over 150 files here, once `.ai/` and paths gone from disk are dropped. Drop the same paths from every source below before counting. **All git commands run against the project: `git -C {root} …`.** This cascade is the only scope source: if nothing below is usable, stop (step 5).

**Usability judgement**: a list is authoritative only when it plausibly maps to the feature. One visibly dominated by work unrelated to the feature (another feature's area, vendored/generated output, a long-lived branch never rebased) is unusable: announce why in one line and take the next source — it falls through whole, file list and all. Rejecting the primary this way leaves:

2. **Fallback A — feature-window commits**: files touched by commits made since the feature started —
   ```
   SINCE=$(git -C {root} log --diff-filter=A --format=%H -1 -- .ai/features/{feature}/SPEC.md)
   git -C {root} log --name-only --pretty=format: ${SINCE}..HEAD | sort -u
   ```
   Skip when SPEC.md has never been committed (`SINCE` empty).
3. **Fallback B — ARCHITECTURE.md**: union of every per-task `Files to modify` + `Files to create`. Heads-up: this captures intent, not actual touches — flag paths that no longer exist.
4. **Fallback C — branch commits**: `git -C {root} log --name-only --pretty=format: <default-branch>..HEAD | sort -u`. Useful when SPEC.md isn't committed and the planner skipped its technical pass (no ARCHITECTURE.md). Same usability rules: over ~150 files, or dominated by unrelated work.
5. **Stop — no usable scope**: every source empty or unusable → write no REVIEW.md and end with the closing message, its Outcome `No usable review scope`, listing the concrete candidates with their filtered counts (e.g. "branch diff vs `main`: 1870 files — unusable", "feature-window commits: 9 files"): go reports it and stops. Only when git itself is unreachable *and* no ARCHITECTURE.md exists, the Outcome is instead:
   > "Cannot determine scope (no git, no ARCHITECTURE.md)."

## Empty cascade

Only when every source came up empty (no usable branch diff, no feature-window commits, no ARCHITECTURE.md file list, no branch commits) and step 5 found genuinely nothing, the Outcome of the closing message (`reviewer.md` §7) is:

```
No changes detected against {default-branch} and no fallback scope available. Nothing to review.
```

An empty branch diff alone is *not* this case — the cascade falls through, and the announcement already names the fallback source used.
