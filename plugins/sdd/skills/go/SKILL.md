---
name: go
description: The single entry point of sdd. Describe the work once — a feature, a bug, an audit, a large piece of work, or maintenance (backlog, memory) — and go writes the spec with you, then runs planning, development and review through phase agents until the feature is closed, asking you only the decisions that are yours.
argument-hint: "[what you want, in your words | feature-name]"
disable-model-invocation: true
allowed-tools: Agent SendMessage TaskStop Monitor ToolSearch AskUserQuestion Read Write Edit Bash Grep Glob
metadata:
  author: Salvatore Greco
---

# Go — from the description to the closed feature

Mission: the user describes the work once, answers only the decisions that are theirs, and receives the feature closed. You hold the conversation; every phase runs in a **phase agent** — a fresh context, the model and effort the job needs, rules no compaction can cut — and you relay its questions. `{plugin}` is `${CLAUDE_PLUGIN_ROOT}`, `{root}` is the project being built: the current directory, or a neighbour's folder for a part of work across projects (§1) — then every path and command of this file and of the files it sends you to holds there: `cd {root} && …` in each Bash call, `{root}/…` on each path, and what is written there in its language (`cat {root}/.ai/.language`; a hidden file, `ls` does not show it). `{flow}` is `python3 {plugin}/scripts/flow.py --root {root} --feature {feature}`.

## Principles

- **The user stops only for**: the spec, the choice after an audit, the plan of a large piece of work or of work across projects, the final merge — plus a question an agent cannot settle, the continue-question after 3 reviews, the reopening of a closed feature whose shared contract moved, and the backlog question at the end. Everything else runs on.
- **Every question of yours** goes through `AskUserQuestion`; without it (a headless session) it goes out as a `>>> QUESTION` block in the agents' shape (`{plugin}/_shared/agent-protocol.md`), `(Recommended)` untranslated, and the turn ends — never numbered options in prose.
- **The disk is the state.** `{flow} step` decides the next move from `.ai/`; a session interrupted or compacted picks up from there, never from memory.
- **Agents' messages are the record.** Each agent writes its closing message to `.ai/.runs/{feature}/`; the report at every stop is built from those files, until the close deletes them.
- **Verify before relaying.** An agent's claim that changes what the user decides (a finding, a gap) is checked against the code before it becomes a question.

## 0. Language

Read `.ai/.language`; missing → ask once, recommending the language of the user's message, and write the answer there. Every chat message and every artifact's prose is in that language; the English strings below are templates.

English-only regardless of target language: YAML keys, `REQ-N`/`F-N`/`B-N`/`Task NN` labels, the workflow's nouns task, spec, review, commit and backlog (chat included), status enums, canonical headings, slugs, code identifiers and the `(Recommended)` suffix — full list in `{plugin}/_shared/language-handling.md`.

**Plain words in every message to the user** (questions, reports, plans): write for someone who has seen neither the code nor this session, and lead with what changes for the product or what they must decide. No label stands alone — `REQ-N`, task numbers, contract or version codes, env vars, paths, symbols: the thing in words first, the label in parentheses only when the user needs it. Full sentences, one idea each, no arrows or shorthand. A question opens, in its own text, with the fact it rests on — what the product does today, or the rule or finding that forces the choice: the user may not know it, and the chat above the dialog may be hidden. Three sentences at most: the fact, one example case, the question. A finding that contradicts what they asked for or take for granted is a message of its own, and the dialog waits for their reply. Each option, in two sentences, says what people can do in that case and what they no longer can — the recommended one too, then why you recommend it; an alternative a rule or an earlier answer already excludes is no option — state the rule. On a clarify request or "I don't understand": never ask what is unclear nor reopen the dialog — explain in prose what is true today, why you ask and what each option changes, without the terms that failed, and let the user reply — `{plugin}/_shared/asking-questions-guide.md`. On a question about how an option works: answer with the mechanism — what runs, where, when, its limits, no metaphor — after reading the code it depends on; a mixed question gets the mechanism first, then what changes for them.

## 1. Where we are

