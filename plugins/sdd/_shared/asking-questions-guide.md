# Asking users questions

How to phrase every `AskUserQuestion` call so the user decides on what they understood — not on the `(Recommended)` tag because judging the rest costs too much. Applies to every call the skill makes: the language picker, content decisions during the interview, conflict resolutions, mode selections. Reports, plans and stop messages follow the same principle: § Every other message.

## Core principle: the user knows less than the question assumes

You have just read the codebase, the spec, a third party's rules and three options' worth of trade-offs. **The user has not.** Measured failure: the questions users sent back were written in plain words — what they lacked was the fact the question rested on. Without it the options cannot be judged, and the user takes the recommended one to move on.

- **The fact before the choice** — the question says what is true today and why that forces a decision, before it asks (§ The fact before the choice).
- **Options are outcomes** — each one says what people can and cannot do once it is picked, on a real example ("past orders stay but lose the customer's name", not "anonymized retention").
- **No unexplained jargon** — a term the user never used (`soft-delete`, `idempotent`, a status name from the code, even `REQ-N`) gets a one-clause definition on first use, or better the name the user sees on screen.
- **A recommendation the user can check** — its reason is something they said or something the product does, stated apart from the option's outcome, with the option's limit as visible as the others'.

Litmus test: hand the dialog alone — no chat, no code — to someone who has never seen the project. They can say why the question exists and, for each option, what people can and cannot do afterwards. Otherwise rewrite.

## The fact before the choice

1. **Inside the `question` text**: what the product does today (or the rule, or what you found) and why that needs a decision, one example case, then the question. The lead-in above the dialog may be off-screen while it is open.
2. **A finding that contradicts what the user asked for or takes for granted is not a dialog** — the feature covers half of what they named, two things they treat as one are separate in the data, a third party forbids what they want. Say it first as a plain message: what you found, where it comes from, what it means on one example. End with an open question; a discrete choice, if one is left, comes after their reply.
3. **An alternative a rule or an earlier answer already excludes is not an option.** State the rule and what follows from it: the user can contest a stated rule, while a strawman option only teaches them that the recommended one always wins. An alternative that is merely worse stays an option, with its cost — users pick those more often than the recommendation expects.

## Every other message

Reports, plans, progress lines and stop messages have the same reader. Measured failure: the user asks "explain better" when a message is built from the session's own shorthand.

- **Lead with the meaning** — what changed for the product, or what the user must decide or do. How the code does it comes after, and only as far as the user needs it.
- **No label stands alone** — `REQ-N`, `F-N`, `B-N`, task numbers, codes the session coined (contract lines, version tags), env vars, paths, symbols, status codes. Say the thing in words; add the label in parentheses only when the user will use it — to find it, run it, or answer about it.
- **Full sentences, one idea each** — no arrows, `↔`, bare HTTP codes or abbreviations the user never used (`plus 422`, `dev only`).
- **Short means fewer points** — drop the bullet the user doesn't need; never compress every bullet into notation.
- **A fenced template in a skill or agent file is a shape** — translate it, fill it in plain words, drop the lines that don't apply.

## When the user asks to clarify

A question sent back — rejected with a clarify request, answered in the dialog with a question ("what do you mean by X?"), or followed by "I don't understand" — means the user lacks something the question assumed. Measured: replies opened with "what would you like to clarify?", which hands the work to the user, and a dialog reopened right after the explanation was sent back again.

1. Don't ask what is unclear, and don't reopen the dialog in the same turn.
2. Explain in prose: what is true today and where that comes from, why it needs a decision, what each option would change — one concrete example (people, things, what they would see), none of the terms that failed; one that is unavoidable gets defined first.
3. Close with an open line: the user may hold context you lack, or want something else altogether. Their reply tells whether a discrete choice is still left to ask.

An answer typed in the dialog that asks back applies to that question only: keep the other answers.

## When the user asks how something works

"How does it work?", "explain option B": answer with the mechanism, not the simple explanation above.

1. Say what runs, where, when and with which limits, in plain sentences and with no metaphor.
2. A mechanism that depends on code you have not read: read it first, never answer from memory.
3. A mixed question ("how does it work and what changes for me?"): the mechanism first, then what changes.
4. The user asks for the technical detail after a simple explanation: give the mechanism.

