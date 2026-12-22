# Feature origin — a stub or a plan

**Consult this file when**: `.ai/features/{feature_name}/` holds `STUB.md` or `EPIC.md`, or its `SPEC.md` carries `epic:` — read before the Spec strategy question, since its Restart deletes the SPEC.

## An epic folder is not a feature

`EPIC.md` in the folder → stop the spec at once, before any question and without writing a file, and follow `epic.md` (beside this file) instead: its existing-epic path revises the plan or builds its next open feature, each feature specified on its own folder. The planner and the developer need no rule: with no SPEC, go never launches them on it.

## Which origin

`epic:` in the frontmatter of the STUB (or of the SPEC, on Update and Restart) → § A feature of a plan. A STUB without it (an earlier release wrote it) is the starting material of a normal spec: what its text says counts as said by the user and the interview asks only what is missing; the documents it points to are not followed, and none of its frontmatter keys goes into the SPEC.

## A feature of a plan

Read the STUB and the plan at `.ai/features/{epic}/EPIC.md`, in this same project. Treat the epic's vision, actors, boundaries, shared parts and its cut into features as settled; focus the interview on this feature's row of the plan. `EPIC.md` missing → go on with the STUB alone and say so in one line.

**Epic drift**: a decision that contradicts the epic's boundaries — it brings in what the plan excludes, or takes over another feature's row — goes in Open Questions tagged `[EPIC-DRIFT]`. At save (`spec.md` §5) suggest `/sdd:go {epic}` to revise the plan (`epic.md`); never edit `EPIC.md` from the interview.

Announce once: `"Picking up {feature} from {epic} — I have the settled context. I'll focus on this feature's specifics."`

## At save

Carry the origin into the SPEC frontmatter:

- `epic: {name}` and `epic-version` = the `version` of `EPIC.md` as read now, even when the STUB names an older one. Updating a SPEC that has `epic:`: re-read `EPIC.md`, absorb what changed and set `epic-version` to its `version`; `EPIC.md` gone → keep `epic-version` as it is and say so in one line.
- **Restart from scratch**: before deleting the SPEC, note its `epic`, `epic-version` and `kind`. The new interview reads the plan as from a STUB, and the new SPEC carries them, `epic-version` re-read as above, `kind` per `{plugin}/_shared/git-conventions.md` § Kind of work.

Delete `STUB.md` once `SPEC.md` exists — the SPEC supersedes it; the project's `EPIC.md` stays as the durable record of the plan.
