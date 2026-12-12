# Recording implementation discoveries

**Consult this file when**: a stop trigger of `developer.md` §4 was resolved with the user, a question was decided under `Mode: decide`, a gap in the code was settled from the SPEC, or a self-review item is being carried forward as a known limitation. The conversation is not an artifact — what was agreed goes into the task file so the reviewer and later tasks inherit it.

## What to record

| Discovery | Record |
|---|---|
| A `REQ-N` is wrong, incomplete, or internally inconsistent (trigger 7) | **yes** |
| An edge case implies behaviour `SPEC.md` does not cover (trigger 3) | **yes** |
| A gap in the code the SPEC settles, handled without a question (`developer.md` §4) | **yes** — as `**From code**`, never as a new row of `## Edge Cases`: the reviewer judges it against the `REQ-N` it cites |
| A design choice with downstream impact was settled — API shape, DB schema, error contract, new public interface (trigger 5) — or a new external dependency was taken on (trigger 4) | **yes** |
| A self-review item carried forward as a **known limitation** (`developer.md` §3, self-review) | **yes** |
| A test still red after 3 different fixes (trigger 8), once the user decided how to go on | **yes** — the attempts and what each showed, so the next run starts from them |
| A flaky test with no cause found, deleted on the user's yes (trigger 9) | **yes** — the attempts and the agreement: the note is what lets the reviewer accept the deletion |
| Ambiguous AC resolved by picking one reading; file/helper renamed; task vs `ARCHITECTURE.md` contradiction (triggers 1, 2, 6) | **no** — implementation detail, the closing message (`developer.md` §6) is enough |
| A satellite task's commit in its own repository | **yes** — the `**Repo commit**` line of `{plugin}/_shared/satellite-repos.md`, which the reviewer scopes from |
| Work outside this feature's scope ("the logical next step is X") | **no** — a backlog candidate in the closing message; go proposes it at the close and appends it only if the user selects it (`{plugin}/_shared/backlog.md`, YAGNI) |
| Under `Mode: decide`: any question the run answered itself with its `(Recommended)` option — every trigger, triggers 1, 2 and 6 included | **yes** — as `**Autonomous decision**`, never as a `divergence`: nobody agreed to it, so the reviewer must judge it, not exempt it. Every other note of the run, a known limitation included, is signed `Developer, decide mode` too |

**Agreed with the user** — only a choice the user made in answer to your question: go records each answer in the feature's `ANSWERS.md`, and the reviewer exempts a `divergence` only when that file holds the answer that chose it. A choice you made without asking — under `decide`, or because asking seemed unnecessary — is an `**Autonomous decision**`, never a `divergence`.

## How to record

Use `Edit` to append to `.ai/features/{feature}/tasks/NN-{task-name}.md` — create the `## Notes from implementation` section at the end of the file if absent, otherwise add a bullet to the existing one. The section is append-only and the only part of the file the developer touches: the sections the planner owns (Objective, Context, Depends on, Expected Behavior, Acceptance Criteria, Edge Cases) stay byte-identical — they are what the review holds the code to.

```markdown
## Notes from implementation

- **REQ-4 / AC 2 — divergence**: {what the spec assumed} → {what the code does and why}. Agreed with the user, YYYY-MM-DD.
- **From code**: {the case, in behavior words} → {what the code does} (REQ-N, which settles it because {its intent}). Developer, YYYY-MM-DD.
- **Known limitation**: {which AC or edge case is not fully met, and the rationale}. Developer, YYYY-MM-DD.
- **Autonomous decision**: {the question, in plain words} → {the option taken}; not taken: {the other options}. Developer, decide mode, YYYY-MM-DD.
```

An autonomous decision of Fix mode goes in the task file whose code the finding cites; when none does, the feature's last task file.

**Propagation** — if the discovery invalidates an assumption of a task still `TODO`, append one bullet to *that* task file too, prefixed `**Impacts Task MM**`. That task's own load (`developer.md` §2) then picks it up, so the same question is never rediscovered.

Prose language: `.ai/.language`; the bold labels (`REQ-N / AC n — divergence`, `From code`, `Known limitation`, `Impacts Task MM`, `Repo commit`, `Autonomous decision`) stay English (`developer.md` § Language).
