# `_shared/` — cross-skill kernel

Single source of truth for rules used by more than one skill or agent: a rule lives here in exactly one copy, and the files that need it point at it (see Policy).

## Files

- `agent-protocol.md` — the brief, the question block, the closing message, when the planner, the developer and the reviewer consult the advisor, and the boundaries (gate commands included) of every phase agent `/sdd:go` launches; each agent reads it first.
- `asking-questions-guide.md` — required shape of every `AskUserQuestion` call (the fact before the choice, stakes, header, options as outcomes, recommendation rule), plain-words rules for every other message, the clarify path. Read by go (it relays the agents' questions).
- `asking-questions-example.md` — its worked example for technical product questions; on demand only.
- `language-handling.md` — what gets translated, what stays English, why `.ai/.language` always wins over the language of a message. go and `agent-protocol.md` carry its one-liner.
- `backlog.md` — `.ai/BACKLOG.md` format (`B-N` items, `open` / `picked-up` / `dropped` / `done`) and its `.ai/BACKLOG-archive.md`. Agents list candidates in their closing message and never write them; go appends the ones the user selects at the close, and its interview flips absorbed items; the developer writes only gate-item notes; `/sdd:status` counts; the backlog agent drains it.
- `memory.md` — project memory `.ai/memory/` (committed) and `.ai/memory.local/` (personal): layout and terms; written by go's interview and large-work planning, by the reviewer when it approves a finished feature, and by the memory agent; read by the planner, the auditor and the docs skill; printed by the `SessionStart` hook, and handed to the planner, the developer and the reviewer by the `SubagentStart` hook.
- `memory-protocol.md` — the agent-neutral protocol `memory.py init` copies verbatim into the project's `AGENTS.md`: what to read, when and where to write, the area-file format.
- `satellite-repos.md` — a task whose code lives in another repository (`**Repo**:` marker): read by the planner, the developer and the reviewer only when a task carries it.
- `review-categories.md` — the six `F-N` categories, the generic observations to skip, the anchor rule and the checks the developer runs before committing a diff: the reviewer's scan uses it, the `sdd:scanner` agents get it in their prompt, the developer's self-review holds its diff to it.
- `outside-docs.md` — the acceptance criteria of a task that produces a document for readers outside the team (opening with what to do and a complete example, complete examples with their outcome, no real credentials) and the rule that an example is valid only when the real system accepts it as written: the planner adds the criteria, the developer runs every example before `DONE`, the reviewer reruns them in the full review.
- `active-feature.md` — when moving `.ai/.current-feature` asks first and when it doesn't (pointer on a closed, missing or broken feature); applied by go before a new feature's first file and by go when it seeds an umbrella's stubs in other projects.
- `git-conventions.md` — the long-lived branches, the feature branch go opens at a new feature's first spec save (or a new plan's), and every commit message's shape: the project's stated rule, then its history, then Conventional Commits; read by go and cited by `agent-protocol.md` for the agents' commits.
- `vague-answers.md` — interview technique for unclear answers; consulted on demand by go's interview, go's large-work and cross-project planning.

## Policy

1. **Edit here, not in the skill or agent.** A skill or agent that needs to deviate from a shared rule edits the file under `_shared/`, never copies it locally.
2. **If a deviation is truly skill-specific**, add a *short* extension in its own folder under `references/` that *references* (does not duplicate) the `_shared/` rule. Example: `references/go/interview-guide.md` points to `_shared/vague-answers.md` for the four vague-answer techniques instead of restating them.
3. **Before adding a new file here**, confirm at least two skills or agents will use it. A rule only one of them uses belongs in its folder under `references/`.

## Why this exists

Before extraction, three identical rule sets lived as 6–7 duplicate copies across skills. A single rule change required N coordinated edits and inevitably drifted. The kernel makes that class of bug impossible.
