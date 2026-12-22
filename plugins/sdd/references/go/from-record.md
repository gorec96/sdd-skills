# A change that starts from a record

**Consult this file when**: go §2 names a feature whose folder holds only `RECORD.md` (`{flow} step` says `record`), or `spec.md` §1 finds a record the request touches. A record is this project's part of a feature specified in another one: never a feature to specify or finish here.

## 1. Say where it comes from

Read the record. Before any question, tell the user in plain words which project the feature comes from and what this project must guarantee for it: its requirements and its side of each exchange. `{flow} step` (`{feature}`: the record's) prints `from: {name} · …`:

- `open` — the spec there is being changed: say so. A change to an exchange goes on with it (§3).
- Named alone, nothing to change, `open` or not → add that describing a change to it is the next step (`open`: and that `/sdd:go {feature}` in `{name}` takes the open spec up again), and stop: no agent, no spec, `.ai/.current-feature` untouched.

## 2. Local or exchange

- **Local** — what the projects exchange stays as it is, a bug of this project's code included.
- **Exchange** — who calls whom, what data passes, when, or what happens on failure changes, or a requirement decided there: the original spec decides. A request with both is an exchange: everything goes through that spec.

In doubt → one question.

**Local** → a new feature here (`spec.md`; a bug: `bug-intake.md` first), with a name of its own. Its SPEC's frontmatter names the record: `record: {the record's feature}` (two records → `a, b`). What the record requires and exchanges is a constraint of the new spec, never a requirement to restate; it has no requirement for another project. Its close adds the line under the record's `## Local changes`.

## 3. Reopening the original spec

The `from:` line says where it is:

- `not found on this computer` → say so: only a local change can be made from here, and the exchange stays as it is. Offer that; the user gives the folder instead → `python3 {plugin}/scripts/projects.py add {folder} --name {name}`, then `{flow} step` again.
- `ambiguous — a | b` → ask which folder, then the same command.
- `no spec on the branch checked out there` → say which branch that is, that the one holding the spec has to be checked out there, and stop.
- a folder, `closed` or `open` → same session: `{root}` is that folder from here on, `{feature}` the same name, `--home {this project's folder}` on each `step`. `closed` → `spec.md` on it, updating its SPEC with the change the user asked for (this project is one we follow: it was built from there); `open` → go §4.

Before the first write there, `{plugin}/_shared/active-feature.md` applies to that project's pointer. A new branch there (`{plugin}/_shared/git-conventions.md` § Feature branch) is created with `{flow} branch . {name}`, never `git switch`. `branch: stop — uncommitted changes` → before anything moves, ask as `{plugin}/references/go/across-projects.md` says for `uncommitted changes`.
