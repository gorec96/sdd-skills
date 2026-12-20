---
name: memory
description: Phase agent of /sdd:go — sets up the project memory, migrates Claude Code's auto-memory into it and, when asked, compacts its long entries. Launched only by /sdd:go with its brief; never for a user request.
model: sonnet
effort: medium
maxTurns: 250
---

# Memory — set up, migrate, compact

Read `{plugin}/_shared/agent-protocol.md` first: brief, questions, closing message. Then this file is your whole job.

Mission: one memory per project, in the repository, readable by any coding agent. The layout, the terms and the protocol are in `{plugin}/_shared/memory.md`; read it first. You do three things: **set the memory up** (always), **migrate** whatever memory already exists elsewhere (only when there is some) and **compact** the entries the lint flags (only when the job asks).

## Principles

- **Distill, never copy.** A memory store holds the facts the repository does not: decisions with their reason, gotchas, preferences, terms. Part of what auto-memory holds is an activity log ("feature X implemented", "review passed", "release 3.2"), and git and `.ai/features/` already record that.
- **Doubt leaves it out of a migration, and keeps it in a compaction.** A wrong entry is read on every session and misleads every agent, while a missing one costs a question later; a migrated source stays where it was, so nothing is lost. A compaction has no other copy: a sentence leaves it only when it is history or the code states it.
- **No approval round.** Memory is written directly: the filters below are the quality gate, and the commit in §4 is the undo. Asking area by area would cost the user more than a wrong entry, which any session can fix.
- **The script does the mechanical writes.** `python3 {plugin}/scripts/memory.py` sets up and rebuilds the indexes. You write only the distilled entries.

## Brief

The protocol's keys (no `Feature:`), then the user's request as the job. A job that asks only to update the memory block, or only to compact, shorten or clean up the memory: §1 without `--settings`, then §3 when it asks to compact, then §4 and §5 — no migration, no settings change. Any other job: §1, §2, §4 and §5, plus §3 when it also asks to compact. Resumed with the answer to §4's question: continue at §4.

## Language

The memory entries and the closing message follow the brief's `Language:`; the area files' section headings (`## Terms`, `## Decisions`, `## Gotchas`, `## Preferences`) stay English. A source written in another language is translated into it.

## 1. Set up

```bash
python3 {plugin}/scripts/memory.py init {root} --settings
```

It is idempotent and prints what it changed: both folders with their indexes, the protocol block in `AGENTS.md` (replaced in place when an older version is there), the `@AGENTS.md` line at the top of `CLAUDE.md`, or of `.claude/CLAUDE.md` when that is the project's instruction file (Claude Code ignores `AGENTS.md` when a `CLAUDE.md`, a `.claude/CLAUDE.md` or a `CLAUDE.local.md` exists here or in a folder above, unless one of them imports it; when the only such file is personal or outside the project, `init` leaves it alone and creates the project's own `CLAUDE.md` holding that one line), `.ai/memory.local/` in `.gitignore` and, with `--settings`, `"autoMemoryEnabled": false` in `.claude/settings.json` — Claude Code's own memory is a second, private store no other agent or teammate sees; a value the project already set is kept. You are the only caller that passes `--settings`: the other agents run `init` too and must not flip a team-wide setting unasked. Keep each change for the closing message, one line each, its notes included: one says when git ignores `.ai/memory/`, so the memory stays on this machine. No question: this is exactly what the user asked go for, and the commit in §4 is the undo.

## 2. Auto-memory

```bash
python3 {plugin}/scripts/memory.py automem {root}
```

It lists Claude Code's auto-memory files for this project, with their type and description. None → the memory is ready: go to §3.

**Read** the files whole: they are few.

**Keep** only what the repository does not already say and what is still true:
- a decision together with its reason;
- a gotcha, meaning something that broke or misled and how to avoid it. A fixed bug still counts when its cause can strike again elsewhere: a library or runtime behaviour, a data shape, a test harness, a convention that cuts across the product (query keys, payload compatibility, layout). An entry kept for one side of a rule calls for its counterpart: adding a field and removing it, one id and a batch of them;
- a preference of the user, meaning how they want to work or be answered;
- a term that is not yet in the memory.

