<div align="center">

# sdd

**Spec-driven development for Claude Code.**<br>
You describe a feature once. sdd writes the spec with you, then plans it, builds it test-first, reviews it and closes it.

**English** · [Italiano](./README.it.md)

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#install)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](./LICENSE)

</div>

---

## In 30 seconds

```shell
/plugin marketplace add gorec96/sdd-skills
/plugin install sdd@sdd-skills
```

```text
/sdd:go customers can apply a discount code at checkout
```

That's it. go asks you questions, shows you the spec, and once you approve it, it works on its own until the feature is reviewed and ready to merge.

## Install

| You need | Why |
|---|---|
| [Claude Code](https://code.claude.com) | sdd is a Claude Code plugin. |
| A git repository | Every task ends in a commit; the review reads the diff since the feature started. |
| Python 3 | The scripts that track where each feature stands. |
| Node.js (`npx`) | The headless browser the review uses to try the running app and the HTML pages meant to be opened as files. |
| [GitHub CLI](https://cli.github.com) (optional) | Lets go open a pull request when the feature closes. |

Install with the two commands above. To have Claude Code offer it to everyone who opens a project, add this to that project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "sdd-skills": { "source": { "source": "github", "repo": "gorec96/sdd-skills" } }
  },
  "enabledPlugins": { "sdd@sdd-skills": true }
}
```

## First run in a project

sdd learns how to check your code from the project's `CLAUDE.md` and the files it imports (such as `@AGENTS.md`): the developer and the reviewer run the commands they name (lint, typecheck, tests). **No commands there means nothing is run**: tasks are committed unchecked and the review reports `Gates skipped`.

### Existing project

1. **Clean working tree.** Commit or stash what you have: the review reads everything changed since the feature started.
2. **`CLAUDE.md` with the commands.** No `CLAUDE.md` yet: run `/init`. Then make sure it lists, one per line, the commands that must pass, for example:

   ```markdown
   ## Checks
   - `npm run lint`
   - `npm run typecheck`
   - `npm test` (needs `docker compose up -d db` first)
   ```

   A command that needs a service first: write it next to the command, as above. The agents start it and stop it afterwards.
3. **Optional: bring over Claude Code's memory.** `/sdd:go set up the project memory` once. It moves what Claude Code remembered about the project into `.ai/memory/` and turns Claude Code's private memory off for this project. See [Project memory](#project-memory).
4. **First feature.** `/sdd:go {what you want}`. The first time, go asks which language to use and saves it in `.ai/.language`.

### New project

sdd builds features on a codebase; it does not choose your stack.

1. `git init`, then create the skeleton: framework, test runner, lint. Commit it.
2. Write a `CLAUDE.md` with the stack and the check commands, as above.
3. `/sdd:go {the first feature}`.

### What sdd writes on its own

| File | When | Check it |
|---|---|---|
| `.ai/.language` | first `/sdd:go` | one line, e.g. `en` |
| `.ai/features/{feature}/` | every feature: spec, tasks, review | nothing to do |
| `.claude/skills/verify/SKILL.md` | first review of an app: how to start, reach and stop it | yes, once: port, start command, test users from your seed data |
| `.ai/memory/`, plus a block in `AGENTS.md`, an `@AGENTS.md` line in `CLAUDE.md`, a line in `.gitignore` | first close (or the memory set-up) | the project memory and its rules, for any coding agent |
| `.ai/BACKLOG.md` | at a close, only what you say yes to | nothing to do |
| `.ai/projects.yml`, and `.ai/projects.local.yml` (git-ignored) | a feature that spans several repositories: their names, and where they are on your computer | nothing to do |
| `.ai/features/{feature}/RECORD.md` in the other repository | at the close of such a feature: that project's part of it | nothing to do |

## Everyday use

| You want | Type |
|---|---|
| A new feature | `/sdd:go customers can save items to a wishlist` |
| A bug fixed | `/sdd:go the order total ignores the discount` |
| An area checked in depth | `/sdd:go check permissions on the admin pages` |
| A large piece of work | `/sdd:go a customer area: orders, returns and invoices` |
| A feature that spans two repositories | `/sdd:go the order page shows the tracking number that shop-api sends`: one spec and one review here, each task built in the project it belongs to; go asks where `shop-api` is and who follows it ([how it works](./docs/how-it-works.md#several-projects-at-once)) |
| A change to a closed feature | `/sdd:go {feature} {the change}` |
| A problem found in a closed feature | `/sdd:go {feature} {the problem}`: no new spec, the review checks what you reported |
| To resume after a break | `/sdd:go` |
| To see where things stand | `/sdd:status` |
| Docs of the code, for people | `/sdd:docs [target directory] [instructions]` |

go recognises the kind of work from your words; when it can't, it asks once. One feature is active per project: for two in parallel, use two branches or two worktrees.

Working in the [Herdr app](https://herdr.dev)? The agents that build in another repository open in terminals of their own under your session: you watch them and answer their permission prompts there, whatever your permission mode.

## What happens after `/sdd:go`

```mermaid
flowchart LR
    you(["You: /sdd:go"]) --> spec{{"Spec<br/>you approve"}}
    spec --> plan["Planner<br/>tasks + technical map"]
    plan --> dev["Developer<br/>test first → code → commit"]
    dev --> review["Reviewer<br/>spec, tests, live app"]
    review -->|findings| dev
    review -->|approved| close{{"Close<br/>you choose: PR / merge / leave"}}
