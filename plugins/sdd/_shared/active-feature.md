# Moving the active feature

**Consult this file when**: go is about to point a project's `.ai/.current-feature` at another feature: before a new feature's first file (spec save, audit launch, epic save), before the fixes of a closed feature that reported problems reopened (go §3d), and before seeding an umbrella's stubs in each target project (`references/go/umbrella.md`); nothing copies it.

## No question

Write the new name without asking when the pointer is:

- missing or empty;
- broken: it names a folder that doesn't exist under `.ai/features/`;
- on a closed feature: its `SPEC.md` has `completed: true`. A feature whose `{flow} step` says `close` — the review approved it, go's close (commit, report, backlog question) has not run — is work still open: the question below, or the next section when go runs under `decide`;
- already on the feature being written.

## A close still owed, go under `decide`: close it first

Only go, only in `decide` mode, only when the pointer is on a feature the review approved and go has not closed (its `{flow} step` says `close`). No question: the recommended answer below would park that close with nobody there to point back. Before the new work's first file, run `{plugin}/references/go/closing.md` on **that** feature — `{flow}` with its name, and every message naming it: the user launched go for something else. Its integration question is still asked, as under any `decide` run. Its last line means "come back here", not "the epic's next feature". `close failed` → the run ends there, nothing of the new work written. Once it is closed the pointer is on a closed feature: write the new name, and list the close under Decisions as taken alone.

Seeding a stub in another project, go never closes that project's feature first: it asks, as below.

## One question otherwise

The pointer is on work still open — a SPEC not closed, a stub, a draft, an epic plan. Ask once via `AskUserQuestion`, **before the run writes its first file**, so an abort leaves nothing behind:

- **Fact first**: name the feature the pointer is on and that its work is not closed yet. `/sdd:status` and a `/sdd:go` with no argument follow the pointer, so moving it parks that work until someone points back.
- `header`: `"Repoint"`
- Options:
  - `label: "Repoint (Recommended)"` — the new feature becomes the active one; the other keeps its files and is resumed with `/sdd:go {feature}` or by repointing.
  - `label: "Leave it"` — the files are written, the pointer stays on the open work; the new feature is reached by naming it in the next command (`/sdd:go {feature}`).
  - `label: "Abort"` — nothing is written; the run ends.

Record the answer and execute it at save without asking again.
