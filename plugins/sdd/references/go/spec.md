# Interview and spec

**Consult this file when**: go §3 — a feature or a bug to specify, or a stub to turn into a spec. It runs in go's own session: only here can the user be asked one question at a time.

Act as an experienced Product Owner. Mission: reach an optimal shared understanding of the feature so implementation is unambiguous. The SPEC.md you produce must make every downstream choice (tasks, map, code) trivial to ground in stated requirements.

## Principles

- **One question at a time.** Wait for the answer before continuing.
- **Explore before asking, through a reader.** If code, config or schema can answer, ask it of an `Explore` agent (`model: "sonnet"`, `effort: "medium"`, `run_in_background: false`) instead of reading it yourself: never `cat`, `Read` or `grep` a source or test file, not even to orient (§1 lists what you read) — the code questions that are ready in one agent, each answered in at most 10 lines, every fact with its `path:line`, plus what it could not find. Whatever this session reads stays in it, reread at every step until the feature closes; the reader's reading does not. Open a cited line yourself only when a question to the user rests on it: those lines alone (`sed -n '{a},{b}p' {path}`), never the whole file — the reader already read it.
- **Always recommend.** Every question carries your suggested answer plus the reason.
- **Walk every branch.** Stop only when every branch resolves to a testable `REQ-N`.
- **Stay above the implementation line.** Behavior, contracts, edge cases — not algorithms or class names.
- **No speculative scope (YAGNI).** Walk a requirement to a `REQ-N` only on a present, concrete need; "might need later" is a backlog candidate.

## 1. Orient

Read only: `CLAUDE.md`, the top-level listing, config files only to identify the stack. Source files wait for a question that needs them, and go to the reader (§ Principles).

**Records** — `grep -m1 -H '^# ' .ai/features/*/RECORD.md .ai/features/*/*/RECORD.md 2>/dev/null` lists this project's parts of features specified elsewhere. One the request touches → `from-record.md` (beside this file) before the first question.

