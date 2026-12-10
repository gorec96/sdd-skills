# Feature origin — umbrella slices and epic features

**Consult this file when**: `.ai/features/{feature_name}/` holds `STUB.md` or `EPIC.md`, or its `SPEC.md` carries `umbrella:` or `epic:` — read before the Spec strategy question, since its Restart deletes the SPEC.

## An epic folder is not a feature

`EPIC.md` in the folder → stop the spec at once, before any question and without writing a file, and follow `epic.md` (beside this file) instead: its existing-epic path revises the plan or builds its next open feature, each feature specified on its own folder. The planner and the developer need no rule: with no SPEC, go never launches them on it.

## Which origin

The frontmatter of the STUB (or of the SPEC, on Update and Restart) picks the branch: `umbrella:` → **Umbrella branch**, `epic:` → **Epic branch**. Both keys → stop and ask which origin holds, one `AskUserQuestion` (`header: "Origin"`): the feature follows that plan's settled context and keeps only that key; the other link is dropped from the SPEC.

## Umbrella branch — a slice of work across projects

Read the STUB — its Inherited Context and this project's slice of the Integration Contract — and, when reachable, the umbrella: `.ai/features/{umbrella}/UMBRELLA.md` under the folder its `umbrella-home` names, relative to this project (a stub without the key: the absolute path in its Inherited Context). Treat the umbrella's vision, personas, boundaries, cross-cutting concerns and **Integration Contract** as settled; focus the interview on how *this* project fulfills its side of the contract.

**Contract drift**: if during the interview a decision contradicts the source, record it in Open Questions tagged `[CONTRACT-DRIFT]` — it breaks the umbrella's Integration Contract and affects the *other* project too. At save (`spec.md` §5) say that `/sdd:go {name}` revises the umbrella (`umbrella.md` §4a); never silently rewrite the umbrella from the interview.

## Epic branch — a feature of a plan written by go's large-work planning

Read the STUB and the plan at `.ai/features/{epic}/EPIC.md`, in this same project. Treat the epic's vision, actors, boundaries, shared parts and its cut into features as settled; focus the interview on this feature's row of the plan. `EPIC.md` missing → go on with the STUB alone and say so in one line. `EPIC.md` carrying `umbrella:` → the plan is the slice of an umbrella: read its `UMBRELLA.md` too (found as in § At save) and treat its Integration Contract as settled, with the Umbrella branch's contract-drift rule.

**Sent back by the plan**: a SPEC with `status: draft` that the plan's `## Open Questions` names (`{the change} → the spec of {feature}`) is no interrupted interview — a contract revision of the plan sent it back (`epic.md` §6). It is an Update without the Spec strategy question: start from the lines of the plan's Open Questions that name this feature, and reopen the interview only there.

**Epic drift**: a decision that contradicts the epic's boundaries — it brings in what the plan excludes, or takes over another feature's row — goes in Open Questions tagged `[EPIC-DRIFT]`. At save (`spec.md` §5) suggest `/sdd:go {epic}` to revise the plan (`epic.md`); never edit `EPIC.md` from the interview.

## Both branches

Announce once: `"Picking up {feature} from {origin} — I have the settled context. I'll focus on this feature's specifics."`

## At save

Carry the origin into the SPEC frontmatter:

- **Umbrella**: `umbrella: {name}`, `umbrella-version` (the contract version this SPEC builds on — `/sdd:status` flags it once the umbrella moves past it), the STUB's `umbrella-home` as it is, plus its cross-project dependency if present: `umbrella-depends-on: {project}/{feature}`. Updating a SPEC that has `umbrella:`: re-read `UMBRELLA.md` (under `umbrella-home`; without the key, under the nearest parent folder whose `.ai/projects.yml` registers this project), absorb what changed and set `umbrella-version` to its `version`.
- **Epic**: `epic: {name}` and `epic-version` = the `version` of `EPIC.md` as read now, even when the STUB names an older one. Updating a SPEC that has `epic:`: re-read `EPIC.md`, absorb what changed and set `epic-version` to its `version`; `EPIC.md` gone → keep `epic-version` as it is and say so in one line. Under a plan that carries `umbrella:` the SPEC takes no `umbrella:` keys: the contract version is the plan's (`epic.md` §6).
- **Restart from scratch**: before deleting the SPEC, note its origin keys (`umbrella`, `umbrella-version`, `umbrella-home`, `umbrella-depends-on`, `epic`, `epic-version`) and its `kind`. The new interview runs its branch as from a STUB, and the new SPEC carries them, versions re-read as above, `kind` per `{plugin}/_shared/git-conventions.md` § Kind of work.

Delete `STUB.md` once `SPEC.md` exists — the SPEC supersedes it; `UMBRELLA.md` or the project's `EPIC.md` stays as the durable record of the plan.