```

**You are asked only:**

1. **The interview**: one question at a time, each with a recommended answer.
2. **The spec**: requirements, edge cases, out of scope and, when you are on the main branch, the new branch it will be built on. No code is written before you approve it.
3. **The merge**: open a pull request, merge, or leave the branch as it is, once for every project the feature touched.

Plus a question an agent cannot settle on its own, what go needs about another repository (where it is, who follows it, open work in it), and which leftover ideas go into the backlog.

**In between**, go posts one line per milestone:

```text
▶ Task 02 — discount code at checkout · sonnet, medium
✓ Task 02 — commit 1a2b3c4
▶ Review 2 · opus, high
✓ Review 2 — NEEDS-CHANGES: 2 must-fix, 1 nit
▶ Fixes after review 2 · sonnet, high
✓ Fixes — commit 5d6e7f8
```

**At the end** you get: what changed, what was verified and what was not, the decisions taken, and how to try the feature in the running app. The report is made of short lists and closes with a numbered block of what waits on you: what to do by hand (migrations, variables), then what to judge.

Close the session whenever you want: the state is in `.ai/`, and `/sdd:go` resumes from the next step.

Details on each agent, the files and the memory: **[How sdd works](./docs/how-it-works.md)**.

## Project memory

What the agents learn about the project stays in the repository, as plain Markdown: the terms the project uses, the decisions with their reason, the traps, your preferences. Every session starts from it, and so does every teammate.

```text
.ai/memory/            committed, shared with the team
├── MEMORY.md          the index: one line per area
└── checkout.md        one file per area of the product
.ai/memory.local/      personal, git-ignored, same layout
```

An area file:

```markdown
# Checkout

Cart, discount codes and payment.

## Terms

### Discount code
A code the customer types at checkout to lower the total. One per order.
_Avoid_: coupon (the marketing team uses it for printed vouchers)

## Decisions

- **Totals rounded once**: the total is rounded only at the end, never per line. Why: per-line rounding was off by a cent on large orders.

## Gotchas

- **Payment sandbox**: the sandbox rejects amounts under 0.50; tests use 1.00 or more.
```

### How it works

| When | What happens |
|---|---|
| Every session starts | The project's `AGENTS.md` imports both indexes, so Claude Code loads them; the agent opens an area file before working on that area. |
| Every agent starts | It gets the same indexes. Spec and plan use the settled terms, never their synonyms. |
| In any session, once the rules are in `AGENTS.md` | When you correct the agent, state a preference or settle a term, it writes it down without being asked: in `.ai/memory/` if a teammate needs it, otherwise in `.ai/memory.local/`. |
| A review approves a feature | The reviewer adds the decisions and traps the feature taught, each checked on the code first, and corrects or deletes the entries the new code made wrong. |
| The close | You see every line added or removed, word for word, in the final report. The memory is committed with the close. |
| Another coding agent works on the project | It follows the same rules, written in the project's `AGENTS.md`. |

It never holds secrets, credentials or customer data, nor what the repository already says (code structure, git history, specs).

### Configure it

| You want | Do this |
|---|---|
| To set it up now and bring over Claude Code's memory | `/sdd:go set up the project memory`. It writes the rules into `AGENTS.md`, adds `@AGENTS.md` to `CLAUDE.md` and `.ai/memory.local/` to `.gitignore`, moves Claude Code's memories into the area files, correcting what the code proves false, turns Claude Code's own memory off (`"autoMemoryEnabled": false` in `.claude/settings.json`) and asks before committing. Without this step the memory starts at the first close that has something to record, with nothing brought over. |
| A project whose memory an earlier version set up | go says so in its first message. `/sdd:go update the memory block` rewrites the memory rules in `AGENTS.md`, and asks before committing; nothing else changes. Until then sessions outside go follow the older rules, and with the oldest ones agents start without the indexes and can miss what the memory says about an area. |
| To keep Claude Code's own memory on as well | Put `"autoMemoryEnabled": true` in `.claude/settings.json` before the set-up: a value already there is kept. |
| The memory on your machine only | Add `.ai/memory/` to `.gitignore`. |
| To fix or delete an entry | Edit the area file by hand, or tell the agent ("forget that…", "from now on…"). It updates the index too. |
| To shorten entries that grew too long | `/sdd:go compact the project memory`. It rewrites only the entries the check flags (the long ones): the meaning stays in the term, a rule becomes a decision of its own, history goes, a sentence leaves as already in the code only once it is found there, and one the code proves false is corrected. It asks before committing. |
| To check the entries against the code | `/sdd:go check the project memory`, or only some areas (`check the memory about billing`). It reads the code behind every entry, corrects what is false and removes the entries about code that is gone. A rule the code does not follow may be a bug: it stays, with a note that says so, and the report lists it. It asks before committing. On a large memory it uses many tokens, so past 60 entries it first asks whether to check all of them or only some areas. |
| The whole index loaded at every start | Keep the areas few and the index short: every session and every agent reads all of it. |

## Code rules in every session

Also when you write to Claude without `/sdd:go`, in any project, sdd gives it a few rules for writing only the code that is needed:

- do not build what nobody asked for;
- use what the project already has first, then the standard library, and only then new code;
- fix a bug at its cause, not where it shows;
- never cut input checks, error handling, security, accessibility or tests to make it shorter.

Your instructions and the project's come first. A vague request gets a smaller version: "build me an app to track expenses" comes without editing entries or exporting them, and Claude tells you what it left out.

To turn them off, open `/config` and switch off **Code rules in every session**, or add this to your `~/.claude/settings.json`:

```json
{
  "pluginConfigs": { "sdd@sdd-skills": { "options": { "code_rules": false } } }
}
```

It takes effect from the next session. The agents of `/sdd:go` have rules of their own and do not change.

## Updates

Installed plugins update when a new version is published. To stay on one version, add `"ref": "vX.Y.Z"` (a [release tag](https://github.com/gorec96/sdd-skills/releases)) to the `source` in the settings above.

## License

[MIT](./LICENSE)
