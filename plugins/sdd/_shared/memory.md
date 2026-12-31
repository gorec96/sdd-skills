# Project memory: `.ai/memory/`

## Layout

```
.ai/memory/          committed: what every teammate needs
├── MEMORY.md        index, one line per area
└── {area}.md        one file per area (billing.md, auth.md, ...)
.ai/memory.local/    git-ignored: this user's preferences, same layout
```

- **The protocol lives in the project's `AGENTS.md`**, between `<!-- sdd:memory -->` markers, copied verbatim from `memory-protocol.md`. `AGENTS.md` is the instruction file every coding agent reads, and Claude Code reads it through an `@AGENTS.md` line in `CLAUDE.md`; the block's `@` imports bring both indexes into every session and every subagent. `memory.py init` writes all of it idempotently: both folders, both indexes, the `AGENTS.md` block, the `@AGENTS.md` import and the `.gitignore` line. Every writer runs it before its first write.
- **The index is derived.** `memory.py index {dir}` rebuilds `MEMORY.md` from the area files: one line per area, its title and scope line. The terms stay out of it, so it does not grow with them: § Terms finds them. Run it after any change to an area file. It also resolves a merge conflict on the index.

Format of an area file and the rules for writing entries: `memory-protocol.md`. That file is the single source; this one adds only what the skills need.

## Which project

An entry belongs to the project whose code it is about. In a feature that touches other projects, a term, decision or gotcha about another one's code goes to that project's `.ai/memory/` (`memory.py init` and `index` there, the prose in its `.ai/.language`), never to the one the feature started from.

## Terms

The `## Terms` section of each area is the project's glossary.

- **Every `### ` heading in an area file is a term.** Decisions, gotchas and preferences are bullets, so `grep -H '^### ' .ai/memory/*.md` lists every settled term with its file, and `grep -A8 '^### {Term}' .ai/memory/*.md` pulls one entry.
- **What the word means, one `_Avoid_` line.** The definition says what the word means and what tells it apart from its neighbours, about three sentences. An entry is read by every interview, large-work plan, planner and docs run. How the name came to be or which module still carries the old one is history, not a definition. Sharpening an entry means replacing words, not adding paragraphs.
- **`_Avoid_` carries the weight.** The banned synonyms are what makes an entry actionable. List the words actually seen in the interview or the code, and say why when a word is reserved for something else.
- **Term headings** use the word as the project uses it, often an English identifier even when the prose follows `.ai/.language`.
- **One term, one entry.** A term doing two jobs is the finding: split it and record both.

## Truth

A wrong entry costs more than a missing one: every later session believes it.

**Before writing or rewriting an entry**, check each claim the code can settle against the lines that do it. A name that still exists, a task's note, a comment or another entry proves nothing.
- The words that turn out false most often are the absolute ones: always, only, never, "the last step", a count, a list of cases. Look for the case that breaks them in every caller and every screen, and never replace one absolute with another you did not check.
- The code says otherwise → write what it does now, by saying less rather than by adding a list of exceptions: a claim no one working there would act on is dropped. This covers definitions and descriptions of how something works.
- What the product must or must never do ("an issued invoice is never edited", "one vote per person") and the code does not follow is kept, with or without a reason, because the code may be the one that is wrong; so is a sentence that could be either. Its words stay and it gains, at the end, where it is not followed today (`path`), so nobody relies on it; the closing message names it under Not verified with `path:line`. The mark goes when the code follows it.
- What the entry is about is gone (the file, function or module it names is nowhere in the code, under another name either) → the entry is deleted, whichever change removed it, and the closing message quotes it.
- Not found either way → a new entry leaves the claim out; an existing one keeps it, and the closing message says so.
- What a feature is still to build is checked when that feature closes, below.

**After a change to the code**, look for the entries it made false by their subject, not only by the files they cite: most entries cite none.
1. Every area whose index line covers something the change touches: read its file to the end (in parts when one command does not show it all) and hold each entry against the diff.
2. In the other areas, the entries `grep` finds for each path changed, each path an entry cites that is no longer on disk, each name the diff removes, renames or gives another value (a field, a status, a role, a constant, a label people read), and the words people use for the behavior it changed.

An entry the change made false is rewritten to what holds now, or deleted when nothing is left that the code does not say. One that repeats another is merged into it, the reason kept.

## Size

An entry holds what makes its information true, and nothing an agent finds in the code when it goes to look: every extra detail is one more claim that can turn false unseen. `memory.py lint {dir}` warns on every entry past its guide, for a compaction (`agents/memory.md` §3): a term's definition past 600 characters (its `_Avoid_` lines apart), a bullet past 500. A warning, not an error: is it one piece of information or several? Several → split: the meaning and what tells it apart stay in the term, a rule with its reason becomes a Decision bullet naming the term in **bold**, what the code states goes. One piece that needs every word stays as it is.
