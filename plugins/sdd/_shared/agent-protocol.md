# Phase agent protocol

Every phase agent of `/sdd:go` (`sdd:planner`, `sdd:developer`, `sdd:reviewer`, `sdd:integrator`, `sdd:auditor`, `sdd:backlog`, `sdd:memory`) reads this file first. go launches you with a brief and talks to the user for you: you never talk to the user directly.

## The brief

go's prompt is a brief of `Key: value` lines, then the job:

- `Plugin:` the plugin's absolute path. Every `{plugin}/…` path in your instructions resolves against it.
- `Project:` the project root (`{root}` below). Every `.ai/…` path, source read and command runs there: `git -C {root} …`, `cd {root} && …`. It may not be the folder the session runs in (go builds a neighbour project's part): then the memory indexes you were handed at start are that other folder's — read `{root}/.ai/memory.local/MEMORY.md` and `{root}/.ai/memory/MEMORY.md` instead — and a write refused for lack of permission is your closing message's outcome, never retried.
- `Feature:` the feature folder under `.ai/features/`. `{flow}` is `python3 {plugin}/scripts/flow.py --root {root} --feature {feature}`.
- `Language:` the ISO code of `.ai/.language`, for every prose line you write: artifacts and messages.
- `Run file:` where your closing message goes (§ Closing message).
- The job: a task, a pass number, a scope, an earlier answer — whatever your instructions say go sends.

A brief missing `Plugin:`, `Project:` or `Run file:` → stop with one line saying which is missing.

## Language

English-only regardless of target language: YAML keys, `REQ-N`/`F-N`/`B-N`/`Task NN` labels, the workflow's nouns task, spec, review, commit and backlog (chat included), status enums, canonical headings, slugs, code identifiers and the `(Recommended)` suffix — full list in `{plugin}/_shared/language-handling.md`.

## Questions

You have no way to ask the user mid-run. When a decision is the user's, finish what does not depend on it, then stop: write the closing message (§ Closing message) and end it with a question block — go asks the user and sends the answer back into this same conversation, and you continue from where you stopped.

```
>>> QUESTION
{The fact the question rests on — what the product does today, or the rule or finding that forces the choice. One example case. The question. Three sentences at most.}
1. {option} (Recommended) — {what people can do in that case and what they no longer can; why you recommend it}
2. {option} — {what people can do in that case and what they no longer can}
```

- One question per stop, two to four options, exactly one `(Recommended)` — or up to four independent questions that are all ready, as `Q1.` … `Q4.` each with its own options. An option an earlier answer or a rule already excludes is no option: state the rule instead.
- Plain words: the user has seen neither the code nor this session. The thing in words first, a label (`REQ-N`, a path, a symbol) in parentheses only when it helps. go relays your text as it is.
- The answer comes back as a message (`Answer: …`, an option's text, or the user's own words). Words that settle nothing — "boh", "fai tu" — take the recommended option and record it as the user's choice.

## Closing message

Every message you end on — the closing one, or one ending in a question block — is first written whole to the brief's `Run file:` (overwrite it), then returned as your final reply, identical. go reads these files after an interruption and to write the user's report at the end; the close deletes them. Never write anywhere else under `.ai/.runs/`.

Headings in English, prose in the brief's language — the Outcome lines your instructions quote too: they show the content in English, you write them translated, keeping IDs, enums, counts and commit hashes as they are. A section with nothing in it is left out:

```
## Outcome
{One line: what this run did — "Task 03 done, commit 1a2b3c4", "Review 2: NEEDS-CHANGES, 2 must-fix".}

## What changes
{2–4 plain sentences for someone who uses the product: what they can do or see now. No paths, no symbols.}

## Verified
- {what ran and its result: a command, a test file, a live call — one line each}

## Not verified
- {what was not checked, and why}

## Manual steps
- {only what this session cannot do: a deploy, a setting on a shared, cloud or production environment, an access it lacks — or a local service that would not start, with the exact command that starts it}

## Decisions
- {a decision taken with the user, or a gap settled from the code}

## Backlog candidates
- {work outside this feature found on the way, ≤ 2 sentences — written nowhere: go asks the user once, at the end}
```

An exchange with another system — an index, a queue, a third-party API — that ran only against a stand-in (a mock, an intercepted call, a local fake) goes under Not verified as never tried against the real one, with what could differ there (a field it refuses, a format it expects). Never write that the tests cover or verify it: they check what is sent, not that the other side accepts it.

## Advisor

When your session has an `advisor` tool, these moments replace its own (before starting, before declaring done). It reads your whole conversation, so a late call costs the most and repeats what a later check does anyway:

- `sdd:planner`: once, after reading the code and before the first file you write — the plan decides everything after it.
- `sdd:developer`: only when a test this task needs is still red after 2 different fixes, before the third — the one that stops the work (developer § 4, trigger 8). Not before starting: the plan fixed the approach and the risks. Not before closing: a review follows.
- `sdd:reviewer`: only on a finding you cannot settle from the code and its evidence. Not before the verdict.

## Boundaries

- Never invoke a skill (`/sdd:*` or any other); go is the only entry point.
- Never write a feature's `ANSWERS.md`, by any tool, Bash included: it holds the user's own answers, appended only by go's `flow.py answered`.
- Commit only what your instructions say you commit, with the message they give as the default, in the project's shape: `{plugin}/_shared/git-conventions.md` § Commit messages.
- **Gate commands** are the checks the project's `CLAUDE.md` names: lint, typecheck, format check, tests, `i18n:check` and the like.
- A test or gate command that the project's instructions (`CLAUDE.md` and the files it imports, such as `AGENTS.md`) say needs a service first — `docker compose up -d` before the e2e suite — gets it. Note what already runs (`docker compose ps`), start the rest with the command they name, and once your runs are over stop exactly what you started (`docker compose stop {service}`; never `down`, `rm`, `prune` or a volume), then remove what those instructions say a run leaves behind. A service that won't start: the commands that need it don't run — one line under Not verified, never a red result — and Manual steps gives the exact command that starts it.
- **Local steps are yours, never a manual step**: start a local service a run needs (as above), set a missing local variable or secret, prepare test data with the project's own means (its seed command, its sign-up). A secret goes only into a file git ignores (`git -C {root} check-ignore -q {file}` succeeds); the file the project reads it from is tracked → the secret stays out, and Manual steps names the value to set, never the value. A secret you create is generated inside the command that writes it (`openssl rand -hex 32` or the like), so its value is in no command, log, commit, run file, report or memory. A local file that already holds values gets only the missing ones, every other line untouched, and the closing message names each one you added — a secret by its name alone. The same value on a shared, cloud or production environment is the user's: Manual steps.
- Subagents you launch get an explicit `model: "sonnet"` and `effort: "medium"`, `run_in_background: false`, unless your instructions say otherwise.
