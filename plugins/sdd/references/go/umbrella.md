# Work across projects

**Consult this file when**: go §1 — the work needs a part of its own in another repository, the argument names an umbrella under `.ai/features/`, or a bare `/sdd:go` while an umbrella is still `status: draft`. It runs in go's own session, in the project the user started from ("here" below: the umbrella lives in it, whether or not it has a part of its own); go §0 has already settled the language (this project's `.ai/.language`) and the plain-words rules.

Act as a senior systems architect. Mission: take a feature that **spans multiple systems** — one that only works if separate projects talk to each other — and turn it into (1) a single **umbrella** record here that owns the shared vision and the **integration contract** between the systems, and (2) one **primed slice** seeded into each target project, which go then builds one after the other from this same session without re-deriving the cross-system design. The cross-project counterpart of `epic.md`, which cuts work inside one project.

## Principles

- **Stay above the implementation line.** Vision, boundaries, and the contract (what crosses the wire, in which direction, who owns each side). No schemas, class names, or endpoints' internals — those belong to each project's spec, written by `/sdd:go` there.
- **The contract is the deliverable.** The one thing no single project's spec can author is the agreement between systems: every exchange, its direction, its producer and consumer, sync vs async, and the failure behavior at the boundary. Get this unambiguous and the per-project work becomes routine.
- **One slice per project.** Decompose by *which system does what*, not by technical layer. Each involved project gets exactly one slice of this umbrella. A repository that needs no spec of its own is no slice: its code is a satellite task of the slice that needs it (`{plugin}/_shared/satellite-repos.md`).
- **Same slug everywhere.** The umbrella and every project slice share one kebab-case name (≤ 3 words). Linking stays trivial: a slice's `umbrella:` equals its `feature:`.
- **Topologically order the slices.** The producer side usually precedes the consumer side; record cross-project `Depends on`.
- **Backward-compatible by design.** Artifacts are additive. A project that never receives a STUB is untouched.
- **Under `decide`**: the interview takes each recommendation, the target projects are the ones the contract names, the plan is shown and saved without waiting, and every choice is listed in the report. The active-feature question of §4d is still asked (go never closes another project's open feature to make room), and so is a collision question with no recommended option (§4b, §4c).

Announce once, in this project's language: `"Capturing the umbrella and seeding STUBs in {language}."` Each part's SPEC is written in its own project's `.ai/.language`.

## 1. Orient

Read only what grounds the conversation:

- `.ai/projects.yml` — the neighbours this project already knows, with their descriptions; it may not exist yet. A repository the work needs and the file lacks → ask where it is, once (never guess a path; `ls` it), and add it at §6.
- `.ai/features/` (here) — existing umbrellas, to detect name collisions later. The user named one, or a bare `/sdd:go` found one in `status: draft` → §4a's Update path (a draft: re-read it, sum up what is settled, ask where to continue).
- For a candidate target project, optionally peek at `{project}/CLAUDE.md` to learn what it is and how it's built — enough to reason about which side of the contract it owns. Stop at `CLAUDE.md` and the glossary.
- **Glossary** — the settled terms of this project (`.ai/memory/`) and of each candidate project (`{ROOT}/.ai/memory/`), read as `{plugin}/_shared/memory.md` § Terms says: headings first, then at most 8 entries that touch the umbrella. They are the contract's vocabulary. When two projects name one thing differently, or one word means different things in each, the contract names both and says which word crosses the boundary. Nothing is written to memory here: each part's spec interview records the terms it settles.

## 2. Vision + integration-contract interview

One question at a time, each with a recommended answer and its rationale. Cover, in order:

1. **Problem & outcome** — what cross-system capability is missing, what "done" looks like end-to-end.
2. **Systems involved** — which projects participate, and the role of each (producer, consumer, both). Reject "all of them" — push for the minimal set.
3. **The integration contract** — the heart. For **each exchange** between two systems, pin down:
   - **What** crosses (the data, event, or call — at the contract level, not the payload schema).
   - **Direction** — which project produces, which consumes.
   - **Trigger & timing** — sync request/response, async event, batch; what initiates it.
   - **Failure behavior** — what each side does on timeout, rejection, or partial data at the boundary.
   - **Ownership** — which project owns the source of truth for that data.
4. **Boundaries** — what is IN scope for this umbrella, what is OUT (one-line rationale per OUT item). Push hard on what is *not* being built.
5. **Personas / actors** — who triggers the end-to-end flow, 1–3 archetypes.
6. **Cross-cutting concerns** — auth/identity across the boundary, idempotency, versioning of the contract, observability of the cross-system flow. Captured once here so each project's spec inherits them.

Use `AskUserQuestion` for discrete or additive choices; plain prose for open-ended discovery (still lead with your recommended framing). Technique: `vision-interview-guide.md` (beside this file); a vague answer: `{plugin}/_shared/vague-answers.md`.

**Contract drafting — draft first, confirm once.** Once points 1–2 are settled, draft and confirm in one pass: an exchange-by-exchange, attribute-by-attribute interview costs up to 5×E round-trips.

- Draft the full Integration Contract table yourself: every exchange, all five attributes, inferred from the target projects' `CLAUDE.md` and the answers so far.
- Present it and collect corrections **in one pass**.
- Spend an `AskUserQuestion` round-trip only on rows you cannot resolve with a confident recommendation, batched up to 4 per call.

**Interrupted interview**: if the user interrupts or parks the run mid-interview, offer to save the settled portion as `.ai/features/{name}/UMBRELLA.md` with `status: draft` (no STUBs are seeded — that only happens at §6). A bare `/sdd:go` here resumes it (§1).

## 3. Decompose into per-project slices

Propose the **umbrella name** (kebab-case, lowercase, **max 3 words** — `return-photo-sync`, `sso-bridge`).

Confirm the **target projects** via `AskUserQuestion` with `multiSelect: true` — options are the projects the interview named (label = project name, `description` = what it is). This is a selector: no `(Recommended)` suffix.

For each selected project, define its slice:

- **Project** — its name in `.ai/projects.yml` (a new one: the repository folder's name); resolve its `{ROOT}` (this folder + its `path`, absolute; this project itself is `.`). **Verify `{ROOT}` exists** (`ls {ROOT}`); if it doesn't, stop and ask whether to fix the path or drop the project from the umbrella — never let a stale entry seed a ghost tree.
- **Mission** — one sentence: what this project builds for the umbrella.
- **Contract side** — which obligations from §2's contract this project owns (produces X / consumes Y / exposes Z).
- **Depends on** — slices in *other* projects that must exist first (e.g. consumer depends on producer's endpoint).
- **Size** — `S` / `M` / `L`; `L` is a warning only: that project's spec covers the slice whole, so split it here into more slices if it must not ship as one.

Order the slices topologically (producers before consumers). Heuristics: `decomposition-guide.md` (beside this file).

**Sanity checks** before presenting:

- Every contract exchange has a producer slice **and** a consumer slice (no dangling side).
- No slice is pure "plumbing" with no user-visible contribution to the end-to-end flow.
- The cross-project dependency graph is a DAG.

## 4. Conflict check

The umbrella slug and the per-project slice (same slug) share the feature name pool. Check, and handle each collision type with its own resolution:

**a. The umbrella exists** — `.ai/features/{name}/UMBRELLA.md` already present here. This is the normal entry point for revising an umbrella (e.g. after a `[CONTRACT-DRIFT]` from a project's spec). Ask via `AskUserQuestion`:

- **Stakes inline**: `"Umbrella '{name}' already exists — this decides whether it gets revised or you pick a new name."`
- `header`: `"Umbrella"`
- Options:
  - `label: "Update this umbrella (Recommended)"`, `description: "Re-read the existing UMBRELLA.md, reopen the interview only on the contract rows that changed, bump its version, and re-seed STUBs into the affected projects. The right path after a [CONTRACT-DRIFT]."`
  - `label: "Rename here"`, `description: "Pick a new kebab-case slug and re-run the conflict check. The existing umbrella stays untouched."`
  - `label: "Abort and inspect"`, `description: "Stop so you can open the existing folder and decide if it's stale or live."`

  The user named the umbrella to revise it → Update, without asking. On **Update**: re-seeding never overwrites a slice that already has a `SPEC.md` — announce those projects, and the ones whose slice was planned as an epic (`EPIC.md` beside the stub), and take each of them in §7 (its spec update, or its plan's revision, absorbs the revised contract).

**b. The folder exists here without UMBRELLA.md** — this project's own stub or SPEC of this umbrella (`umbrella: {name}`): not a conflict. Anything else: collision, the same question minus the Update option.

**c. Target project folder exists** — `{ROOT}/.ai/features/{name}/` present. If it holds this umbrella's own artifacts (a prior `STUB.md` with `umbrella: {name}`, or a SPEC carrying `umbrella: {name}` in the Update case), it's not a conflict — proceed per (a). Otherwise same question as (b), scoped to that project.

**d. Target `.current-feature` points to another feature** — not a folder collision; renaming the umbrella wouldn't resolve it. Apply `{plugin}/_shared/active-feature.md` once per affected project: its question, when it fires, comes here, and §6 executes the answer without asking again.

Never overwrite an existing feature folder.

## 5. Approval gate

Present the full plan inline:

```
Umbrella: {name}

Vision
  {1–2 sentence summary}

Integration Contract
  - {producer} → {consumer}: {what} ({sync|async}, on {trigger}); on failure: {behavior}
  - ...

Boundaries
  In:  {bullet list}
  Out: {bullet list with rationale}

Slices ({N} projects, topologically ordered)
  01. {project}  — {mission}  (owns: {contract side}; depends on: {…}; size)
  02. {project}  — {mission}  (owns: {contract side}; depends on: {…}; size)
```

Under the plan, one line per neighbour holding `.mcp.json` or `.claude/settings.json`: its part's agents run as sessions of their own there, so its MCP servers and hooks will run (approving the plan approves them).

Ask: `"Does this look right? Anything to add, remove, rename, or reorder before I save?"` Apply revisions, repeat until explicit approval.

## 6. Save

After approval, in order:

1. `mkdir -p .ai/features/{name}/` (here). `.ai/projects.yml`: add what is missing — this project as `path: .`, each target with its `path` relative to this folder and a one-line `description`, in exactly this shape (the scripts read no other):

   ```yaml
   projects:
     storefront:
       path: .
       description: The customer-facing shop.
     shop-backend:
       path: ../shop-backend
       description: Orders and returns API.
   ```
2. Write `.ai/features/{name}/UMBRELLA.md` following `umbrella-template.md` (beside this file) — vision, personas, boundaries, the full **Integration Contract**, and the slice table (one row per project). Set frontmatter `status: approved` (the template's `draft` is only for the §2 interrupted-interview checkpoint); on an Update run (§4a), bump `version` by 0.1. Nobody writes `done`: `/sdd:status` treats an umbrella as done once every slice is `completed: true` on its current version.
3. For each target project, in topological order:
   - `mkdir -p {ROOT}/.ai/features/{name}/`
   - Write `{ROOT}/.ai/features/{name}/STUB.md` following `stub-example.md` (beside this file):
     - Frontmatter: `umbrella: {name}`, `umbrella-version: {version}` (the umbrella's, after the bump), `umbrella-home: {the path from {ROOT} to this folder, relative — `.` for this project's own slice}`, `feature: {name}`, `status: stub`, `project: {project}`.
     - Body: this project's mission, its **slice of the contract**, and its cross-project `Depends on` from §3 (so the project's spec can carry it into its frontmatter).
     - An Inherited Context line pointing to the umbrella by that same relative path, never an absolute one: the same checkout layout then works on every machine.
   - Write `{name}` to `{ROOT}/.ai/.current-feature`, unless §4d recorded "Leave it" for this project.

This project's own slice is the umbrella's folder itself: its STUB sits beside `UMBRELLA.md`.

## 7. Confirm

- Umbrella saved at `.ai/features/{name}/UMBRELLA.md` with `{E}` contract exchanges and `{N}` slices.
- `{N}` project STUBs seeded: list each as `{project} → {ROOT}/.ai/features/{name}/STUB.md`.
- Then build, from this session: the first slice of the table that is not closed — `{root}` is its `{ROOT}`, go §3 from its STUB (its spec approval is a stop), then go §4 until it closes. Each close's `umbrella: next` line (go §1) leads to the following slice, producers before consumers, until every slice is closed or the user stops; a later `/sdd:go`, here or in any of the projects, picks up from the same line.
