# Language handling

Every skill and agent that produces written artifacts in this workflow (`/sdd:go` for the spec, the large-work plan and, from a hub, the umbrella; the planner, developer, reviewer and auditor agents; the `/sdd:docs` skill) localizes the **prose** of those artifacts to a single project-wide target language. The choice persists in `.ai/.language` (one line, ISO 639-1 code — e.g. `it`, `en`, `es`) so downstream skills inherit it without re-asking.

## Resolution protocol

Before reading any other file or writing anything, go runs this protocol; agents receive the result as the brief's `Language:`. `.ai/` below is the project's — from a hub, go localizes the umbrella and stubs from the hub's own `.ai/.language`, each project's spec later following that project's.

1. If `.ai/.language` exists, read it and use that code for all prose written below.
2. If absent, ask the user **once** via `AskUserQuestion`. Follow `./asking-questions-guide.md` for the question shape (stakes sentence inline, `header` chip, per-option `description` with "what happens + trade-off"). The recommended option mirrors the language of the user's most recent message. Save the answer to `.ai/.language` so downstream skills inherit it.
3. Mention the active language **once** at the start of the run (`"Conducting interview and writing SPEC.md in Italian."` or the equivalent line for the current skill) so the user can correct before any file is written.

## What gets translated (prose)

- Body text of all artifacts: vision, mission, requirements text, edge-case descriptions, task objectives, finding rationales, doc page bodies.
- Section headings of variable content within an artifact (e.g. open-ended "Notes" subsections that the skill creates ad hoc).
- Interactive interview questions and recommended-answer rationales — including every `question`, `label`, and `description` field of an `AskUserQuestion` call.
- `docs/` HTML page titles and prose.
- **Every message to the user in chat** — progress lines, task summaries, reports, stop and error messages, the run announcement. The English strings a skill or agent file quotes (`"Capturing the umbrella and seeding STUBs in {language}."`) are templates: translate them, keeping only commands, paths and the items below in English. The skill and agent files being written in English is never a reason to reply in English.

## What stays in English regardless of target language

These items keep regex tooling, cross-skill parsing, and downstream graders stable. Translate the body around them, never them:

- YAML frontmatter keys (`feature`, `kind`, `version`, `status`, `umbrella`, `spec-version`, `reviewed`).
- Fixed structural labels: `REQ-N`, `F-N`, `B-N`, `Task NN`, `N/A` rows, the SPEC's `kind` values (`feature`, `bug`, `audit`), status enums (`stub`, `draft`, `approved`, `TODO`, `IN_PROGRESS`, `DONE`, `APPROVED`, `NEEDS-CHANGES`, `APPROVED-WITH-NITS`, `DRAFT`, `open`, `picked-up`, `dropped`), and the `**Risk**: high` / `**Risk**: low` line of an ARCHITECTURE.md task section (`flow.py` picks the task's model from it).
- The workflow's own nouns — **task, spec, review, commit, backlog** — wherever they appear, chat messages and milestone lines included: `✓ Task 03`, `3 task su 6`, `la review approva`, never a translation of them (`compito`, `revisione`). Inflect them as the target language does with loanwords. Why: the user knows the workflow by these words, and a translated one reads as a different thing.
- Canonical section headings of skill artifacts, exactly as the templates emit them (`## Vision`, `## Actors`, `## Boundaries`, `## Functional Requirements`, `## Edge Cases & Error Handling`, `## Acceptance Criteria`, `## Out of Scope`, `## Open Questions`, …) — translate the prose underneath, not the heading.
- Slugs and identifiers: feature names, file names, kebab-case slugs.
- **Exception — docs pages**: doc-page filenames and section headings follow the docs target language (they're artifacts for human readers, parsed by no other skill or agent) — see the docs skill's language rules (`skills/docs/SKILL.md`). This is the one deliberate deviation from the two rules above.
- Code identifiers (variables, functions, classes, file paths) inside embedded snippets.
- The `(Recommended)` suffix used on `AskUserQuestion` labels (see `./asking-questions-guide.md`).

### The canonical one-liner

A skill or agent writing localized prose must not have to read this file first — so `skills/go/SKILL.md` (§0) and `_shared/agent-protocol.md` (§ Language, read first by every phase agent and by the backlog and memory agents) carry this summary **verbatim**:

> English-only regardless of target language: YAML keys, `REQ-N`/`F-N`/`B-N`/`Task NN` labels, the workflow's nouns task, spec, review, commit and backlog (chat included), status enums, canonical headings, slugs, code identifiers and the `(Recommended)` suffix — full list in `{plugin}/_shared/language-handling.md`.

It is a replica, not a variant: **never shorten or re-order it per file.** The list above stays the authority; the one-liner exists so the common case costs no extra read. Verify the copies have not drifted with:

```shell
grep -c "English-only regardless of target language: YAML keys" skills/*/SKILL.md agents/*.md _shared/agent-protocol.md   # from the plugin folder
```

`go` must return `1`; `status` and `docs` return `0` (docs writes pages for people, under the inverted rule below), and so does every agent: the phase agents and the backlog and memory agents take it from `agent-protocol.md` (`grep -c` on that file returns `1`), the scanner and cells workers write no prose of their own. A `0` means someone rewrote the sentence — the failure mode this replaces was six divergent hand-written lists, none of which mentioned `(Recommended)`, so every skill was free to translate it and break `asking-questions-guide.md`.

### Per-agent additions

Only these agents and the docs skill add exemptions on top of the shared list, each in its own § Language. Anything not listed here adds nothing:

| Agent or skill | Additional English-only items |
|---|---|
| reviewer (`agents/reviewer.md`) | the `[ADDRESSED]` marker, severity and category enums, file paths in findings, the `**Evidence**` label and the `## Runtime observations` heading |
| auditor (`agents/auditor.md`) | severity, lens and cell-verdict enums (`ok` / `violated` / `n/a` / `unverified`), finding status enums (`to-fix` / `deferred` / `accepted` / `open`), the bold finding labels `**Status**` / `**File**` / `**Issue**` / `**Scenario**` / `**Change**` / `**Why**` (the planner greps them), file paths, the rule-source tags (`baseline` / `declared` / `user`) |
| developer (`agents/developer.md`) | the bold labels of `## Notes from implementation`: `REQ-N / AC n — divergence`, `Known limitation`, `Impacts Task MM`, `Repo commit`, `Autonomous decision` |
| docs (`skills/docs/SKILL.md`) | **inverted** — doc-page filenames and section headings follow the docs target language (the exception above) |

## Mid-flow change

`.ai/.language` always wins. The language a message is written in never changes it and is never a reason to ask: invocation arguments and messages are often written by tools or scripts in English, and a user may simply type in another language. Keep writing in the recorded language, without asking.

Only an **explicit request** to change the language ("write in English from now on") switches it. Then confirm before overwriting — switching mid-feature can leave half-translated artifacts: present the trade-off (switch from this point on vs. retranslate prior prose), follow `./asking-questions-guide.md`, and only update `.ai/.language` once the user has explicitly picked "switch".
