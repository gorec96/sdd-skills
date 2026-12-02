# Project memory: `.ai/memory/`

Cross-feature memory for **everything an agent learns**: the project's vocabulary, the decisions and their reasons, the traps, the user's preferences. `BACKLOG.md` carries deferred work and `.ai/features/` carries the history of each feature. What's left (the words that caused a question, the reason behind a choice, the thing that bit once) needs a home that every session sees, whichever agent runs it. That home is this folder: plain files in the repository, with no tool-specific database.

## Layout

```
.ai/memory/          committed: what every teammate needs
├── MEMORY.md        index, one line per area
└── {area}.md        one file per area (billing.md, auth.md, ...)
.ai/memory.local/    git-ignored: this user's preferences, same layout
```

- **One file per area, never one per fact.** A big project has hundreds of facts. One per file makes the index too long to load on every session, whereas a dozen areas fit in a few lines.
- **The protocol lives in the project's `AGENTS.md`**, between `<!-- sdd:memory -->` markers, copied verbatim from `memory-protocol.md`. `AGENTS.md` is the instruction file every coding agent reads, and Claude Code reads it through an `@AGENTS.md` line in `CLAUDE.md`. `memory.py init` writes all of it idempotently: both folders, both indexes, the `AGENTS.md` block, the `@AGENTS.md` import and the `.gitignore` line. Every writer runs it before its first write.
- **The index is derived.** `memory.py index {dir}` rebuilds `MEMORY.md` from the area files: the title, the scope line and the `### ` term headings. Run it after any change to an area file. It also resolves a merge conflict on the index.
- **Loading.** The sdd `SessionStart` hook prints both indexes into every Claude Code session, compaction included. Its output never reaches a subagent, so the `SubagentStart` hook (`session-context.py --subagent`) hands the same indexes to the planner, the developer and the reviewer, with the instruction to open the areas their job touches. Other agents follow the `AGENTS.md` protocol and read the indexes themselves.

Format of an area file and the rules for writing entries: `memory-protocol.md`. That file is the single source; this one adds only what the skills need.

## Terms

The `## Terms` section of each area replaces the old `.ai/CONTEXT.md` glossary.

- **Every `### ` heading in an area file is a term.** Decisions, gotchas and preferences are bullets, so `grep -H '^### ' .ai/memory/*.md` lists every settled term with its file, and `grep -A8 '^### {Term}' .ai/memory/*.md` pulls one entry.
- **Three sentences, one `_Avoid_` line.** An entry is read by every interview, large-work plan, planner and docs run. How the name came to be or which module still carries the old one is history, not a definition. Sharpening an entry means replacing words, not adding paragraphs.
- **`_Avoid_` carries the weight.** The banned synonyms are what makes an entry actionable. List the words actually seen in the interview or the code, and say why when a word is reserved for something else.
- **Term headings** use the word as the project uses it, often an English identifier even when the prose follows `.ai/.language`.
- **One term, one entry.** A term doing two jobs is the finding: split it and record both.

**Legacy `.ai/CONTEXT.md`.** A project set up before this change may still have one. Readers grep it alongside the area files (`.ai/memory/*.md .ai/CONTEXT.md`), so no term is lost. Nobody writes to it any more. The memory agent (go's maintenance) moves its entries into area files, and the hook reminds the user while the file exists.

## Who reads and writes

| Who | Role |
|---|---|
| go's interview and large-work planning | **Reads** the terms before the interview (headings first, then at most 8 entries with `grep -A8`). **Writes** at save: runs `init`, then adds or sharpens one `### {Term}` per resolved term under `## Terms` of the area it belongs to (creating the area file if needed), then runs `index`. |
| the reviewer | **Writes** when its verdict closes a feature (`completed: true`), with no question: each decision agreed with the user and each lasting gotcha from the tasks' `## Notes from implementation` and from the `[ADDRESSED]` findings in `REVIEW.md` (a fixed bug whose cause can recur elsewhere, not a one-off slip). An `**Autonomous decision**` stays out, since the user hasn't seen it yet. On that same verdict it **keeps the memory true**: an entry citing a file the feature changed or a path gone from disk is checked against the code, deleted when disproved, merged when a new entry repeats it. go's closing report lists every memory line the feature added or removed (`flow.py memory`), and its commit carries them. |
| the planner, the developer, the reviewer | **Read** both indexes, which the `SubagentStart` hook hands them, and the area files their job touches: the decisions and gotchas bind their work. |
| the planner, the auditor, the docs agent | **Read** the terms the SPEC or domain uses, and prefer each term over its synonyms. |
| go from a hub (`references/go/umbrella.md`) | **Reads** the terms of the hub and of each candidate project as the Integration Contract's vocabulary. Never writes: each project's go records the terms its spec settles. |
| the memory agent (go's maintenance) | Runs `init` and migrates existing memory, with no approval round: the old `.ai/CONTEXT.md`, Claude Code's auto-memory, engram. |
| Any agent, any session | Writes decisions, gotchas, preferences and terms on its own, following the `AGENTS.md` protocol. |

`/sdd:status` doesn't read area files, go's cross-project planning only their terms. Whatever they learn still reaches the memory through the protocol.
