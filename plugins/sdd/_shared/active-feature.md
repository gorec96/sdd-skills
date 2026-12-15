# Moving the active feature

**Consult this file when**: go is about to point a project's `.ai/.current-feature` at another feature: before a new feature's first file (spec save, audit launch, epic save), before the fixes of a closed feature that reported problems reopened (go §3d), and before seeding an umbrella's stubs in each target project (`references/go/umbrella.md`); nothing copies it.

## No question

Write the new name without asking when the pointer is:

- missing or empty;
- broken: it names a folder that doesn't exist under `.ai/features/`;
- on a closed feature: its `SPEC.md` has `completed: true`. A feature whose `{flow} step` says `close` — the review approved it, go's close (commit, report, backlog question) has not run — is work still open: the question below;
- already on the feature being written.

## One question otherwise

The pointer is on work still open — a SPEC not closed, a stub, a draft, an epic plan. Ask once via `AskUserQuestion`, **before the run writes its first file**, so an abort leaves nothing behind:

- **Fact first**: name the feature the pointer is on and that its work is not closed yet. `/sdd:status` and a `/sdd:go` with no argument follow the pointer, so moving it parks that work until someone points back.
- `header`: `"Repoint"`
- Options:
  - `label: "Repoint (Recommended)"` — the new feature becomes the active one; the other keeps its files and is resumed with `/sdd:go {feature}` or by repointing.
  - `label: "Leave it"` — the files are written, the pointer stays on the open work; the new feature is reached by naming it in the next command (`/sdd:go {feature}`).
  - `label: "Abort"` — nothing is written; the run ends.

Record the answer and execute it at save without asking again.
