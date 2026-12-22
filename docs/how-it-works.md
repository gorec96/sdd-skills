# How sdd works

**English** · [Italiano](./how-it-works.it.md)

You describe the work to `/sdd:go`. go writes the spec with you, then runs each phase through a dedicated agent until the feature is closed. This page explains what happens at each step, where you are asked something, and what stays in your repository.

- [The flow](#the-flow)
- [Kinds of work](#kinds-of-work)
- [When go asks you something](#when-go-asks-you-something)
- [The agents](#the-agents)
- [While the agents work](#while-the-agents-work)
- [The close](#the-close)
- [What stays in your repository](#what-stays-in-your-repository)
- [Project memory](#project-memory)
- [Interruptions and resuming](#interruptions-and-resuming)
- [Several projects at once](#several-projects-at-once)

## The flow

Hexagons are where go waits for you.

```mermaid
flowchart TD
    start(["/sdd:go"]) -->|feature or bug| spec["go: interview → SPEC.md<br/>(bug: finds the cause first)"]
    spec --> approve{{"You approve the spec"}}
    approve --> plan["planner<br/>splits the work into tasks"]
    start -->|audit of an area| audit["auditor<br/>checks the area's rules<br/>on every entry point"]
    audit --> choose{{"You choose<br/>which findings to fix"}}
    choose -->|SPEC.md from the selection| plan
    plan --> dev["developer, one per task<br/>test first → code → commit"]
    dev -->|next task| dev
    dev -->|all tasks done| review["reviewer<br/>code vs spec, tests, live app check"]
    review -->|findings| fix["developer<br/>fixes → commit"]
    fix --> review
    review -->|approved| close["go: backlog proposals"]
    close --> merge{{"You choose<br/>pull request / merge / leave"}}
    merge --> report["go: report and how to try it"]
```

## Kinds of work

go reads your request and picks the path. When it cannot tell, it asks you once.

| You ask for | Example | What happens |
|---|---|---|
| **A feature** | "customers can save items to a wishlist" | Interview, spec, then plan, tasks and review. |
| **A bug** | "the order total ignores the discount" | go looks for the cause in the code first, then writes a spec for the fix with you. |
| **A problem in a closed feature** | "wishlist: the counter stays at zero after I add an item" | No new spec and no new plan. The reviewer checks what you reported; what holds is fixed on a new branch and reviewed again, then the feature closes as usual. A request that changes what the feature must do goes to its spec instead. |
| **An audit** | "check permissions on the admin pages" | The auditor states the rules of that area and checks every entry point against them. You choose which findings to fix; those become the spec. |
| **Large work** | "a customer area: orders, returns and invoices" | go plans it as three or more features, each usable on its own, in order. You approve the plan; then each feature goes through its own spec and cycle. |
| **Maintenance** | "tidy up the backlog", "set up the project memory" | The matching agent does the job and reports. No spec, no review. |

Technical docs of the code, for people, are a separate command: `/sdd:docs` writes them in the session, out of the feature cycle.

## When go asks you something

go stops only for:

- **the spec**: you read and approve the draft before any code is written. When you are on the main branch, or on a branch that holds a feature already closed, the draft also names the new branch the work will be built on, in the project's naming (`feat/…` for a feature and `fix/…` for a bug when the project has none); you can rename it or stay where you are. Every commit follows the project's commit style, Conventional Commits when it has none;
- **the choice after an audit**: which findings to fix and which trade-offs to accept; the fixes then go on a new branch (`fix/…` when the project has no naming), named in the report;
- **the plan of a large piece of work**: the features, their order and the new branch they are built on;
- **the plan of a feature across projects**: the contract between them and each project's part;
- **the merge**: pull request, local merge or leave the branch as it is.

Beyond those, a question reaches you only when an agent hits a decision that is yours (go checks the claim against the code before asking), after three reviews in a row that did not approve (go or stop?), when the project has no test suite and the feature has behavior a test can check (introduce one as the first task, or plan without? your answer is kept in the project's memory and not asked again), when you name a closed feature whose contract with other projects has changed since (reopen it or leave it?), when the check of work across projects finds an exchange that breaks the contract (reopen the parts responsible?), and at the close, to choose which leftover ideas go into the backlog.

Every question states the fact it rests on, gives a concrete case and recommends an option, with the reason. If something is not clear, say so: go explains it again in plain words. Ask how an option works and go answers with the mechanism: what runs, where, when, and its limits.

## The agents

Each phase runs in its own agent: a clean context, its own rules (no compaction in the main chat can cut them) and the model the job needs.

| Agent | Job | Model |
|---|---|---|
| **planner** | Splits the approved spec into small ordered tasks, each with what it must do and how to check it; writes a technical map and studies the impact of risky tasks. | Opus |
| **developer** | One task: a failing test for each criterion a test can observe, then the code, then a commit once the project's checks are green. After a review, it fixes the findings. | Sonnet, thinking harder on risky tasks and must-fix fixes |
| **reviewer** | Compares the diff with the spec and the tasks, runs the project's checks and full test suite, starts the app and tries the finished behaviour in a headless browser, compares each page with the design when you gave one, writes the verdict. | Opus; Sonnet for the light check after nit fixes |
| **integrator** | Work across projects only, before the last part closes: starts every part's app, connects them on this machine, tries every exchange of the contract between them, then puts everything back as it was. | Opus |
| **auditor** | Deep check of one area of existing code, not of a diff. | Opus |
| **backlog**, **memory** | Maintenance: backlog triage, project memory set-up. | Sonnet |
| **Explore** (built into Claude Code) | Reads the code for go during the interview and the search for a bug's cause, and answers with the lines it found: go's own conversation stays short, so every later step costs less. | Sonnet |

Name another model in the conversation and it wins.

With Claude Code's advisor turned on, the agents consult it only where a decision is at stake: the planner once, before it writes the plan; the developer when a test is still red after two fixes; the reviewer on a finding it cannot settle from the code. The advisor rereads the whole conversation, so a call at the end of a long run costs the most and repeats what the review checks anyway.

Every finding, nits included, is fixed before the next task and before the next review. The feature closes only when the review approves and every task is done. When a review leaves only nits, their fixes get a light check instead of another full review: each fix and each objection, then lint, type checks and the tests of the files touched and of the code that uses them, without the whole test suite or the running app. A new problem it finds, even a nit, goes back to fixes and a full review.

A task that writes a document for readers outside the team (another team, users, operators) opens it with what to do and a complete example, with no code file names. The developer runs every example against the real system before committing, and the review runs them again: an example that does not work blocks the approval.

The reviewer judges the developer's work, so it takes nothing the developer writes about it as proof. A requirement the developer changed counts as agreed only when your answer to its question is on record; a new test counts only if it would fail when the behaviour it covers breaks; after the fixes, the reviewer checks that each problem is gone, not that its own suggested fix was applied. A feature closed with an earlier version of the plugin has no record of your answers: if you reopen it, the choices agreed back then come back as findings, for you to confirm or have fixed.

## While the agents work

The agent runs in the background. go writes one line per milestone, and you can write to it at any time: it answers with who is running, since when and what it is waiting for, so a stalled command shows up:

```text
▶ Task 03 — export to csv · sonnet, medium
⏱ Task 03 · 20 min · waiting 4 min on: npm test
✓ Task 03 — commit 1a2b3c4
```

To get that `⏱` line on its own every few minutes, write the minutes in `.ai/.pulse` (at most 30). Without the file go stays quiet until the agent ends.

When a feature closes, or go stops on something other than a question, it reports as below. A question carries in its own text what you need to answer it:

```text
Outcome         where the feature stands
What changes    for whoever uses the product
Verified        what ran green: tests, checks, the live app
Not verified    what was not checked, and why
Decisions       taken with you
Waiting on you  numbered: what only you can do (a deploy, production, an
                access go lacks), then what you must judge (a choice
                go took alone, something never tried for real)
```

Every part is a list, one fact per line. What is yours to do or to judge is always in the last block, never in the middle of the text.

Local steps are never yours: go and its agents start the services they need, set missing local settings and secrets, and prepare test data themselves. A secret they create goes only into a file git ignores, and they name it without its value. Only a local service that will not start reaches you, with the command that starts it.

## The close

When the review approves, go:

1. asks which leftover ideas go into the backlog: nothing enters without your yes;
2. when the feature is on its own branch, asks the last question: open a pull request, merge into the base branch, or leave it. The question opens with what was never tried against the real thing (for example a service the tests replace with a stand-in), then gives the choices an agent made alone and what changes. When the branch carries another feature whose pull request is still open and fully contained in it, the question names that pull request and says the new one replaces it: after you choose a pull request, go closes the old one with a comment pointing to the new one;
3. commits the close and carries out your choice;
4. ends with the report, in one message: what the feature changes in plain words, the lines the agents added to or removed from the project memory, word for word, and how to try it: the commands that start the app, the pages to open and what to check on each. A push or a pull request that fails does not stop the report: it gives the error.

## What stays in your repository

Everything lives under `.ai/` in your project, in plain text you can read and edit:

```text
.ai/
├── .language               the language of questions and documents
├── .current-feature        the feature in progress, git-ignored
├── BACKLOG.md              ideas set aside, only with your yes
├── memory/                 project memory, committed
├── memory.local/           your personal memory, git-ignored
└── features/{feature}/
    ├── SPEC.md             what to build: requirements, edge cases, out of scope
    ├── ARCHITECTURE.md     the technical map of each task
    ├── tasks/NN-name.md    one file per task
    ├── progress.txt        the status of each task
    ├── ANSWERS.md          your answers to the agents' questions, word for word
    └── REVIEW.md           the findings and the verdict
```

While a feature is open, `.ai/.runs/` keeps each agent's closing message, out of git; it is deleted at the close.

## Project memory

What agents learn about a project (terms, decisions with their reason, gotchas) lives in the repository as Markdown, one file per area of the product, with an index. `.ai/memory/` is committed and shared with the team; `.ai/memory.local/` is personal and git-ignored.

The rules for reading and writing it go into the project's `AGENTS.md`, so any coding agent uses the same memory, not only Claude Code. Ask `/sdd:go` to set it up once: it also brings over Claude Code's own memory and turns Claude Code's memory off for the project (a value the project already set is kept):

```json
{ "autoMemoryEnabled": false }
```

When a feature closes, the reviewer records its decisions and gotchas and removes the entries the new code made wrong. Entries that grew too long are shortened only when you ask `/sdd:go` to compact the memory: nothing true leaves unless the code already says it.

## Interruptions and resuming

The state is on disk, never only in the chat. If the session ends, is compacted or you close it on purpose, a bare `/sdd:go` reads `.ai/` and resumes from the next step, a pending question or a close cut short included. `/sdd:status` shows where things stand without changing anything.

One feature is active per project. To work on two in parallel, use two branches or two worktrees.

## Several projects at once

When a feature spans several projects (a backend and an app, say), launch `/sdd:go` from the one you are in. It asks where the other repository is, once, and whether it only receives code (one spec, here) or needs a part of its own, with its spec and review there. For parts of their own, go interviews you on the whole feature and the contract between the projects (what each one sends, receives and owns, and what happens when an exchange fails). You approve the plan; go leaves a starting point in each project and then builds every part from that same session, producers first, each one specified, reviewed and closed in its own repository, with its merge question at its own close. The contract stays in the project you started from, which remembers its neighbours in `.ai/projects.yml`.

Before the last part closes, with every other part closed on the current contract, an agent of its own starts every part's app, connects them with local addresses and secrets (only in files git ignores, never the credentials of a shared environment, even when a local file holds them) and tries every exchange of the contract. An exchange it cannot try is read in the code of both parts and named among what was never tried for real. When it ends it stops what it started and puts every local file back as it was. A local setting that was wrong goes into the project's memory and the report; an exchange that breaks the contract is reported on the part responsible, and go asks you once whether to reopen those parts. Each one's reviewer checks the problem in its code and reopens the part only when it holds, the part about to close included; with a no, the parts close as they are and the problems stay in the report for you to judge. The check runs once per close, and again when a part it reopened closes again. With a single project holding a part (the other systems outside), there is nothing to start together and no check runs.

The planner, developer and reviewer of another project's part run as a Claude Code session of their own inside that project, so they have its MCP servers, skills, settings, hooks and memory, as if you had opened it there. Its servers and hooks therefore run: the plan you approve names every project that has them, and the line that announces each of its agents says so. In the [Herdr app](https://herdr.dev), which runs every terminal in herdr-core, each of those sessions opens in a terminal of its own under go's: you watch it work and answer its permission prompts there, so any permission mode will do. go tells you when one waits for you (a permission, or trusting a folder Claude Code has never opened, which also loads its MCP servers), waits, goes on as soon as the session does, and closes the terminal once its work is read. Herdr TUI, the older terminal app, is not the Herdr app: there, as everywhere else, this needs the session's permission mode to be auto, or permission checks off (a session of its own has nobody to answer a permission prompt); in any other mode the agents run inside your session, without the other project's tools, and go says so. If your permission mode then stops writes outside the folder you started in, go asks you to add the other one with `/add-dir`, or to restart with `--add-dir`. go's own steps in the other project, the interview and the close, always run in your session.

When the contract is revised after a project has built on it, `/sdd:status` says so where the contract lives and inside that project, on every feature built on the older version, closed ones included. `/sdd:go` on such a closed feature tells you what changed and asks whether to reopen it. When the project's part was planned as large work, go revises that plan first: it starts from the contract's changes, names the features they touch and, once you confirm, sends those back to their spec, so the next `/sdd:go` picks them up without you having to remember them.