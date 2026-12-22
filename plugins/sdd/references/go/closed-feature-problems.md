# Problems reported on a closed feature

**Consult this file when**: go §2 — a closed feature is named with problems found using it (it does not do what its spec says, another review's findings) and nothing new to build.

No spec, no plan. `{flow} step --reported` prints a review whose job names `.ai/.runs/{feature}/reported.md`: write the problems there in the user's words (a file they name: its content), then launch it (go §5). `step: record` → another project's feature, nothing to review here: `from-record.md`. `reported: ignored` otherwise → the feature is not closed: go §3 on it. The reviewer checks those problems alone.

- `feature reopened` → `.ai/.current-feature` moves to it (`{plugin}/_shared/active-feature.md`), the branch `{plugin}/_shared/git-conventions.md` § Feature branch calls for (on a long-lived branch `{flow} step` says `branch` until it exists), then go §4: fixes, review, close.
- None holds → the report (go §6), delete `.ai/.runs/{feature}/`, stop.
- A problem listed as `needs the spec` changes what the feature must do: report it with the others, and that `/sdd:go {feature} {the change}` takes it to the spec.