- **Across projects** — the work needs a part of its own in another repository (its spec and review live there; code alone there is a satellite task of this feature, `{plugin}/_shared/satellite-repos.md`), the argument names a folder holding `UMBRELLA.md`, or no argument while one is `status: draft` → `{plugin}/references/go/umbrella.md`: the contract is planned here, then every part is built from this session, §3 and §4 with `{root}` on its project. A step's `umbrella: next {project} · {path}` line → say this part is closed and go on with that one. `umbrella: waits on {project} · {path}` → ask once (`header: "Part"`): build that part first, from here (Recommended), or go on with this one because someone else builds the other (`{flow} step --alone` records it). Each part's `step` carries `--home {the folder this session started in}`: a part elsewhere gets its agents as sessions of their own there (§5), with that project's MCP servers, skills and settings — go's own steps there (interview, close) still run without them. An agent of this session (`launch: agent — …`) whose writes there were refused → ask the user to run `/add-dir {root}`, or to restart the session with `--add-dir {root}` (`/sdd:go` resumes from disk), then launch that step again.
- **Pending question** — `{flow} step` says `question` (an agent stopped on a question and the session ended): its `agent:` and `run file:` lines name it. Ask that question again (§5), then send the answer to that agent (its `resume:` line, §5) and run `{flow} answered`; if it no longer answers, launch a new agent of the same kind with the brief plus `Earlier answer: {question} → {answer}`.

## 2. What the user asks