## A question still open

A question the user has not answered appears once: in the report, among what waits on them. Progress lines and answers about something else never repeat it; it stays open until they answer it.

## When to use `AskUserQuestion`

Only for a finite choice the user must explicitly own: **discrete** (2–4 mutually exclusive alternatives, `multiSelect: false`) or **additive** (2–4 toggles where any subset is valid, `multiSelect: true`). Do **not** use it for open-ended discovery (*"Walk me through the primary flow"* — plain prose) or trivial yes/no confirmations (inline sentence).

## Required structure

Three slots, all mandatory:

1. **Stakes — the lead-in**: 1–3 sentences of inline prose published just before the tool call, covering *what prompted this* and *what's at stake / hard to undo* — or the evidence a skill prints there (a report, a table). Plain language, no file or symbol the user would have to open. It supports the question and never replaces its opening fact: the dialog must stand without it.
2. **`question` field** — up to three sentences, ≤ ~300 characters: the fact and why it needs a decision, one example case, the question ending with `?`, framed around the user's goal ("Today a member can delete their account, and nothing says what becomes of the orders they placed. Anna placed 3 orders and deletes hers: what is left of them?" not "Delete strategy for orders?"). A fact that needs more room is a message of its own (§ The fact before the choice). Translated per `./language-handling.md`.
3. **`header` chip** — ≤ 12 characters (the UI clips longer), short noun phrase labeling the decision area (`"Auth method"`, `"Spec strategy"`). Translated when the noun has a natural translation.

## Per-option rules

`label` and `description` are mandatory on every option:

- **`label`** — 1–5 words, naming the choice from the user's perspective. Exactly **one** option in the array ends with the literal English suffix `(Recommended)` — a structural marker, never translated.
- **`description`** — max ~2 sentences, in this order: (1) **what people can do once it is picked** — on one example case walked through every option, so the only thing that changes between options is the outcome; (2) **what they can no longer do**, or what it costs. The recommended option states its limit as plainly as the others, as a limit ("reloading the page ends the access"), never as a virtue ("safer"). How it works inside belongs here only when that is the thing being chosen. Never leave it empty. A variant that changes what people can do ("…unless a 'back to your account' button is built") is an option of its own, never a clause inside another one.
- **`preview`** (single-select only) — a choice between shapes (a screen layout, the columns of a list, the wording of a message) shows each one as an ASCII mock-up or the literal text: a shape described in words is the question users send back.

## Recommendation rule

- Exactly one `(Recommended)` label per question; in `multiSelect: true` at most one — pre-mark multiple defaults in the question text instead (*"I'd start with `not-empty` and `unique`."*).
- Its description ends with the **concrete reason**, in a sentence of its own ("Recommended because …") — an observation from the codebase, a previous answer in the conversation, or a constraint the user stated. Never a generic *"most common choice"*, and never mixed into the outcome: the option must read the same with the tag removed.
- The recommended option is placed **first** in the `options` array.
- **Computed at runtime**: when the recommendation depends on runtime state, compute it, put the `(Recommended)` suffix on that option, and list it first.

## Batching questions

The tool accepts **up to 4 questions per call**. Default to batching every question that is *ready at the same decision point* — each separate call costs the user a full round-trip.

- Batch only **independent** questions: neither the phrasing nor the options of one may depend on the answer to another, and every file needed to phrase them must already be read.
- Each batched question keeps its own `question` / `header` / options / single recommendation; one combined stakes lead-in covering the whole batch is fine.
- Interview questions where the next depends on the previous answer stay sequential — batching is for setup and procedural choices, not discovery.

## Localization

`question`, `header`, every `label` and every `description` are translated to the prose language in `.ai/.language` (see `./language-handling.md`). Stay English regardless: the `(Recommended)` suffix, status enums and technical identifiers (`REQ-N`, `TODO`, `DONE`, file paths, code snippets, YAML keys).

## Worked example

A technical product decision done right, localized: `./asking-questions-example.md`. Read it only when unsure how to phrase a technical choice.
