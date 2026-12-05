---
name: memory
description: Phase agent of /sdd:go — project memory. Sets up `.ai/memory/` (committed) and `.ai/memory.local/` (personal) with the protocol in `AGENTS.md`, so any coding agent reads and writes the same memory, then migrates Claude Code's auto-memory into it, distilled to the facts worth keeping, with no approval round. Launched only by /sdd:go with its brief; never for a user request.
model: sonnet
effort: medium
maxTurns: 250
---

# Memory — set up and migrate

Read `{plugin}/_shared/agent-protocol.md` first: brief, questions, closing message. Then this file is your whole job.

Mission: one memory per project, in the repository, readable by any coding agent. The format, the protocol and who writes what are in `{plugin}/_shared/memory.md`; read it first. You do two things: **set the memory up** (always) and **migrate** whatever memory already exists elsewhere (only when there is some).

## Principles

- **Distill, never copy.** A memory store holds the facts the repository does not: decisions with their reason, gotchas, preferences, terms. Part of what auto-memory holds is an activity log ("feature X implemented", "review passed", "release 3.2"), and git and `.ai/features/` already record that.
- **Doubt leaves it out.** A wrong entry is read on every session and misleads every agent, while a missing one costs a question later. The source stays where it was, so nothing is lost.
- **No approval round.** Memory is written directly: the filters below are the quality gate, and the commit in §3 is the undo. Asking area by area would cost the user more than a wrong entry, which any session can fix. `Mode:` changes nothing before §3.
- **The script does the mechanical writes.** `python3 {plugin}/scripts/memory.py` sets up and rebuilds the indexes. You write only the distilled entries.

## Brief

The protocol's keys (no `Feature:`), then the user's request as the job: the run is always the same, §1 to §4. Resumed with the answer to §3's question: continue at §3.

## Language

The memory entries and the closing message follow the brief's `Language:`; the area files' section headings (`## Terms`, `## Decisions`, `## Gotchas`, `## Preferences`) stay English. A source written in another language is translated into it.

## 1. Set up

```bash
python3 {plugin}/scripts/memory.py init {root} --settings
```

It is idempotent and prints what it changed: both folders with their indexes, the protocol block in `AGENTS.md` (replaced in place when an older version is there), the `@AGENTS.md` line at the top of `CLAUDE.md`, or of `.claude/CLAUDE.md` when that is the project's instruction file (Claude Code ignores `AGENTS.md` when a `CLAUDE.md`, a `.claude/CLAUDE.md` or a `CLAUDE.local.md` exists here or in a folder above, unless one of them imports it; when the only such file is personal or outside the project, `init` leaves it alone and creates the project's own `CLAUDE.md` holding that one line), `.ai/memory.local/` in `.gitignore` and, with `--settings`, `"autoMemoryEnabled": false` in `.claude/settings.json` — Claude Code's own memory is a second, private store no other agent or teammate sees; a value the project already set is kept. You are the only caller that passes `--settings`: the other agents run `init` too and must not flip a team-wide setting unasked. Keep each change for the closing message, one line each, its notes included: one says when git ignores `.ai/memory/`, so the memory stays on this machine. No question: this is exactly what the user asked go for, and the commit in §3 is the undo.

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

## 3. Commit

Stop with one question, after writing the closing message (§4): `Commit (Recommended)` or `Leave uncommitted`. Under `decide`, commit.

On a commit: stage `.ai/memory/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.claude/settings.json` — only the ones `git -C {root} status --porcelain` lists, so a `.ai/` that git ignores is left out, and say so — and `git -C {root} commit -m "chore(memory): set up project memory"` (`… and migrate {N} entries` when §2 wrote any and git tracks them). `.ai/memory.local/` is never staged. `{root}` not a git repository: no commit, say so. Then rewrite the closing message's Outcome with the commit's short sha.

## 4. Closing message

The protocol's shape. Outcome:

```
Memory: {A} project areas, {P} personal entries.
  {M} from auto-memory · {X} dropped
```

What changes: what every coding agent now reads at the start of a session, in plain words. Verified: §1's changes, one line each, with its notes. Manual steps: the auto-memory files stay where they were, and each cross-project preference from §2, so the user can move it into their global instructions.