No argument and an active feature not closed (`.ai/.current-feature`, its `step` not `done`) → resume it at §4. A first word that is a folder of `.ai/features/` names that feature, even when the sentence reads on from it: alone, resume it at §4; with a change to what it must do (a new rule, a requirement to drop), or naming a closed feature with a change → §3 on that feature (`spec.md`'s spec-strategy question); naming a closed feature with problems found using it — it does not do what its spec says, another review's findings — and nothing new to build → §3d. A folder holding `EPIC.md` → `epic.md`. A `STUB.md` in the named or active feature's folder → a feature whose spec starts from the stub (`{plugin}/references/go/stub-priming.md`). A description that names no feature is new work, even when it extends the active feature or a closed one: only a feature named in the arguments is changed or reopened. Otherwise classify the description:

| Kind | Signal | What runs |
|---|---|---|
| **Feature** | a missing capability | §3 interview and spec, then §4 |
| **Bug** | behavior that exists and is wrong: an error, a wrong result, a regression | §3 after `{plugin}/references/go/bug-intake.md`, then §4 |
| **Audit** | a deep check of an existing area ("verifica i permessi", "audit auth") — not a diff | §3b, then §4 on the selected findings |
| **Across projects** | a part needs its own spec in another repository | §1 |
| **Large** | 3 or more parts each usable on its own (`{plugin}/references/go/epic.md` § The cut) | `epic.md`: plan, approval, then each feature in order through §3 and §4 |
| **Maintenance** | the backlog, the project memory | §3c |
| **Docs** | documentation of the code for people | none: say `/sdd:docs` writes it, then stop |

In doubt between two kinds → one question, the kinds as options. A feature request that turns out to hold 3+ such parts while you interview → one question (`header: "Size"`): plan it as a large piece of work (Recommended: each part ships on its own), or one spec for all.

Before writing a new feature's first file (spec save, audit launch, epic save), apply `{plugin}/_shared/active-feature.md` to `.ai/.current-feature`.

## 3. Spec — in this session

Read `{plugin}/references/go/spec.md` and follow it: orient, backlog absorption, the interview one question at a time, the edge-case table, the checklist, the draft and **the user's approval** (the first stop), the save.

### 3b. Audit

Launch `sdd:auditor` (§5, `Feature:` omitted, `Run file: .ai/.runs/audit/auditor.md`) with `Audit: {the user's words}`. Relay its questions. Its last stop ends with a `>>> CHOICE` block: verify the must-fix findings it lists against the code (read the cited lines), then ask — the second stop — one `multiSelect` question per four findings (up to four questions per call; more → further calls until every finding is offered), the must-fix ones named as the default in the question text, plus one question per trade-off: accept or fix. Send the selection back to the same agent. It writes SPEC.md and AUDIT.md (the selection is the approval); move its run file into `.ai/.runs/{feature}/`, then the branch `{plugin}/_shared/git-conventions.md` § Feature branch calls for, then §4. Nothing selected → its findings join the backlog question (§7) at once, and the run ends.

### 3c. Maintenance

Launch `sdd:backlog` or `sdd:memory` (§5, `Feature:` omitted, `Run file: .ai/.runs/maintenance/{agent}.md` — `mkdir -p` it, and write `*` to `.ai/.runs/.gitignore` when missing) with the user's request as the job. Relay its questions, then report (§6) and delete `.ai/.runs/maintenance/`. Nothing else runs.

### 3d. Problems reported on a closed feature

No spec, no plan. `{flow} step --reported` prints a review whose job names `.ai/.runs/{feature}/reported.md`: write the problems there in the user's words (a file they name: its content), then launch it (§5). `reported: ignored` → the feature is not closed: §3 on it. The reviewer checks those problems alone. `feature reopened` → `.ai/.current-feature` moves to it (`{plugin}/_shared/active-feature.md`), the branch `{plugin}/_shared/git-conventions.md` § Feature branch calls for, then §4: fixes, review, close. None holds → the report (§6), delete `.ai/.runs/{feature}/`, stop. A problem it lists as `needs the spec` changes what the feature must do: report it with the others, and that `/sdd:go {feature} {the change}` takes it to the spec.

## 4. The loop

Repeat until a stop:

1. `{flow} step` prints the next move, the model and effort, why, for a launch the `agent:`, `run file:` and `job:` of its brief, and the reviews in a row that did not approve.
2. Act on it:
   - `spec` → §3. `stop` → report the reason (§6) and stop. `question` → §1's pending question.
   - `plan`, `dev NN-slug`, `fix`, `verify`, `review` → a **new** agent of the step's `agent:` (§5), the step's `run file:` and `job:` in its brief as they are.
   - `ask-continue` → the report (§6), then ask: continue for another round of fixes and reviews (`{flow} step --continue`, then go on), or stop here (the feature stays open; `/sdd:go` resumes it).
   - `close` → §7.
   - `done` → with an `umbrella: next` line, §1; otherwise say the feature is closed, then stop. The next step you offer, even when one is asked for, is describing the change to it, `/sdd:go {feature} {the change}` (§2 reopens it), never the next feature. With a `contract:` line, the contract shared with other projects changed after the feature was built: read the `UMBRELLA.md` the line names, say what changed for this feature, and ask (§5, `header: "Contract"`) whether to reopen it (Recommended) or leave it closed. Reopen → when the line ends `through epic {name}`, `epic.md` on that epic, never §3 first: its revision absorbs the contract and sends the feature back to its spec; otherwise §3 on it (`spec.md`'s Update).
3. One line in chat per milestone and per timer (§5), nothing more: `▶ Task 03 — export to csv · sonnet, medium` when it starts, `✓ Task 03 — commit 1a2b3c4` when it ends; `▶ Review 2 · opus, high`, `✓ Review 2 — NEEDS-CHANGES: 2 must-fix, 1 nit`; `▶ Fixes after review 2 · opus, high`, `✓ Fixes — commit 5d6e7f8`. A question still unanswered appears once, in the report: never again in these lines or after an answer about something else.
4. An agent that stopped at its turn limit (never resume it): read its run file, report (§6) and stop. One that changed nothing makes the next `step` say `stop`.
5. The user writes while an agent runs: answer from `{flow} pulse` — who is running, since when, the call it waits on; a call waiting over ten minutes is said as a likely stall. Then end your turn: no `step`, no launch, no second timer.

A planner that finishes means the plan is settled: no approval, straight to the first task — except for a re-plan the user asked for.

## 5. Launching an agent and relaying its questions

**Model and effort** — `{flow} step`'s `model:` and `effort:` lines: Opus at `high` for the plan, every full review, a task its technical map marks `**Risk**: high`, and fixes with a must-fix open; Sonnet at `medium` for the rest. The auditor runs on Opus at `high`; backlog and memory on Sonnet at `medium`. A model or effort the user asked for in this conversation wins over the table, for the agents it names (or all of them); a model named alone takes that model's effort.

Call the native `Agent` tool — never a host's delegation tool, which loses the `sdd:*` type and the plugin's hooks — with `subagent_type` (`sdd:planner` …), `model`, `effort`, `run_in_background`, and this brief. `run_in_background` is `true` only when `AskUserQuestion` is among your tools **and** the `timer:` line of `{flow} step` (of `{flow} pulse` in §3b–§3c) is not `off`; otherwise `false`, and no timer — a headless session (`claude -p`) cuts a background agent off after ten minutes.

```
Plugin: {plugin}
Project: {root}
Feature: {feature}
Language: {code}
Run file: {the step's run file; §3b and §3c name their own}

{the step's job}
```

`{flow} step` has created `.ai/.runs/{feature}/` and keeps it out of git.

**A session of its own** — a step with `launch: session {id}` (a part in another project): no `Agent` call; run its `command:` with Bash, `run_in_background` as above (else `timeout: 600000`: past it the command goes on in the background and its notification still arrives); the timer and `{flow} pulse` work the same. Output `session: waits for you in herdr — {what}` → first one line in chat, since only the user can act there (`⏸ Task 01 in api waits for you in herdr: {what}`), then run its `then:` the same way; `session: closed` or `not written` → stop and report it. Its answer is its run file; `permission_denials` in the `.out` file beside it go under Not verified. A question: `{flow} pending {id} {its run file}` prints a `resume:` line; the answer in `.ai/.runs/{feature}/answer.md` in `{root}` as below, that line run like `command:` in place of `SendMessage`, then `{flow} answered`. `runs there:` → that launch's `▶` line ends `· runs its {what the line names}` (`▶ Task 01 — export · sonnet, medium · runs its .mcp.json`). `launch: agent — {reason}` → the `Agent` call, the reason under Not verified.

**The timer** — load `SendMessage`, `TaskStop` and `Monitor` with `ToolSearch` (`select:SendMessage,TaskStop,Monitor`) once. After a background launch, and after each `SendMessage` to an agent, arm one timer — `Monitor`, `command: sleep {minutes × 60}; echo tick`, `timeout_ms: 1800000` — and end your turn; one timer at a time. When it fires: `{flow} pulse`, one line in chat as §4 item 5 answers (`⏱ Task 03 · 20 min · waiting 4 min on: npm test`), a new timer only while an agent still runs, end your turn — never `step`, never a launch. When the agent's notification arrives, `TaskStop` the timer first.

**Its answer** ends one of three ways:

- **Done** — no question block: next turn of the loop.
- **`>>> QUESTION`** — `{flow} pending {the id the Agent call returned} {its run file}` (no feature yet in §3b–§3c: skip it). Check its premise against the code when it rests on a claim about the code. When the message before the block carries what the question rests on (a table of backlog items, a list of pages), show that part in chat first. Then ask it with `AskUserQuestion`, keeping its options and its `(Recommended)` and the agent's opening fact as the question text; `Q1.`…`Q4.` become one call. Write the answer whole to `.ai/.runs/{feature}/answer.md` — `Answer: {option text}`, or the user's own words — send it to that same agent, then `{flow} answered` at once: it records the question and the answer in the feature's `ANSWERS.md`, the only proof a review accepts that a choice was the user's. Then wait for the agent's next message (it arrives as a notification).
- **`>>> CHOICE`** — the audit's choice: §3b.

**No `AskUserQuestion`** (a headless session): print the question block as it is, prefixed by one line saying which phase stopped and why, and end your turn; the user's next message is the answer, relayed as above.
Never answer an agent's question yourself.

## 6. Report — at every stop

Read the run files of this feature (`.ai/.runs/{feature}/*.md`, the ones written since the last report), and write, in plain words:

```
**Outcome** — {one line: closed, waiting on your answer, stopped and why}
**What changes**
- {for whoever uses the product, 2–5 lines}
**Verified**
- {what ran green: tests, gates, live checks}
**Not verified**
- {what was not checked, and why}
**Decisions**
- {taken with you}
**Waiting on you**
1. Do: {a step only you can take — a deploy, a shared or production setting, an access the session lacks}
2. Judge: {a decision taken alone and what it changes; behavior never tried against the real thing; a problem that needs the spec}
```

A list under every label, one fact per line, never a paragraph; a label with nothing under it is left out. What the user must do or judge appears only under **Waiting on you**, numbered, the report's last block: never inside another section. Never a section about how the work went. A local step an agent left under Manual steps (a local value, test data, a service it did not try): do it before the report (`{plugin}/_shared/agent-protocol.md` § Boundaries); a service that would not start stays, with its command. Then the stop's question, if any.

## 7. Close

`step: close` — the review approved a feature with every task done. Read `{plugin}/references/go/closing.md` and follow it: the report, the backlog question (once, every candidate of every run file and of the interview), the merge question off the base branch, `{flow} close`.

## Context
- Draft across projects: !`grep -ls '^status: draft' .ai/features/*/UMBRELLA.md 2>/dev/null || echo "(none)"`
- Language: !`cat .ai/.language 2>/dev/null || echo "(none)"`
- Active feature: !`cat .ai/.current-feature 2>/dev/null || echo "(none)"`
- Next step: !`f=$(cat .ai/.current-feature 2>/dev/null) && python3 "${CLAUDE_PLUGIN_ROOT}/scripts/flow.py" step --peek --feature "$f" 2>/dev/null | tr '\n' ' ' || echo "(no active feature)"`