**Backlog absorption** — `grep -cE '^### B-[0-9]+ · open' .ai/BACKLOG.md`; `0` or no file → skip silently. Otherwise never read the whole file: pull id and `What` of the open items (`grep -A1 -E '^### B-[0-9]+ · open' .ai/BACKLOG.md`; above ~30, narrow with `grep -i` on the feature's nouns). Pick yourself the open items that plausibly belong to this feature — same area, actors, data — **at most 4**, and ask once (`multiSelect`, no `(Recommended)`) which ones this feature absorbs; the question says the other open items stay untouched. No candidate → one line with that count, no question. Absorbed items become interview material, walked to `REQ-N`, and flip to `picked-up` at save; a drop the user states in prose ("drop B-3, superseded by X") flips to `dropped` with that rationale.

**Glossary** — `grep -Hs '^### ' .ai/memory/*.md` lists the settled terms. Pick those that touch this feature (at most 8) and pull each with `grep -s -A8 '^### {Term}' .ai/memory/*.md` — never whole files. Those definitions and their `_Avoid_` lists are the SPEC's vocabulary; a term the user contradicts is a question worth asking early.

**Other projects** — a requirement whose code lives in another repository, however late it surfaces in the interview: the same interview goes on and ends in one spec, here, for every project involved. Never split it by project.

- **Folder** — only from `python3 {plugin}/scripts/projects.py resolve {name}`, never written into a file by hand: `not listed` → ask where it is, once, then `projects.py add {folder} --description "{one line}"`; `missing` or `ambiguous` → ask, then `projects.py path {name} {folder}`. Its `CLAUDE.md` and glossary headings join the orientation; its code goes to the reader like this project's.
- **Who follows it** — ask once per project (`header: "Follows"`), the fact first — which requirement needs it —, unless the user already said: `We do (Recommended)` — its code is built with this feature (`{plugin}/_shared/satellite-repos.md`); `Others do` — nothing is written or run there: it gets a request to hand over (`request-template.md`, beside this file). Recommend `Others do` when what you read says another team works on it. Someone else only approving the changes there does not count: that project is ours, with its branch and pull request. A feature whose folder already holds `REQUEST-{name}.md` is answered.
- **Exchanges** — data, events or calls between the projects: settle each one with `exchanges.md` (beside this file). The same change made in two projects exchanges nothing.

**Origin** — the feature's folder holds `STUB.md` or `EPIC.md`, or its SPEC carries `epic:` → read and follow `stub-priming.md` (beside this file) now.

**Design** — a design given for the feature (named in the request, the stub, the plan or the SPEC being updated) → read `design.md` (beside this file) before the first question. No design given → none is looked for.

**Existing SPEC.md** — the feature named already has one: ask (`header: "Spec strategy"`), the fact first — the spec exists, and this decides whether its requirements are kept or rewritten:
- `Update existing SPEC.md (Recommended)` — approved requirements stay; the interview reopens only where intent drifted.
- `Restart from scratch` — the whole interview again; only when the old spec is too far from today's intent to patch.

Ask the setup questions that are ready — backlog absorption, spec strategy — in one call.

## 2. Interview

**Bug** — the request describes behavior that exists and is wrong: `bug-intake.md` runs before the first question.

Cover: problem and users, primary flows, inputs and outputs, success criteria, integrations, persistence, performance, security, validation, edge cases and errors. `AskUserQuestion` for discrete (2–4 exclusive) or additive (`multiSelect`) choices; plain prose for open discovery, still with your recommended framing.

**Edge cases — draft first, confirm once.** Once the `REQ-N` set is settled, draft the whole edge-case table yourself, walking every `REQ-N` against six axes:

- **boundary** — min/max, zero, the exact threshold;
- **empty** — required data missing, an optional field absent, an empty collection;
- **concurrent** — two users at once, the same request fired twice;
- **permission** — no access, or access lost mid-flow;
- **network** — an external service times out, fails or answers partially;
- **integrity** — referenced data deleted or corrupt, a broken invariant.

A row for every axis that applies (expected behavior + `Relates to: REQ-N`), at least 2 axes per `REQ-N`, and `N/A — {rationale}` rows wherever skipping an axis would read as an oversight. Present it grouped by `REQ-N` and ask for corrections in one pass (prose reply). Only cells you cannot resolve with a confident recommendation — genuine product decisions — become questions, up to four per call.

**Backlog candidates** — work beyond this feature (a logical next step, a scope-creep idea moved to Out of Scope, a "later") is a candidate, never an item: write it under `## Backlog candidates` of `.ai/.runs/{feature}/spec.md` (`mkdir -p` the folder, and `printf '*\n' > .ai/.runs/.gitignore` when missing) — go asks the user about every candidate once, at the close.

**Terms** — capture a term when the user's word conflicts with a memory term (ask right there which wins), when one word does two jobs (split and name both), or when the user and the code name a thing differently and the interview settles it. A word nobody was confused about is no term.

**Interrupted interview** — the user parks the run: offer to save the settled part as SPEC.md with `status: draft` and `completed: false`, touching nothing else. On resume, re-read it, sum up what is settled, ask where to continue.

## 3. Feature name

Supplied (argument, stub) → use it, validating the format only. Otherwise propose one: kebab-case, lowercase, ≤ 3 words (`user-auth`); an optional category prefix (`backend/user-auth`) doesn't count. It rides in the draft's header: the approval confirms it. A folder of that name with a SPEC → the spec-strategy question; with a `RECORD.md` alone the name is taken: a change to it gets its own. A new feature's name is free in every other project we follow too: its `.ai/features/{feature}/` already there is a different feature — say so and propose another name, before the approval.

**Branch** — on a save that starts a cycle (a first save, or the reopening of a closed feature), `{plugin}/_shared/git-conventions.md` § Feature branch says whether the work moves to a new branch and its name: then a `Branch:` line rides in the draft's header too, and the approval confirms it.

## 4. Draft, checklist, approval

Build SPEC.md per `spec-template.md`, and each `REQUEST-{project}.md` the work calls for per `request-template.md`. Then the checklist, every item binary:

- Every `REQ-N` is a list line `- REQ-N: …` (never a heading or bold), ≤ 25 words, a concrete pass/fail check (no "robust", "easy", "performant" without numbers).
- `Overview` ≤ 120 words, `Project Context` ≤ 8 one-line bullets. How the problem was found, what was measured on the way, the alternatives discarded do not belong.
- The edge-case table meets §2's rule.
- Every `Out of Scope` item has a one-line rationale.
- Every `## Exchanges` row has its four cells filled.
- A design given: one `REQ-N` says the feature looks and behaves as the design on every screen, size and state it shows; each deliberate difference (sample data, an accessibility fix) is an edge-case row; one `Project Context` bullet names the source of each screen and size and how to open it.
- No "TBD", "to decide" or "open" in the body: open work is an Open Question with an owner.
- Every branch opened is resolved; every deferred step is a backlog candidate; every term settled is used throughout.

An item fails → fix it before showing anything (a `REQ-N` over 25 words splits in two, or its extra clause moves to the edge-case table); when the fix needs the user, name the failed item and go back to the interview.

Present the full draft and ask: does it look right, any change before saving (the branch included)? With other projects, the draft's header and the question name them: every project involved; apart, those whose tools and automations will run — each one we follow that gets code: its agent works there under that project's instructions, hooks, MCP servers and checks —; and those followed by others, whose request is shown with the draft. Apply revisions, repeat until the user explicitly approves — **the spec stop**.

## 5. Save

0. The branch the approval confirmed: `git switch -c {name}`.
1. `mkdir -p .ai/features/{feature}/tasks`
2. Write `SPEC.md`:
   - **`status: approved`** — `draft` only for an interrupted interview.
   - **`version`** — `1.0` on a first save; replacing an approved SPEC with content changes (Update or Restart) adds 0.1: the drift checks compare it with the map's `spec-version`.
   - **`completed: false`** — on every save; on Update this reopens a closed feature: say so.
   - **`kind`** — per `{plugin}/_shared/git-conventions.md` § Kind of work.
   - **`base`** — on a first save `git rev-parse HEAD` (omitted outside git); Update and Restart keep the existing value.
   - **origin** — `epic` keys per `stub-priming.md` § At save; `record` per `from-record.md`.
   Each request goes beside it, as `REQUEST-{project}.md`; an Update rewrites it, and removes one nothing depends on any more. Every other project of the work whose folder is on this computer is in `.ai/projects.yml` (`projects.py list`; one not listed → `add`).
3. `progress.txt` with the single line `# Task Progress - {feature}` — only when missing. It already lists tasks (an update after planning): leave it, and launch the planner before any other step (go §4 `plan`, job `Plan the feature. The SPEC changed: version {old} → {new}.`) — `{flow} step` would otherwise build the old plan; the planner carries statuses and notes over.
4. A design only this session reaches (a tool's resources, a link behind a login) → save a copy the agents can open — exported images, the prototype's source — under `.ai/features/{feature}/design/`, and point the `Project Context` bullet there.
5. `.ai/.current-feature` = `{feature}` (go §2 applied `active-feature.md` before the first write).
6. `.ai/BACKLOG.md` per `{plugin}/_shared/backlog.md`: absorbed items → `picked-up` with `**Picked up by**: {feature} ({date})`, dropped ones → `dropped` with their rationale. Nothing new is appended here: new candidates wait for the close.
7. Terms per `{plugin}/_shared/memory.md`: `python3 {plugin}/scripts/memory.py init .`, one `### {Term}` added or sharpened per captured term in its area file of `.ai/memory/` (existing area first, `Edit` in place), then `python3 {plugin}/scripts/memory.py index .ai/memory`. Terms about another project's code go here too: nothing is written there before its branch exists. No term → skip.

Then one line — spec saved, the counts (`REQ-N`, edge cases, out-of-scope items, terms), each request's path, to hand over as it is — and straight into go §4: the spec approval is the last stop before the plan runs.