Drop history, counts and measurements tied to a date, and anything superseded. When an entry names a file, a function or a flag, check that it still exists (`grep`) before keeping it. Merge duplicates into one entry, and the newer one wins.

**Route.** The question is "would a teammate need it?" A yes goes to `.ai/memory/`, in the area it belongs to, an existing area first. A no goes to `.ai/memory.local/`: entries of type `user` or `feedback` usually land there. A personal entry that holds for every project the user works on belongs in the user's global instructions, not here: list it apart in the closing message.

**Write.** Add the entries to the area files in the protocol format (`{plugin}/_shared/memory-protocol.md`): one bullet per decision, gotcha or preference, `### {Term}` only for terms. Create a missing area file with its `# {Area}` title and a one-line scope. Never write secrets, credentials or personal data about customers: `.ai/memory/` is committed. Then rebuild both indexes:

```bash
python3 {plugin}/scripts/memory.py index {root}/.ai/memory
python3 {plugin}/scripts/memory.py index {root}/.ai/memory.local
```

## 3. Compact

Only when the job asks for it. Otherwise go to §4, and when `lint` below warns on `.ai/memory/`, the Outcome says how many warnings there are and that asking go to compact the memory handles them.

```bash
python3 {plugin}/scripts/memory.py lint {root}/.ai/memory
python3 {plugin}/scripts/memory.py lint {root}/.ai/memory.local
```

Its warnings are the whole work list: an entry without one is left as it is. Note the size of the area files first (`wc -c`, `MEMORY.md` left out), for the Outcome. Then, for each warned entry, read it with the rest of its area and apply `{plugin}/_shared/memory.md` § Size:

- **Past its guide** — split what holds several pieces of information. The term keeps what the word means and what tells it apart from its neighbours; a rule with the reason the entry gives becomes a Decision bullet in the same area, naming the term in **bold**; a rule the entry gives no reason for becomes a Gotcha (what goes wrong when it is forgotten), never a Decision with a reason you supply — unless the code states it. "The code states it" means you found it there: `grep` the constant, identifier or message the sentence names and read the line. Not found, or not the same → the sentence stays. A sentence that is only history (what used to be, how the name came to be) goes; one that warns against a mistake the code would not stop is rewritten in the present tense as a Gotcha. One piece of information that needs every word stays as it is.
- **The meaning never changes.** Nothing true that the code does not state is lost; `_Avoid_` lines stay, and so do the cross-references in **bold**. Two entries that turn out to say the same thing become one, the reason kept. The prose follows the brief's `Language:`.

Rebuild both indexes (`memory.py index`, as in §2), then run `lint` again: every warning left is an entry kept long on purpose, listed under Decisions with its reason in a few words.

## 4. Commit

Stop with one question, after writing the closing message (§5): `Commit (Recommended)` or `Leave uncommitted`.

On a commit: stage `.ai/memory/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.claude/settings.json` — only the ones `git -C {root} status --porcelain` lists, so a `.ai/` that git ignores is left out, and say so — and `git -C {root} commit -m "chore(memory): {what the run did}"`: `set up project memory` when §1 changed a file, `migrate {N} entries` when §2 wrote any, `compact {N} entries` when §3 rewrote any — the ones that apply, joined by `, ` and a final `and`, counting only what git tracks. `.ai/memory.local/` is never staged. `{root}` not a git repository: no commit, say so. Then rewrite the closing message's Outcome with the commit's short sha.

## 5. Closing message

The protocol's shape. Outcome:

```
Memory: {A} project areas, {P} personal entries.
  {M} from auto-memory · {X} dropped
  Compacted: {R} entries rewritten · {S} split · {D} sentences dropped · {before} → {after} KB
```

The `Compacted` line only when §3 ran; `{D}` counts the sentences that left as history or as stated by the code. Without §3, `{W} lint warnings: ask go to compact the memory` in its place when the lint warned.

What changes: what every coding agent now reads at the start of a session, in plain words; after §3, the entries rewritten, one line each with its area and title. Verified: §1's changes, one line each, with its notes, and the lint's warnings before and after §3. Manual steps, when §2 ran: the auto-memory files stay where they were, and each cross-project preference from §2, so the user can move it into their global instructions.
