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
| **A feature** | "customers can save items to a wishlist" | Interview, spec, then plan, tasks and review, in one project or [several](#several-projects-at-once). |
| **A bug** | "the order total ignores the discount" | go looks for the cause in the code first, then writes a spec for the fix with you. |
| **A problem in a closed feature** | "wishlist: the counter stays at zero after I add an item" | No new spec and no new plan. The reviewer checks what you reported; what holds is fixed on a new branch and reviewed again, then the feature closes as usual. A request that changes what the feature must do goes to its spec instead. |
| **An audit** | "check permissions on the admin pages" | The auditor states the rules of that area and checks every entry point against them. You choose which findings to fix; those become the spec. |
| **Large work** | "a customer area: orders, returns and invoices" | go plans it as three or more features, each usable on its own, in order. You approve the plan; then each feature goes through its own spec and cycle. |
| **Maintenance** | "tidy up the backlog", "set up the project memory", "check the project memory" | The matching agent does the job and reports. No spec, no review. |

Technical docs of the code, for people, are a separate command: `/sdd:docs` writes them in the session, out of the feature cycle.

## When go asks you something

go stops only for:

- **the spec**: you read and approve the draft before any code is written. When you are on the main branch, or on a branch that holds a feature already closed, the draft also names the new branch the work will be built on, in the project's naming (`feat/…` for a feature and `fix/…` for a bug when the project has none); you can rename it or stay where you are. Every commit follows the project's commit style, Conventional Commits when it has none;
- **the choice after an audit**: which findings to fix and which trade-offs to accept; the fixes then go on a new branch (`fix/…` when the project has no naming), named in the report;
- **the plan of a large piece of work**: the features, their order and the new branch they are built on;
- **another project**, when the work spans [several](#several-projects-at-once): where its folder is, who follows it and, before anything is written there, what to do with uncommitted changes or open work in it;
- **the merge**: pull request, local merge or leave the branch as it is, once for every project the feature touched.

Beyond those, a question reaches you only when an agent hits a decision that is yours (go checks the claim against the code before asking), after three reviews in a row that did not approve (go or stop?), when the project has no test suite and the feature has behavior a test can check (introduce one as the first task, or plan without? your answer is kept in the project's memory and not asked again), and at the close, to choose which leftover ideas go into the backlog.

Every question states the fact it rests on, gives a concrete case and recommends an option, with the reason. If something is not clear, say so: go explains it again in plain words. Ask how an option works and go answers with the mechanism: what runs, where, when, and its limits.

## The agents

Each phase runs in its own agent: a clean context, its own rules (no compaction in the main chat can cut them) and the model the job needs.

| Agent | Job | Model |
|---|---|---|
| **planner** | Splits the approved spec into small ordered tasks, each with what it must do and how to check it; writes a technical map and studies the impact of risky tasks. | Opus |
| **developer** | One task, in the project its code belongs to: one behaviour at a time, a failing test for each criterion and edge case a test can observe, then its code; a commit once that project's checks are green. After a review, it fixes the findings, a bug starting from a test that reproduces it. | Sonnet, thinking harder on risky tasks and must-fix fixes |
| **reviewer** | Compares the diff with the spec and the tasks, runs the project's checks and full test suite, starts the app and tries the finished behaviour in a headless browser, compares each page with the design when you gave one, writes the verdict. With several projects it covers them all, runs them together and tries every exchange. | Opus; Sonnet for the light check after nit fixes |
| **auditor** | Deep check of one area of existing code, not of a diff. | Opus |
| **backlog**, **memory** | Maintenance: backlog triage, project memory set-up and check. | Sonnet |
| **Explore** (built into Claude Code) | Reads the code for go during the interview and the search for a bug's cause, and answers with the lines it found: go's own conversation stays short, so every later step costs less. | Sonnet |

Name another model in the conversation and it wins.

With Claude Code's advisor turned on, the agents consult it only where a decision is at stake: the planner once, before it writes the plan; the developer when a test is still red after two fixes; the reviewer on a finding it cannot settle from the code. The advisor rereads the whole conversation, so a call at the end of a long run costs the most and repeats what the review checks anyway.

Every finding, nits included, is fixed before the next task and before the next review. The feature closes only when the review approves and every task is done. When a review leaves only nits, their fixes get a light check instead of another full review: each fix and each objection, then lint, type checks and the tests of the files touched and of the code that uses them, without the whole test suite or the running app. A new problem it finds, even a nit, goes back to fixes and a full review.

An HTML page meant to be opened as a file, such as an offline site or a report, is tried in the browser too, even in a project with no app: the reviewer serves the page's folder for the length of the check, reachable only from your computer. What works served and may fail with a double-click (a page that loads neighbouring files with a script, or uses paths starting with `/`) is listed as not verified.

When a finished behaviour goes through a confirmation window ("Delete" → "Are you sure?"), the reviewer answers it and checks the result, as long as what follows stays in your local data. In a project that already has browser tests (Pest, Dusk, Playwright, Cypress), the developer also writes one for each main flow that only a real browser can prove, and the reviewer reports it when it is missing: the live check happens once, the test keeps running afterwards. These tests are slow, so each flow gets one, plus a second only for a case that would lose your data or work; the smaller cases of the page are tried live in the review. sdd never adds a browser test tool on its own. If those tests have a command of their own, name it in `CLAUDE.md`, or the review won't run them: when it is missing, the developer runs them all once before its commit, and sdd tells you which line to add. If the browser of those tests can't start on your computer, the test is not written and the review lists that flow as not verified.

The project's checks are the ones its instructions named when the feature started, plus any the feature adds: a feature that removes a check from `CLAUDE.md`, or from a file it imports, is still reviewed with that check.

A task that writes a document for readers outside the team (another team, users, operators) opens it with what to do and a complete example, with no code file names. The developer runs every example against the real system before committing, and the review runs them again: an example that does not work blocks the approval.

The reviewer judges the developer's work, so it takes nothing the developer writes about it as proof. A requirement the developer changed counts as agreed only when your answer to its question is on record; a new test counts only if it would fail when the behaviour it covers breaks; a criterion, an edge case or a fixed bug that a test could check and none does is a finding, apart from the smaller cases of a page, tried live as said above; after the fixes, the reviewer checks that each problem is gone, not that its own suggested fix was applied. A feature closed with an earlier version of the plugin has no record of your answers: if you reopen it, the choices agreed back then come back as findings, for you to confirm or have fixed.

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
Decisions       taken with you, then the minor ones go took alone
Waiting on you  numbered: what only you can do (a deploy, production, an
                access go lacks), then what you must judge (a choice
                go took alone that could change your mind, something
                that matters never tried for real)
```

Every part is a list, one fact per line. What is yours to do or to judge is always in the last block, never in the middle of the text.

Local steps are never yours: go and its agents start the services they need, set missing local settings and secrets, and prepare test data themselves. A secret they create goes only into a file git ignores, and they name it without its value. Only a local service that will not start reaches you, with the command that starts it.

## The close

When the review approves, go:

1. asks which leftover ideas go into the backlog: nothing enters without your yes;
2. when the feature is on its own branch, asks the last question, once for every project it touched: open a pull request, merge into the base branch, or leave it. The question opens with what was never tried against the real thing (for example a service the tests replace with a stand-in), then gives the choices an agent made alone that could make you hold the merge: at most five lines. The minor ones are counted there and listed in the report. When the branch carries another feature whose pull request is still open and fully contained in it, the question names that pull request and says the new one replaces it: after you choose a pull request, go closes the old one with a comment pointing to the new one;
3. commits the close and carries out your choice;
4. ends with the report, in one message: what the feature changes in plain words, the lines the agents added to or removed from the project memory, word for word, and how to try it: the commands that start the app, the pages to open and what to check on each. A push or a pull request that fails does not stop the report: it gives the error.

## What stays in your repository

Everything lives under `.ai/` in your project, in plain text you can read and edit:

```text
.ai/
├── .language               the language of questions and documents
├── .current-feature        the feature in progress, git-ignored
├── BACKLOG.md              ideas set aside, only with your yes
├── projects.yml            other projects of the work: name, repository
├── projects.local.yml      their folders on this computer, git-ignored
├── memory/                 project memory, committed
├── memory.local/           your personal memory, git-ignored
└── features/{feature}/
    ├── SPEC.md             what to build: requirements, edge cases, out of scope
    ├── ARCHITECTURE.md     the technical map of each task
    ├── tasks/NN-name.md    one file per task
    ├── progress.txt        the status of each task
    ├── projects.txt        branch and starting commit in each other project
    ├── REQUEST-{project}.md  what a project followed by others must provide
    ├── ANSWERS.md          your answers to the agents' questions, word for word
    └── REVIEW.md           the findings and the verdict
```

A project touched by a feature specified in another one holds a single file for it, `.ai/features/{feature}/RECORD.md`: [its part of that feature](#several-projects-at-once).

While a feature is open, `.ai/.runs/` keeps each agent's closing message, out of git; it is deleted at the close.

## Project memory

What agents learn about a project (terms, decisions with their reason, gotchas) lives in the repository as Markdown, one file per area of the product, with an index. `.ai/memory/` is committed and shared with the team; `.ai/memory.local/` is personal and git-ignored.

The rules for reading and writing it go into the project's `AGENTS.md`, so any coding agent uses the same memory, not only Claude Code. Ask `/sdd:go` to set it up once: it also brings over Claude Code's own memory and turns Claude Code's memory off for the project (a value the project already set is kept):

```json
{ "autoMemoryEnabled": false }
```

When a feature closes, the reviewer records its decisions and gotchas and corrects or removes the entries the new code made wrong. Every agent checks an entry against the code before writing it, and `/sdd:go check the project memory` checks the existing ones. Entries that grew too long are shortened only when you ask `/sdd:go` to compact the memory: nothing true leaves unless the code already says it.

## Interruptions and resuming

The state is on disk, never only in the chat. If the session ends, is compacted or you close it on purpose, a bare `/sdd:go` reads `.ai/` and resumes from the next step, a pending question or a close cut short included. A feature across projects resumes on another computer too: go takes the feature's branch of each project from its remote, brings one already there up to date with it (fast-forward only: when the two have diverged it says so and stops), and when nobody pushed the branch it says so and stops. `/sdd:status` shows where things stand without changing anything.

One feature is active per project. To work on two in parallel, use two branches or two worktrees.

## Several projects at once

Run `/sdd:go` in the project where you want the spec to live, and name the others in your description. For example, from the website:

```text
/sdd:go the order page shows the tracking number that shop-api sends
```

go asks where the `shop-api` folder is and who follows it (answer "We do"), interviews you, and shows one spec for both projects. After your approval the agents build it, and their lines say where they work:

```text
▶ Task 01 — tracking number in the order response · sonnet, medium · in shop-api
✓ Task 01 — commit 1a2b3c4
▶ Task 02 — tracking number on the order page · sonnet, medium
✓ Task 02 — commit 5d6e7f8
▶ Review 1 · opus, high
✓ Review 1 — APPROVED
```

At the end go asks how to merge the website's branch and how to merge `shop-api`'s.

It is one feature: one interview, one spec, one approval, one review. The spec has an **Exchanges** section (who calls whom, what data passes, when, what happens when it fails), and each task belongs to one project, the one that provides data before the one that uses it. A large piece of work is split into features that each cross the projects they need.

### What you are asked

| Question | When | What to answer |
|---|---|---|
| Where the project is | The first time go needs it and you did not say | Its folder on your computer |
| Who follows it | Once per project | **We do**: its code is built with the feature. **Others do**: nothing is touched there, and go writes a request to hand over |
| Uncommitted changes there | Before the branch is created | Commit or stash them yourself, or stop. go never moves them |
| Open work on its branch there | Before the branch is created | A new branch from the base (recommended), or the current one |
| The merge | At the close, per project | Pull request, merge, or leave the branch |

A requirement that depends on a project others follow does not hold the feature: it closes, and the report names that requirement as not verified.

### While it is built

go creates the feature's branch in each project, following that project's naming. The tasks of another project, and their fixes, are built by a Claude Code session started inside it, with its MCP servers, skills, settings, hooks and memory, and with its own checks. Its servers and hooks therefore run: the spec you approve names every project involved, and the line that announces its agents says what runs there.

- In the [Herdr app](https://herdr.dev), which runs every terminal in herdr-core, each of those sessions opens in a terminal of its own under go's: you watch it work and answer its permission prompts there, so any permission mode will do. go tells you when one waits for you (a permission, or trusting a folder Claude Code has never opened).
- Everywhere else, Herdr TUI (the older terminal app) included, a separate session needs your permission mode to be auto, or permission checks off: it has nobody to answer a prompt. In any other mode the agent runs inside your session, without the other project's tools, and go says so. If writes outside your folder are then refused, go asks you to add the other one with `/add-dir`, or to restart with `--add-dir`.

The single review reads the changes of every project and runs the checks of each. It starts the apps together, connects them with local addresses and secrets (only in files git ignores, never those of a shared environment) and tries every exchange; one it cannot try is read in the code of both sides and listed as not verified. Every local file it changed is put back.

### What each project keeps

| Project | Keeps |
|---|---|
| The one you started in | Spec, plan, tasks, review and your answers |
| Each other one | Its code, its memory, and a **record** of its part (`RECORD.md`): why, its requirements and exchanges, the decisions, where the spec lives |

Records and memory are written at the close, without asking, and committed on the feature's branch of that project before its merge question. The report says which branches are left to merge and in what order to release.

No shared file holds a folder of your computer: a project is its name and its repository (`.ai/projects.yml`), and the folders stay in a file git ignores (`.ai/projects.local.yml`). A colleague's go looks for the repository among the folders next to the project and asks only when it cannot find it. The close stops if a file of the feature holds such a folder.

### Afterwards

Run `/sdd:go` in a project that has a record and name the feature, with what to change:

```text
/sdd:go order-tracking the tracking number is shown with its carrier
```

go first says which project the feature comes from. Then:

- A change that stays inside this project, a bug included, is a new feature here; at its close the record gets a line about it.
- A change to what the projects exchange reopens the original spec, from the same session. It needs the starting project on your computer; without it, only a change inside this project is possible.

`/sdd:status` shows a feature across projects as one, with the other projects and their branches.
