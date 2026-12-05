<div align="center">

# sdd

**Spec-driven development for Claude Code.**<br>
Describe the feature once. Get it specified, planned, built test-first, reviewed and closed.

**English** · [Italiano](./README.it.md)

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#install)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](./LICENSE)

</div>

---

## Why

Asking a coding agent for a whole feature in one chat works until it doesn't: the context fills up, the rules you agreed on at the start get lost in a compaction, the tests come last, if at all, and "done" means "the agent says it's done".

sdd turns that chat into a short, repeatable process. You talk to one command, `/sdd:go`. It agrees **what** to build with you in a written spec, then hands each phase to a dedicated agent that starts fresh, follows its own rules, and leaves its work on disk. You are asked only the decisions that are yours.

## What you get

- **One entry point.** A feature, a bug, an audit of an area, a large piece of work, work across several projects, or maintenance: `/sdd:go` recognises which and runs the right path.
- **A spec you approve before any code.** Requirements, edge cases and what is out of scope, written with you one question at a time.
- **Test-first, one task at a time.** The work is split into small tasks; each one gets a failing test first, then the code, then a commit once the project's checks are green.
- **A real review.** The finished feature is checked against its spec, the project's full test suite and checks run again, and the app is started and tried in a headless browser. Findings are fixed before the feature can close.
- **The right model for each job.** Opus for planning, reviews, risky tasks and must-fix fixes; Sonnet for the rest.
- **Nothing to remember.** Every step's state is in files under `.ai/`: close the session, come back tomorrow, type `/sdd:go`, and it picks up where it stopped.
- **Project memory any agent can read.** Terms, decisions and gotchas live in plain Markdown inside the repository, shared with the team.
- **Your language.** Questions, reports and documents are written in the language you choose.

## Install

In Claude Code:

```shell
/plugin marketplace add gorec96/sdd-skills
/plugin install sdd@sdd-skills
```

To have Claude Code offer it to everyone who opens a project, add this to that project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "sdd-skills": { "source": { "source": "github", "repo": "gorec96/sdd-skills" } }
  },
  "enabledPlugins": { "sdd@sdd-skills": true }
}
```

### Requirements

| What | Why |
|---|---|
| [Claude Code](https://code.claude.com) | sdd is a Claude Code plugin. |
| A git repository | Every task ends in a commit; the review reads the diff since the feature started. |
| Python 3 | The scripts that track where each feature stands. |
| Node.js (`npx`) | The headless browser the review uses to try the running app. |
| [GitHub CLI](https://cli.github.com) (optional) | Lets go open a pull request when the feature closes. |

## Your first feature

```text
/sdd:go customers can apply a discount code at checkout
```

1. **The interview.** go reads the project, then asks what it cannot find there, one question at a time, each with a recommended answer.
2. **The spec.** You read the draft (requirements, edge cases, out of scope) and approve it. This is the first stop. On the main branch, the draft also names the branch the feature gets, in the project's naming; branches and commits follow the project's conventions, Conventional Commits when it has none.
3. **The work.** go runs the agents in the background and posts one line per milestone:

   ```text
   ▶ Task 02 — discount code at checkout · sonnet, medium
   ✓ Task 02 — commit 1a2b3c4
   ▶ Review 2 · opus, high
   ✓ Review 2 — NEEDS-CHANGES: 2 must-fix, 1 nit
   ▶ Fixes after review 2 · opus, high
   ✓ Fixes — commit 5d6e7f8
   ```

4. **The close.** Once the review approves, go reports what changed, what was and was not verified, what you must do by hand and which decisions were taken, and ends with how to try the feature in the running app. If the feature is on its own branch, it asks the last question: open a pull request, merge, or leave the branch as it is.

Want it to run without stopping? `/sdd:go --auto …` takes the recommended answer at every question and lists what it decided. The merge is still asked.

## Commands

| Command | What it does |
|---|---|
| `/sdd:go [--auto] [what you want]` | The entry point. Starts new work from your description, or resumes the active feature when called alone. In a workspace that groups several projects, it plans a feature that spans them. |
| `/sdd:status` | Read-only: the active feature, its phase, task progress, review status and what `/sdd:go` does next. |
| `/sdd:docs [target directory] [instructions]` | Writes the technical docs of the code for people: one page per feature plus a single-file HTML site. Outside the feature cycle. |

## How it works

```mermaid
flowchart LR
    you(["You: /sdd:go"]) --> spec{{"Spec<br/>you approve"}}
    spec --> plan["Planner<br/>tasks + technical map"]
    plan --> dev["Developer<br/>test first → code → commit"]
    dev --> review["Reviewer<br/>spec, tests, live app"]
    review -->|findings| dev
    review -->|approved| close{{"Close<br/>you choose: PR / merge / leave"}}
```

The full picture (the kinds of work, where go stops, each agent's job, the files it leaves in your repository, memory and resuming) is in **[How sdd works](./docs/how-it-works.md)**.

## Staying up to date

Installed plugins update when a new version is published. To stay on one version, add `"ref": "vX.Y.Z"` (a [release tag](https://github.com/gorec96/sdd-skills/releases)) to the `source` in the settings above.

## License

[MIT](./LICENSE)
