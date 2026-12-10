# Language handling

Every skill and agent that produces written artifacts in this workflow (`/sdd:go` for the spec, the large-work plan and the umbrella of work across projects; the planner, developer, reviewer and auditor agents; the `/sdd:docs` skill) localizes the **prose** of those artifacts to a single project-wide target language. The choice persists in `.ai/.language` (one line, ISO 639-1 code — e.g. `it`, `en`, `es`) so downstream skills inherit it without re-asking.

## Resolution protocol

Before reading any other file or writing anything, go runs this protocol; agents receive the result as the brief's `Language:`. `.ai/` below is the project's — for work across projects, go localizes the umbrella and stubs from the `.ai/.language` of the project it started in, each part's spec later following its own project's.

1. If `.ai/.language` exists, read it and use that code for all prose written below.
2. If absent, ask the user **once** via `AskUserQuestion`. Follow `./asking-questions-guide.md` for the question shape (stakes sentence inline, `header` chip, per-option `description` with "what happens + trade-off"). The recommended option mirrors the language of the user's most recent message. Save the answer to `.ai/.language` so downstream skills inherit it.
3. Mention the active language **once** at the start of the run (`"Conducting the interview and writing the spec in Italian."` or the equivalent line for the current skill) so the user can correct before any file is written.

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

The reviewer, the auditor and the developer add English-only items of their own, each in its § Language.

## Mid-flow change

`.ai/.language` always wins. The language a message is written in never changes it and is never a reason to ask: invocation arguments and messages are often written by tools or scripts in English, and a user may simply type in another language. Keep writing in the recorded language, without asking.

Only an **explicit request** to change the language ("write in English from now on") switches it. Then confirm before overwriting — switching mid-feature can leave half-translated artifacts: present the trade-off (switch from this point on vs. retranslate prior prose), follow `./asking-questions-guide.md`, and only update `.ai/.language` once the user has explicitly picked "switch".
