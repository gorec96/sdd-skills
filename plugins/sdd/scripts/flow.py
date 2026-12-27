#!/usr/bin/env python3
"""The mechanical steps of /sdd:go and its phase agents, done by code instead of prose.

    flow.py step     [--root DIR] [--feature NAME] [--home DIR] [--continue] [--peek] [--reported]
    flow.py scope    [--root DIR] [--feature NAME] [--full]
    flow.py verdict  [--root DIR] [--feature NAME]
    flow.py next     [TASK] [--root DIR] [--feature NAME]
    flow.py set      TASK TODO|IN_PROGRESS|DONE [--root DIR] [--feature NAME]
    flow.py findings [--root DIR] [--feature NAME]
    flow.py address  F-N... [--root DIR] [--feature NAME]
    flow.py dispute  F-N REASON... [--root DIR] [--feature NAME]
    flow.py close    [--others] [-m MSG] [PATH...] [--root DIR] [--feature NAME]
    flow.py memory   [--root DIR] [--feature NAME]
    flow.py pulse    [--root DIR] [--feature NAME]
    flow.py pending  AGENT_ID RUN_FILE [--root DIR] [--feature NAME]
    flow.py answered [--root DIR] [--feature NAME]
    flow.py session  SESSION_ID [--answer TEXT | --wait] [--root DIR] [--feature NAME]
    flow.py branch   PROJECT [BRANCH] [--base | --current] [-m MSG] [--root DIR] [--feature NAME]
    flow.py --selftest

step     /sdd:go's next move: state.py's move() — record, spec, plan, dev TASK, fix, verify, review, close, done or stop.
         record (the folder holds only another project's RECORD.md) prints `why:` and `from: NAME · FOLDER · closed|open|no
         spec on the branch checked out there` (or `not found on this computer`, `ambiguous — a | b`), writes and launches
         nothing, --reported included. Plus
         ask-continue after three reviews in a row without APPROVED (until --continue records the user's go-ahead),
         a `record:` line with each close for every other project of the feature (the file go writes there, and its language),
         branch before the fixes of a closed feature reported problems reopened on a long-lived branch,
         the model and effort of the agent (high on Opus, medium on Sonnet, high on Sonnet for a high-risk task and for a fix pass with a must-fix), and for a launch the `agent:`, `run file:`
         and `job:` lines of its brief. A fix prints an `open:` line, the findings left to fix, and takes one project's at a
         time, the first open finding's: with another project in the feature its job names those findings, and one in another
         project gets the `repo:` line a task there gets. verify is the light pass on
         the fixes of a review that left only nits (REVIEW.md `nits-only: true`, back in DRAFT) when nothing beyond the
         files of its findings changed, in any project, since its `head:` and no task was finished since: the reviewer on Sonnet, `verify-P.md` after review P (the review
         count does not move), the launch recorded in .ai/.runs/{feature}/verifying for verdict. A launch that would
         repeat the last one on the same state (same move, commit, tasks and findings: the agent before changed nothing)
         is `step: stop` instead, once. Close comes once the review approved every task at the current commit; a
         commit after the approval sends it back to review. A close cut short (completed: true on disk, not in the last
         commit, review APPROVED, every task DONE) is close again, not done. It creates .ai/.runs/{feature}/ (git-ignored) and puts
         `.current-feature` and `projects.local.yml` in .ai/.gitignore. Its `timer:` line is how often go writes where things stand while an
         agent works: the minutes in .ai/.pulse (over 30: 30; missing, 0 or not a number: off). With --home, the folder go's
         session runs in, and a launch whose --root is another project: `launch: session ID` and the `command:` that starts
         the agent as a Claude Code session of its own inside ROOT (its brief written to .ai/.runs/{feature}/NAME.brief,
         its output to NAME.out), so it gets that project's MCP servers, skills, settings and memory; a pending question of
         such an agent adds the `resume:` command, which sends .ai/.runs/{feature}/answer.md back into the same session.
         In a terminal of the Herdr app (HC_TERMINAL_ID set, herdr-core's `hc` found) the `command:` is `flow.py session ID`
         and the `resume:` its --answer, in any permission mode; elsewhere only in auto or bypassPermissions.
         A task whose `**Repo**:` line names another project adds `repo: NAME · FOLDER` to its dev step (go's brief carries
         it), and its agent is a session there whenever that folder is not go's (`--home`, else ROOT): the same lines as
         above, the run files, brief and answers staying in ROOT, which the session is given (`--add-dir`). `step: locate`
         with `then:` when the project is not found on this computer (go asks where it is); `step: stop` when the line
         names neither a listed project nor a folder.
         Every launch prints `say:`, the `▶` line go writes in chat first, with the project the agent works in and what of
         that project's own its session runs (.mcp.json, hooks); a `command:` or `resume:`
         prints `how:` go runs it.
         --peek prints the same but `say:` and writes nothing (go's load-time context). A question an agent asked and the user has
         not answered yet (`pending`) makes it `step: question`, with
         the agent and its run file, before any launch. A REVIEW.md finding heading the parser
         cannot read (`### F-1 · Must-fix`, `### F1`, `#### F-1`) exits 1 with `step: stop` and the headings, before
         any write: go reports it instead of reviewing or closing. --reported is for problems someone found using a
         closed feature: instead of done it prints a review whose job names `.ai/.runs/{feature}/reported.md`, where go then writes them — the
         reviewer checks those alone, and a verdict that does not approve reopens the feature, so the next plain step is
         fix: no spec, no plan. The same report twice is never a stall. On any other move it changes nothing and adds the
         line `reported: ignored — the feature is not closed`.
branch   the feature's branch in another project (`.ai/features/{feature}/projects.txt`: name, branch, starting commit,
         written here alone). Before any agent, step says `step: branch` with `repo:`, `state:` (new, open work, uncommitted
         changes, switch, missing here, no git repository) and the `then:` to follow: for each project the feature already
         started in that is on another branch, and for the next task's or fix's project when it has no start yet. On its
         branch there but maybe behind (a remote-tracking ref ahead, or a published branch this session has not read, kept
         in .ai/.runs/{feature}/synced) it is `step: branch` too, with no `state:`. step reads only;
         this command creates, switches, fetches the branch from the remote or fast-forwards it (diverged: it stops), never
         over uncommitted changes. A start a
         close concluded counts as none: a reopened feature gets a new branch there, the starting commit kept. A new
         start is committed in the feature's project with its spec and plan, in a commit of its own. PROJECT `.` is the
         feature's own project, its spec reopened from another project's session: BRANCH is created from HEAD, never over
         uncommitted changes, nothing recorded.
scope    the review's file list: on a DRAFT REVIEW.md the delta since its `head:` (plus the
         files of [ADDRESSED] findings and the tasks finished since), otherwise the diff since the
         SPEC's `base:` (branch diff when absent), then the feature-window commits when that diff is
         empty or over 150 files. A `base:` or `head:` that is not a 7-40 character hex hash is named "not a
         commit" and never reaches git; `changed lines: unknown (git failed)` when git cannot count them.
         Everything under .ai/ and every path gone from disk is dropped. Paths are
         relative to the project folder; when it sits below the repository's top, what changed elsewhere in the
         repository is counted on a `changed outside this folder` line and left out.
         After the project's own files, a `project: NAME · FOLDER` block for each other project of the feature (projects.txt
         and the tasks' `**Repo**:` lines), paths relative to it: since its recorded start — on a DRAFT, since the commit the
         review saw —, one in this repository since `base:`; without git or a start, the tasks whose map names the files. Then
         `this project: NAME` names the own one, and `changed lines:` counts them all.
         Read-only. Judgement stays with the skill: a list dominated by unrelated work, and the
         non-git fallbacks of references/reviewer/scope-cascade.md.
verdict  after REVIEW.md is written: counts the open findings, sets `status:`, `reviewed:`, `head:`, `project-heads:`
         (the commit seen in each other project: an approval holds while every one stays) and the `**Findings**:` line; on APPROVED with every task DONE it says the feature is approved (step then
         says close); any other status reopens a completed feature. Only nits open with every task DONE sets
         `nits-only: true` and says so (the light pass that follows records no memory) — never after a light verification, so
         whatever that pass leaves open goes to the fixes and then a full review. A rerun on the REVIEW.md it wrote, at the
         same commit, is not counted again in the streak. An unreadable finding heading exits 1, nothing written.
next     the developer's task selection, read-only: tasks/ and progress.txt must agree, then TASK (number or
         slug), else the IN_PROGRESS task(s) to resume, else the first TODO; a `Depends on` task not
         DONE blocks it.
set      flips one progress.txt line, every other byte untouched; reopens a completed feature.
findings the open REVIEW.md findings, one line each.
address  appends [ADDRESSED] to those findings; once nothing is left to fix — every finding still open is
         disputed — sets REVIEW.md to DRAFT; until then the next step is another fix, never a review.
         Reopens a completed feature. An unreadable finding heading exits 1, nothing written (dispute too).
dispute  appends [DISPUTED] and a **Dispute** line (REASON, once: the same reason again adds nothing) to one finding, then address's DRAFT
         rule: a disputed finding waits for the reviewer, it does not block the hand-back. Refused on a
         finding the reviewer already confirmed (a **Reply** line): the developer applies it or asks the user.
close    --others: the other projects' commits alone, before go asks how to integrate them. Each one (projects.txt and the
         tasks' `**Repo**:` lines, those whose start an earlier close concluded aside) needs its record,
         .ai/features/{feature}/RECORD.md in its folder: it is committed with that project's memory and each
         `NAME:PATH` given, on the feature's branch there, never anything else; REVIEW.md's `project-heads:` follows. Without
         git it stays uncommitted, as does an ignored .ai/; another folder of this repository goes in the close commit.
         Before the first commit it stops on a missing record, on a `## Local changes` line a rewrite dropped and on a path of
         this computer (absolute, `~/` or relative) in the feature's folder, or in a line the other files add, naming file and
         line. One `record:` line per project, one `integrate:` line per other repository. Plain `close` does the same
         first, then marks every start concluded (` done` in projects.txt). Then it
         sets SPEC.md `completed: true`, adds one line under `## Local changes` of each record the SPEC's `record:`
         names (`record: NAME · line added`, or that the file is not on this branch), and commits it with those records,
         the closing REVIEW.md, the memory the review wrote, the backlog
         items the user picked and each PATH given (the set-up files `memory.py init` reported), with `-m MSG` as
         its message (default `chore({feature}): close after approved review`); prints the short sha, or nothing to commit. Then it
         deletes the agents' closing messages (.ai/.runs/{feature}/): the feature is closed. A `git add` or
         `git commit` that fails (a pre-commit hook, a merge in progress, a lock) exits 1 with git's message and
         deletes nothing, SPEC.md back as it was: `step` keeps saying close; a close while `step` says anything else exits 1, nothing written; so does a `git status` that fails in a repository (a corrupt
         index, dubious ownership, a timeout). Outside a repository it closes with nothing to commit. The commit has
         no time limit, a hook may run the whole suite.
memory   the project-memory lines (`.ai/memory/*.md`, the derived MEMORY.md left out) added (`+`) or removed (`-`) since
         the SPEC's `base:` — under `project: NAME`, each other project's since the start there —, per area file, new untracked files included: what the feature puts into every later
         session, for go's closing report. Read-only; run it before close. A memory git does not track (an ignored
         `.ai/`) or a `base:` git cannot resolve prints one line saying so.
pulse    where things stand while an agent works, for go to answer "a che punto siamo?": one line per agent still
         running in this session and the feature's (who, since when, tool calls), then what it waits on — every call
         without a result yet, the oldest with its minutes: a call waiting for long is a stall — or how long ago its
         last line was; then the tasks done, the last commit and step's `timer:` line. From Claude Code's transcripts; of a call only its
         tool name, file name or, for Bash and Agent, description is printed, never its input. Read-only, writes nothing; works without
         a feature folder (an audit before its SPEC, a maintenance agent). An agent waiting for the agents it
         launched is said so, not counted as a waiting call. A run cut short (the session killed) is never
         marked finished: it stays listed, its wait growing, for 12 hours. No transcript folder for the session at all
         prints `agents running: unknown`, never `none`.
pending  records the question an agent stopped on (its id and run file, and the question block itself in
         question.md: the agent's next message overwrites its run file), for `step` to bring it back after an
         interruption; answered deletes the record once go sent the answer to that agent, after appending the question
         and the answer go wrote — a folder of this computer in them written as its project's name —
         to .ai/.runs/{feature}/answer.md to the feature's ANSWERS.md (A-N, versioned): the
         record the reviewer checks a note's "agreed with the user" against. An empty answer.md records nothing.
session  the agent step launched as a session of its own when go runs in a terminal of the Herdr app: starts it as an
         interactive Claude Code session in a terminal of its own under go's (herdr-core's `hc run`, its brief as the first
         message), or with --answer TEXT types the answer into that same session (in a new terminal, resumed, when its
         terminal ended with go's session), or with --wait (what a `then:` adds) first holds while the dialog it reported
         is still open and only waits again — or answers then, with --answer; then waits until `session: done · RUN_FILE`
         (its turn over with the run file written anew; the terminal is closed unless the file holds a question or a
         choice), `session: waits for you in herdr — WHAT` with that `then:` (a permission prompt, an error on its screen,
         or the folder's trust question on its first start), or `session: closed — WHY` (its terminal ended, or it never
         started its first step). herdr-core's waits also return on the session's start and on check-ins: only a turn
         over with the run file written anew ends one. A session idle for about a minute without it is `session: done ·
         RUN_FILE not written`.

--root is the project (default: cwd), --feature defaults to .ai/.current-feature. A feature name
that is not lowercase kebab-case with at most one category prefix (backend/user-auth) exits 1 before anything is read.
Parsing and the next move are state.py's, so /sdd:status shows what go would do and counts the same findings.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from projects import LOCAL, find, folder, ignore, path_pattern, record, registry, spellings, unpath  # noqa: E402
from state import (NITS_DONE, RECIPE, RECORD, SHA, START, STARTS, addressed_files, concluded, done_since, finding_blocks, depends_on, disputed,  # noqa: E402
                   facts, frontmatter, git, git_head, match, next_task, open_findings, other_heads, others, progress_counts, progress_lines, read, repo_of, reviewed_heads,
                   same_repo, starts, unreadable_findings)

MAX_FILES = 150
FEATURE = re.compile(r"[a-z0-9][a-z0-9-]*(/[a-z0-9][a-z0-9-]*)?")  # a folder under .ai/features: never `..`, never absolute
OPUS, SONNET = "opus", "sonnet"
EFFORT = {OPUS: "high", SONNET: "medium"}  # effort follows the model, a high-risk task (task_model) and a must-fix aside; xhigh only once an eval measures a gain
LOCAL_CHANGES = "## Local changes"  # a record's section of the changes made there later: a rewrite keeps its lines


def launch(model, effort=None):
    return [f"model: {model}", f"effort: {effort or EFFORT[model]}"]


POINTER = ".ai/.current-feature"  # personal: two branches committing it would conflict on its one line at every merge


def ignore_pointer(root):
    """The personal files of `.ai/` in its `.gitignore`: the feature pointer and the other projects' folders."""
    ignore(root, os.path.basename(POINTER), os.path.basename(LOCAL))


def runs_dir(root, feature, create=False):
    """The agents' closing messages and the review verdicts of a feature: kept until the close, never committed."""
    d = os.path.join(root, ".ai/.runs", feature)
    if create:
        os.makedirs(d, exist_ok=True)
        ignore = os.path.join(root, ".ai/.runs/.gitignore")
        if not os.path.exists(ignore):
            with open(ignore, "w", encoding="utf-8") as f:
                f.write("*\n")  # ignores the whole folder, itself included: no project file to edit
        ignore_pointer(root)
    return d


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def record_session(root, feature):
    """Note the Claude Code session running go, once, for `pulse`."""
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    path = os.path.join(runs_dir(root, feature), "sessions")
    if sid and sid not in (read(path) or ""):
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{sid} {now()}\n")


def streak(root, feature):
    """Reviews in a row that did not approve, since the last APPROVED or the user's go-ahead."""
    n = 0
    for line in (read(os.path.join(runs_dir(root, feature), "verdicts")) or "").split():
        n = 0 if line in ("APPROVED", "continue") else n + 1
    return n


def lines(out):
    return [l for l in (out or "").splitlines() if l.strip()]


def diff_files(root, anchor):
    """Files changed since `anchor`, working tree included: git diff misses new files nobody added yet."""
    out = git(root, "diff", "--name-only", "--relative", "--diff-filter=d", anchor)  # --relative: root may sit below the repository's top
    return None if out is None else lines(out) + lines(git(root, "ls-files", "--others", "--exclude-standard"))


def keep(root, paths):
    """Drops .ai/, the run recipe and paths gone from disk; returns (kept, excluded_ai, gone)."""
    paths = sorted(set(paths))
    ai = [p for p in paths if p.startswith(".ai/")]
    rest = [p for p in paths if not p.startswith((".ai/", RECIPE + "/"))]
    kept = [p for p in rest if os.path.exists(os.path.join(root, p))]
    return kept, len(ai), len(rest) - len(kept)


def deleted_files(root, anchor):
    """Files deleted since `anchor`, outside .ai/: the scope drops them, but a deleted test is still a finding."""
    return [p for p in lines(git(root, "diff", "--name-only", "--relative", "--diff-filter=D", anchor)) if not p.startswith(".ai/")]


def changed_lines(root, anchor):
    """None when git fails: an unknown count is never 0."""
    # shortcut: untracked files don't count; fine for the ~1500-line fan-out threshold it feeds
    out = git(root, "diff", "--shortstat", anchor, "--", ".", ":!.ai")
    return None if out is None else sum(map(int, re.findall(r"(\d+) (?:insertion|deletion)", out)))


def outside(root, anchor, theirs=()):
    """How many files changed since `anchor` outside the project folder, when it sits below the repository's top
    (a monorepo app, a hub in one repository): they are never in the scope, so the count has to be said. `theirs`: the
    folders of the feature's other projects, whose files their own blocks list."""
    own = (git(root, "rev-parse", "--show-prefix") or "").strip()
    if not own:
        return 0
    top = os.path.realpath((git(root, "rev-parse", "--show-toplevel") or "").strip())
    inside = [os.path.relpath(os.path.realpath(where), top).replace(os.sep, "/") for where in theirs]
    covered = (own, *("" if p == "." else p + "/" for p in inside))
    return sum(not p.startswith(covered) for p in lines(git(root, "diff", "--name-only", anchor)))


def tasks_in(root, d, name):
    """The tasks of the feature whose code lives in the other project `name`."""
    tasks = os.path.join(d, "tasks")
    return [t[:-3] for t in (sorted(os.listdir(tasks)) if os.path.isdir(tasks) else [])
            if (value := repo_of(read(os.path.join(tasks, t)))) and folder(root, value)[3] == name]


def elsewhere(root, d, review, base, since=None):
    """The scope's share of the feature's other projects: (lines, changed lines; None when git fails, their folders).
    Each is read from its recorded start, one in this repository from `base`. `since`: on a DRAFT pass, the review's `head:` — each is then
    read from the commit the review saw there, its addressed findings' files included."""
    out, total, theirs = [], 0, []
    seen = reviewed_heads(review) if since else {}
    named = addressed_files(review) if since else []
    for name, (where, start) in others(root, d).items():
        theirs += [where] if where else []
        if not where:
            out.append(f"project: {name} · not on this computer: its changes are not in the scope")
            continue
        if same_repo(root, where):
            anchor, label = (since, "since review head") if since else (base, "since base")
        elif name in seen:
            anchor, label = seen[name], "since the review's"
        else:
            anchor, label = (start or ("", ""))[1], "since its start"
        paths = diff_files(where, anchor) if anchor and SHA.fullmatch(anchor) else None
        fixed = [p for repo, p in named if repo == name and os.path.exists(os.path.join(where, p))]
        if paths is None:
            why = "no git repository" if repository(where) is None else f"{anchor} does not resolve" if anchor else "no start recorded"
            out.append(f"project: {name} · {where} · {why}: read the files the map sections of its tasks name "
                       f"({', '.join(tasks_in(root, d, name))}), and say so in the review")
            out += [f"  {p}" for p in sorted(set(fixed))]
            continue
        kept = sorted(set(keep(where, paths)[0] + fixed))
        n = changed_lines(where, anchor)
        total = None if n is None or total is None else total + n
        out.append(f"project: {name} · {where} · {label} {anchor[:8]} · {len(kept)} files · "
                   f"{'unknown (git failed)' if n is None else n} changed lines")
        dl = deleted_files(where, anchor)
        if dl:
            out.append(f"  deleted: {', '.join(dl)}")
        out += [f"  {p}" for p in kept]
    return out, total, theirs


def own_name(root):
    """The feature's own project, as the review names it beside the others: as listed, else its folder."""
    real = os.path.realpath(root)
    return next((n for n, p, _ in registry(root) if p and os.path.realpath(p) == real), os.path.basename(real))


def scope(root, feature, full=False):
    d = os.path.join(root, ".ai/features", feature)
    review = read(os.path.join(d, "REVIEW.md"))
    rfm = frontmatter(review)
    head = rfm.get("head", "")
    out = []
    if rfm.get("status") == "DRAFT" and not full:
        if head and SHA.fullmatch(head) and git(root, "cat-file", "-e", head + "^{commit}") is not None:
            return delta(root, d, review, head)
        why = "missing" if not head else f"{head} is not a commit" if not SHA.fullmatch(head) else f"{head[:8]} does not resolve"
        out.append(f"full pass: REVIEW.md head {why} — nothing tells what changed since the verdict")

    base = frontmatter(read(os.path.join(d, "SPEC.md"))).get("base", "")
    anchor, label, paths = None, None, None
    there = elsewhere(root, d, review, base)
    if base and not SHA.fullmatch(base):
        why = f"base {base} is not a commit"
    elif base:
        anchor, label, paths = base, f"diff since base {base[:8]}", diff_files(root, base)
        why = f"base {base[:8]} does not resolve"
    else:
        why = "no base: and no main/master/develop branch"
        for b in ("main", "master", "develop"):
            branch = git(root, "diff", "--name-only", "--relative", "--diff-filter=d", f"{b}...HEAD")
            if branch is not None:
                anchor, label, paths = f"{b}...HEAD", f"branch diff vs {b} (no base: in SPEC)", lines(branch)
                break
    if paths is None:
        out.append(f"primary rejected: {why}")
    else:
        kept, ai, gone = keep(root, paths)
        if (kept or there[0]) and len(kept) <= MAX_FILES:  # a feature built elsewhere alone has an empty local diff
            return out + report(root, label, kept, ai, gone, anchor, there)
        out.append(f"primary rejected: {label} has {len(kept)} files" + (" (over 150)" if kept else " after the filter"))

    since = lines(git(root, "log", "--diff-filter=A", "--format=%H", "-1", "--", f".ai/features/{feature}/SPEC.md"))
    if since:
        kept, ai, gone = keep(root, lines(git(root, "log", "--name-only", "--relative", "--pretty=format:", f"{since[0]}..HEAD")))
        if kept and len(kept) <= MAX_FILES:
            return out + report(root, "feature-window commits (fallback A)", kept, ai, gone, since[0], there)
        out.append(f"fallback A rejected: feature-window commits have {len(kept)} files" + (" (over 150)" if kept else ""))
    return out + there[0] + ["source: none from git — continue the cascade at fallback B (references/reviewer/scope-cascade.md)"]


def delta(root, d, review, head):
    kept, ai, gone = keep(root, diff_files(root, head) or [])
    other = others(root, d)
    fixed = [p for repo, p in addressed_files(review) if repo not in other and p not in kept and os.path.exists(os.path.join(root, p))]
    added = done_since(root, d, head)
    done = "progress.txt not tracked by git: check every DONE task" if added is None else ", ".join(added) or "none"
    n_addr = sum(1 for l in (review or "").splitlines() if l.startswith("### F-") and "[ADDRESSED]" in l)
    n_disp = len(disputed(review))
    head_lines = [f"addressed findings: {n_addr}" + (f", disputed: {n_disp}" if n_disp else "")
                  + (f" (their unchanged files added: {', '.join(fixed)})" if fixed else ""),
                  f"tasks finished since: {done}"]
    return report(root, f"delta since review head {head[:8]}", sorted(set(kept + fixed)), ai, gone, head,
                  elsewhere(root, d, review, None, since=head), head_lines)


def report(root, label, kept, ai, gone, anchor, there, extra=()):
    share, more, theirs = there
    n = changed_lines(root, anchor)
    n = None if n is None or more is None else n + more
    if share:
        extra = [f"this project: {own_name(root)}", *extra]
    out = [f"source: {label}", *extra,
           f"kept: {len(kept)} files · excluded: {ai} under .ai/" + (f", {gone} gone from disk" if gone else ""),
           f"changed lines: {'unknown (git failed)' if n is None else n}"]
    dl = deleted_files(root, anchor)
    if dl:
        out.append(f"deleted: {', '.join(dl)}")
    n = outside(root, anchor, theirs)
    if n:
        out.append(f"changed outside this folder: {n} file(s) elsewhere in the repository, not in the scope")
    return out + ["files:"] + [f"  {p}" for p in kept] + share


def set_keys(text, pairs, after="feature"):
    """Sets `key: value` in the frontmatter, inserting a missing key after `after:`; None drops the key."""
    end = text.find("\n---", 3)
    if not text.startswith("---") or end < 0:
        raise SystemExit("no frontmatter: the file must open with the template's --- block")
    fm, body = text[:end], text[end:]
    for key, value in pairs:
        if value is None:
            fm = re.sub(rf"^{key}:[^\n]*\n?", "", fm, count=1, flags=re.M)
        elif re.search(rf"^{key}:", fm, re.M):
            fm = re.sub(rf"^{key}:[^\n]*", f"{key}: {value}", fm, count=1, flags=re.M)
        else:
            anchor = rf"^({after}:[^\n]*)" if re.search(rf"^{after}:", fm, re.M) else r"^(---)"
            fm = re.sub(anchor, rf"\1\n{key}: {value}", fm, count=1, flags=re.M)
            after = key
    return fm + body


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def refuse_unreadable(review, lead=""):
    """Exit 1 before any write when a finding heading is one the parser would skip: read as nothing open, it approves."""
    bad = unreadable_findings(review)
    if bad:
        raise SystemExit(f"{lead}REVIEW.md: {len(bad)} finding heading(s) not in the form `### F-N · must-fix|should-fix|nit · …`, "
                         "nothing written. Fix them by hand, then run again:\n" + "\n".join(f"  {b}" for b in bad))


def write(path, text):
    """Rewrite `path` in UTF-8, keeping CRLF when the file on disk uses it (`read` hands over text with LF only)."""
    try:
        with open(path, "rb") as f:
            crlf = b"\r\n" in f.read()
    except OSError:
        crlf = False
    with open(path, "w", encoding="utf-8", newline="\r\n" if crlf else None) as f:
        f.write(text)


def verdict(root, feature):
    d = os.path.join(root, ".ai/features", feature)
    path = os.path.join(d, "REVIEW.md")
    review = read(path)
    if review is None:
        return ["no REVIEW.md: write it first"]
    refuse_unreadable(review)
    by, _ = open_findings(review)
    status = ("NEEDS-CHANGES" if by["must-fix"] else
              "APPROVED-WITH-NITS" if by["should-fix"] or by["nit"] else "APPROVED")
    head = (git(root, "rev-parse", "HEAD") or "").strip() or None
    there = other_heads(root, d)
    heads = json.dumps(there, ensure_ascii=False) if there else None
    # The same REVIEW.md at the same commits is the review already counted, not one more in the streak.
    seen = os.path.join(runs_dir(root, feature, create=True), "last-verdict")
    again = read(seen) == f"{head} {heads} {digest(review)}"
    # Only nits open after a full review: their fixes get a light verification. Never after one (step recorded its launch):
    # whatever it leaves open goes back to the fixes and a full review. A rerun keeps the mark it wrote.
    light = os.path.join(runs_dir(root, feature), "verifying")
    p, _ = progress_counts(read(os.path.join(d, "progress.txt")))
    left = p["TODO"] + p["IN_PROGRESS"]
    if again:
        nits_only = frontmatter(review).get("nits-only") == "true"
    else:
        # a task still to do: its code needs the full review, so no mark (its files could be the nits' own)
        nits_only = (bool(by["nit"]) and not by["must-fix"] and not by["should-fix"] and not os.path.exists(light)
                     and not left and bool(p["DONE"]))
    if os.path.exists(light):
        os.remove(light)
    done_list = os.path.join(runs_dir(root, feature), NITS_DONE)
    if nits_only and not again:  # beyond_nits reads it when git cannot diff progress.txt (.ai/ ignored)
        with open(done_list, "w", encoding="utf-8") as f:
            f.write("\n".join(t for t, s in progress_lines(d) if s == "DONE") + "\n")
    elif not nits_only and os.path.exists(done_list):
        os.remove(done_list)
    text = set_keys(review, [("status", status), ("reviewed", datetime.date.today().isoformat()), ("head", head),
                             ("project-heads", heads), ("nits-only", "true" if nits_only else None)])
    counts = f"{by['must-fix']} must-fix · {by['should-fix']} should-fix · {by['nit']} nit"
    text = re.sub(r"^\*\*Findings\*\*:[^\n]*", f"**Findings**: {counts}", text, count=1, flags=re.M)
    write(path, text)
    out = [f"status: {status} · {counts} open"]
    with open(seen, "w", encoding="utf-8") as f:
        f.write(f"{head} {heads} {digest(text)}")
    if not again:
        with open(os.path.join(runs_dir(root, feature), "verdicts"), "a", encoding="utf-8") as f:
            f.write(status + "\n")
    if nits_only:  # the feature's last full review: the light pass records no memory
        out.append("nits only: their fixes get a light verification, not another review — record the memory on this pass")
    if status != "APPROVED":
        return reopen(d) + out  # a closed feature with open findings is not done
    if left or not p["DONE"]:
        return out + [f"feature stays open: {left} task(s) not DONE"]
    if frontmatter(read(os.path.join(d, "SPEC.md"))).get("completed") == "true":
        return out + ["feature already closed (completed: true)"]
    return out + ["feature approved: go closes it (flow.py close sets SPEC.md completed: true)"]


RISK = re.compile(r"^(?:- )?\*\*Risk:?\*\*:?[ \t]*(high|low)\b", re.M | re.I)  # `**Risk**: high — …` or `**Risk:** low`, never prose


def task_model(d, slug):
    """Model, effort and why. Sonnet at `high` for a task whose map section the planner marked `**Risk**: high`, at
    `medium` for `low`. A section without the line (a plan older than the marker, a planner that forgot it) is read
    the careful way: any `Watch out for` → `high`. A low-risk task keeps its `Watch out for` block at `medium`."""
    arch = read(os.path.join(d, "ARCHITECTURE.md")) or ""
    num = slug.split("-", 1)[0]
    m = re.search(rf"^### Task {num}\b.*?(?=^### Task |^## |\Z)", arch, re.M | re.S)
    risk = RISK.search(m.group(0)) if m else None
    if risk:
        return (SONNET, "high", "marked high-risk in its technical map") if risk.group(1).lower() == "high" else (SONNET, "medium", "marked low-risk in its technical map")
    return (SONNET, "high", "Watch out for in its technical map, no Risk line") if m and "Watch out for" in m.group(0) else (SONNET, "medium", "no risk flagged")


def project(root, value, what, peek, whose="the task's"):
    """(name, folder, None) of the other project `value` names, or (name, None, the step to print instead) when it is
    not on this computer; `what` opens the why. A folder found beside the project is remembered, not under `peek`."""
    where, how, choices, name = folder(root, value)
    if how == "unlisted":
        return name, None, ["step: stop", f"why: {what} {name}, which is neither a listed project nor a folder on this "
                            f"computer — list it with projects.py, or fix {whose} **Repo** line"]
    if not where:
        command = f"python3 {shlex.quote(os.path.join(PLUGIN, 'scripts', 'projects.py'))} --root {shlex.quote(root)} path {shlex.quote(name)} FOLDER"
        return name, None, ["step: locate", f"why: {what} {name}, " + (f"and {' and '.join(choices)} are both that repository"
                            if choices else "which isn't found on this computer"),
                            f"then: ask the user {'which folder to use' if choices else 'where it is'}, run `{command}`, then step again"]
    if how == "found" and not peek:
        record(root, name, where)
    return name, where, None


def task_project(root, d, slug, peek):
    """([`repo: NAME · FOLDER`], None) for a task whose code lives in another project, ([], None) for one of this
    project, ([], the step to print instead) when that project is not on this computer."""
    value = repo_of(read(os.path.join(d, "tasks", slug + ".md")))
    if not value:
        return [], None
    name, where, instead = project(root, value, f"task {slug} lives in", peek)
    if instead:
        return [], instead
    return ([] if os.path.realpath(where) == os.path.realpath(root) else [f"repo: {name} · {where}"]), None


def fix_target(root, f, peek):
    """The fixes go one project at a time, the first open finding's: ((its `repo:` line, the job, a must-fix among them),
    None), or (None, the step to print instead) when that project is not on this computer."""
    blocks = {b[4:].split(" ·")[0]: b for b in finding_blocks(read(os.path.join(f["dir"], "REVIEW.md")))}
    found, at = {"": ("", "")}, {}
    for i in f["fix_ids"]:
        value = repo_of(blocks.get(i))
        if value not in found:
            name, where, instead = project(root, value, f"finding {i} is in", peek, "its")
            if instead:
                return None, instead
            found[value] = ("", "") if os.path.realpath(where) == os.path.realpath(root) else (name, where)
        at[i] = found[value]
    name, where = at[f["fix_ids"][0]]
    ids = [i for i in f["fix_ids"] if at[i] == (name, where)]
    job = "Fix the open review findings."
    if others(root, f["dir"]):  # the developer fixes only its own project's: name them
        job = f"Fix the open review findings{f' in {name}' if name else ''}: {', '.join(ids)}."
    must = any(blocks.get(i, "").split("\n")[0].split(" · ")[1:2] == ["must-fix"] for i in ids)
    return ([f"repo: {name} · {where}"] if name else [], job, must), None


# ---------- the feature's branch in the other projects ----------

LONG = ("main", "master", "develop", "dev")  # _shared/git-conventions.md § Long-lived branches, plus origin's default


def gitrun(root, *args, **kw):
    """git's finished process, for the callers that need the exit code or git's own words. LC_ALL stays the caller's."""
    try:
        return subprocess.run(["git", "-C", root, *args], capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, **kw)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 1, "", f"timed out after {kw['timeout']} s")


def unreadable(where, r):
    """A git that cannot tell is never read as a clean tree or as no repository."""
    return SystemExit(f"step: stop\nwhy: git cannot read {where}: {(r.stderr or r.stdout).strip()[:300]}")


def repository(path):
    """The top folder of the repository holding `path`, None outside one."""
    r = gitrun(path, "rev-parse", "--show-toplevel", timeout=60, env={**os.environ, "LC_ALL": "C"})
    if r.returncode == 0:
        return os.path.realpath(r.stdout.strip())
    if "not a git repository (or any" in r.stderr:
        return None
    raise unreadable(path, r)


def dirty(where):
    """Uncommitted changes, new files included: a branch switch would carry them along."""
    r = gitrun(where, "--no-optional-locks", "status", "--porcelain", timeout=60)
    if r.returncode:
        raise unreadable(where, r)
    return bool(r.stdout.strip())


def checked_out(where):
    return (git(where, "branch", "--show-current") or "").strip()


def has_ref(where, ref):
    return git(where, "show-ref", "--verify", "--quiet", ref) is not None


def long_lived_names(where):
    origin = (git(where, "symbolic-ref", "--short", "refs/remotes/origin/HEAD") or "").strip().removeprefix("origin/")
    return {*LONG, origin} - {""}


def base_of(where, ref="HEAD"):
    """(commits of `ref` beyond it, the full ref) of the long-lived branch `ref` forked from: the fewest commits, local
    or remote-tracking, the newest among equals (a branch nobody moves any more is no base). None without one."""
    found = []
    for name in long_lived_names(where):
        for full in (f"refs/heads/{name}", f"refs/remotes/origin/{name}"):
            n = git(where, "rev-list", "--count", f"{full}..{ref}")
            if n:
                when = int((git(where, "log", "-1", "--format=%ct", full) or "0").strip() or 0)
                found.append((int(n), -when, full))
    return (min(found)[0], min(found)[2]) if found else None


def off_branch(root, feature, f, verb, arg, peek):
    """The step to print instead of a launch while another project is not ready for it: each one the feature has a start
    in (a concluded one aside) must be on the feature's branch, not behind its remote, and the project of the next task or fix, when it has
    none, gets its start first. None when ready. No other repository is touched here, and the network never:
    `flow.py branch` does both."""
    d = f["dir"]
    def run(name, *words):
        return flow_cmd(root, feature, "branch", shlex.quote(name), *words)

    def held(where):  # the user's changes: theirs to commit or stash
        return f"then: nothing moves; ask the user to commit or stash the changes in {where}, then step again"

    done, over = [], concluded(d)  # the folders of the projects already started
    for name, (branch, _) in starts(d).items():
        if name in over:
            continue
        _, where, instead = project(root, name, "the feature has its branch in", peek)
        if instead:
            return instead
        done.append(os.path.realpath(where))
        here = branch and checked_out(where)
        if here == branch:
            why = branch and stale(root, feature, name, where, branch)
            if why:
                return ["step: branch", f"why: the feature's branch in {name} {why}", f"repo: {name} · {where}",
                        f"then: run `{run(name)}`, then step again"]
            continue
        head = ["step: branch", f"why: the feature's branch in {name} is not the one checked out", f"repo: {name} · {where}"]
        on = f"on {here or 'a detached HEAD'}"
        if dirty(where):
            return head + [f"state: uncommitted changes · {on}", held(where)]
        state = "switch" if has_ref(where, f"refs/heads/{branch}") else "missing here"
        return head + [f"state: {state} · {on}, the feature's branch is {branch}", f"then: run `{run(name)}`, then step again"]
    value, what, whose = "", "", "the task's"
    if verb == "dev":
        value, what = repo_of(read(os.path.join(d, "tasks", arg + ".md"))), f"task {arg} lives in"
    elif verb == "fix":
        first = f["fix_ids"][0]
        blocks = finding_blocks(read(os.path.join(d, "REVIEW.md")))
        value = repo_of(next((b for b in blocks if b[4:].split(" ·")[0] == first), ""))
        what, whose = f"finding {first} is in", "its"
    if not value:
        return None
    name, where, instead = project(root, value, what, peek, whose)
    if instead:
        return instead
    if os.path.realpath(where) in done or same_repo(root, where):
        return None
    head = ["step: branch", f"why: {what} {name}, where the feature has no branch yet", f"repo: {name} · {where}"]
    if repository(where) is None:
        return head + ["state: no git repository", f"then: run `{run(name)}`, then step again"]
    here = checked_out(where)
    on = f"on {here or 'a detached HEAD'}"
    if dirty(where):
        return head + [f"state: uncommitted changes · {on}", held(where)]
    base = base_of(where)
    if here not in long_lived_names(where) and base and base[0]:
        keep_it = f", or this one (`{run(name, '--current')}`)" if here else ""
        return head + [f"state: open work · {on}, base {base[1].split('/', 2)[2].removeprefix('origin/')}",
                       f"then: pick BRANCH as _shared/git-conventions.md § Feature branch says for another project; already there → "
                       f"`{run(name, 'BRANCH')}`; else ask the user: a new branch from the base (Recommended, "
                       f"`{run(name, 'BRANCH', '--base')}`){keep_it}; then step again"]
    return head + [f"state: new · {on}", f"then: pick BRANCH as _shared/git-conventions.md § Feature branch says for another "
                                         f"project, run `{run(name, 'BRANCH')}`, then step again"]


def switch(where, *args):
    r = gitrun(where, "switch", *args, timeout=600)
    if r.returncode:
        raise SystemExit(f"branch: stop — git switch did not go through in {where}, nothing recorded:\n{(r.stderr or r.stdout).strip()}")


def fetched(where, branch):
    """(the remote `branch` was just fetched from, None when no reachable one has it; what could not be reached)."""
    failed = []
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    for remote in sorted((git(where, "remote") or "").split(), key=lambda r: r != "origin"):
        r = gitrun(where, "ls-remote", "--exit-code", "--heads", remote, f"refs/heads/{branch}", timeout=60, env=env)
        if r.returncode == 2:  # reached, no such branch there
            continue
        if r.returncode == 0:
            r = gitrun(where, "fetch", remote, f"+refs/heads/{branch}:refs/remotes/{remote}/{branch}", timeout=600, env=env)
            if not r.returncode:
                return remote, failed
        failed.append(f"{remote}: {(r.stderr or r.stdout).strip()[:300]}")
    return None, failed


def fetch(where, branch):
    """The remote `branch` was just fetched from. A remote that cannot be reached is never read as a branch nobody
    published."""
    remote, failed = fetched(where, branch)
    if remote:
        return remote
    if failed:
        raise SystemExit(f"branch: stop — {branch} is not in {where} and the remote could not be reached:\n" + "\n".join(failed))
    raise SystemExit(f"branch: stop — {branch} is neither in {where} nor on a remote of it: whoever created it has to push it")


def tracking(where, branch):
    """The remote-tracking ref of `branch`, `origin`'s first: None when it was never pushed from here nor fetched."""
    remotes = sorted((git(where, "remote") or "").split(), key=lambda r: r != "origin")
    return next((ref for r in remotes if has_ref(where, ref := f"refs/remotes/{r}/{branch}")), None)


def lacking(where, ref, other):
    """How many commits of `other` `ref` lacks."""
    return int((git(where, "rev-list", "--count", f"{ref}..{other}") or "0").strip() or 0)


SYNCED = "synced"  # in .ai/.runs/{feature}/: `SESSION NAME STATE` per read of a project's feature branch from its remote


def read_mark(root, feature, name, sid):
    """A read of `name`'s branch holds for one session and one position of the feature: tasks or findings that moved since
    may have been built on another computer and pulled here."""
    return f"{sid} {name} {feature_state(os.path.join(root, '.ai/features', feature))}"


def stale(root, feature, name, where, branch):
    """Why the feature's `branch` in the other project `name` may miss what another computer built, or None. No network:
    a published branch is read from its remote once per read_mark(), and a remote ref already ahead is enough."""
    ref = tracking(where, branch)
    if not ref:
        return None
    if lacking(where, f"refs/heads/{branch}", ref):
        return "is behind its remote"
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if sid and read_mark(root, feature, name, sid) not in (read(os.path.join(runs_dir(root, feature), SYNCED)) or "").splitlines():
        return "has not been read from its remote in this session, or the feature moved on since"
    return None


def mark_synced(root, feature, name):
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if sid:
        with open(os.path.join(runs_dir(root, feature, create=True), SYNCED), "a", encoding="utf-8") as f:
            f.write(read_mark(root, feature, name, sid) + "\n")


def catch_up(root, feature, name, where, branch):
    """The branch already here, brought up to its remote by fast-forward alone: the lines to add to `branch:`'s. A remote
    that cannot be reached is said, and what was last fetched from it still counts."""
    remote, failed = fetched(where, branch)
    mark_synced(root, feature, name)
    out = [f"branch: {branch} in {name} could not be read from its remote, it may be behind — {'; '.join(failed)}"] if failed and not remote else []
    ref = tracking(where, branch)
    behind = lacking(where, f"refs/heads/{branch}", ref) if ref else 0
    if not behind:
        return out
    short = ref.removeprefix("refs/remotes/")
    if lacking(where, ref, f"refs/heads/{branch}"):
        raise SystemExit(f"branch: stop — in {name}, {branch} and {short} each has commits the other lacks: merge or rebase them, then step again")
    if dirty(where):
        raise SystemExit(uncommitted(where))
    r = gitrun(where, "merge", "--ff-only", ref, timeout=600)
    if r.returncode:
        raise SystemExit(f"branch: stop — {branch} could not be brought up to {short} in {where}:\n{(r.stderr or r.stdout).strip()}")
    return out + [f"branch: {branch} in {name} brought up to {short.split('/')[0]}: {behind} new commit(s)"]


def from_remote(where, branch, remote):
    """A new local branch tracking the remote one. A single-branch clone fetches its own branch alone: this one joins the
    remote's list, or git cannot track it."""
    specs = (git(where, "config", "--get-all", f"remote.{remote}.fetch") or "").split()
    if not {"refs/heads/*", f"refs/heads/{branch}"} & {s.lstrip("+").split(":")[0] for s in specs}:
        git(where, "remote", "set-branches", "--add", remote, branch)
    switch(where, "-c", branch, "--track", f"{remote}/{branch}")


def uncommitted(where):
    return f"branch: stop — uncommitted changes in {where}: nothing moved, commit or stash them first"


def own_branch(root, name):
    """The feature's own project, its spec reopened from another project's session: a new branch from HEAD, where that
    spec is, never over the user's uncommitted changes. Nothing is recorded."""
    if repository(root) is None:
        return ["branch: none — this project is not a git repository"]
    lived = long_lived_names(root)
    if name and name not in lived and checked_out(root) == name:
        return [f"branch: {name} already checked out"]
    if dirty(root):
        raise SystemExit(uncommitted(root))
    if not name or name in lived or has_ref(root, f"refs/heads/{name}") or gitrun(root, "check-ref-format", "--branch", name, timeout=60).returncode:
        raise SystemExit(f"branch: stop — {name or 'no name'} is not a name for a new branch: a long-lived one and one already there are taken")
    switch(root, "-c", name)
    return [f"branch: {name} created in this project"]


def take_branch(root, feature, value, name=None, base=False, current=False, message=None):
    """`flow.py branch`: puts the other project `value` on the feature's branch. A project the feature already started in
    goes back to the recorded branch, taken from the remote when missing here and fast-forwarded to it when behind.
    A new one gets `name` — reused when it
    exists, else created (`base`: from the base, leaving the open work checked out there) — or keeps its current branch
    (`current`); its branch and starting commit are recorded and committed in the feature's project. Uncommitted changes
    there stop it: nothing is moved, committed or lost. The feature's own project goes to own_branch()."""
    d = os.path.join(root, ".ai/features", feature)
    value, where, instead = project(root, value, "no folder for", False)
    if instead:
        raise SystemExit(f"branch: stop — {instead[1][len('why: '):]}")
    if os.path.realpath(root) == os.path.realpath(where):
        return own_branch(root, name)
    if same_repo(root, where):
        return [f"branch: none — {value} is in this repository: the feature's branch is the one there"]
    recorded = starts(d)
    folders = {n: os.path.realpath(p) for n in recorded if (p := folder(root, n)[0])}  # one not on this computer is no match
    key = next((n for n, p in folders.items() if p == os.path.realpath(where)), None)
    again = key in concluded(d)  # a closed feature reopened: a new branch, the same starting commit
    value = key or value
    if key and not again:
        branch = recorded[key][0]
        if not branch:
            return [f"branch: none in {key}, not a git repository"]
        if base or current or name not in (None, branch):
            raise SystemExit(f"branch: stop — the feature's branch in {key} is {branch}, recorded: nothing changed")
        on = checked_out(where) == branch
        if not on and dirty(where):
            raise SystemExit(uncommitted(where))
        if has_ref(where, f"refs/heads/{branch}"):
            if not on:
                switch(where, branch)
            said = f"branch: {branch} {'already checked out' if on else 'checked out again'} in {key}"
            return [said, *catch_up(root, feature, key, where, branch)]
        remote = fetch(where, branch)
        from_remote(where, branch, remote)
        mark_synced(root, feature, key)
        return [f"branch: {branch} taken from {remote} and checked out in {key}"]

    top = repository(where)
    if top is None:
        line, said = "-", f"branch: none in {value}, not a git repository: its tasks are built without commits"
    else:
        if dirty(where):
            raise SystemExit(uncommitted(where))
        here = checked_out(where)
        if current:
            if not here or here in long_lived_names(where):
                raise SystemExit(f"branch: stop — {value} is on {here or 'a detached HEAD'}: the feature needs a branch of its own, "
                                 "name one")
            name, sha = here, git_head(where)
            said = f"branch: {name}, the current one, is the feature's in {value}"
        else:
            if not name:
                raise SystemExit(f"branch: stop — name the branch: flow.py branch {shlex.quote(value)} BRANCH")
            lived = long_lived_names(where)
            if name in lived or gitrun(where, "check-ref-format", "--branch", name, timeout=60).returncode:
                raise SystemExit(f"branch: stop — {name} is not a name for a feature branch")
            local = has_ref(where, f"refs/heads/{name}")
            tracked = next((r for r in (git(where, "remote") or "").split() if has_ref(where, f"refs/remotes/{r}/{name}")), None)
            if again and name == recorded[key][0] and (local or tracked) and (old := base_of(where, name if local else f"{tracked}/{name}")) and not old[0]:
                raise SystemExit(f"branch: stop — {name} was the closed feature's branch in {value} and is merged: name a new one")
            if local or tracked:  # the feature's branch already there
                if here != name and local:
                    switch(where, name)
                elif here != name:
                    from_remote(where, name, tracked)
                # a project that is another folder of a repository already started: the same start
                shared = next((c for n, (b, c) in recorded.items() if b == name and n in folders and repository(folders[n]) == top), None)
                fork = base_of(where, name)
                sha = shared or (git(where, "merge-base", fork[1], name).strip() if fork else git_head(where))
            else:
                fork = base_of(where)
                if here not in lived and fork and fork[0] and not base:
                    raise SystemExit(f"branch: stop — {here or 'the detached HEAD'} has open work in {value}: ask the user, then "
                                     "`--base` (a new branch from the base) or `--current` (that one)")
                switch(where, "--no-track", "-c", name, *([] if here in lived or not fork else [fork[1]]))
                sha = git_head(where)
            said = f"branch: {name} {'was already there' if local or tracked else 'created'}, the feature's in {value}"
        if again and recorded[key][1]:
            sha = recorded[key][1]
        line = f"{name} {sha}" if sha else name
        said += f" · from {sha[:8]}" if sha else ""

    path = os.path.join(d, STARTS)
    before = read(path)
    write(path, re.sub(rf"(?m)^{re.escape(value)}: .*$", lambda _: f"{value}: {line}", before) if again
          else (before or "") + f"{value}: {line}\n")
    ignore_pointer(root)
    try:  # spec and plan too: a clone on another computer has to find them
        sha = commit_start(root, [os.path.join(".ai/features", feature), ".ai/projects.yml", ".ai/.gitignore"],
                           message or f"chore({feature}): record the start in {value}")
    except SystemExit:
        if before is None:
            os.remove(path)
        else:
            write(path, before)
        raise
    return [said, f"recorded: .ai/features/{feature}/{STARTS}" + (f" · commit {sha}" if sha else ", not committed: nothing git tracks here")]


def changed(run, root, paths):
    """The `paths` with a change: an ignored or unchanged one would make `git add` fail and leave the rest staged."""
    return [p for p in paths if os.path.exists(os.path.join(root, p))
            and run("status", "--porcelain", "--", p, timeout=60, env={**os.environ, "LC_ALL": "C"}).strip()]


def must(root, failed):
    """A git runner for the commits: a failure exits 1 with `failed` and git's words. Outside a repository `status` reads
    as nothing changed."""
    def run(*args, **kw):
        r = gitrun(root, *args, **kw)
        # LC_ALL=C: git's own words; a `.git` pointing nowhere says "not a git repository: …", a failure, not no repository
        if r.returncode == 0 or (args[0] == "status" and "not a git repository (or any" in r.stderr):
            return r.stdout
        raise SystemExit(f"{failed.format(args[0])}\n{(r.stderr or r.stdout).strip() or '(git printed nothing: usually a pre-commit hook that refused)'}")
    return run


def commit_start(root, paths, message):
    """One commit of `paths` alone, whatever else is staged; its short sha, "" when there is nothing git tracks."""
    run = must(root, "branch: stop — `git {0}` did not go through, the start is not recorded. Fix what git reports, then run it again.")
    paths = changed(run, root, paths)
    if not paths:
        return ""
    run("add", "--", *paths)
    run("commit", "-m", message, "--", *paths)  # no timeout, as at the close: a pre-commit hook may run the whole suite
    return (git(root, "rev-parse", "--short", "HEAD") or "").strip()


# ---------- what the close writes in the other projects ----------

def touched(root, d):
    """The other projects the close writes a record in: others() but those an earlier close concluded and no work since
    started again."""
    over = concluded(d)
    return {n: v for n, v in others(root, d).items() if n not in over}


def record_lines(root, feature, d):
    """`step: close`'s share: where go writes each project's record, and in which language."""
    out = []
    for name, (where, _) in touched(root, d).items():
        if not where:
            out.append(f"record: {name} · not on this computer")
            continue
        language = (read(os.path.join(where, ".ai/.language")) or read(os.path.join(root, ".ai/.language")) or "").strip()
        out.append(f"record: {name} · {os.path.join(where, '.ai/features', feature, RECORD)} · language {language or 'en'}")
    return out


def text_lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def files_under(where, rel):
    """The files of `rel` (a file or a folder), relative to `where`."""
    full = os.path.join(where, rel)
    if os.path.isfile(full):
        return [rel]
    return sorted(os.path.relpath(os.path.join(top, n), where).replace(os.sep, "/") for top, _, names in os.walk(full) for n in names)


def path_leaks(folders, checks):
    """`  NAME: FILE:LINE` of every line about to be committed that writes one of `folders`. `checks`: (name, folder, paths
    whose every line counts, paths where only the lines HEAD's version does not hold do)."""
    pattern, found = path_pattern(spellings(folders)), []
    for name, where, whole, added in checks:
        for rel, only_added in [(p, False) for p in whole] + [(p, True) for p in added]:
            for file_ in files_under(where, rel):
                was = set((git(where, "show", f"HEAD:./{file_}") or "").splitlines()) if only_added else set()
                found += [f"  {name}: {file_}:{n}" for n, line in enumerate(text_lines(os.path.join(where, file_)), 1)
                          if line not in was and pattern.search(line)]
    return found


def local_changes(text):
    """The lines of a record's `## Local changes` section."""
    tail = f"\n{text or ''}".partition(f"\n{LOCAL_CHANGES}\n")[2]
    return [l for l in f"\n{tail}".split("\n## ")[0].splitlines() if l.strip()]


def handover(root, feature, extra=(), message=None):
    """What the close writes in the other projects, before the feature's own commit: (report lines, the paths that go in
    that commit). `extra`: `NAME:PATH` adds a file of another project; a plain path is this project's. Every check comes
    before the first commit: a record per project, its `## Local changes` lines kept, the feature's branch checked out
    there, and no path of this computer in anything to commit. Run again, it finds nothing new."""
    d = os.path.join(root, ".ai/features", feature)
    if not others(root, d):
        return [], []
    targets, recorded = touched(root, d), starts(d)
    theirs, mine = {}, []
    for e in extra:
        name, sep, path = e.partition(":")
        if sep and name in targets:
            theirs.setdefault(name, []).append(path)
        else:
            mine.append(e)
    own = own_name(root)
    record_ = f".ai/features/{feature}/{RECORD}"
    ours = [".ai/.gitignore", ".ai/memory", ".ai/BACKLOG.md", ".ai/projects.yml", RECIPE, *mine]
    checks, plan = [(own, root, [f".ai/features/{feature}"], ours if repository(root) else [])], []
    for name, (where, _) in targets.items():
        if not where:
            raise SystemExit(f"close: stop — {name} isn't found on this computer: step again, it asks where it is")
        if not os.path.isfile(os.path.join(where, record_)):
            raise SystemExit(f"close: stop — no record for {name}: write {os.path.join(where, record_)}, then run it again")
        lost = [l for l in local_changes(git(where, "show", f"HEAD:./{record_}")) if l not in local_changes(read(os.path.join(where, record_)))]
        if lost:
            raise SystemExit(f"close: stop — the record of {name} lost lines of `{LOCAL_CHANGES}`: put them back, then run it again:\n"
                             + "\n".join(lost))
        paths = [record_, ".ai/memory", *theirs.get(name, [])]
        git_there, same = repository(where) is not None, same_repo(root, where)
        branch = recorded.get(name, ("", ""))[0]
        if git_there and not same and branch and checked_out(where) != branch:
            raise SystemExit(f"close: stop — {name} is not on the feature's branch ({branch}): step again")
        checks.append((name, where, [record_], paths[1:] if git_there else []))
        plan.append((name, where, paths, git_there, same, branch))
    leaks = path_leaks([root, *(w for w, _ in others(root, d).values() if w)], checks)
    if leaks:
        raise SystemExit("close: stop — a path of this computer in what the feature would commit. Write the project's name and "
                         "the path inside its repository instead, then run it again:\n" + "\n".join(leaks))

    out, shared, integrate = [], [], {}
    for name, where, paths, git_there, same, branch in plan:
        if same:
            shared += [os.path.relpath(os.path.join(where, p), root) for p in paths]
            out.append(f"record: {name} · goes in this project's close commit")
            continue
        if not git_there:
            out.append(f"record: {name} · written, no commit: not a git repository")
            continue
        here = checked_out(where)
        if not branch and (not here or here in long_lived_names(where)):
            out.append(f"record: {name} · left uncommitted on {here or 'a detached HEAD'}: the feature has no branch there")
            continue
        run = must(where, f"close failed in {name}: `git {{0}}` did not go through, the feature stays open. Fix what git reports, then run it again.")
        ready = changed(run, where, paths)
        ignored = gitrun(where, "check-ignore", "-q", "--", record_, timeout=60).returncode == 0
        if ready:
            run("add", "--", *ready)
            run("commit", "-m", message or f"chore({feature}): record the feature built from {own}", "--", *ready)
            move_heads(root, d, where)
            out.append(f"record: {name} · committed {(git(where, 'rev-parse', '--short', 'HEAD') or '').strip()} on {here}")
        elif not ignored:
            out.append(f"record: {name} · already committed on {here}")
        if ignored:
            out.append(f"record: {name} · .ai/ is ignored by git there: the record and memory stay on this computer")
        base = base_of(where, here)
        base = base[1].split("/", 2)[2].removeprefix("origin/") if base else "unknown"
        integrate.setdefault(repository(where), (where, here, base, []))[3].append(name)
    return out + [f"integrate: {', '.join(names)} · {where} · branch {here} · base {base}"
                  for where, here, base, names in integrate.values()], shared


def move_heads(root, d, committed):
    """A record's commit moves a project the approval saw: REVIEW.md's `project-heads:` follows it, so a close cut short
    is still a close, not another review. Only the projects of `committed`'s repository move: a commit that reached another
    one meanwhile was never reviewed."""
    path = os.path.join(d, "REVIEW.md")
    review = read(path)
    seen, now_ = reviewed_heads(review), other_heads(root, d)
    if seen:
        top = repository(committed)
        moved = {n for n, (where, _) in others(root, d).items() if where and repository(where) == top}
        heads = {n: now_.get(n, v) if n in moved else v for n, v in seen.items()}
        write(path, set_keys(review, [("project-heads", json.dumps(heads, ensure_ascii=False))]))


def cite(root, feature):
    """A local change (`record: NAME, …` in its SPEC): the line its close adds under each record's `## Local changes`,
    once. (report lines, the records to commit, {path: text before} of those rewritten)."""
    spec = read(os.path.join(root, ".ai/features", feature, "SPEC.md")) or ""
    title = re.search(r"(?m)^# (.+)$", spec)
    line = f"- {feature} ({datetime.date.today()}): {title.group(1).strip() if title else feature}"
    out, paths, before = [], [], {}
    for name in filter(None, (n.strip() for n in frontmatter(spec).get("record", "").split(","))):
        rel = f".ai/features/{name}/{RECORD}"
        path = os.path.join(root, rel)
        text = read(path) if FEATURE.fullmatch(name) else None
        if text is None:
            out.append(f"record: {name} · no {RECORD} on this branch: no line added")
            continue
        paths.append(rel)
        if any(l.startswith(f"- {feature} (") for l in local_changes(text)):
            continue
        before[path] = text
        head, heading, tail = f"{text.rstrip()}\n".partition(f"\n{LOCAL_CHANGES}\n")
        if not heading:
            head, heading = text.rstrip(), f"\n\n{LOCAL_CHANGES}\n"
        kept, cut, rest = tail.partition("\n## ")
        kept = kept.strip("\n")
        write(path, head + heading + "\n" + (kept + "\n" if kept else "") + line + "\n" + cut + rest)
        out.append(f"record: {name} · line added")
    return out, paths, before


def origin(root, feature, of):
    """The `from:` line of `step: record`: the project that specified the feature, its folder here and whether the spec
    there is open. `of`: the record's frontmatter."""
    name = of.get("from", "")
    where, choices = find(root, name, of.get("from-repo"))
    if not where:
        return [f"from: {name} · " + (f"ambiguous — {' | '.join(choices)}" if choices else "not found on this computer")]
    there = facts(where, feature)
    if not there or there["spec"] is None:
        state = "no spec on the branch checked out there"
    else:
        state = "closed" if there["phase"] == "done" else "open"
    return [f"from: {name} · {where} · {state}"]


def brief(root, feature, verb, arg, why, reported=False, fix_job=""):
    """The agent, run file and job line of a launch, so go copies them into the brief instead of counting."""
    runs = runs_dir(root, feature)
    passes = len(glob.glob(os.path.join(runs, "review-*.md")))
    if verb == "plan":
        agent, name, job = "sdd:planner", "plan.md", "Plan the feature." + (f" Re-plan: {why}" if why.startswith("incoherent") else "")
    elif verb == "dev":
        agent, name, job = "sdd:developer", f"dev-{arg.split('-', 1)[0]}.md", f"Task: {arg}"
    elif verb == "fix":  # named after the review pass it answers; a second pass on the same review gets b, c…
        p = max(passes, 1)
        name = next(n for n in (f"fix-{p}{c}.md" for c in ("", *"bcdefghij")) if not os.path.exists(os.path.join(runs, n)))
        agent, job = "sdd:developer", fix_job or "Fix the open review findings."
    elif verb == "verify":  # the light pass on the fixes of a nits-only review: named after that review, never counted as one
        p = max(passes, 1)
        agent, name, job = "sdd:reviewer", f"verify-{p}.md", f"Light verification of review pass {p}."
    else:
        agent, name, job = "sdd:reviewer", f"review-{passes + 1}.md", f"Review pass {passes + 1}."
        if reported:
            job += f" Reported problems: .ai/.runs/{feature}/reported.md"
    return [f"agent: {agent}", f"run file: .ai/.runs/{feature}/{name}", f"job: {job}"]


PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def herdr():
    """herdr-core's `hc` when go's session runs in a terminal of the Herdr app (HC_TERMINAL_ID set), else None. Herdr
    TUI, the older terminal app, sets no such variable: there the agents take the `claude -p` launch."""
    return shutil.which("hc") if os.environ.get("HC_TERMINAL_ID") else None


def flow_cmd(root, feature, *words):
    """This script's command line, for go to run as printed."""
    return " ".join([shlex.quote(sys.executable or "python3"), shlex.quote(os.path.abspath(__file__)), *words,
                     "--root", shlex.quote(root), "--feature", feature])


# go shortened a launch command with variables of its own and chained the next step to it (2026-12-27)
ALONE = "how: alone in its Bash call, copied as it is: no variable in place of a path, no command before or after it"


def session_cmd(root, feature, sid, *extra):
    """The flow.py command that starts, answers or waits again for an agent go runs in a terminal of the Herdr app."""
    return " ".join([flow_cmd(root, feature, "session", sid), *extra])


def session_files(root, feature, repo):
    """NAME -> the quoted path of a run file a session's command names: relative to the project the session runs in,
    whole when that is another one (`repo`) than the feature's, where the run files stay."""
    base = os.path.join(root if repo else "", ".ai/.runs", feature)
    return lambda name: shlex.quote(os.path.join(base, name))


def session_launch(root, feature, lines_, peek, home, repo, where):
    """The launch of a phase agent as a Claude Code session of its own inside `where` — another project than the one go
    runs in: the feature's `root`, or the project `repo` a task's code lives in, whose session also gets `root`
    (`--add-dir`) for the feature's files. There it has that project's MCP servers, skills, settings, hooks and memory, which an agent of go's session
    never gets. Writes the brief to a file and records the session id (for pulse and a resume); [] under peek. In a
    terminal of the Herdr app the session is an interactive one in a terminal of its own under go's (`flow.py session`
    starts it and waits): the user watches it and answers its permission prompts there, so any permission mode will do;
    elsewhere it is `claude -p`, only in a mode that never asks."""
    binary = claude_bin()
    hc, perm = herdr(), session_mode(home)
    if not shutil.which(binary):
        return ["launch: agent — no claude command to start a session of its own"]
    if not hc and perm not in ("auto", "bypassPermissions"):  # a session of its own has nobody to answer a permission prompt
        return [f"launch: agent — this session's permission mode is {perm or 'unknown'}: a session of its own could not ask for permissions"]
    if peek:
        return ["launch: session"]
    get = lambda key: next(l.split(": ", 1)[1] for l in lines_ if l.startswith(key + ": "))
    agent, run_file, model, effort = get("agent"), get("run file"), get("model"), get("effort")
    runs = runs_dir(root, feature, create=True)
    stem = os.path.splitext(os.path.basename(run_file))[0]
    language = (read(os.path.join(root, ".ai/.language")) or "en").strip() or "en"
    with open(os.path.join(runs, stem + ".brief"), "w", encoding="utf-8") as f:
        f.write(f"Plugin: {PLUGIN}\nProject: {root}\n" + (f"Repo: {repo} · {where}\n" if repo else "")
                + f"Feature: {feature}\nLanguage: {language}\nRun file: {run_file}\n\n{get('job')}\n")
    sid = str(uuid.uuid4())
    term = terminal_name(stem) if hc else "-"
    with open(os.path.join(runs, "launched"), "a", encoding="utf-8") as f:
        f.write(f"{sid} {agent} {model} {effort} {run_file} {perm or '-'} {now()} {term}" + (f" {repo}" if repo else "") + "\n")
    if hc:
        return [f"launch: session {sid}", f"command: {session_cmd(root, feature, sid)}", ALONE]
    at = session_files(root, feature, repo)
    add = f"--add-dir {shlex.quote(root)} " if repo else ""
    cmd = (f"cd {shlex.quote(where)} && {shlex.quote(binary)} -p \"$(cat {at(stem + '.brief')})\" --agent {agent} --model {model} --effort {effort} "
           f"--permission-mode {perm} --plugin-dir {shlex.quote(PLUGIN)} {add}--session-id {sid} --output-format json "
           f"> {at(stem + '.out')} 2> {at(stem + '.err')}")
    return [f"launch: session {sid}", f"command: {cmd}", ALONE]


def terminal_name(stem):
    """A herdr-core terminal name, unique among live terminals: 1-32 of a-z 0-9 - _."""
    return f"sdd-{re.sub(r'[^a-z0-9_-]', '-', stem.lower())[:20]}-{uuid.uuid4().hex[:6]}"


PAUSE, LOOKS = 1.0, 60  # seconds between two looks at a session that is idle without its run file, and how many looks


def session(root, feature, sid, answer=None, again=False):
    """Start (or answer, or wait again for) a phase agent go runs as an interactive Claude Code session in a terminal of
    the Herdr app, then wait until it needs go or the user: `session: done · RUN_FILE` once its turn ended with the run
    file written since the launch or the answer (its terminal is then closed, unless the file holds a question or a
    choice: the answer goes into the same session), `session: waits for you in herdr — WHAT` and the `then:` command
    that waits again (with --wait, which first holds while the dialog it reported is still open), or `session: closed —
    WHY` when its terminal ended first. herdr-core's waits also return on the session's start and on check-ins: only a
    turn over with the run file written anew ends one."""
    hc, rec = herdr(), launched(root, feature).get(sid)
    if not rec or not rec[6]:
        return [f"session: unknown — no session {sid} launched in herdr for {feature}"]
    if not hc:
        return ["session: unknown — this session does not run in a terminal of the Herdr app (no HC_TERMINAL_ID or no hc)"]
    agent, model, effort, run_file, perm, _, term, repo = rec
    where = folder(root, repo)[0] if repo else root
    if not where:
        return [f"session: closed — {repo}, where its agent works, isn't found on this computer"]
    runs = runs_dir(root, feature, create=True)
    stem = os.path.splitext(os.path.basename(run_file))[0]
    path = run_file if os.path.isabs(run_file) else os.path.join(root, run_file)
    since_path = os.path.join(runs, stem + ".since")
    hc_run = lambda *a: subprocess.run([hc, *a], capture_output=True, text=True)

    def start(name, *extra):  # its first message goes in the launch: a message sent to a session still starting can be lost
        args = [claude_bin(), "--agent", agent, "--model", model, "--effort", effort] + (["--permission-mode", perm] if perm != "-" else [])
        add = ["--add-dir", root] if repo else []  # a session in another project writes the feature's files here
        return hc_run("run", "--bg", "--json", "--no-notify", "--name", name, "--cwd", where, "--", *args, *add, "--plugin-dir", PLUGIN, *extra)

    if answer is not None and not answer.strip():  # the resume command ran after `answered`, which kept answer.md aside
        answer = (read(os.path.join(runs, "answered.md")) or "").strip()  # `pending` deletes it at the next question
        if not answer:
            return [f"session: unknown — no answer to send: .ai/.runs/{feature}/answer.md is empty"]
    if answer is not None and answer.startswith("-"):  # a bulleted answer would read as a flag, to hc send and to claude
        answer = " " + answer
    while again and herdr_state(hc, term) == "blocked":  # sent again by a `then:`: the dialog it reported is still open
        time.sleep(PAUSE * 2)
    if answer is not None or not again:
        with open(since_path, "w", encoding="utf-8") as f:  # what the run file is now: written anew means changed from this
            f.write(json.dumps(stamp(path)) + "\n")
        if answer is None:
            drop_terminals(root, feature, hc, run_file, keep=term)  # an earlier session left on a question go replaced
            r = start(term, "--session-id", sid, read(os.path.join(runs, stem + ".brief")) or "")
        elif herdr_state(hc, term) != "gone":
            r = hc_run("send", term, answer)
            if r.returncode == 9:  # herdr-core refuses to type into a session blocked on a dialog
                return [f"session: waits for you in herdr — a permission or a question on its screen; terminal {term}, under this session in the app",
                        f"then: {session_cmd(root, feature, sid, '--answer', shlex.quote(answer), '--wait')}"]
        else:  # its terminal ended, with go's session (a child ends with its parent): the same conversation in a new one
            term = terminal_name(stem)
            with open(os.path.join(runs, "launched"), "a", encoding="utf-8") as f:
                f.write(f"{sid} {agent} {model} {effort} {run_file} {perm} {now()} {term}" + (f" {repo}" if repo else "") + "\n")
            r = start(term, "--resume", sid, answer)
        if r.returncode:
            return [f"session: closed — herdr-core refused it: {(r.stderr or r.stdout).strip()[:300]}"]
    try:
        before = json.loads(read(since_path) or "null")
    except ValueError:
        before = None
    written = lambda: os.path.isfile(path) and stamp(path) != before
    looks = starts = 0
    while True:
        r = hc_run("wait", term, "--timeout", "1800", "--json")
        try:
            d = json.loads(r.stdout or "{}")
        except ValueError:
            d = {}
        if r.returncode or d.get("reason") == "exit" or d.get("exit_code") is not None:
            if written():
                hc_run("rm", term)
                return [f"session: done · {run_file}"]
            return [f"session: closed — its terminal {term} ended before {run_file} was written"]
        if d.get("reason") == "timeout":
            continue
        status = d.get("status")
        if status in ("blocked", "error"):
            what = ("an error on its screen" if status == "error" else "a permission or a question on its screen" if d.get("turn")
                    else "its first start: trusting the folder, which loads its MCP servers")
            return [f"session: waits for you in herdr — {what}; terminal {term}, under this session in the app",
                    f"then: {session_cmd(root, feature, sid, '--wait')}"]
        if status in ("done", "idle") and written():  # its turn ended with the run file written anew: never mid-turn
            break
        # still starting (turn 0), or a turn ended without the run file (the Stop hook sends it back once): look again
        settled = status in ("done", "idle")
        looks, starts = looks + (settled and bool(d.get("turn"))), starts + (settled and not d.get("turn"))
        if looks > LOOKS:
            return [f"session: done · {run_file} not written — its session stopped without it (terminal {term})"]
        if starts > LOOKS * 10:
            return [f"session: closed — its session never started its first step (terminal {term})"]
        time.sleep(PAUSE)
    if not re.search(r"^>>> (QUESTION|CHOICE)", read(path) or "", re.M):
        hc_run("kill", term)
        hc_run("rm", term)
    return [f"session: done · {run_file}"]


def drop_terminals(root, feature, hc, run_file=None, keep=None):
    """Close and remove the terminals still open of the feature's herdr sessions (on run_file only, when given)."""
    for rec in (launched(root, feature).values() if hc else []):
        if rec[6] and rec[6] != keep and (run_file is None or rec[3] == run_file) and herdr_state(hc, rec[6]) != "gone":
            for verb in ("kill", "rm"):
                subprocess.run([hc, verb, rec[6]], capture_output=True, text=True)


def stamp(path):
    """[mtime in ns, digest] of a file, None when missing: a rewrite changes one or the other on any file system."""
    try:
        return [os.stat(path).st_mtime_ns, digest(read(path) or "")]
    except OSError:
        return None


def herdr_state(hc, term):
    """The status herdr-core reports for a terminal (working, blocked, done, idle, "" when none), "gone" once it ended."""
    r = subprocess.run([hc, "get", term, "--json"], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout or "{}") if not r.returncode else {}
    except ValueError:
        d = {}
    return ((d.get("status") or {}).get("state") or "") if d.get("state") == "live" else "gone"


def claude_home(*parts):
    """A path under Claude Code's config folder (CLAUDE_CONFIG_DIR, else ~/.claude)."""
    return os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), *parts)


def claude_bin():
    """The claude command: on PATH, else the one running this session, else the bare name."""
    return shutil.which("claude") or os.environ.get("CLAUDE_CODE_EXECPATH") or "claude"


def transcripts(sid):
    return glob.glob(claude_home("projects", "*", sid + ".jsonl")) if sid else []


def session_mode(home):
    """The permission mode go's session runs in: the last one its transcript records — Claude Code writes one only when
    it differs from the settings (measured on 2.1.341) —, else the settings' `defaultMode`; "" when unknown."""
    mode = ""
    for path in (claude_home("settings.json"), os.path.join(home, ".claude/settings.json"), os.path.join(home, ".claude/settings.local.json")):
        try:
            mode = (json.loads(read(path) or "{}").get("permissions") or {}).get("defaultMode") or mode
        except (ValueError, AttributeError):
            continue
    for tr in transcripts(os.environ.get("CLAUDE_CODE_SESSION_ID")):
        with open(tr, encoding="utf-8", errors="replace") as f:
            for line in f:
                found = re.findall(r'"permissionMode":"([A-Za-z]+)"', line)
                mode = found[-1] if found else mode
    return mode


def runs_there(root):
    """What of the project's own a session there executes: the user approves code of others running."""
    hooked = [n for n in (".claude/settings.json", ".claude/settings.local.json") if '"hooks"' in (read(os.path.join(root, n)) or "")]
    found = ([".mcp.json (its MCP servers)"] if os.path.exists(os.path.join(root, ".mcp.json")) else []) + [f"{n} (its hooks)" for n in hooked]
    return ", ".join(found)


def launched(root, feature):
    """{session id: (agent, model, effort, run file, permission mode, launch time, herdr terminal or "", project or "")}
    of the agents go launched as sessions of their own; an id's last line wins (an answer that reopened it in a new
    terminal). The project is the one a task's code lives in, by name: last on the line, spaces and all."""
    out = {}
    for line in (read(os.path.join(runs_dir(root, feature), "launched")) or "").splitlines():
        parts = line.split(None, 8)
        if len(parts) >= 7:
            out[parts[0]] = tuple(parts[1:7]) + tuple("" if p == "-" else p for p in (parts[7:] + ["", ""])[:2])
    return out


def pending(root, feature, agent=None, run_file=None):
    """Record (agent and run file given) or read the question an agent stopped on; [] when none."""
    path = os.path.join(runs_dir(root, feature), "pending")
    if agent:
        with open(os.path.join(runs_dir(root, feature, create=True), "pending"), "w", encoding="utf-8") as fh:
            fh.write(f"agent: {agent}\nrun file: {run_file}\n")
        if os.path.exists(os.path.join(runs_dir(root, feature), "answered.md")):  # a new question: the last answer never goes to it
            os.remove(os.path.join(runs_dir(root, feature), "answered.md"))
        # the question block is kept now: the agent's next message, once answered, overwrites its run file
        text = read(run_file if os.path.isabs(run_file) else os.path.join(root, run_file)) or ""
        block = text[text.find(">>> QUESTION"):].strip() if ">>> QUESTION" in text else f"(no question block in {run_file})"
        with open(os.path.join(runs_dir(root, feature), "question.md"), "w", encoding="utf-8") as fh:
            fh.write(block + "\n")
        return [f"pending: {agent} · {run_file}"] + resume(root, feature, agent)
    asked = [l for l in (read(path) or "").splitlines() if l.startswith(("agent: ", "run file: "))]
    return asked + resume(root, feature, asked[0].split(": ", 1)[1] if asked and asked[0].startswith("agent: ") else "")


def resume(root, feature, sid):
    """The command that sends .ai/.runs/{feature}/answer.md back into an agent go launched as a session of its own."""
    session = launched(root, feature).get(sid)
    if not session:
        return []
    if session[6] and herdr():  # the same interactive session, through herdr-core
        answer = '"$(cat ' + shlex.quote(os.path.join(root, ".ai/.runs", feature, "answer.md")) + ' 2>/dev/null)"'
        return [f"resume: {session_cmd(root, feature, sid, '--answer', answer)}", ALONE]
    repo = session[7]
    where = folder(root, repo)[0] if repo else root
    if not where:
        return []  # nothing to resume there: go starts a new agent with the answer
    at, stem = session_files(root, feature, repo), os.path.splitext(os.path.basename(session[3]))[0]
    binary = claude_bin()
    perm = f"--permission-mode {session[4]} " if session[4] != "-" else ""
    add = f"--add-dir {shlex.quote(root)} " if repo else ""
    kept = f"{at('answer.md')} 2>/dev/null || cat {at('answered.md')}"  # run after `answered` too
    return [f"resume: cd {shlex.quote(where)} && {shlex.quote(binary)} -p \"$(cat {kept})\" -r {sid} --agent {session[0]} "
            f"--model {session[1]} --effort {session[2]} {perm}--plugin-dir {shlex.quote(PLUGIN)} {add}"
            f"--output-format json > {at(stem + '.out')} 2> {at(stem + '.err')}", ALONE]


def answered(root, feature):
    """Clear the pending question, and append it — as `pending` kept it in question.md — with the user's answer (go
    writes it whole to answer.md) to the feature's ANSWERS.md: the only proof the reviewer accepts that a divergence a
    note records was agreed with the user. Written here, never by an agent, so the agent the review judges cannot
    write its own licence. The record is written before anything is cleared: a failure in between loses nothing."""
    runs = runs_dir(root, feature)
    path, qpath, apath = (os.path.join(runs, n) for n in ("pending", "question.md", "answer.md"))
    if not os.path.exists(path):
        return ["answered: no pending question"]
    rec = dict(l.split(": ", 1) for l in (read(path) or "").splitlines() if ": " in l)
    run_file = rec.get("run file", "")
    block = (read(qpath) or "").strip() or f"(no question kept for {run_file})"
    answer = (read(apath) or "").strip()
    # no agent can correct a path in the user's own words, and the close refuses one: the project's name goes in its place
    known = {p: n for n, p, _ in registry(root) if p}
    known.update({w: n for n, (w, _) in others(root, os.path.join(root, ".ai/features", feature)).items() if w})
    if known:
        known.setdefault(root, own_name(root))
        block, answer = unpath(block, known), unpath(answer, known)
    out = ["answered: pending question cleared"]
    if answer:
        log = os.path.join(root, ".ai/features", feature, "ANSWERS.md")
        old = read(log) or (f"# Answers — {feature}\n\nThe user's answers to the agents' questions, appended by `flow.py answered` "
                            "only. A divergence a task note records as agreed holds only when its answer is here.\n")
        n = 1 + max([int(m) for m in re.findall(r"^## A-(\d+)\b", old, re.M)] or [0])
        quote = lambda t: "\n".join("> " + l if l else ">" for l in t.splitlines())
        entry = (f"\n## A-{n} · {datetime.date.today().isoformat()} · {os.path.basename(run_file)}\n\n"
                 f"**Question**\n\n{quote(block)}\n\n**Answer**\n\n{quote(answer)}\n")
        write(log, old.rstrip("\n") + "\n" + entry)
        out.append(f"recorded: A-{n} in .ai/features/{feature}/ANSWERS.md")
    else:
        out.append("not recorded: answer.md is empty — write the answer there before `answered`")
    for p in (path, qpath):
        if os.path.exists(p):
            os.remove(p)
    if os.path.exists(apath):  # kept aside, not deleted: a resume command run after this still finds the answer
        os.replace(apath, os.path.join(runs, "answered.md"))
    return out


def feature_state(d):
    """One digest of the tasks and findings of the feature folder `d`."""
    return digest((read(os.path.join(d, "progress.txt")) or "") + (read(os.path.join(d, "REVIEW.md")) or ""))


def stalled(root, feature, verb, arg):
    """True when this launch would repeat the last one on the same state: same move, same commit, same tasks and
    findings — the agent before changed nothing. The record is dropped then, so the next step retries once."""
    d = os.path.join(root, ".ai/features", feature)
    state = " ".join([verb, arg, git_head(root) or "-", feature_state(d)])
    path = os.path.join(runs_dir(root, feature), "last-step")
    if read(path) == state:
        os.remove(path)
        return True
    with open(path, "w", encoding="utf-8") as f:
        f.write(state)
    return False


REOPENED = "reopened-closed"  # step --reported on a closed feature: its fixes wait for a branch of their own


def long_lived(root):
    """The current branch when it is long-lived (_shared/git-conventions.md § Long-lived branches), else None."""
    cur = checked_out(root)
    return cur if cur and cur in long_lived_names(root) else None


def step(root, feature, cont=False, peek=False, reported=False, home=None):
    """go's next move: state.py's move(), plus the model, the streak, the stall check and the brief. `peek` writes nothing.
    `reported`: problems found using a closed feature — a review of those alone instead of done."""
    f = facts(root, feature)
    verb, arg, why = f["move"]
    if verb == "record":  # before any write: its spec, tasks and reviews are in another project
        return (["step: record", f"why: {why}", *origin(root, feature, f["record"])]
                + (["reported: ignored — a record's spec is in another project"] if reported else []))
    if reported and verb != "done":
        return step(root, feature, cont, peek, home=home) + ["reported: ignored — the feature is not closed"]
    if reported:
        if not peek:  # if the review reopens the closed feature, its fixes need a branch of their own
            open(os.path.join(runs_dir(root, feature, create=True), REOPENED), "w").close()
        verb, why = "review", "problems reported on a closed feature"
    if verb == "done":
        refuse_unreadable(read(os.path.join(f["dir"], "REVIEW.md")), "step: stop\nwhy: ")
        return ["step: done", "why: closed"]
    out = step_open(root, feature, f, verb, arg, why, cont, peek, reported)
    repo, where = next((l[len("repo: "):].split(" · ", 1) for l in out if l.startswith("repo: ")), ("", root))
    home = home or root  # go's session folder
    if not any(l.startswith("model: ") for l in out):  # not a launch: a question's "agent:" record is none
        return out
    session = []
    if os.path.realpath(home) != os.path.realpath(where):
        session = session_launch(root, feature, out, peek, home, repo, where)  # work in another project: a session there
    if not peek:
        out.append(say(verb, arg, out, repo, runs_there(where) if session and session[0].startswith("launch: session") else ""))
    return out + session


def say(verb, arg, lines_, repo, runs):
    """The `▶` line go writes in chat before a launch: left to go's own wording, a whole run had none (2026-12-27)."""
    get = lambda key: next(l.split(": ", 1)[1] for l in lines_ if l.startswith(key + ": "))
    n = re.search(r"-(\d+)[a-z]?\.md$", get("run file"))
    num, _, title = (arg or "").partition("-")
    what = {"plan": "Plan", "dev": f"Task {num} — {title.replace('-', ' ')}", "fix": f"Fixes after review {n and n[1]}",
            "verify": f"Light check of the fixes after review {n and n[1]}", "review": f"Review {n and n[1]}"}[verb]
    return (f"say: ▶ {what} · {get('model')}, {get('effort')}" + (f" · in {repo}" if repo else "")
            + (f" · runs its {runs}" if runs else ""))


def step_open(root, feature, f, verb, arg, why, cont, peek, reported):
    """step() for a feature that is not closed."""
    # before any agent, a resumed one included; a closed feature's report review runs on its code as it is
    if verb != "spec" and f["spec"].get("completed") != "true":
        instead = off_branch(root, feature, f, verb, arg, peek)
        if instead:
            return instead
    asked = pending(root, feature)
    if asked:  # the user owes an agent an answer: nothing launches before it
        return ["step: question", "why: an agent stopped on a question the user has not answered", *asked]
    if verb == "spec":
        return ["step: spec", f"why: {why}"]
    refuse_unreadable(read(os.path.join(f["dir"], "REVIEW.md")), "step: stop\nwhy: ")  # before any write, any review or close
    if verb == "close":
        return ["step: close", f"why: {why}", *record_lines(root, feature, f["dir"])]
    lived = verb == "fix" and os.path.exists(os.path.join(runs_dir(root, feature), REOPENED)) and long_lived(root)
    if lived:  # go once skipped the branch and committed the fix and the close on main (2026-12-18)
        return ["step: branch", f"why: reported problems reopened the closed feature on {lived}, a long-lived branch",
                "then: create the fix branch as _shared/git-conventions.md § Feature branch says, then step again"]
    if not peek:
        runs_dir(root, feature, create=True)  # every move from here on launches an agent that writes its message there
        record_session(root, feature)
        if cont:
            with open(os.path.join(runs_dir(root, feature), "verdicts"), "a", encoding="utf-8") as fh:
                fh.write("continue\n")
    n = streak(root, feature)
    tail = [timer(root), f"reviews not approved in a row: {n}"]
    if verb == "stop":
        return ["step: stop", f"why: {why}"] + tail
    if n >= 3:
        return ["step: ask-continue", f"why: {n} reviews in a row did not approve"] + tail
    repo, fix_job, must = [], "", False
    instead = None  # before the stall record: asking where a project is never counts as a run that changed nothing
    if verb == "dev":
        repo, instead = task_project(root, f["dir"], arg, peek)
    elif verb == "fix":
        target, instead = fix_target(root, f, peek)
        repo, fix_job, must = target or (repo, fix_job, must)
    if instead:
        return instead + tail
    if not peek and not reported and stalled(root, feature, verb, arg):  # a second report at the same commit is new input, not a stall
        return ["step: stop", f"why: the last {verb} run changed nothing (same commit, same tasks and findings); "
                "/sdd:go again retries it once"] + tail
    effort = None
    if verb == "dev":
        model, effort, why = task_model(f["dir"], arg)
    else:
        model = OPUS if verb in ("plan", "review") else SONNET
        if must:
            effort = "high"
    light = os.path.join(runs_dir(root, feature), "verifying")  # verdict reads it: a light pass never marks nits-only
    if not peek and verb == "verify":
        open(light, "w").close()
    elif not peek and verb == "review" and os.path.exists(light):  # a full review: a light launch that never reached its verdict
        os.remove(light)
    head = [f"step: {verb}" + (f" {arg}" if verb == "dev" else ""), *launch(model, effort), f"why: {why}"]
    if verb == "fix":
        head.append(f"open: {arg}")
    return head + repo + brief(root, feature, verb, arg, why, reported, fix_job) + tail


def reopen(d):
    path = os.path.join(d, "SPEC.md")
    spec = read(path)
    if spec is None or frontmatter(spec).get("completed") != "true":
        return []
    write(path, set_keys(spec, [("completed", "false")]))
    return ["reopened: SPEC.md completed: false — the feature was closed"]


def set_status(root, feature, want, new):
    d = os.path.join(root, ".ai/features", feature)
    if new not in ("TODO", "IN_PROGRESS", "DONE"):
        return [f"unknown status '{new}'"]
    path = os.path.join(d, "progress.txt")
    found = match([s for s, _ in progress_lines(d)], want)
    if len(found) != 1:
        return [f"no single task matches '{want}'" + (f": {', '.join(found)}" if found else "")]
    text = read(path)
    text = re.sub(rf"^({re.escape(found[0])}:\s*)(TODO|IN_PROGRESS|DONE)\b", rf"\g<1>{new}", text, count=1, flags=re.M)
    write(path, text)
    return reopen(d) + [f"{found[0]}: {new}"]


def findings(root, feature):
    review = read(os.path.join(root, ".ai/features", feature, "REVIEW.md"))
    if review is None:
        return ["no REVIEW.md"]
    _, ids = open_findings(review)
    heads = [l[4:].strip() for l in review.splitlines() if l.startswith("### F-") and l[4:].split(" ·")[0] in ids]
    return [f"status: {frontmatter(review).get('status', '?')} · {len(heads)} open"] + [f"  {h}" for h in heads]


def block(review, i):
    """(start, end) of finding i's lines, heading included, or None."""
    m = re.search(rf"^### {re.escape(i)} ·.*$", review, re.M)
    if not m:
        return None
    nxt = re.search(r"^#{2,3} ", review[m.end():], re.M)
    return m.start(), m.end() + (nxt.start() if nxt else len(review) - m.end())


def mark(root, feature, ids, label, reason=None):
    d = os.path.join(root, ".ai/features", feature)
    path = os.path.join(d, "REVIEW.md")
    review = read(path)
    if review is None:
        return ["no REVIEW.md"]
    refuse_unreadable(review)
    missing = [i for i in ids if not block(review, i)]
    if missing:
        return [f"no finding {', '.join(missing)} in REVIEW.md: nothing changed"]
    for i in ids:
        if reason is not None:
            a, b = block(review, i)
            if "\n**Reply**:" in review[a:b]:
                return [f"{i} was confirmed by the reviewer after a dispute: apply it, or ask the user"]
            body = review[a:b].rstrip("\n")
            if f"**Dispute**: {reason}" not in body.splitlines():  # the same reason twice is one line
                review = review[:a] + body + f"\n**Dispute**: {reason}\n" + ("\n" if b < len(review) else "") + review[b:]
        review = re.sub(rf"^(### {re.escape(i)} ·(?:(?!\[(?:ADDRESSED|DISPUTED|WITHDRAWN)\]).)*?)\s*$", rf"\1   [{label}]",
                        review, count=1, flags=re.M)
    by, _ = open_findings(review)
    held = disputed(review)
    if all(by[k] == held.count(k) for k in by):  # nothing left to fix: what is still open waits on the reviewer
        review = set_keys(review, [("status", "DRAFT")])
    write(path, review)
    st = frontmatter(review).get("status")
    return reopen(d) + [f"{label.lower()}: {', '.join(ids)} · open: {by['must-fix']} must-fix · {by['should-fix']} should-fix · {by['nit']} nit · status: {st}"]


def close(root, feature, extra=(), message=None):
    """Set SPEC.md `completed: true` and commit it with the closing REVIEW.md, the records a local change cites (cite()),
    the memory and the run recipe the review wrote, the backlog, the list of neighbour projects and the `extra` paths (the
    memory set-up files); a pointer git still tracks leaves the index in the same commit (`.ai/.gitignore` keeps it out).
    The other projects come first (handover()): their lines, cite()'s, then the short
    sha, or "" when nothing was committed. Their starts are marked concluded in that commit. A failed commit puts SPEC.md
    and the starts back as they were and deletes nothing: `step` still says close. The command line runs it only when
    `step` says close (main)."""
    # a failure raises before any delete: the run files stay until the feature's files are committed
    run = must(root, "close failed: `git {0}` did not go through, nothing was deleted. Fix what git reports, then run close again.")

    delivered, shared = handover(root, feature, extra)  # before any write: it stops on a path, or a project not ready
    cited, records, uncited = cite(root, feature)
    starts_path = os.path.join(root, ".ai/features", feature, STARTS)
    recorded = read(starts_path)
    spec_path = os.path.join(root, ".ai/features", feature, "SPEC.md")
    spec = read(spec_path)
    if spec is not None and frontmatter(spec).get("completed") != "true":
        write(spec_path, set_keys(spec, [("completed", "true")], after="status"))
    if recorded is not None:  # after the flip: a kill in between leaves no mark that reads as a finished close
        write(starts_path, START.sub(lambda m: m.group(0) if m.group(4) else m.group(0) + " done", recorded))
    ignore_pointer(root)
    pointer_path = os.path.join(root, POINTER)
    tracked = git(root, "ls-files", "--error-unmatch", "--", POINTER) is not None
    pointer = (read(pointer_path) or git(root, "show", f"HEAD:./{POINTER}")) if tracked else None  # a killed close may have removed it
    sha = ""
    try:
        paths = changed(run, root, (os.path.join(".ai/features", feature), ".ai/.gitignore", ".ai/memory", ".ai/BACKLOG.md",
                                    ".ai/projects.yml", RECIPE, *records, *extra, *shared))
        if paths or tracked:  # else clean, ignored, or not a git repo
            if paths:
                run("add", "--", *paths)
            if tracked and os.path.exists(pointer_path):  # gone from disk for the commit, which records its removal; the file comes back below
                os.remove(pointer_path)
            # No timeout here: a pre-commit hook may run the project's whole suite, and killing git mid-commit leaves index.lock.
            run("commit", "-m", message or f"chore({feature}): close after approved review", "--", *paths, *([POINTER] if tracked else []))
            sha = (git(root, "rev-parse", "--short", "HEAD") or "").strip()
    except SystemExit:
        if spec is not None:
            write(spec_path, spec)
        if recorded is not None:
            write(starts_path, recorded)
        for path, text in uncited.items():
            write(path, text)
        raise
    finally:
        if pointer is not None and not os.path.exists(pointer_path):
            with open(pointer_path, "w", encoding="utf-8") as f:
                f.write(pointer)
    drop_terminals(root, feature, herdr())  # a session left on a question nobody went back to: its terminal goes too
    shutil.rmtree(runs_dir(root, feature), ignore_errors=True)
    return "\n".join([*delivered, *cited, *([sha] if sha else [])])


def memory_changes(root, feature):
    """The memory lines added or removed since the SPEC's base, per area file; then, under `project: NAME`, those of each
    other project the close writes in, since the feature's start there."""
    d = os.path.join(root, ".ai/features", feature)
    base = frontmatter(read(os.path.join(d, "SPEC.md")) or "").get("base", "")
    theirs = []
    for name, (where, start) in touched(root, d).items():
        if where and os.path.isdir(os.path.join(where, ".ai/memory")):
            found = memory_lines(where, base if same_repo(root, where) else (start or ("", ""))[1])
            theirs += [f"project: {name}", *found] if found != ["no memory change"] else []
    own = memory_lines(root, base)
    return theirs if theirs and own == ["no memory change"] else own + theirs


def memory_lines(root, base):
    mem = os.path.join(root, ".ai/memory")
    if git(root, "check-ignore", "-q", "--no-index", ".ai/memory/MEMORY.md") is not None or git(root, "rev-parse", "--git-dir") is None:
        return ["memory not tracked by git: no changes listed"]
    if not SHA.fullmatch(base) or git(root, "cat-file", "-e", base + "^{commit}") is None:
        return [f"memory changes unknown: base '{base}' (SPEC.md's, or the start in another project) does not resolve"]
    was = set(lines(git(root, "ls-tree", "--name-only", base, ".ai/memory/") or ""))
    now = {".ai/memory/" + n for n in os.listdir(mem)} if os.path.isdir(mem) else set()
    body = lambda text: [l for l in (text or "").splitlines() if l.strip() and not re.match(r"#{1,2} ", l)]
    out = []
    for path in sorted(p for p in was | now if p.endswith(".md") and not p.endswith("/MEMORY.md")):
        old, new = body(git(root, "show", f"{base}:./{path}")), body(read(os.path.join(root, path)))
        diff = [f"+ {l}" for l in new if l not in old] + [f"- {l}" for l in old if l not in new]
        if diff:
            out += [path] + diff
    return out or ["no memory change"]


def activity(path):
    """What an agent's transcript shows: (its start, its last timestamp, tool calls, {call id: (timestamp, words)} still
    without a result, the last call's words, True when it ended on its final text). A call is its tool's short name, a
    file's name or the description of a Bash or Agent call — never its input: the live check types test passwords into
    browser calls, and an MCP tool's description can repeat them."""
    first = last = recent = ""
    n, waiting, done = 0, {}, False
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("timestamp") or ""
            if not ts:
                continue
            last = ts
            c = (d.get("message") or {}).get("content")
            blocks = [b for b in c if isinstance(b, dict)] if isinstance(c, list) else []
            if d.get("type") in ("assistant", "user"):  # an agent that stopped ends on a text of its own, no call in it
                # its start is its brief: a subagent's transcript opens on attachment lines copied from go's session
                # (queued_command), each with its own older time (2.1.x)
                first = first or ts
                done = d["type"] == "assistant" and not any(b.get("type") == "tool_use" for b in blocks)
            for b in blocks:
                if b.get("type") == "tool_use":
                    i = b.get("input") if isinstance(b.get("input"), dict) else {}
                    name = str(b.get("name") or "?")
                    said = i.get("description") if name in ("Bash", "Agent", "Task") else None  # another tool's may quote its input
                    words = said if isinstance(said, str) else os.path.basename(str(i.get("file_path") or ""))
                    recent = name.split("__")[-1] + (f": {words.strip()}" if words else "")
                    n, waiting[b.get("id")] = n + 1, (ts, recent)
                elif b.get("type") == "tool_result":
                    waiting.pop(b.get("tool_use_id"), None)
    return first, last, n, waiting, recent, done


def timer(root):
    """How often go writes where things stand while an agent works: `.ai/.pulse` in minutes; missing, 0 or not a number: off."""
    raw = (read(os.path.join(root, ".ai/.pulse")) or "").strip()
    n = int(raw) if raw.isdigit() else 0  # each tick is one go turn on its cached context
    n = min(n, 30)  # go's timer is a Monitor, which waits 30 minutes at most
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "sdk-cli":  # claude -p: a background agent is cut off at ten minutes
        return "timer: off · headless: every agent in the foreground"
    return f"timer: {n} min" if n else "timer: off"


def pulse(root, feature, clock=None):
    """Who is working now and on what, the tasks done, the last commit. Read-only."""
    clock = clock or datetime.datetime.now(datetime.timezone.utc)
    mins = lambda ts: max(0, int((clock - datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds() // 60))
    sids = [l.split()[0] for l in (read(os.path.join(runs_dir(root, feature), "sessions")) or "").splitlines()] if feature else []
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if sid and sid not in sids:  # no feature yet (an audit, a maintenance agent), or a session `step` has not seen
        sids.append(sid)
    base = claude_home("projects")
    found = []

    def described(title, lead, first, last, n, waiting, recent):
        lines = [f"{lead}{title} · running {mins(first)} min · {n} tool call(s)"]
        own = [w for w in waiting.values() if not w[1].startswith("Agent")]  # an agent it launched is a wait, not a stall
        if own:
            lines.append(f"{lead}  waiting on {len(own)} call(s), the oldest for {mins(min(own)[0])} min: {min(own)[1]}")
        elif waiting:
            lines.append(f"{lead}  waiting on {len(waiting)} agent(s) it launched")
        else:
            lines.append(f"{lead}  last line {mins(last)} min ago" + (f", after: {recent}" if recent else ""))
        return lines

    for s in sids:
        for meta in glob.glob(os.path.join(base, "*", s, "subagents", "*.meta.json")):
            try:
                info = json.loads(read(meta) or "{}")
                first, last, n, waiting, recent, done = activity(meta[:-10] + ".jsonl")
                # Claude Code marks the meta file `finished` when the agent ends and clears it while a resumed agent
                # works again (2.1.332). The transcript alone is no proof either way: one finished agent in three ends
                # on a tool result. A run cut short gets neither sign: past 12 hours it is not listed any more.
                if info.get("finished") or done or not first or mins(last) > 720:
                    continue
                lead = "  ↳ " if (info.get("spawnDepth") or 1) > 1 else ""
                found.append((first, described(f"{str(info.get('agentType', 'agent')).split(':')[-1]} · {info.get('description', '')}",
                                               lead, first, last, n, waiting, recent)))
            except (OSError, ValueError, AttributeError):  # a transcript or a timestamp out of shape: that agent is skipped
                continue
    hc = herdr()
    if feature:  # agents go launched as sessions of their own in another project: their transcript is a main one
        for s, (agent, _, _, run_file, _, _, term, repo) in launched(root, feature).items():
            stem = os.path.join(runs_dir(root, feature), os.path.splitext(os.path.basename(run_file))[0])
            if os.path.exists(stem + ".out") and os.path.getsize(stem + ".out"):
                continue  # the session printed its result: it ended
            state = herdr_state(hc, term) if hc and term else ""
            if state == "gone":
                continue  # its terminal in the Herdr app ended
            for tr in transcripts(s):
                try:
                    first, last, n, waiting, recent, done = activity(tr)
                    if not (done or not first or mins(last) > 720):
                        lines = described(f"{agent.split(':')[-1]} · session in {repo or os.path.basename(root)}", "", first, last, n, waiting, recent)
                        found.append((first, lines + ([f"  waits for you in herdr: a permission or a question on its screen (terminal {term})"] if state == "blocked" else [])))
                except (OSError, ValueError, AttributeError):
                    continue
    out = [l for _, lines in sorted(found) for l in lines]  # by start: a parent before the agents it launched
    seen = any(glob.glob(os.path.join(base, "*", s)) for s in sids)  # no transcript folder: Claude Code moved them, not "nobody runs"
    out = ["agents running:"] + out if out else ["agents running: none" if seen else "agents running: unknown (no Claude Code transcript found for this session)"]
    d = os.path.join(root, ".ai/features", feature) if feature else ""
    if d and os.path.isdir(d):
        p, _ = progress_counts(read(os.path.join(d, "progress.txt")))
        busy = [s for s, st in progress_lines(d) if st == "IN_PROGRESS"]
        if sum(p.values()):
            out.append(f"tasks: {p['DONE']}/{sum(p.values())} done" + (f" · in progress: {', '.join(busy)}" if busy else ""))
    commit = (git(root, "log", "-1", "--format=%h %s (%cr)") or "").strip()
    return out + ([f"last commit: {commit}"] if commit else []) + [timer(root)]


def close_command(root, feature, words, others_only):
    """`flow.py close [--others] [-m MSG] [PATH...]`. `--others`: the other projects' commits alone, before go asks how to
    integrate them."""
    message, paths = (words[1], words[2:]) if words[:1] == ["-m"] and len(words) > 1 else (None, words)
    if others_only:
        return handover(root, feature, paths, message)[0] or ["nothing to write in another project"]
    return [close(root, feature, paths, message) or "nothing to commit"]


def main(argv):
    if "--selftest" in argv:
        return selftest()
    # --root and --feature leave by position, before or after the command, `--root DIR` or `--root=DIR`: never by value,
    # which dropped a task named like the feature. Every other word stays, dashes or not: a dispute reason may open with a flag.
    given, args, i = {}, [], 0
    while i < len(argv):
        key, eq, value = argv[i].partition("=")
        if key in ("--root", "--feature", "--home") and (eq or i + 1 < len(argv)):
            given[key], i = (value, i + 1) if eq else (argv[i + 1], i + 2)
        else:
            args.append(argv[i])
            i += 1
    flags = {"step": ("--continue", "--peek", "--reported"), "scope": ("--full",), "session": ("--wait",),
             "branch": ("--base", "--current"), "close": ("--others",)}.get(args[0] if args else "", ())
    opts = {a for a in args[1:] if a in flags}
    args = [a for a in args if a not in opts]
    cmds = ("step", "scope", "verdict", "next", "set", "findings", "address", "dispute", "close", "memory", "pulse",
            "pending", "answered", "session", "branch")
    free = {"dispute": 99, "address": 99, "close": 99, "set": 2, "next": 1, "pending": 2, "session": 3, "branch": 4}  # words a command takes after its name
    message = None
    if args[:1] == ["branch"] and args[-2:-1] == ["-m"]:
        args, message = args[:-2], args[-1]
    if (not args or args[0] not in cmds or len(args) - 1 > free.get(args[0], 0) or (args[0] == "set" and len(args) != 3)
            or (args[0] == "address" and len(args) < 2) or (args[0] == "dispute" and len(args) < 3)
            or (args[0] == "pending" and len(args) != 3)
            or (args[0] == "branch" and len(args) not in (2, 3))
            or (args[0] == "session" and not (len(args) == 2 or (len(args) == 4 and args[2] == "--answer")))):
        print("\n\n".join(__doc__.split("\n\n")[:2]))  # the synopsis: a word the command does not take (`step --contine`) is an error, never a silent plain run
        return 2
    root = os.path.abspath(given.get("--root") or os.getcwd())
    feature = given.get("--feature") or (read(os.path.join(root, ".ai/.current-feature")) or "").strip()
    if feature and not FEATURE.fullmatch(feature):  # empty: pulse runs without a feature
        raise SystemExit(f"invalid feature name '{feature}': a feature is lowercase kebab-case with at most one category prefix "
                         f"(user-auth, backend/user-auth); rename .ai/features/{feature} and .ai/.current-feature to match")
    if args[0] == "pulse":  # an audit before its SPEC and the maintenance agents run with no feature folder
        print("\n".join(pulse(root, feature)))
        return 0
    if not feature or not os.path.isdir(os.path.join(root, ".ai/features", feature)):
        print(f"no feature directory for '{feature}' under {root}/.ai/features")
        return 1
    cmd, rest = args[0], args[1:]
    if cmd == "close":  # the only gate on completed: true: an unreviewed feature never reads as closed
        verb, _, why = facts(root, feature)["move"]
        if verb != "close":
            print(f"close refused: step says {verb} ({why}), not close. Nothing written.")
            return 1
    out = {"step": lambda: step(root, feature, "--continue" in opts, "--peek" in opts, "--reported" in opts, given.get("--home")),
           "pending": lambda: pending(root, feature, rest[0], rest[1]),
           "answered": lambda: answered(root, feature),
           "session": lambda: session(root, feature, rest[0], rest[2] if len(rest) == 3 else None, "--wait" in opts),
           "scope": lambda: scope(root, feature, "--full" in opts),
           "verdict": lambda: verdict(root, feature),
           "next": lambda: [next_task(root, feature, rest[0] if rest else None)],
           "set": lambda: set_status(root, feature, rest[0], rest[1]),
           "findings": lambda: findings(root, feature),
           "address": lambda: mark(root, feature, rest, "ADDRESSED"),
           "dispute": lambda: mark(root, feature, rest[:1], "DISPUTED", " ".join(rest[1:])),
           "close": lambda: close_command(root, feature, rest, "--others" in opts),
           "memory": lambda: memory_changes(root, feature),
           "branch": lambda: take_branch(root, feature, rest[0], rest[1] if len(rest) > 1 else None, "--base" in opts, "--current" in opts, message)}[cmd]()
    print("\n".join(out))
    return 0


def selftest():
    import contextlib
    import io
    import tempfile

    env = dict(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    os.environ.update(env)
    os.environ.pop("HC_TERMINAL_ID", None)  # run from a terminal of the Herdr app: the plain launches are tested as they are elsewhere
    os.environ.pop("CLAUDE_CODE_SESSION_ID", None)  # run from a session: the cases that need one set their own

    def write(root, files):
        for path, text in files.items():
            full = os.path.join(root, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)

    def commit(root, msg):
        git(root, "add", "-A")
        git(root, "commit", "-qm", msg)
        return git(root, "rev-parse", "HEAD").strip()

    def refused(fn, *args, **kw):
        try:
            fn(*args, **kw)
        except SystemExit as e:
            return str(e)
        raise AssertionError(f"{fn.__name__} went through: {args} {kw}")

    def task(value=""):
        return "## Context\n**Satisfies**: REQ-1\n" + (f"**Repo**: {value}\n" if value else "") + "## Depends on\nNone\n"

    def three_projects(two, more={}, web_work={}):
        """A feature of `web` with three tasks done: its own, one in `api` (git), one in `plain` (no git), each on the
        feature's branch; task 02's change in `api` is the caller's to write. `more`: files of the three from the start."""
        web, api, plain = (os.path.join(two, n) for n in ("web", "api", "plain"))
        f = ".ai/features/shop/"
        write(two, {"web/src/a.js": "web\n", "api/src/a.js": "api\n", "plain/p.js": "p\n", **more})
        for p in (web, api):
            git(p, "init", "-qb", "main")
        web_base, api_start = commit(web, "base"), commit(api, "base")
        git(web, "switch", "-qc", "feat/shop")
        git(api, "switch", "-qc", "feature/shop")
        write(web, {".ai/projects.yml": "projects:\n  api:\n  plain:\n", **web_work,
                    f + "SPEC.md": f"---\nfeature: shop\nstatus: approved\nbase: {web_base}\ncompleted: false\n---\n- REQ-1: x\n",
                    f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n03-c: DONE\n",
                    f + "tasks/01-a.md": task(), f + "tasks/02-b.md": task("api"), f + "tasks/03-c.md": task("plain"),
                    f + "projects.txt": f"api: feature/shop {api_start}\nplain: -\n"})
        record(web, "api", api)
        record(web, "plain", plain)
        commit(web, "task 01")
        return web, api, plain, f, web_base, api_start

    with tempfile.TemporaryDirectory() as root:
        git(root, "init", "-qb", "main")
        write(root, {"src/old.js": "x\n", "src/gone.js": "x\n", "test/old.test.js": "t\n"})
        base = commit(root, "base")
        f = ".ai/features/f/"
        write(root, {".ai/.current-feature": "f\n",
                     f + "SPEC.md": f"---\nfeature: f\nstatus: approved\nbase: {base}\ncompleted: false\n---\n- REQ-1: x\n",
                     f + "progress.txt": "# Task Progress - f\n\n01-a: DONE\n02-b: TODO\n",
                     f + "tasks/01-a.md": "# Task 01\n", f + "tasks/02-b.md": "## Context\n**Repo**: `../other`\n"})
        commit(root, "po + prep")
        write(root, {"src/a.js": "a\n", "src/old.js": "y\n"})
        os.remove(os.path.join(root, "src/gone.js"))
        commit(root, "task 01")
        write(root, {"src/wip.js": "uncommitted but tracked later\n", RECIPE + "/SKILL.md": "r\n"})
        git(root, "add", "src/wip.js")

        r = scope(root, "f")
        assert r[0] == f"source: diff since base {base[:8]}", r
        assert "kept: 3 files · excluded: 5 under .ai/" in r, r
        assert r[r.index("files:") + 1:-1] == ["  src/a.js", "  src/old.js", "  src/wip.js"], r  # deletion and .ai/ dropped, working tree in
        assert "deleted: src/gone.js" in r, r  # out of the scope, still named: a deleted test is a finding
        assert "project: ../other · not on this computer: its changes are not in the scope" in r, r
        assert not any(RECIPE in l for l in r), r  # the untracked recipe a review left is not feature code
        os.remove(os.path.join(root, RECIPE, "SKILL.md"))
        write(root, {"src/名前.js": "n\n", "src/日本.js": "j\n"})  # git quotes non-ASCII names unless told not to
        git(root, "add", "src/名前.js")
        r = scope(root, "f")
        assert "  src/名前.js" in r and "  src/日本.js" in r, r  # the tracked diff and the untracked listing
        git(root, "rm", "-qf", "--cached", "src/名前.js")
        for name in ("src/名前.js", "src/日本.js"):
            os.remove(os.path.join(root, name))

        # an unusable primary falls through to the feature-window commits
        write(root, {f"gen/{i}.js": "g\n" for i in range(151)})
        git(root, "add", "gen")
        r = scope(root, "f")
        assert r[0].startswith("primary rejected:") and "over 150" in r[0] and r[1] == "source: feature-window commits (fallback A)", r
        git(root, "rm", "-rqf", "gen")
        commit(root, "drop gen")
        head = git(root, "rev-parse", "HEAD").strip()
        write(root, {".ai/features/g/SPEC.md": f"---\nfeature: g\nbase: {head}\n---\n",
                     ".ai/features/g/tasks/01-x.md": "**Repo**: ../other\n"})
        r = scope(root, "g")
        assert r[0].startswith("source: diff since base") and "kept: 0 files" in r[2], r  # built elsewhere alone: no fall-through
        assert "changed lines: 0" in r, r  # an empty diff is 0, not a git failure
        assert "changed lines: unknown (git failed)" in report(root, "x", [], 0, 0, "0000000", ([], 0, [])), "not 0 when git fails"
        # a base that is no commit never reaches git: as an option it would write the diff over a project file
        write(root, {".ai/features/g/SPEC.md": "---\nfeature: g\nbase: --output=src/app.js\n---\n"})
        r = scope(root, "g")
        assert r[0] == "primary rejected: base --output=src/app.js is not a commit" and r[-1].startswith("source: none from git"), r
        assert not os.path.exists(os.path.join(root, "src/app.js")), "nothing written"

        # verdict: only nits → APPROVED-WITH-NITS; none open → APPROVED, but task 02 is TODO → stays open
        rv = "---\nfeature: f\nstatus: x\n---\n# Review\n\n**Findings**: ?\n\n### F-1 · must-fix · bug · a   [ADDRESSED]\n**File**: `src/old.js:1`, `:5`\n\n### F-2 · nit · simplify · b\n**File**: `src/a.js:1`\n"
        write(root, {f + "REVIEW.md": rv})
        assert verdict(root, "f")[0] == "status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 1 nit open"
        text = read(os.path.join(root, f + "REVIEW.md"))
        assert "**Findings**: 0 must-fix · 0 should-fix · 1 nit" in text and re.search(r"^head: [0-9a-f]{40}$", text, re.M), text
        assert "reviewed: " in text.split("\n---")[0], text
        write(root, {f + "REVIEW.md": rv.replace("simplify · b", "simplify · b   [ADDRESSED]")})
        r = verdict(root, "f")
        assert r == ["status: APPROVED · 0 must-fix · 0 should-fix · 0 nit open", "feature stays open: 1 task(s) not DONE"], r

        # DRAFT: delta since head, plus the unchanged file of an addressed finding and the task finished since
        head = git(root, "rev-parse", "HEAD").strip()
        write(root, {f + "REVIEW.md": rv.replace("status: x", f"status: DRAFT\nhead: {head}"),
                     f + "progress.txt": "# Task Progress - f\n\n01-a: DONE\n02-b: DONE\n", "src/b.js": "b\n"})
        os.remove(os.path.join(root, "test/old.test.js"))
        r = scope(root, "f")
        assert r[0] == f"source: delta since review head {head[:8]}" and "tasks finished since: 02-b" in r, r
        assert "deleted: test/old.test.js" in r, r
        assert "addressed findings: 1 (their unchanged files added: src/old.js)" in r and r[-3:-1] == ["  src/b.js", "  src/old.js"], r
        assert scope(root, "f", full=True)[0].startswith("source: diff since base"), "--full ignores the delta"
        write(root, {f + "REVIEW.md": rv.replace("status: x", "status: DRAFT\nhead: deadbeef")})
        assert "does not resolve" in scope(root, "f")[0]
        write(root, {f + "REVIEW.md": rv.replace("status: x", "status: DRAFT\nhead: --output=x")})
        r = scope(root, "f")
        assert r[0].startswith("full pass: REVIEW.md head --output=x is not a commit") and r[1].startswith("source: diff since base"), r
        assert not os.path.exists(os.path.join(root, "x")), "nothing written"

        # every task DONE, no open finding → approved; the SPEC is left for close to flip
        write(root, {f + "REVIEW.md": rv.replace("### F-2 · nit · simplify · b", "### F-2 · nit · simplify · b   [ADDRESSED]"),
                     f + "SPEC.md": "---\nfeature: f\nstatus: approved\n---\n"})
        assert verdict(root, "f")[-1].startswith("feature approved: go closes it"), verdict(root, "f")
        assert read(os.path.join(root, f + "SPEC.md")) == "---\nfeature: f\nstatus: approved\n---\n"
        assert step(root, "f", peek=True)[0] == "step: close", step(root, "f", peek=True)
        git(root, "commit", "-qm", "after the approval", "--allow-empty")  # a commit the review never saw: review again
        assert step(root, "f", peek=True)[:3] == ["step: review", "model: opus", "effort: high"], step(root, "f", peek=True)
        write(root, {f + "SPEC.md": "---\nfeature: f\nstatus: approved\ncompleted: true\n---\n"})
        assert verdict(root, "f")[-1] == "feature already closed (completed: true)"
        write(root, {f + "REVIEW.md": rv})  # findings open again on a closed feature → reopened first, then the status line
        assert verdict(root, "f") == ["reopened: SPEC.md completed: false — the feature was closed",
                                      "status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 1 nit open",
                                      "nits only: their fixes get a light verification, not another review — record the memory on this pass"]
        assert set_keys("---\nfeature: f\n---\n", [("completed", "true")], after="status") == "---\ncompleted: true\nfeature: f\n---\n"
        assert set_keys("---\nhead: abc\nstatus: x\n---\n", [("head", None)]) == "---\nstatus: x\n---\n"

    with tempfile.TemporaryDirectory() as root:  # the developer: selection, flips, review-fix marks
        f = ".ai/features/f/"
        prog = "# Task Progress - f\n\n01-a: IN_PROGRESS\n02-b: TODO   \n03-c: TODO\n"
        write(root, {f + "SPEC.md": "---\nfeature: f\nstatus: approved\ncompleted: true\n---\n", f + "progress.txt": prog,
                     f + "tasks/01-a.md": "## Depends on\nNone\n", f + "tasks/02-b.md": "## Depends on\n- Task 01\n\n## Edge Cases\n- Task 03 later\n",
                     f + "tasks/03-c.md": "## Depends on\n- 02-b\n"})
        assert next_task(root, "f") == "in progress: 01-a"
        assert next_task(root, "f", "2") == "blocked: 02-b depends on 01-a (IN_PROGRESS)", "Edge Cases' Task 03 is not a dependency"
        assert next_task(root, "f", "c") == "blocked: 03-c depends on 02-b (TODO)"
        assert next_task(root, "f", "x").startswith("no single task")
        assert set_status(root, "f", "01", "DONE") == ["reopened: SPEC.md completed: false — the feature was closed", "01-a: DONE"]
        assert read(os.path.join(root, f + "progress.txt")) == prog.replace("01-a: IN_PROGRESS", "01-a: DONE"), "other bytes untouched"
        assert "completed: false" in read(os.path.join(root, f + "SPEC.md"))
        # the refusals of `set` write nothing; a CRLF progress.txt and REVIEW.md keep every CRLF
        for args in (("01", "BOGUS"), ("zz", "DONE")):
            assert set_status(root, "f", *args)[0].startswith(("unknown status", "no single task")), args
            assert read(os.path.join(root, f + "progress.txt")) == prog.replace("01-a: IN_PROGRESS", "01-a: DONE")
        crlf = lambda t: t.replace("\n", "\r\n").encode()
        raw = lambda n: open(os.path.join(root, f + n), "rb").read()
        with open(os.path.join(root, f + "progress.txt"), "wb") as fh:
            fh.write(crlf(prog))
        set_status(root, "f", "02", "DONE")
        assert raw("progress.txt") == crlf(prog.replace("02-b: TODO", "02-b: DONE")), raw("progress.txt")
        with open(os.path.join(root, f + "REVIEW.md"), "wb") as fh:
            fh.write(crlf("---\nstatus: DRAFT\n---\n\n### F-1 · nit · x\n**Issue**: y\n"))
        mark(root, "f", ["F-1"], "ADDRESSED")
        assert raw("REVIEW.md").count(b"\n") == raw("REVIEW.md").count(b"\r\n") > 3 and b"[ADDRESSED]" in raw("REVIEW.md"), raw("REVIEW.md")
        os.remove(os.path.join(root, f + "REVIEW.md"))
        with open(os.path.join(root, f + "progress.txt"), "w", encoding="utf-8") as fh:
            fh.write(prog.replace("01-a: IN_PROGRESS", "01-a: DONE"))
        assert next_task(root, "f") == "next: 02-b (TODO) · tasks/02-b.md"
        assert set_status(root, "f", "b", "IN_PROGRESS") == ["02-b: IN_PROGRESS"]
        write(root, {f + "tasks/04-d.md": ""})
        assert next_task(root, "f").startswith("incoherent: task files without a progress line: 04-d;")

        rv = "---\nfeature: f\nstatus: NEEDS-CHANGES\n---\n### F-1 · must-fix · bug · a\n### F-2 · nit · dead · b\n### F-3 · nit · dup · c   [ADDRESSED]\n"
        write(root, {f + "REVIEW.md": rv})
        assert findings(root, "f") == ["status: NEEDS-CHANGES · 2 open", "  F-1 · must-fix · bug · a", "  F-2 · nit · dead · b"]
        assert mark(root, "f", ["F-9"], "ADDRESSED") == ["no finding F-9 in REVIEW.md: nothing changed"]
        assert mark(root, "f", ["F-2", "F-3"], "ADDRESSED")[-1].endswith("1 must-fix · 0 should-fix · 0 nit · status: NEEDS-CHANGES")
        assert mark(root, "f", ["F-1"], "ADDRESSED")[-1].endswith("0 must-fix · 0 should-fix · 0 nit · status: DRAFT")
        text = read(os.path.join(root, f + "REVIEW.md"))
        assert text.count("[ADDRESSED]") == 3 and "### F-1 · must-fix · bug · a   [ADDRESSED]\n" in text, text

        # dispute: a disputed finding stays open for the verdict but no longer keeps the review from the reviewer;
        # the hand-back (DRAFT) waits until nothing else is left to fix; withdrawn closes
        rv = ("---\nfeature: f\nstatus: NEEDS-CHANGES\n---\n## Findings\n\n### F-1 · must-fix · bug · a\n**File**: `src/a.js:1`\n\n"
              "### F-2 · nit · dead · b\n**File**: `src/b.js:2`\n\n## Runtime observations\n- x\n")
        write(root, {f + "REVIEW.md": rv})
        r = mark(root, "f", ["F-1"], "DISPUTED", "src/a.js:3 already rejects it")
        assert r[-1].endswith("1 must-fix · 0 should-fix · 1 nit · status: NEEDS-CHANGES"), "the nit is still to fix"
        r = mark(root, "f", ["F-2"], "ADDRESSED")
        assert r[-1].endswith("1 must-fix · 0 should-fix · 0 nit · status: DRAFT"), "only the disputed one is open: back to the reviewer"
        write(root, {f + "REVIEW.md": rv})
        mark(root, "f", ["F-1"], "DISPUTED", "src/a.js:3 already rejects it")
        r = mark(root, "f", ["F-2"], "DISPUTED", "x")
        assert r[-1].endswith("1 must-fix · 0 should-fix · 1 nit · status: DRAFT"), "everything open is disputed"
        write(root, {f + "REVIEW.md": rv})
        mark(root, "f", ["F-1"], "DISPUTED", "src/a.js:3 already rejects it")
        text = read(os.path.join(root, f + "REVIEW.md"))
        assert "### F-1 · must-fix · bug · a   [DISPUTED]\n**File**: `src/a.js:1`\n**Dispute**: src/a.js:3 already rejects it\n\n### F-2" in text, text
        assert addressed_files(text) == [("", "src/a.js")] and disputed(text) == ["must-fix"]
        assert findings(root, "f")[0] == "status: NEEDS-CHANGES · 2 open", "a dispute is open until the reviewer settles it"
        write(root, {f + "REVIEW.md": text.replace("   [DISPUTED]", "").replace("rejects it\n", "rejects it\n**Reply**: it does not\n")})
        assert mark(root, "f", ["F-1"], "DISPUTED", "again") == ["F-1 was confirmed by the reviewer after a dispute: apply it, or ask the user"]
        r = mark(root, "f", ["F-2"], "DISPUTED", "used by src/c.js:9")
        assert "**Dispute**: used by src/c.js:9\n\n## Runtime" in read(os.path.join(root, f + "REVIEW.md")), "the line lands before the next section"
        write(root, {f + "REVIEW.md": rv.replace("### F-1 · must-fix · bug · a", "### F-1 · must-fix · bug · a   [WITHDRAWN]")})
        assert findings(root, "f") == ["status: NEEDS-CHANGES · 1 open", "  F-2 · nit · dead · b"]

        # close: the feature folder, the memory and the named set-up files, nothing else
        git(root, "init", "-q"); mbase = commit(root, "base")
        assert memory_changes(root, "f")[0].startswith("memory changes unknown"), "SPEC without a base"
        write(root, {f + "SPEC.md": "---\nfeature: f\nbase: HEAD\n---\n"})  # resolves, but only a hash reaches git
        assert memory_changes(root, "f")[0].startswith("memory changes unknown"), memory_changes(root, "f")
        write(root, {".ai/memory/old.md": "# Old\n\nScope.\n\n## Gotchas\n\n- **a**: stays.\n- **b**: wrong.\n",
                     ".ai/memory/MEMORY.md": "- [Old](old.md)\n"})
        mbase = commit(root, "memory")
        write(root, {f + "SPEC.md": f"---\nfeature: f\nbase: {mbase}\n---\n",
                     ".ai/memory/old.md": "# Old\n\nScope.\n\n## Gotchas\n\n- **a**: stays.\n- **c**: new.\n",
                     ".ai/memory/new.md": "# New\n\nScope.\n\n## Terms\n\n### Due date\nThe day.\n",
                     ".ai/memory/MEMORY.md": "- [Old](old.md)\n- [New](new.md)\n"})
        assert memory_changes(root, "f") == [".ai/memory/new.md", "+ Scope.", "+ ### Due date", "+ The day.",
                                             ".ai/memory/old.md", "+ - **c**: new.", "- - **b**: wrong."], memory_changes(root, "f")
        write(root, {".gitignore": ".ai/\n"})
        assert memory_changes(root, "f") == ["memory not tracked by git: no changes listed"]
        os.remove(os.path.join(root, ".gitignore"))
        write(root, {f + "SPEC.md": "---\nfeature: f\ncompleted: true\n---\n", ".ai/memory/a.md": "x\n", "AGENTS.md": "m\n", "src/x.js": "x\n"})
        sha = close(root, "f", ["AGENTS.md", "CLAUDE.md"])
        assert sha and git(root, "log", "-1", "--format=%s").strip() == "chore(f): close after approved review"
        assert git(root, "status", "--porcelain").strip() == "?? src/", git(root, "status", "--porcelain")
        assert close(root, "f") == "", "nothing left to commit"
        with contextlib.redirect_stdout(io.StringIO()):  # the command line refuses a feature step does not close
            assert main(["--root", root, "--feature", "f", "close"]) == 1
        assert git(root, "status", "--porcelain").strip() == "?? src/", "nothing written"
        tasks = sorted(x[:-3] for x in os.listdir(os.path.join(root, f + "tasks")))
        write(root, {f + "SPEC.md": "---\nfeature: f\nstatus: approved\ncompleted: false\n---\n",
                     f + "progress.txt": "".join(f"{t}: DONE\n" for t in tasks),
                     f + "REVIEW.md": f"---\nfeature: f\nstatus: APPROVED\nhead: {git(root, 'rev-parse', 'HEAD').strip()}\n---\n"})
        assert step(root, "f", peek=True)[0] == "step: close", step(root, "f", peek=True)
        with contextlib.redirect_stdout(io.StringIO()):  # the project's own shape, from the command line
            assert main(["--root", root, "--feature", "f", "close", "-m", "[GRT-15] Close greeting", "AGENTS.md"]) == 0
        assert git(root, "log", "-1", "--format=%s").strip() == "[GRT-15] Close greeting"
        write(root, {".gitignore": ".claude/\n", ".claude/skills/verify/SKILL.md": "r\n", f + "REVIEW.md": "y\n"})
        close(root, "f")
        assert git(root, "show", "--name-only", "--format=").split() == [".ai/features/f/REVIEW.md"], "an ignored recipe stays local"
        os.remove(os.path.join(root, ".gitignore"))
        write(root, {f + "REVIEW.md": "z\n"})
        close(root, "f")
        assert git(root, "show", "--name-only", "--format=").split() == [".ai/features/f/REVIEW.md", ".claude/skills/verify/SKILL.md"]
    with tempfile.TemporaryDirectory() as root:  # /sdd:go: the next step, the model, the review streak, the close
        git(root, "init", "-qb", "main")
        write(root, {"src/a.js": "x\n"})
        base = commit(root, "base")
        f = ".ai/features/g/"
        first = lambda: step(root, "g", peek=True)[0]
        write(root, {f + "SPEC.md": f"---\nfeature: g\nstatus: draft\nbase: {base}\ncompleted: false\n---\n"})
        assert first() == "step: spec", first()
        write(root, {f + "SPEC.md": f"---\nfeature: g\nstatus: approved\nbase: {base}\ncompleted: false\n---\n- REQ-1: x\n",
                     f + "progress.txt": "# Task Progress - g\n"})
        assert step(root, "g", peek=True)[:3] == ["step: plan", "model: opus", "effort: high"], step(root, "g", peek=True)
        write(root, {f + "progress.txt": "# Task Progress - g\n\n01-a: DONE\n02-b: TODO\n",
                     f + "tasks/01-a.md": "# Task 01: a\n## Depends on\nNone\n",
                     f + "tasks/02-b.md": "# Task 02: b\n## Depends on\nTask 01\n",
                     f + "ARCHITECTURE.md": "### Task 01: a\n- Watch out for: x\n\n### Task 02: b\nfiles\n"})
        assert step(root, "g", peek=True)[:3] == ["step: dev 02-b", "model: sonnet", "effort: medium"], step(root, "g", peek=True)
        write(root, {f + "ARCHITECTURE.md": "### Task 01: a\nfiles\n\n### Task 02: b\n**Watch out for**\n- y\n"})
        assert step(root, "g", peek=True)[:3] == ["step: dev 02-b", "model: sonnet", "effort: high"], "no Risk line: a Watch out for block is read the careful way"
        risk = lambda line: (write(root, {f + "ARCHITECTURE.md": f"### Task 01: a\n**Risk**: high — auth\n\n### Task 02: b\n{line}\nA high-risk caller.\n\n**Watch out for:**\n- y\n"}),
                             step(root, "g", peek=True)[1:3])[1]
        low, high = ["model: sonnet", "effort: medium"], ["model: sonnet", "effort: high"]
        assert risk("**Risk**: low") == low, "a low-risk task keeps its block and runs at medium"
        assert risk("**Risk:** low") == low and risk("- **Risk**: low") == low
        assert risk("**Risk**: high — changes a contract others consume") == high and risk("**Risk:** high") == high
        assert risk("**Risk**: Low") == low and risk("**Risk**:\nlow") == high, "the value sits on the label's line"
        assert risk("**Rischio**: basso") == high, "a translated label is no marker: back to the careful reading"
        set_status(root, "g", "02", "DONE")
        assert step(root, "g", peek=True)[:2] == ["step: review", "model: opus"], step(root, "g", peek=True)
        review = lambda sev: (f"---\nfeature: g\nstatus: DRAFT\n---\n**Findings**: x\n\n## Findings\n\n"
                              f"### F-1 · {sev} · bug · broken thing\n**File**: src/a.js:1\n")
        write(root, {f + "REVIEW.md": review("must-fix")})
        commit(root, "work")
        for n in (1, 2):
            verdict(root, "g")
            assert step(root, "g", peek=True)[:3] == ["step: fix", "model: sonnet", "effort: high"] and step(root, "g", peek=True)[-1].endswith(str(n)), step(root, "g", peek=True)
            mark(root, "g", ["F-1"], "ADDRESSED")
            assert first() == "step: review", step(root, "g", peek=True)
            write(root, {f + "REVIEW.md": review("nit" if n == 2 else "must-fix")})
        two = review("must-fix") + "\n### F-2 · nit · dead · unused helper\n**File**: src/a.js:2\n"  # a fix pass leaves the nit unmarked
        saved = read(os.path.join(root, f + "REVIEW.md"))
        write(root, {f + "REVIEW.md": two.replace("status: DRAFT", "status: NEEDS-CHANGES")})
        assert step(root, "g", peek=True)[:5] == ["step: fix", "model: sonnet", "effort: high", "why: a must-fix is open", "open: F-1, F-2"], step(root, "g", peek=True)
        assert mark(root, "g", ["F-1"], "ADDRESSED")[-1].endswith("status: NEEDS-CHANGES"), "one finding is still to fix"
        assert step(root, "g", peek=True)[:5] == ["step: fix", "model: sonnet", "effort: medium", "why: only should-fix and nits open", "open: F-2"], "another fix, not a review"
        assert mark(root, "g", ["F-2"], "ADDRESSED")[-1].endswith("status: DRAFT") and first() == "step: review"
        write(root, {f + "REVIEW.md": saved})
        verdict(root, "g")  # third review in a row that does not approve: ask before the fix
        assert step(root, "g", peek=True)[:2] == ["step: ask-continue", "why: 3 reviews in a row did not approve"], step(root, "g", peek=True)
        assert step(root, "g", cont=True)[:2] == ["step: fix", "model: sonnet"], "go-ahead resets the streak; a nit is Sonnet's"
        mark(root, "g", ["F-1"], "ADDRESSED")
        write(root, {f + "REVIEW.md": "---\nfeature: g\nstatus: DRAFT\n---\n**Findings**: x\n"})
        assert verdict(root, "g")[-1].startswith("feature approved"), verdict(root, "g")
        assert first() == "step: close", step(root, "g", peek=True)
        step(root, "g")  # a real step: the runs folder and the pointer's ignore line
        assert read(os.path.join(root, ".ai/.gitignore")) == ".current-feature\nprojects.local.yml\n"
        assert open(os.path.join(root, ".ai/.runs/.gitignore")).read() == "*\n"
        assert not git(root, "status", "--porcelain", "--", ".ai/.runs"), "the agents' messages are never committed"
        idx = os.path.join(root, ".git/index")  # a repository git cannot read is no "nothing to commit"
        with open(idx, "rb") as fh:
            saved = fh.read()
        with open(idx, "wb") as fh:
            fh.write(b"garbage")
        try:
            close(root, "g")
            raise AssertionError("a failed git status must not read as a clean close")
        except SystemExit as e:
            assert "close failed: `git status`" in str(e) and "index" in str(e), e
        with open(idx, "wb") as fh:
            fh.write(saved)
        assert os.path.isdir(os.path.join(root, ".ai/.runs/g")) and first() == "step: close", "nothing deleted, still to close"
        assert "completed: false" in read(os.path.join(root, f + "SPEC.md")), "a failed close puts the SPEC back"
        lock = os.path.join(root, ".git/index.lock")  # a commit that cannot go through: git already running, a hook that refuses
        open(lock, "w").close()
        try:
            close(root, "g")
            raise AssertionError("a failed commit must not read as a close")
        except SystemExit as e:
            assert "close failed: `git add`" in str(e) and "index.lock" in str(e), e
        assert os.path.isdir(os.path.join(root, ".ai/.runs/g")) and first() == "step: close", "nothing deleted, still to close"
        os.remove(lock)
        write(root, {".git/hx/pre-commit": "#!/bin/sh\necho 'lint failed' >&2\nexit 1\n"})  # set in the repo: a global hooksPath would skip .git/hooks
        os.chmod(os.path.join(root, ".git/hx/pre-commit"), 0o755)
        git(root, "config", "core.hooksPath", ".git/hx")
        try:
            close(root, "g")
            raise AssertionError("a refused commit must not read as a close")
        except SystemExit as e:
            assert "close failed: `git commit`" in str(e) and "lint failed" in str(e), e
        assert os.path.isdir(os.path.join(root, ".ai/.runs/g")) and first() == "step: close", "nothing deleted, still to close"
        git(root, "config", "--unset", "core.hooksPath")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "s0"
        assert close(root, "g") and first() == "step: done", step(root, "g", peek=True)
        assert not os.path.exists(os.path.join(root, ".ai/.runs/g")), "the close deletes the closing messages"
        assert not git(root, "status", "--porcelain"), "the close leaves the tree clean"
        assert "completed: true" in git(root, "show", "HEAD:.ai/features/g/SPEC.md"), "close flips the SPEC in its own commit"
        # problems reported on the closed feature: a review of those alone, twice in a row too; the plain step stays done
        for _ in range(2):
            rep = step(root, "g", reported=True)
            assert rep[0] == "step: review" and "model: opus" in rep and "why: problems reported on a closed feature" in rep, rep
            assert "agent: sdd:reviewer" in rep and "job: Review pass 1. Reported problems: .ai/.runs/g/reported.md" in rep, rep
        assert first() == "step: done" and "completed: true" in read(os.path.join(root, f + "SPEC.md")), "the report alone reopens nothing"
        write(root, {f + "REVIEW.md": "---\nfeature: g\nstatus: NEEDS-CHANGES\n---\n### F-1 · must-fix · bug · a\n"})
        verdict(root, "g")  # the reported problem holds: reopened on main, so the fix waits for its branch
        assert step(root, "g")[:2] == ["step: branch", "why: reported problems reopened the closed feature on main, a long-lived branch"], step(root, "g")
        git(root, "switch", "-qc", "fix/g")
        assert first() == "step: fix", step(root, "g", peek=True)
        git(root, "switch", "-q", "main")
        git(root, "checkout", "--", ".")
        shutil.rmtree(os.path.join(root, ".ai/.runs/g"))

    with tempfile.TemporaryDirectory() as root:  # the brief step prints, the stall check, --peek, the pointer leaving git
        git(root, "init", "-qb", "main")
        f = ".ai/features/k/"
        write(root, {".ai/.current-feature": "k\n", "src/a.js": "x\n",
                     f + "SPEC.md": "---\nfeature: k\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                     f + "progress.txt": "01-a: TODO\n", f + "tasks/01-a.md": "# Task 01\n"})
        commit(root, "base")  # the pointer is tracked, as in a project that versions .ai/
        assert step(root, "k", peek=True)[3:7] == ["why: no risk flagged", "agent: sdd:developer", "run file: .ai/.runs/k/dev-01.md",
                                                   "job: Task: 01-a"], step(root, "k", peek=True)
        assert not os.path.exists(os.path.join(root, ".ai/.runs")) and not os.path.exists(os.path.join(root, ".ai/.gitignore")), "--peek writes nothing"
        assert step(root, "k")[0] == "step: dev 01-a"
        stop = step(root, "k")  # the developer changed nothing: no second launch on the same state
        assert stop[0] == "step: stop" and "changed nothing" in stop[1], stop
        assert step(root, "k")[0] == "step: dev 01-a", "after the stop, /sdd:go again retries once"
        set_status(root, "k", "01", "DONE")
        write(root, {f + "REVIEW.md": "---\nfeature: k\nstatus: NEEDS-CHANGES\n---\n### F-1 · nit · dead · a\n"})
        write(root, {".ai/.runs/k/review-1.md": "r\n"})
        out = step(root, "k")
        assert out[-5:-3] == ["run file: .ai/.runs/k/fix-1.md", "job: Fix the open review findings."], out
        assert out[-1].startswith("say: ▶ Fixes after review 1 · sonnet, "), out
        write(root, {".ai/.runs/k/fix-1.md": "x\n"})
        mark(root, "k", ["F-1"], "ADDRESSED")
        write(root, {f + "REVIEW.md": "---\nfeature: k\nstatus: NEEDS-CHANGES\n---\n### F-1 · nit · dead · a\n"})  # reopened
        assert "run file: .ai/.runs/k/fix-1b.md" in step(root, "k", peek=True), "a second fix pass on the same review"
        mark(root, "k", ["F-1"], "ADDRESSED")
        assert step(root, "k", peek=True)[-4:-2] == ["run file: .ai/.runs/k/review-2.md", "job: Review pass 2."]
        plain = step(root, "k", peek=True)
        assert not any(l.startswith("mode:") for l in plain), plain
        write(root, {".ai/.runs/k/mode": "decide\n"})  # an older release's record: nothing reads it
        assert step(root, "k", peek=True) == plain, step(root, "k", peek=True)
        write(root, {".ai/.runs/k/review-2.md": "## Outcome\nStopped.\n\n>>> QUESTION\nThe spec says X.\n1. Keep X (Recommended) — a\n2. Drop X — b\n"})
        assert pending(root, "k", "a1b2", ".ai/.runs/k/review-2.md") == ["pending: a1b2 · .ai/.runs/k/review-2.md"]
        assert step(root, "k", peek=True) == ["step: question", "why: an agent stopped on a question the user has not answered",
                                              "agent: a1b2", "run file: .ai/.runs/k/review-2.md"], step(root, "k", peek=True)
        write(root, {".ai/.runs/k/review-2.md": "## Outcome\nReview 2 done.\n",  # the resumed agent's next message overwrote it
                     ".ai/.runs/k/answer.md": "Answer: Drop X — b\n"})
        assert answered(root, "k") == ["answered: pending question cleared", "recorded: A-1 in .ai/features/k/ANSWERS.md"]
        assert step(root, "k", peek=True)[0] == "step: review"
        log = read(os.path.join(root, ".ai/features/k/ANSWERS.md"))
        assert "## A-1 · " in log and "> >>> QUESTION\n> The spec says X." in log and "**Answer**\n\n> Answer: Drop X — b" in log, log
        assert not os.path.exists(os.path.join(root, ".ai/.runs/k/answer.md")), "an answer is recorded once"
        assert answered(root, "k") == ["answered: no pending question"]
        assert not os.path.exists(os.path.join(root, ".ai/.runs/k/question.md")), "the kept question goes with the record"
        pending(root, "k", "c3d4", ".ai/.runs/k/review-2.md")
        assert answered(root, "k")[1].startswith("not recorded: answer.md is empty"), "no answer written: nothing recorded"
        write(root, {".ai/.runs/k/review-2.md": ">>> QUESTION\nSecond question.\n1. A (Recommended) — a\n2. B — b\n",
                     ".ai/.runs/k/answer.md": "the user's own words"})
        pending(root, "k", "e5f6", os.path.join(root, ".ai/.runs/k/review-2.md"))
        assert answered(root, "k")[1].startswith("recorded: A-2"), "an absolute run file, the numbering goes on"
        assert "> Second question." in read(os.path.join(root, ".ai/features/k/ANSWERS.md")).split("## A-2")[1]
        assert read(os.path.join(root, ".ai/features/k/ANSWERS.md")).count("# Answers") == 1
        assert ".current-feature" in read(os.path.join(root, ".ai/.gitignore")).split()
        assert close(root, "k")
        assert not git(root, "ls-files", ".ai/.current-feature").strip(), "the close takes the pointer out of git"
        assert read(os.path.join(root, ".ai/.current-feature")) == "k\n", "and leaves it on disk"
        assert not git(root, "status", "--porcelain").strip(), git(root, "status", "--porcelain")

    with tempfile.TemporaryDirectory() as root:  # a close cut short: completed: true on disk, not in the last commit
        f = ".ai/features/q/"
        spec = "---\nfeature: q\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n"
        files = {f + "progress.txt": "01-a: DONE\n", f + "tasks/01-a.md": "# Task 01\n", ".ai/.current-feature": "q\n"}
        write(root, {**files, f + "SPEC.md": spec})
        write(root, {f + "SPEC.md": spec.replace("false", "true"), f + "REVIEW.md": "---\nfeature: q\nstatus: APPROVED\n---\n"})
        assert step(root, "q", peek=True)[:2] == ["step: done", "why: closed"], "no repository: the SPEC on disk is the truth"
        git(root, "init", "-qb", "main")
        assert step(root, "q", peek=True)[0] == "step: close", "never committed: the close is still owed"
        write(root, {".gitignore": ".ai/\n"})
        assert step(root, "q", peek=True)[0] == "step: done", "an ignored .ai/ has no commit to compare with"
        os.remove(os.path.join(root, ".gitignore"))
        write(root, {f + "SPEC.md": spec})
        commit(root, "base")  # the pointer tracked, as in a project that versions .ai/
        head = git(root, "rev-parse", "HEAD").strip()
        write(root, {f + "REVIEW.md": f"---\nfeature: q\nstatus: APPROVED\nhead: {head}\n---\n", f + "SPEC.md": spec.replace("false", "true")})
        os.remove(os.path.join(root, ".ai/.current-feature"))  # a kill after close took the pointer off disk
        assert step(root, "q", peek=True)[:2] == ["step: close", "why: SPEC.md completed: true is not committed yet: a close cut short"], step(root, "q", peek=True)
        git(root, "commit", "-qm", "unrelated work", "--allow-empty")  # the review's head is behind: the flip already passed the close
        assert step(root, "q", peek=True)[0] == "step: close", step(root, "q", peek=True)
        write(root, {f + "progress.txt": "01-a: TODO\n"})
        assert step(root, "q", peek=True)[0] == "step: done", "a task not DONE: no close owed"
        write(root, {f + "progress.txt": "01-a: DONE\n"})
        with contextlib.redirect_stdout(io.StringIO()):
            assert main(["--root", root, "--feature", "q", "close"]) == 0, "the guard lets the owed close through"
        assert step(root, "q", peek=True)[0] == "step: done" and "completed: true" in git(root, "show", "HEAD:.ai/features/q/SPEC.md")
        assert read(os.path.join(root, ".ai/.current-feature")) == "q\n" and not git(root, "ls-files", ".ai/.current-feature").strip(), "pointer back on disk, out of git"
        write(root, {f + "SPEC.md": spec.replace("false", "true") + "- REQ-2: y\n"})
        assert step(root, "q", peek=True)[0] == "step: done", "a closed SPEC edited after its close commit stays closed"
        write(root, {f + "SPEC.md": spec})
        commit(root, "reopened")
        write(root, {f + "SPEC.md": spec.replace("false", "true"), f + "REVIEW.md": "---\nfeature: q\nstatus: NEEDS-CHANGES\n---\n"})
        assert facts(root, "q")["unclosed"], "the flip is uncommitted"
        assert step(root, "q", peek=True)[0] == "step: done", "no APPROVED review: no close owed"

    with tempfile.TemporaryDirectory() as top:  # a project below the repository's top: its own files, relative to its folder
        git(top, "init", "-qb", "main")
        root = os.path.join(top, "apps/web")
        mem = "# M\n\nScope.\n\n## Gotchas\n\n- **a**: stays.\n"
        write(top, {"apps/web/src/a.js": "a\n", "packages/shared/x.js": "x\n", "apps/web/.ai/memory/m.md": mem})
        base = commit(top, "base")
        write(top, {"apps/web/.ai/features/f/SPEC.md": f"---\nfeature: f\nbase: {base}\n---\n", "apps/web/src/a.js": "b\n",
                    "apps/web/src/new.js": "n\n", "packages/shared/x.js": "y\n", "apps/web/.ai/memory/m.md": mem + "- **b**: new.\n"})
        r = scope(root, "f")
        assert r[0].startswith("source: diff since base") and r[-2:] == ["  src/a.js", "  src/new.js"], r
        assert "changed outside this folder: 1 file(s) elsewhere in the repository, not in the scope" in r, r
        assert memory_changes(root, "f") == [".ai/memory/m.md", "+ - **b**: new."], memory_changes(root, "f")

    with tempfile.TemporaryDirectory() as root:  # Depends on: what a line opens with, never the reason after it
        slugs = ["01-a", "02-b", "03-c", "05-e", "11-k"]

        def dep(body):
            write(root, {"tasks/03-c.md": f"## Depends on\n{body}\n\n## Edge Cases\n- Task 05 later\n"})
            return depends_on(root, "03-c", slugs)
        assert dep("- Task 01 (Task 05 reuses this parser)") == ["01-a"]
        assert dep("- Task 01 (the 2026-11-27 migration must exist)") == ["01-a"]
        assert dep("Task 01 (drafts), Task 02 (fields) — the tasks that\nadd the strings Task 05 removes") == ["01-a", "02-b"]
        assert dep("01-a, 02-b") == ["01-a", "02-b"] and dep("None (ordered after Task 01)") == [] and dep("- 02-b: needs Task 05") == ["02-b"] and dep("- `01-a`") == ["01-a"]

    with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as cfg:
        os.makedirs(os.path.join(root, ".ai/features/c"))
        os.environ.update(CLAUDE_CODE_SESSION_ID="s1", CLAUDE_CONFIG_DIR=cfg)
        runs_dir(root, "c", create=True)
        record_session(root, "c")
        record_session(root, "c")
        sid, seen = read(os.path.join(root, ".ai/.runs/c/sessions")).split()
        assert sid == "s1" and len(read(os.path.join(root, ".ai/.runs/c/sessions")).splitlines()) == 1
        lang = {k: os.environ.get(k) for k in ("LC_ALL", "LANGUAGE")}
        os.environ.update(LC_ALL="it_IT.UTF-8", LANGUAGE="it")  # a translated "not a git repository" is still no repository
        try:
            assert close(root, "c") == "" and not os.path.exists(os.path.join(root, ".ai/.runs/c")), "not a repository: closed, nothing committed"
        finally:
            for k, v in lang.items():
                if v is None:
                    os.environ.pop(k)
                else:
                    os.environ[k] = v
        runs_dir(root, "c", create=True)
        write(root, {".git": "gitdir: /nonexistent/x\n"})  # a repository git cannot open is not "no repository"
        try:
            close(root, "c")
            raise AssertionError("a broken .git must not read as a clean close")
        except SystemExit as e:
            assert "close failed: `git status`" in str(e), e
        assert os.path.isdir(os.path.join(root, ".ai/.runs/c")), "nothing deleted"
        os.remove(os.path.join(root, ".git"))
        shutil.rmtree(runs_dir(root, "c"))

    with tempfile.TemporaryDirectory() as root:  # the command line: options by position, every other word kept
        f = ".ai/features/export/"
        write(root, {".ai/.current-feature": "other\n", ".ai/features/other/SPEC.md": "---\nfeature: other\n---\n",
                     f + "SPEC.md": "---\nfeature: export\nstatus: approved\ncompleted: false\n---\n",
                     f + "progress.txt": "# Task Progress - export\n\n01-a: DONE\n02-export: TODO\n", f + "tasks/01-a.md": "x\n", f + "tasks/02-export.md": "x\n",
                     f + "REVIEW.md": "---\nfeature: export\nstatus: NEEDS-CHANGES\n---\n### F-1 · must-fix · bug · a\n**File**: `src/a.js:1`\n"})

        def run(*argv):
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    code = main(list(argv))
            except SystemExit as e:
                return 1, str(e)
            return code, buf.getvalue().strip()
        assert run("--root", root, "--feature", "export", "set", "export", "IN_PROGRESS") == (0, "02-export: IN_PROGRESS"), "a task named like the feature"
        assert run("next", f"--root={root}", "--feature=export")[1].startswith("in progress: 02-export"), "the = form, after the command"
        assert run("--root", root, "--feature", "export", "dispute", "F-1", "--dry-run is already rejected at src/cli.js:40")[0] == 0
        assert "**Dispute**: --dry-run is already rejected at src/cli.js:40" in read(os.path.join(root, f + "REVIEW.md"))
        assert run("--root", root, "--feature", "export", "step", "--contine")[0] == 2, "a mistyped option is an error, not a plain step"
        tree = lambda: sorted(os.path.join(d, n) for d, _, names in os.walk(root) for n in names)
        before = tree()
        code, said = run("--root", root, "--feature", "export", "step", "--auto")
        assert code == 2 and said.startswith("The mechanical steps") and "flow.py --selftest" in said and len(said) < 1500 and tree() == before, "an unknown option: the synopsis, nothing written"
        assert run("--root", root, "--feature", "export", "step", "--continue")[0] == 0 and run("--root", root, "--feature", "export", "findings", "x")[0] == 2
        # a feature name is a folder under .ai/features: `..` would make close delete .ai/ itself
        code, said = run("--root", root, "--feature", "..", "close")
        assert code == 1 and "invalid feature name '..'" in said and os.path.isdir(os.path.join(root, ".ai/features/export")), said
        for bad in ("..", "../x", os.path.join(root, ".ai/features/export")):
            write(root, {".ai/.current-feature": bad + "\n"})
            code, said = run("--root", root, "findings")
            assert code == 1 and said.startswith("invalid feature name"), (bad, said)
        write(root, {".ai/.current-feature": "other\n"})
        code, said = run("--root", root, "--feature", "Old_Name", "findings")
        assert code == 1 and "lowercase kebab-case" in said and ".ai/features/Old_Name" in said, said
        write(root, {".ai/features/backend/user-auth/SPEC.md": "---\nfeature: backend/user-auth\n---\n"})
        assert run("--root", root, "--feature", "backend/user-auth", "findings") == (0, "no REVIEW.md"), "a category prefix"

    with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as cfg:  # pulse: who is working, on what
        os.environ.update(CLAUDE_CODE_SESSION_ID="s9", CLAUDE_CONFIG_DIR=cfg)
        line = lambda ts, kind, *blocks: json.dumps(dict(type=kind, timestamp=f"2000-01-02T00:{ts}.000Z", message=dict(content=list(blocks))), separators=(",", ":"))
        use = lambda i, name, **inp: dict(type="tool_use", id=i, name=name, input=inp)
        res = lambda i: dict(type="tool_result", tool_use_id=i, content="x")
        brief = json.dumps(dict(type="user", timestamp="2000-01-02T00:00:00.000Z", message=dict(content="Plugin: /p\n\nReview pass 1.")), separators=(",", ":"))
        sub = "projects/p/s9/subagents/"
        write(cfg, {
            sub + "agent-a.jsonl": "\n".join([json.dumps(dict(type="attachment", timestamp="2000-01-01T23:00:00.000Z", attachment=dict(type="queued_command"))),  # copied from go's session, older
                                              brief, line("01:00", "assistant", use("t1", "Read", file_path="/x/src/a.js")), line("01:01", "user", res("t1")),
                                              line("02:00", "assistant", use("t2", "mcp__plugin_sdd_playwright__browser_type", text="s3cret", description="Type s3cret into the password field")),
                                              line("03:00", "assistant", use("t3", "Bash", command="pnpm e2e", description="Run the e2e suite")),
                                              line("03:05", "user", res("t3"))]) + "\n",
            sub + "agent-a.meta.json": '{"agentType":"sdd:reviewer","description":"Review pass 1","spawnDepth":1}',
            sub + "agent-b.jsonl": "\n".join([brief.replace("00:00:00", "00:04:00"), line("05:00", "assistant", use("t1", "Bash", command="x", description="List files")), line("05:01", "user", res("t1"))]) + "\n",
            sub + "agent-b.meta.json": '{"agentType":"sdd:scanner","description":"group 1","spawnDepth":2}',
            # finished, though its transcript ends on a tool result: one finished agent in three does
            sub + "agent-d.jsonl": "\n".join([brief, line("01:00", "assistant", use("t1", "Bash", command="x", description="Commit")), line("01:01", "user", res("t1"))]) + "\n",
            sub + "agent-d.meta.json": '{"agentType":"sdd:developer","description":"Task 02","spawnDepth":1,"finished":true}',
            sub + "agent-c.jsonl": "\n".join([brief, line("01:00", "assistant", dict(type="text", text="## Outcome\nTask 01 done"))]) + "\n",
            sub + "agent-c.meta.json": '{"agentType":"sdd:developer","description":"Task 01","spawnDepth":1,"finished":true}'})
        clock = datetime.datetime(2000, 1, 2, 0, 30, tzinfo=datetime.timezone.utc)
        before = sorted(os.walk(root))
        out = pulse(root, "", clock)  # no feature at all: an audit before its SPEC, a maintenance agent
        assert out == ["agents running:", "reviewer · Review pass 1 · running 30 min · 3 tool call(s)",
                       "  waiting on 1 call(s), the oldest for 28 min: browser_type",
                       "  ↳ scanner · group 1 · running 26 min · 1 tool call(s)", "  ↳   last line 24 min ago, after: Bash: List files",
                       "timer: off"], out
        with open(os.path.join(cfg, sub + "agent-a.jsonl"), "a") as f:  # the type call returns, the reviewer launches its scanner and waits for it
            f.write(line("03:30", "user", res("t2")) + "\n" + line("04:00", "assistant", use("t4", "Agent", description="group 1", prompt="x")) + "\n")
        assert pulse(root, "", clock)[2] == "  waiting on 1 agent(s) it launched", "a wait on its own agent is no stalled call"
        assert "s3cret" not in "\n".join(out) and sorted(os.walk(root)) == before, "no input of a call, nothing written"
        write(root, {".ai/features/f/progress.txt": "# Task Progress - f\n\n01-a: DONE\n02-b: IN_PROGRESS\n03-c: TODO\n"})
        assert pulse(root, "f", clock)[-2] == "tasks: 1/3 done · in progress: 02-b" and not os.path.exists(os.path.join(root, ".ai/.runs"))
        os.environ["CLAUDE_CODE_SESSION_ID"] = "other"  # no transcript folder at all: unknown, never "none"
        assert pulse(root, "", clock) == ["agents running: unknown (no Claude Code transcript found for this session)", "timer: off"]
        os.makedirs(os.path.join(cfg, "projects/p/other"))
        assert pulse(root, "", clock) == ["agents running: none", "timer: off"]
        os.environ["CLAUDE_CODE_ENTRYPOINT"] = "sdk-cli"
        write(root, {".ai/.pulse": "15"})
        assert timer(root) == "timer: off · headless: every agent in the foreground", timer(root)
        os.environ["CLAUDE_CODE_ENTRYPOINT"] = "cli"
        for raw, want in (("0\n", "timer: off"), ("15", "timer: 15 min"), ("ogni 5", "timer: off"), ("-3", "timer: off"), ("45", "timer: 30 min")):
            write(root, {".ai/.pulse": raw})
            assert timer(root) == want, (raw, timer(root))

    with tempfile.TemporaryDirectory() as root:  # REVIEW.md state: unreadable headings, repeated verdicts and disputes
        git(root, "init", "-qb", "main")
        f = ".ai/features/h/"
        spec = "---\nfeature: h\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n"
        write(root, {f + "SPEC.md": spec, f + "progress.txt": "# Task Progress - h\n\n01-a: DONE\n02-b: TODO\n",
                     f + "tasks/01-a.md": "# Task 01\n", f + "tasks/02-b.md": "# Task 02\n"})
        commit(root, "base")
        runs = os.path.join(root, ".ai/.runs/h")
        files = lambda: [read(os.path.join(root, f + n)) for n in ("REVIEW.md", "SPEC.md")] + [read(os.path.join(runs, "verdicts"))]

        rv = "---\nfeature: h\nstatus: NEEDS-CHANGES\n---\n**Findings**: x\n\n### F-1 · {} · bug · a\n\n### F-2 · nit · dead · b\n"
        write(root, {f + "progress.txt": "# Task Progress - h\n\n01-a: DONE\n02-b: DONE\n"})
        for head in ("### F-1 · Must-fix · bug · a", "### F1 · must-fix · bug · a", "#### F-1 · must-fix · bug · a"):
            write(root, {f + "REVIEW.md": rv.replace("### F-1 · {} · bug · a", head)})
            before = files()
            for fn, args in ((verdict, ()), (mark, (["F-2"], "ADDRESSED")), (mark, (["F-2"], "DISPUTED", "x"))):
                e = refused(fn, root, "h", *args)
                assert head in e and files() == before, (fn.__name__, e, files())
            e = refused(step, root, "h")
            assert e.startswith("step: stop\nwhy: ") and head in e and "review" not in e.split("\n")[0], e
            assert "completed: false" in read(os.path.join(root, f + "SPEC.md")), "an unreadable must-fix never closes the feature"
        head = git(root, "rev-parse", "HEAD").strip()
        write(root, {f + "REVIEW.md": f"---\nfeature: h\nstatus: APPROVED\nhead: {head}\n---\n"})
        assert step(root, "h", peek=True)[0] == "step: close", step(root, "h", peek=True)
        write(root, {f + "REVIEW.md": rv.format("Must-fix")})
        assert refused(step, root, "h").startswith("step: stop"), "no close on a heading nobody counted"
        write(root, {f + "SPEC.md": spec.replace("false", "true")})
        assert refused(step, root, "h").startswith("step: stop"), "nor done"
        write(root, {f + "SPEC.md": spec})
        shutil.rmtree(os.path.join(root, ".ai/.runs"), ignore_errors=True)

        os.remove(os.path.join(root, f + "REVIEW.md"))  # the refusals verdict already had
        assert verdict(root, "h") == ["no REVIEW.md: write it first"] and not os.path.exists(runs)
        write(root, {f + "REVIEW.md": "# Review\n\n### F-1 · nit · dead · b\n"})
        before = files()
        assert refused(verdict, root, "h").startswith("no frontmatter") and files() == before

        count = lambda: len((read(os.path.join(runs, "verdicts")) or "").split())
        write(root, {f + "REVIEW.md": rv.format("must-fix")})
        verdict(root, "h")
        assert count() == 1
        verdict(root, "h")
        assert count() == 1, "the same REVIEW.md at the same commit is the same review"
        commit(root, "fix")
        verdict(root, "h")
        assert count() == 2, "a new commit is a new review"
        head = git(root, "rev-parse", "HEAD").strip()
        write(root, {f + "REVIEW.md": rv.format("must-fix").replace("status: NEEDS-CHANGES", f"status: NEEDS-CHANGES\nhead: {head}") + "\n### F-3 · nit · dead · c\n"})
        verdict(root, "h")
        assert count() == 3, "a new REVIEW.md written at the current commit is a new review"
        mark(root, "h", ["F-2"], "ADDRESSED")
        verdict(root, "h")
        assert count() == 4, "a REVIEW.md the developer marked is another one"

        mark(root, "h", ["F-1"], "DISPUTED", "src/a.js:3 already rejects it")
        before = read(os.path.join(root, f + "REVIEW.md"))
        mark(root, "h", ["F-1"], "DISPUTED", "src/a.js:3 already rejects it")
        assert read(os.path.join(root, f + "REVIEW.md")) == before and before.count("**Dispute**") == 1, before
        mark(root, "h", ["F-1"], "DISPUTED", "and src/b.js:4 too")
        assert read(os.path.join(root, f + "REVIEW.md")).count("**Dispute**") == 2, "a new reason is a new line"

        write(root, {f + "REVIEW.md": "---\nfeature: h\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · b\n",
                     f + "progress.txt": "# Task Progress - h\n\n01-a: DONE\n02-b: TODO\n"})
        assert step(root, "h", cont=True)[0] == "step: fix", "an open nit comes before the next task"
        assert findings(root, "h") == ["status: APPROVED-WITH-NITS · 1 open", "  F-1 · nit · dead · b"]
        write(root, {f + "REVIEW.md": "---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · Nit · dead · b\n"})
        assert findings(root, "h") == ["status: APPROVED-WITH-NITS · 1 open", "  F-1 · Nit · dead · b"], "findings still lists, never refuses"

    with tempfile.TemporaryDirectory() as root:  # a closed feature, and the artifacts an earlier release left: read by nobody
        old = os.path.join(root, "project")
        shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../skills/status/evals/files/earlier-release/project"), old)
        assert step(old, "shipped") == ["step: done", "why: closed"], step(old, "shipped")
        assert step(old, "shipped", reported=True)[0] == "step: review", "a report on a closed feature is reviewed"
        out = step(old, "track", peek=True)
        assert out[0] == "step: dev 02-b" and out[-1] == "reviews not approved in a row: 0", out
        write(old, {".ai/features/track/progress.txt": "01-a: DONE\n02-b: DONE\n", ".ai/features/track/REVIEW.md": "---\nstatus: APPROVED\n---\n"})
        closing = step(old, "track", peek=True)
        assert closing == ["step: close", "why: the review approved every task"], closing
        assert step(old, "track", peek=True, reported=True) == closing + ["reported: ignored — the feature is not closed"], "an open feature keeps its move"
        for status in ("superseded\nsuperseded-by: next", "draft"):  # closed stays closed whatever its status
            write(old, {".ai/features/shipped/SPEC.md": f"---\nfeature: shipped\nstatus: {status}\ncompleted: true\n---\n"})
            assert step(old, "shipped") == ["step: done", "why: closed"], step(old, "shipped")

    with tempfile.TemporaryDirectory() as two:  # a feature of another project than the session's: its agents run there
        two = os.path.realpath(two)
        web, api = os.path.join(two, "web"), os.path.join(two, "api")
        write(two, {"web/.ai/features/track/SPEC.md": "---\nfeature: track\nstatus: approved\ncompleted: false\n---\n",
                    "api/.ai/.language": "en\n"})
        assert step(web, "track", peek=True)[0] == "step: plan"
        assert not any(l.startswith("launch:") for l in step(web, "track", peek=True, home=web)), "the session's own project: an agent of the session"
        cfg2 = os.path.join(two, "cfg")
        fake = os.path.join(two, "bin/claude")
        write(two, {"bin/claude": "#!/bin/sh\n", "cfg/projects/api/go-session.jsonl": '{"type":"permission-mode","permissionMode":"acceptEdits"}\n'})
        os.chmod(fake, 0o755)
        path_was = os.environ.get("PATH", "")
        os.environ.update(CLAUDE_CONFIG_DIR=cfg2, CLAUDE_CODE_SESSION_ID="go-session", PATH=os.path.dirname(fake) + os.pathsep + path_was)
        assert step(web, "track", peek=True, home=api)[-1].startswith("launch: agent — this session's permission mode is acceptEdits"), "nobody would answer its prompts"
        os.rename(os.path.join(cfg2, "projects/api/go-session.jsonl"), os.path.join(cfg2, "held"))  # no record: the mode equals the settings'
        assert step(web, "track", peek=True, home=api)[-1].startswith("launch: agent — this session's permission mode is unknown")
        write(api, {".claude/settings.local.json": '{"permissions": {"defaultMode": "auto"}}'})
        assert step(web, "track", peek=True, home=api)[-1] == "launch: session", "the session folder's settings say auto"
        os.remove(os.path.join(api, ".claude/settings.local.json"))
        os.rename(os.path.join(cfg2, "held"), os.path.join(cfg2, "projects/api/go-session.jsonl"))
        with open(os.path.join(cfg2, "projects/api/go-session.jsonl"), "a") as fh:
            fh.write('{"type":"permission-mode","permissionMode":"auto"}\n')
        assert step(web, "track", peek=True, home=api)[-1] == "launch: session" and not os.path.exists(os.path.join(web, ".ai/.runs/track/launched"))
        out = step(web, "track", home=api)  # the session runs in api, the part is web's: its agent runs as a session inside web
        sid = out[out.index(next(l for l in out if l.startswith("launch: session ")))].split()[-1]
        cmd = next(l for l in out if l.startswith("command: "))[9:]
        assert cmd.startswith(f"cd {web} && {fake} -p \"$(cat .ai/.runs/track/plan.brief)\" --agent sdd:planner --model opus --effort high --permission-mode auto") and f"--session-id {sid}" in cmd and cmd.endswith("> .ai/.runs/track/plan.out 2> .ai/.runs/track/plan.err"), cmd
        brief_text = read(os.path.join(web, ".ai/.runs/track/plan.brief"))
        assert "say: ▶ Plan · opus, high" in out, "nothing of its own to run"
        assert out[-1].startswith("how: alone in its Bash call"), out
        write(web, {".mcp.json": "{}", ".claude/settings.json": '{"hooks": {}}'})
        assert runs_there(web) == ".mcp.json (its MCP servers), .claude/settings.json (its hooks)"
        assert brief_text == f"Plugin: {PLUGIN}\nProject: {web}\nFeature: track\nLanguage: en\nRun file: .ai/.runs/track/plan.md\n\nPlan the feature.\n", brief_text
        rec = pending(web, "track", sid, ".ai/.runs/track/plan.md")
        assert rec[1].startswith(f"resume: cd {web} && ") and f" -r {sid} " in rec[1], "the resume command comes with the record: go may clear it before its next step"
        q = step(web, "track", home=api)
        assert q[0] == "step: question" and any(l.startswith(f"resume: cd {web} && {fake} -p \"$(cat .ai/.runs/track/answer.md 2>/dev/null || cat .ai/.runs/track/answered.md)\" -r {sid} --agent sdd:planner --model opus --effort high --permission-mode auto") for l in q), q
        answered(web, "track")
        os.makedirs(os.path.join(cfg2, "projects/api/go-session"))
        stamp = lambda m: f"2000-01-02T00:{m}:00.000Z"
        write(cfg2, {f"projects/web/{sid}.jsonl": "\n".join(json.dumps(x) for x in (
            {"type": "agent-setting", "agentSetting": "sdd:planner"},
            {"type": "user", "timestamp": stamp("00"), "message": {"content": "Plugin: /p"}},
            {"type": "assistant", "timestamp": stamp("05"), "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"description": "Map the code"}}]}})) + "\n"})
        clock = datetime.datetime(2000, 1, 2, 0, 20, tzinfo=datetime.timezone.utc)
        seen = pulse(web, "track", clock)
        assert seen[:3] == ["agents running:", "planner · session in web · running 20 min · 1 tool call(s)", "  waiting on 1 call(s), the oldest for 15 min: Bash: Map the code"], seen
        write(web, {".ai/.runs/track/plan.out": '{"result": "done"}'})
        assert pulse(web, "track", clock)[0] == "agents running: none", "the session printed its result: ended"
        os.environ.pop("CLAUDE_CONFIG_DIR")
        os.environ["PATH"] = path_was
        shutil.rmtree(os.path.join(web, ".ai/.runs"))
        assert pulse(web, "track")[-1].startswith("timer:"), "pulse on a neighbour's root"

    with tempfile.TemporaryDirectory() as two:  # a task whose code lives in another project: its agent runs there
        two = os.path.realpath(two)
        web, api, cfg, bin_ = (os.path.join(two, n) for n in ("web", "billing app", "cfg", "bin"))
        f = ".ai/features/shop/"
        hc_state = os.path.join(two, "hc.json")
        write(two, {"web/" + f + "SPEC.md": "---\nfeature: shop\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                    "web/" + f + "progress.txt": "# Task Progress - shop\n\n01-a: TODO\n",
                    "web/" + f + "tasks/01-a.md": task("billing app"),
                    "web/.ai/projects.yml": "projects:\n  billing app:\n    repo: acme/billing\n  web:\n    repo: acme/web\n",
                    "billing app/.mcp.json": "{}", "bin/claude": "#!/bin/sh\n", "bin/hc": FAKE_HC,
                    "cfg/settings.json": '{"permissions": {"defaultMode": "auto"}}'})
        for p, repo in ((web, "acme/web"), (api, "acme/billing")):
            git(p, "init", "-qb", "main")
            git(p, "remote", "add", "origin", f"git@github.com:{repo}.git")
        for b in ("claude", "hc"):
            os.chmod(os.path.join(bin_, b), 0o755)
        fake = os.path.join(bin_, "claude")
        path_was = os.environ.get("PATH", "")
        os.environ.update(CLAUDE_CONFIG_DIR=cfg, CLAUDE_CODE_SESSION_ID="go-session", PATH=bin_ + os.pathsep + path_was)
        local = os.path.join(web, ".ai/projects.local.yml")
        there = f"repo: billing app · {api}"
        commit(api, "base")
        assert step(web, "shop", peek=True)[0] == "step: branch" and not os.path.exists(local), "its start first"
        take_branch(web, "shop", "billing app", "feature/shop")
        os.remove(local)
        peeked = step(web, "shop", peek=True)
        assert peeked[0] == "step: dev 01-a" and there in peeked and peeked[-1] == "launch: session", peeked
        assert not os.path.exists(local) and not os.path.exists(os.path.join(web, ".ai/.runs")), "peek writes nothing"
        inside = step(web, "shop", peek=True, home=api)
        assert there in inside and not any(l.startswith("launch:") for l in inside), "go's session is in that project: its own agent"
        out = step(web, "shop", home=web)
        assert there in out and "billing app:" in read(local), "found beside the project: remembered"
        assert "say: ▶ Task 01 — a · sonnet, medium · in billing app · runs its .mcp.json (its MCP servers)" in out, out
        sid = next(l for l in out if l.startswith("launch: session ")).split()[-1]
        cmd = next(l for l in out if l.startswith("command: "))[9:]
        runs = os.path.join(web, ".ai/.runs/shop")
        q = lambda name: shlex.quote(os.path.join(runs, name))
        assert cmd.startswith(f"cd {shlex.quote(api)} && {fake} -p \"$(cat {q('dev-01.brief')})\" --agent sdd:developer"), cmd
        assert f" --add-dir {web} --session-id {sid} " in cmd and cmd.endswith(f"> {q('dev-01.out')} 2> {q('dev-01.err')}"), cmd
        assert read(os.path.join(runs, "dev-01.brief")) == (f"Plugin: {PLUGIN}\nProject: {web}\nRepo: billing app · {api}\nFeature: shop\n"
                                                            "Language: en\nRun file: .ai/.runs/shop/dev-01.md\n\nTask: 01-a\n")
        assert not os.path.exists(os.path.join(api, ".ai")), "run files and progress stay in the starting project"
        resumed_ = pending(web, "shop", sid, ".ai/.runs/shop/dev-01.md")[1]  # the answer goes back into the same session, there
        assert resumed_.startswith(f"resume: cd {shlex.quote(api)} && {fake} -p \"$(cat {q('answer.md')} 2>/dev/null || cat {q('answered.md')})\" -r {sid} "), resumed_
        assert f" --add-dir {web} " in resumed_ and resumed_.endswith(f"> {q('dev-01.out')} 2> {q('dev-01.err')}"), resumed_
        assert step(web, "shop", home=web)[0] == "step: question", "no second agent for the task"
        answered(web, "shop")
        stamp = lambda m: f"2000-01-02T00:{m}:00.000Z"
        write(cfg, {f"projects/billing/{sid}.jsonl": json.dumps({"type": "user", "timestamp": stamp("00"), "message": {"content": "Plugin: /p"}}) + "\n"})
        seen = pulse(web, "shop", datetime.datetime(2000, 1, 2, 0, 20, tzinfo=datetime.timezone.utc))
        assert seen[1].startswith("developer · session in billing app · running 20 min"), seen

        shutil.rmtree(os.path.join(web, ".ai/.runs"))
        os.environ.update(HC_TERMINAL_ID="t1", FAKE_HC=hc_state)
        out = step(web, "shop", home=web)
        sid = next(l for l in out if l.startswith("launch: session ")).split()[-1]
        done = {"reason": "status", "status": "done", "turn": 1, "write": {os.path.join(web, ".ai/.runs/shop/dev-01.md"): "## Outcome\n"}}
        flags = lambda call: (call[call.index("--cwd") + 1], call[call.index("--add-dir") + 1], call[call.index("--add-dir") + 2])
        for answer, gone in ((None, False), ("Answer: a", True)):  # launched, then resumed in a new terminal
            write(two, {"hc.json": json.dumps({"gone": gone, "waits": [dict(done, write=dict(done["write"]))]})})
            assert session(web, "shop", sid, answer) == ["session: done · .ai/.runs/shop/dev-01.md"]
            call = next(c for c in json.loads(read(hc_state))["log"] if c[0] == "run")
            assert flags(call) == (api, web, "--plugin-dir"), call
            os.remove(os.path.join(web, ".ai/.runs/shop/dev-01.md"))
        assert launched(web, "shop")[sid][7] == "billing app", "the name, not the folder"
        for k in ("HC_TERMINAL_ID", "FAKE_HC"):
            os.environ.pop(k)

        shutil.rmtree(os.path.join(web, ".ai/.runs"))
        write(web, {f + "tasks/01-a.md": task("web")})
        own = step(web, "shop", peek=True, home=web)
        assert not any(l.startswith(("repo:", "launch:")) for l in own), "the project itself: built as before"
        write(web, {f + "tasks/01-a.md": task("`../billing app`")})  # a plan that names the other project by path
        assert f"repo: ../billing app · {api}" in step(web, "shop", peek=True, home=web), "built the same, without planning again"
        write(web, {f + "tasks/01-a.md": task("../nowhere")})
        lost = step(web, "shop", home=web)
        assert lost[0] == "step: stop" and "../nowhere" in lost[1], lost
        write(web, {f + "tasks/01-a.md": task("billing app")})
        os.rename(api, os.path.join(two, "cfg/moved"))
        for _ in range(2):  # asking where it is never counts as a run that changed nothing
            lost = step(web, "shop", home=web)
            assert lost[0] == "step: locate" and "billing app" in lost[1] and lost[2].endswith(f"--root {web} path 'billing app' FOLDER`, then step again"), lost
        os.environ.pop("CLAUDE_CONFIG_DIR")
        os.environ["PATH"] = path_was

    with tempfile.TemporaryDirectory() as two:  # another project: the feature's branch there before anything runs in it
        two = os.path.realpath(two)
        web, api, plain, hub = (os.path.join(two, n) for n in ("web", "api", "plain", "hub.git"))
        f = ".ai/features/shop/"
        write(two, {"web/src/w.js": "w\n", "api/src/a.js": "a\n", "plain/p.js": "p\n"})
        for p in (web, api):
            git(p, "init", "-qb", "main")
            commit(p, "base")
        main_sha = git(api, "rev-parse", "HEAD").strip()
        git(web, "switch", "-qc", "feat/shop")
        write(web, {".ai/projects.yml": "projects:\n  api:\n  plain:\n", "staged.js": "mine\n",
                    f + "SPEC.md": "---\nfeature: shop\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                    f + "progress.txt": "# Task Progress - shop\n\n01-a: TODO\n", f + "tasks/01-a.md": task("api")})
        git(web, "add", "staged.js")
        record(web, "api", api)
        record(web, "plain", plain)
        now_on = lambda p: git(p, "branch", "--show-current").strip()
        listing = os.path.join(web, f + "projects.txt")

        stops = lambda *a, **kw: refused(take_branch, *a, **kw)
        first = step(web, "shop", peek=True, home=web)
        assert first[:4] == ["step: branch", "why: task 01-a lives in api, where the feature has no branch yet",
                             f"repo: api · {api}", "state: new · on main"], first
        assert first[4].startswith("then: ") and f" branch api BRANCH --root {web} --feature shop" in first[4], first
        assert not os.path.exists(os.path.join(web, ".ai/.runs")) and not os.path.exists(listing), "peek writes nothing"
        assert step(web, "shop", home=web)[0] == "step: branch" and now_on(api) == "main", "step itself moves nothing"

        # the user's uncommitted changes: nothing moves
        write(api, {"src/a.js": "the user's\n"})
        dirty_ = step(web, "shop", home=web)
        assert dirty_[0] == "step: branch" and dirty_[3] == "state: uncommitted changes · on main" and "ask the user" in dirty_[4], dirty_
        assert "uncommitted changes" in stops(web, "shop", "api", "feature/shop")
        assert now_on(api) == "main" and read(os.path.join(api, "src/a.js")) == "the user's\n" and not os.path.exists(listing)
        git(api, "checkout", "--", ".")
        assert "a branch of its own" in stops(web, "shop", "api", current=True), "never the long-lived one"

        # a branch with open work there: a new one from the base, or that one — the user's choice
        git(api, "switch", "-qc", "feat/other")
        write(api, {"src/other.js": "o\n"})
        other_sha = commit(api, "other work")
        opened = step(web, "shop", home=web)
        assert opened[3] == "state: open work · on feat/other, base main" and " branch api BRANCH --base " in opened[4] and " branch api --current " in opened[4], opened
        assert "open work" in stops(web, "shop", "api", "feature/shop") and now_on(api) == "feat/other"
        assert "not a name" in stops(web, "shop", "api", "main") and "not a name" in stops(web, "shop", "api", "a..b")
        assert take_branch(web, "shop", "api", current=True)[0] == f"branch: feat/other, the current one, is the feature's in api · from {other_sha[:8]}"
        assert read(listing) == f"api: feat/other {other_sha}\n", read(listing)
        git(web, "reset", "-q", "--soft", "HEAD~1")
        os.remove(listing)
        git(web, "restore", "--staged", ".ai")

        # a commit of the starting project that fails records nothing
        write(web, {".git/hx/pre-commit": "#!/bin/sh\nexit 1\n"})
        os.chmod(os.path.join(web, ".git/hx/pre-commit"), 0o755)
        git(web, "config", "core.hooksPath", ".git/hx")
        assert "`git commit`" in stops(web, "shop", "api", "feature/shop", base=True) and not os.path.exists(listing)
        assert now_on(api) == "feature/shop" and git(api, "rev-parse", "HEAD").strip() == main_sha, "created from the base, not from the open work"
        git(web, "config", "--unset", "core.hooksPath")
        git(web, "reset", "-q", "--", ".ai")
        git(api, "switch", "-q", "feat/other")

        # run again: recorded, and committed with the spec and the plan: nothing else goes in
        assert take_branch(web, "shop", "api", "feature/shop", base=True)[0] == f"branch: feature/shop was already there, the feature's in api · from {main_sha[:8]}"
        assert now_on(api) == "feature/shop"
        assert read(listing) == f"api: feature/shop {main_sha}\n", read(listing)
        assert git(web, "log", "-1", "--format=%s").strip() == "chore(shop): record the start in api"
        in_head = git(web, "show", "--name-only", "--format=", "HEAD").split()
        assert {f + "SPEC.md", f + "tasks/01-a.md", f + "projects.txt", ".ai/projects.yml", ".ai/.gitignore"} <= set(in_head), in_head
        assert "staged.js" not in in_head and git(web, "status", "--porcelain").strip() == "A  staged.js", git(web, "status", "--porcelain")
        assert step(web, "shop", peek=True, home=web)[0] == "step: dev 01-a"

        # on another branch there: no agent of any kind before the way back
        git(api, "switch", "-q", "main")
        away = step(web, "shop", home=web)
        assert away[:4] == ["step: branch", "why: the feature's branch in api is not the one checked out", f"repo: api · {api}",
                            "state: switch · on main, the feature's branch is feature/shop"], away
        assert f" branch api --root {web} " in away[4], away
        write(web, {f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n"})
        assert step(web, "shop", peek=True)[0] == "step: branch", "the review too"
        pending(web, "shop", "s1", f + "none.md")
        assert step(web, "shop", peek=True)[0] == "step: branch", "and before an agent's question is answered"
        answered(web, "shop")
        write(web, {f + "progress.txt": "# Task Progress - shop\n\n01-a: TODO\n"})
        write(api, {"src/a.js": "the user's\n"})
        assert step(web, "shop", home=web)[3] == "state: uncommitted changes · on main"
        assert "uncommitted changes" in stops(web, "shop", "api") and now_on(api) == "main"
        git(api, "checkout", "--", ".")
        assert "is feature/shop" in stops(web, "shop", "api", "feature/else")
        assert take_branch(web, "shop", "api") == ["branch: feature/shop checked out again in api"] and now_on(api) == "feature/shop"
        write(api, {"src/a.js": "half a task\n"})
        assert step(web, "shop", peek=True, home=web)[0] == "step: dev 01-a", "on its branch, changes are the task's own"
        git(api, "checkout", "--", ".")

        # a branch of that name already there: reused, from where it forked
        shutil.rmtree(os.path.join(web, ".ai/.runs"))
        os.remove(listing)
        git(api, "switch", "-q", "feature/shop")
        write(api, {"src/b.js": "b\n"})
        commit(api, "work of the feature")
        git(api, "switch", "-q", "main")
        assert take_branch(web, "shop", "api", "feature/shop")[0] == f"branch: feature/shop was already there, the feature's in api · from {main_sha[:8]}"
        assert now_on(api) == "feature/shop" and read(listing) == f"api: feature/shop {main_sha}\n"

        # a new clone of both: the branch comes from the remote, and the first task not done is next
        git(two, "init", "-q", "--bare", hub + "/web")
        git(two, "init", "-q", "--bare", hub + "/api")
        for p, n in ((web, "web"), (api, "api")):
            git(p, "remote", "add", "origin", os.path.join(hub, n))
        write(web, {f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: TODO\n", f + "tasks/02-b.md": task("api")})
        git(web, "add", ".ai")
        git(web, "commit", "-qm", "task 01")
        git(web, "push", "-q", "origin", "feat/shop", "main")
        git(api, "push", "-q", "origin", "main")
        web2, api2 = os.path.join(two, "clone/web"), os.path.join(two, "clone/api")
        git(two, "clone", "-qb", "feat/shop", os.path.join(hub, "web"), web2)
        git(two, "clone", "-qb", "main", "--single-branch", os.path.join(hub, "api"), api2)
        record(web2, "api", api2)
        gone = step(web2, "shop", home=web2)
        assert gone[0] == "step: branch" and gone[3] == "state: missing here · on main, the feature's branch is feature/shop", gone
        assert "has to push it" in stops(web2, "shop", "api") and now_on(api2) == "main", "never published"
        git(api2, "remote", "set-url", "origin", os.path.join(two, "nowhere"))
        unreachable = stops(web2, "shop", "api")
        assert "could not be reached" in unreachable and "push it" not in unreachable, unreachable
        git(api2, "remote", "set-url", "origin", os.path.join(hub, "api"))
        git(api, "push", "-q", "origin", "feature/shop")
        assert take_branch(web2, "shop", "api") == ["branch: feature/shop taken from origin and checked out in api"]
        assert now_on(api2) == "feature/shop" and read(os.path.join(api2, "src/b.js")) == "b\n"
        assert step(web2, "shop", peek=True, home=web2)[0] == "step: dev 02-b", step(web2, "shop", peek=True, home=web2)

        # the other computer builds on the branch and publishes: here it is already there, and behind
        def published(path):
            write(api2, {path: "there\n"})
            commit(api2, "built there")
            git(api2, "push", "-q", "origin", "feature/shop")

        published("src/c.js")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "s2"
        late = step(web, "shop", peek=True, home=web)
        assert late[:2] == ["step: branch", "why: the feature's branch in api has not been read from its remote in this session, or the feature moved on since"], late
        assert take_branch(web, "shop", "api") == ["branch: feature/shop already checked out in api",
                                                   "branch: feature/shop in api brought up to origin: 1 new commit(s)"]
        assert read(os.path.join(api, "src/c.js")) == "there\n" and step(web, "shop", peek=True, home=web)[0] == "step: dev 02-b"
        # the session stays open while the other computer finishes a task, and only the feature's project is pulled
        published("src/c2.js")
        kept = {p: read(os.path.join(web, f + p)) for p in ("progress.txt", "REVIEW.md")}
        write(web, {f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n03-c: TODO\n", f + "tasks/03-c.md": task("api")})
        later = step(web, "shop", peek=True, home=web)
        assert later[:2] == late[:2], later
        assert take_branch(web, "shop", "api")[1] == "branch: feature/shop in api brought up to origin: 1 new commit(s)"
        assert step(web, "shop", peek=True, home=web)[0] == "step: dev 03-c", step(web, "shop", peek=True, home=web)
        write(web, {f + "progress.txt": kept["progress.txt"]})
        os.remove(os.path.join(web, f + "tasks/03-c.md"))
        os.environ.pop("CLAUDE_CODE_SESSION_ID")

        # a remote ref already ahead is enough, whatever the session; uncommitted or diverged, nothing moves
        published("src/d.js")
        git(api, "fetch", "-q", "origin")
        behind = step(web, "shop", peek=True, home=web)
        assert behind[:2] == ["step: branch", "why: the feature's branch in api is behind its remote"], behind
        write(api, {"src/c.js": "half\n"})
        assert "uncommitted changes" in stops(web, "shop", "api") and not os.path.exists(os.path.join(api, "src/d.js"))
        commit(api, "built here too")
        assert "has commits the other lacks" in stops(web, "shop", "api") and not os.path.exists(os.path.join(api, "src/d.js"))
        git(api, "reset", "-q", "--hard", "HEAD~1")
        git(api, "remote", "set-url", "origin", os.path.join(two, "nowhere"))
        offline = take_branch(web, "shop", "api")
        assert "could not be read from its remote" in offline[1] and offline[2].endswith("brought up to origin: 1 new commit(s)"), offline
        git(api, "remote", "set-url", "origin", os.path.join(hub, "api"))

        # not a repository: listed without a branch, and built all the same
        write(web, {f + "tasks/02-b.md": task("plain")})
        bare = step(web, "shop", peek=True, home=web)
        assert bare[0] == "step: branch" and bare[3] == "state: no git repository", bare
        assert take_branch(web, "shop", "plain")[0] == "branch: none in plain, not a git repository: its tasks are built without commits"
        assert read(listing).endswith("plain: -\n") and step(web, "shop", peek=True, home=web)[0] == "step: dev 02-b"

        # a folder of this same repository: the feature's branch is the one there
        os.makedirs(os.path.join(web, "sub"))
        write(web, {".ai/projects.yml": "projects:\n  api:\n  plain:\n  sub:\n", f + "tasks/02-b.md": task("sub")})
        record(web, "sub", os.path.join(web, "sub"))
        assert step(web, "shop", peek=True, home=web)[0] == "step: dev 02-b"
        assert take_branch(web, "shop", "sub", "feature/sub")[0].startswith("branch: none") and now_on(web) == "feat/shop"

        # nothing open there (a branch already merged): the new one starts from the base that moves, not one left behind
        git(api, "branch", "dev", main_sha)
        git(api, "switch", "-qc", "old", main_sha)
        git(api, "switch", "-q", "main")
        write(api, {"src/m.js": "m\n"})
        os.environ["GIT_COMMITTER_DATE"] = "2099-01-01T00:00:00Z"
        newer = commit(api, "main moved on")
        os.environ.pop("GIT_COMMITTER_DATE")
        git(api, "switch", "-q", "old")
        write(web, {".ai/features/next/SPEC.md": "---\nfeature: next\n---\n"})
        with contextlib.redirect_stdout(io.StringIO()) as said:
            assert main(["branch", "api", "feature/next", "-m", "feat(next): start in api", "--root", web, "--feature", "next"]) == 0
            assert main(["branch", "--root", web, "--feature", "next"]) == 2, "no project named"
        assert said.getvalue().startswith(f"branch: feature/next created, the feature's in api · from {newer[:8]}\n"), said.getvalue()
        assert git(web, "log", "-1", "--format=%s").strip() == "feat(next): start in api"

    with tempfile.TemporaryDirectory() as root:  # a review that leaves only nits: their fixes get a light verification
        git(root, "init", "-qb", "main")
        f = ".ai/features/v/"
        write(root, {f + "SPEC.md": "---\nfeature: v\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                     f + "progress.txt": "# Task Progress - v\n\n01-a: DONE\n", f + "tasks/01-a.md": "# Task 01\n## Depends on\nNone\n",
                     "src/a.js": "a\n", "src/b.js": "b\n", "src/c.js": "c\n",
                     ".ai/.runs/v/review-1.md": "r\n", ".ai/.runs/v/review-2.md": "r\n"})
        commit(root, "task 01")
        nits = ("---\nfeature: v\nstatus: x\n---\n**Findings**: ?\n\n### F-1 · nit · dead · unused helper\n**File**: `src/a.js:1`\n\n"
                "### F-2 · nit · simplify · long branch\n**File**: `src/b.js:1`\n")
        write(root, {f + "REVIEW.md": nits})
        r = verdict(root, "v")
        assert r[0] == "status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 2 nit open" and r[-1].startswith("nits only:"), r
        assert "nits-only: true" in read(os.path.join(root, f + "REVIEW.md")).split("\n---")[0]
        commit(root, "review 2")
        assert step(root, "v", peek=True)[:2] == ["step: fix", "model: sonnet"], "the nits are fixed first"
        write(root, {"src/a.js": "a2\n"})
        mark(root, "v", ["F-1"], "ADDRESSED")
        assert mark(root, "v", ["F-2"], "DISPUTED", "the branch is the spec's")[-1].endswith("status: DRAFT")
        commit(root, "fix(v): address review findings")
        light = step(root, "v", peek=True)
        assert light[:4] == ["step: verify", "model: sonnet", "effort: medium",
                             "why: the review left only nits and the fixes touched only their files"], light
        assert light[4:7] == ["agent: sdd:reviewer", "run file: .ai/.runs/v/verify-2.md", "job: Light verification of review pass 2."], light
        assert not os.path.exists(os.path.join(root, ".ai/.runs/v/verifying")), "peek records nothing"
        from state import report as status_report
        shown = status_report(root, "v")
        assert "Phase:   verify — the review left only nits" in shown and "Next:    /sdd:go  (checks the fixes of the nits" in shown, shown
        assert step(root, "v")[0] == "step: verify" and os.path.exists(os.path.join(root, ".ai/.runs/v/verifying")), "the launch is recorded"
        verified = read(os.path.join(root, f + "REVIEW.md")).replace("long branch   [DISPUTED]", "long branch   [WITHDRAWN]")
        write(root, {f + "REVIEW.md": verified + "\n### F-3 · nit · dead · debug line left\n**File**: `src/a.js:2`\n",
                     ".ai/.runs/v/verify-2.md": "r\n"})
        r = verdict(root, "v")  # a new problem, even a nit: back to the normal cycle
        assert r == ["status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 1 nit open"], r
        assert "nits-only" not in read(os.path.join(root, f + "REVIEW.md")), "never marked after a light verification"
        assert not os.path.exists(os.path.join(root, ".ai/.runs/v/verifying"))
        assert verdict(root, "v") == r and "nits-only" not in read(os.path.join(root, f + "REVIEW.md")), "a rerun keeps it unmarked"
        commit(root, "verify 2")
        assert "run file: .ai/.runs/v/fix-2.md" in step(root, "v", peek=True), "verify-2 moves no numbering"
        write(root, {"src/a.js": "a3\n", ".ai/.runs/v/fix-2.md": "x\n"})
        mark(root, "v", ["F-3"], "ADDRESSED")
        commit(root, "fix(v): address review findings")
        full = step(root, "v", peek=True)
        assert full[:2] == ["step: review", "model: opus"] and "run file: .ai/.runs/v/review-3.md" in full, full
        assert step(root, "v")[0] == "step: review"
        write(root, {f + "REVIEW.md": nits.replace("dead · unused helper", "dead · unused helper   [ADDRESSED]")
                     .replace("long branch", "long branch   [ADDRESSED]")})
        r = verdict(root, "v")  # the full review that follows: nothing open → approved, no mark
        assert r[0].startswith("status: APPROVED ·") and r[-1].startswith("feature approved"), r
        assert "nits-only" not in read(os.path.join(root, f + "REVIEW.md"))
        assert step(root, "v", peek=True)[0] == "step: close"
        commit(root, "review 3")

        # a should-fix among the nits: the fixes go to a full review
        write(root, {f + "REVIEW.md": nits.replace("nit · simplify", "should-fix · simplify")})
        r = verdict(root, "v")
        assert "nits-only" not in read(os.path.join(root, f + "REVIEW.md")) and not r[-1].startswith("nits only"), r
        commit(root, "review 4")
        write(root, {"src/a.js": "a4\n", "src/b.js": "b4\n"})
        mark(root, "v", ["F-1", "F-2"], "ADDRESSED")
        commit(root, "fix")
        assert step(root, "v", peek=True)[0] == "step: review", step(root, "v", peek=True)

        # a file beyond the nits' own: a full review, and why says which
        write(root, {f + "REVIEW.md": nits})
        verdict(root, "v")
        commit(root, "review 5")
        write(root, {"src/a.js": "a5\n", "src/c.js": "c5\n"})
        mark(root, "v", ["F-1", "F-2"], "ADDRESSED")
        assert step(root, "v", peek=True)[:3] == ["step: review", "model: opus", "effort: high"], step(root, "v", peek=True)
        assert step(root, "v", peek=True)[3] == "why: REVIEW.md is DRAFT; changed beyond the nits' files: src/c.js", step(root, "v", peek=True)
        git(root, "checkout", "-q", "--", "src/c.js")
        assert step(root, "v", peek=True)[0] == "step: verify", "uncommitted fixes count too"
        os.remove(os.path.join(root, "src/b.js"))
        assert step(root, "v", peek=True)[0] == "step: verify", "a nit's own file deleted"
        os.remove(os.path.join(root, "src/c.js"))
        assert step(root, "v", peek=True)[0] == "step: review", "a deleted file beyond the nits"
        git(root, "checkout", "-q", "--", "src")
        write(root, {"src/new.js": "n\n"})
        assert step(root, "v", peek=True)[0] == "step: review", "an untracked file beyond the nits"
        os.remove(os.path.join(root, "src/new.js"))
        write(root, {f + "REVIEW.md": re.sub(r"(?m)^head: \w+", "head: deadbeef", read(os.path.join(root, f + "REVIEW.md")))})
        assert step(root, "v", peek=True)[0] == "step: review", "a head git cannot resolve tells nothing: full review"

        # only nits with a task left: no mark — the fixes first, then the task, then a full review even when the
        # task wrote only into a nit's file
        write(root, {".ai/.runs/v/verdicts": "",  # the streak of the cases above is not this one's
                     f + "progress.txt": "# Task Progress - v\n\n01-a: DONE\n02-b: TODO\n", f + "tasks/02-b.md": "# Task 02\n## Depends on\nNone\n",
                     f + "REVIEW.md": nits})
        r = verdict(root, "v")
        assert r[-1] == "status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 2 nit open", "no memory hint with a task left"
        assert "nits-only" not in read(os.path.join(root, f + "REVIEW.md")), "never marked with a task left"
        commit(root, "review 6")
        mark(root, "v", ["F-1", "F-2"], "ADDRESSED")
        assert step(root, "v", peek=True)[0] == "step: dev 02-b", step(root, "v", peek=True)
        write(root, {"src/a.js": "task\n", f + "progress.txt": "# Task Progress - v\n\n01-a: DONE\n02-b: DONE\n"})
        commit(root, "task 02")
        assert step(root, "v", peek=True)[0] == "step: review", step(root, "v", peek=True)

        # every task DONE at the review (marked), then a task added before the fixes and written only into a nit's
        # file: it was never reviewed, so a full review
        write(root, {".ai/.runs/v/verdicts": "", f + "REVIEW.md": nits})
        assert verdict(root, "v")[-1].startswith("nits only:")
        commit(root, "review 7")
        write(root, {f + "progress.txt": "# Task Progress - v\n\n01-a: DONE\n02-b: DONE\n03-c: TODO\n", f + "tasks/03-c.md": "# Task 03\n## Depends on\nNone\n"})
        commit(root, "re-plan: task 03")
        write(root, {"src/a.js": "fix7\n"})
        mark(root, "v", ["F-1", "F-2"], "ADDRESSED")
        commit(root, "fix")
        assert step(root, "v", peek=True)[0] == "step: dev 03-c", step(root, "v", peek=True)
        write(root, {"src/a.js": "task 03\n", f + "progress.txt": "# Task Progress - v\n\n01-a: DONE\n02-b: DONE\n03-c: DONE\n"})
        commit(root, "task 03")
        r = step(root, "v", peek=True)
        assert r[:2] == ["step: review", "model: opus"] and r[3] == "why: REVIEW.md is DRAFT; changed beyond the nits' files: task 03-c", r

    for ft in ("v", "back/v"):  # .ai/ ignored by git: progress.txt has no diff, the list the verdict wrote stands in
        with tempfile.TemporaryDirectory() as root:
            git(root, "init", "-qb", "main")
            f = f".ai/features/{ft}/"
            write(root, {".gitignore": ".ai/\n", f + "SPEC.md": "---\nfeature: " + ft + "\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                         f + "progress.txt": "# Task Progress - " + ft + "\n\n01-a: DONE\n", f + "tasks/01-a.md": "# Task 01\n## Depends on\nNone\n",
                         "src/a.js": "a\n"})
            commit(root, "task 01")
            write(root, {f + "REVIEW.md": "---\nfeature: " + ft + "\nstatus: x\n---\n**Findings**: ?\n\n### F-1 · nit · dead · unused helper\n**File**: `src/a.js:1`\n"})
            assert verdict(root, ft)[-1].startswith("nits only:")
            assert read(os.path.join(root, ".ai/.runs/" + ft + "/nits-done")).split() == ["01-a"]
            write(root, {"src/a.js": "a2\n"})
            mark(root, ft, ["F-1"], "ADDRESSED")
            commit(root, "fix")
            assert step(root, ft, peek=True)[0] == "step: verify", step(root, ft, peek=True)
            write(root, {f + "progress.txt": "# Task Progress - " + ft + "\n\n01-a: DONE\n02-b: TODO\n", f + "tasks/02-b.md": "# Task 02\n## Depends on\nNone\n"})
            write(root, {"src/a.js": "task 02\n", f + "progress.txt": "# Task Progress - " + ft + "\n\n01-a: DONE\n02-b: DONE\n"})
            commit(root, "task 02")
            r = step(root, ft, peek=True)
            assert r[0] == "step: review" and r[3].endswith("task 02-b"), r
            os.remove(os.path.join(root, ".ai/.runs/" + ft + "/nits-done"))
            assert step(root, ft, peek=True)[0] == "step: review", "no list and no diff: git cannot tell"

    with tempfile.TemporaryDirectory() as two:  # one review for every project of the feature
        two = os.path.realpath(two)
        web, api, plain, f, _, api_start = three_projects(two, {"api/src/gone.js": "g\n"}, {"src/w.js": "new\n"})
        write(api, {"src/a.js": "api 2\n"})
        os.remove(os.path.join(api, "src/gone.js"))
        api_sha = commit(api, "task 02")

        # the files of every project, each under its name and relative to its own repository
        r = scope(web, "shop")
        assert "this project: web" in r and "changed lines: 4" in r, r  # 1 here, 3 there
        at = r.index(f"project: api · {api} · since its start {api_start[:8]} · 1 files · 3 changed lines")
        assert r[r.index("files:") + 1:at] == ["  src/w.js"] and r[at + 1:at + 3] == ["  deleted: src/gone.js", "  src/a.js"], r
        assert r[-1] == f"project: plain · {plain} · no git repository: read the files the map sections of its tasks name (03-c), and say so in the review", r

        # the approval holds for the commits it saw, in every project
        finding = lambda n, sev, repo, path: f"### F-{n} · {sev} · bug · broken\n" + (f"**Repo**: {repo}\n" if repo else "") + f"**File**: `{path}:1`\n\n"
        review = lambda *found: write(web, {f + "REVIEW.md": "---\nfeature: shop\nstatus: x\n---\n**Findings**: ?\n\n" + "".join(found)})
        review()
        assert verdict(web, "shop")[0].startswith("status: APPROVED")
        assert f'\nproject-heads: {{"api": "{api_sha}"}}\n' in read(os.path.join(web, f + "REVIEW.md"))
        assert step(web, "shop", peek=True)[0] == "step: close", step(web, "shop", peek=True)
        git(api, "switch", "-q", "main")
        assert facts(web, "shop")["move"][0] == "close", "the branch's commit counts, not what is checked out"
        git(api, "switch", "-q", "feature/shop")
        git(api, "commit", "-qm", "after the approval", "--allow-empty")
        assert step(web, "shop", peek=True)[0] == "step: review", "a commit there the review never saw"

        # a fix per project, then one review
        review(finding(1, "should-fix", "", "src/a.js"), finding(2, "must-fix", "api", "src/a.js"), finding(3, "nit", "", "src/w.js"), finding(4, "nit", "api", "src/a.js"))
        verdict(web, "shop")
        r = step(web, "shop", peek=True)
        assert r[:5] == ["step: fix", "model: sonnet", "effort: medium", "why: a must-fix is open", "open: F-1, F-2, F-3, F-4"], r
        assert "job: Fix the open review findings: F-1, F-3." in r and not any(l.startswith("repo: ") for l in r), r
        mark(web, "shop", ["F-1", "F-3"], "ADDRESSED")
        r = step(web, "shop", peek=True, home=web)
        assert r[2] == "effort: high" and f"repo: api · {api}" in r and "job: Fix the open review findings in api: F-2, F-4." in r, r
        assert any(l.startswith("launch: ") for l in r), "its fix runs as a session in that project"
        mark(web, "shop", ["F-2", "F-4"], "ADDRESSED")
        assert step(web, "shop", peek=True)[0] == "step: review"
        review(finding(1, "nit", "apj", "src/a.js"))
        verdict(web, "shop")
        assert step(web, "shop", peek=True)[:2] == ["step: stop", "why: finding F-1 is in apj, which is neither a listed project nor a folder on this "
                                                    "computer — list it with projects.py, or fix its **Repo** line"]

        # only nits: a light verification while no project changed beyond the files of their findings
        os.remove(os.path.join(web, f + "tasks/03-c.md"))  # a project without git cannot tell what changed
        write(web, {f + "projects.txt": f"api: feature/shop {api_start}\n",
                    f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n"})
        commit(web, "two tasks")
        shutil.rmtree(os.path.join(web, ".ai/.runs"), ignore_errors=True)
        review(finding(1, "nit", "api", "src/a.js"))
        assert verdict(web, "shop")[-1].startswith("nits only:")
        seen = git(api, "rev-parse", "HEAD").strip()
        write(api, {"src/a.js": "api 3\n"})
        commit(api, "fix")
        mark(web, "shop", ["F-1"], "ADDRESSED")
        assert step(web, "shop", peek=True)[0] == "step: verify", step(web, "shop", peek=True)
        r = scope(web, "shop")
        at = r.index(f"project: api · {api} · since the review's {seen[:8]} · 1 files · 2 changed lines")
        assert r[at + 1:] == ["  src/a.js"] and "  src/a.js" not in r[:at], r
        write(web, {"src/a.js": "the same path, this project's\n"})
        r = step(web, "shop", peek=True)
        assert r[0] == "step: review" and r[3].endswith("changed beyond the nits' files: src/a.js"), r
        git(web, "checkout", "--", "src/a.js")
        write(api, {"src/new.js": "n\n"})
        r = step(web, "shop", peek=True)
        assert r[0] == "step: review" and r[3].endswith("changed beyond the nits' files: api: src/new.js"), r
        os.remove(os.path.join(api, "src/new.js"))

        # a plan from before the starts: nothing says what changed there, the map does
        os.remove(os.path.join(web, f + "projects.txt"))
        write(web, {f + "REVIEW.md": "---\nfeature: shop\nstatus: x\n---\n"})
        r = scope(web, "shop")
        assert r[-1] == f"project: api · {api} · no start recorded: read the files the map sections of its tasks name (02-b), and say so in the review", r

    with tempfile.TemporaryDirectory() as top:  # a project that is another folder of the same repository
        top = os.path.realpath(top)
        web, api, f = os.path.join(top, "web"), os.path.join(top, "api"), ".ai/features/shop/"
        git(top, "init", "-qb", "main")
        write(top, {"web/.ai/projects.yml": "projects:\n  api:\n", "api/a.js": "a\n"})
        base = commit(top, "base")
        record(web, "api", api)
        write(top, {"web/" + f + "SPEC.md": f"---\nfeature: shop\nbase: {base}\n---\n", "web/" + f + "tasks/01-a.md": "**Repo**: api\n", "api/a.js": "b\n"})
        commit(top, "task 01")
        r = scope(web, "shop")
        assert r[-2:] == [f"project: api · {api} · since base {base[:8]} · 1 files · 2 changed lines", "  a.js"], r
        assert not any(l.startswith("changed outside") for l in r), r  # listed under its project: in the scope
        write(top, {"other.js": "x\n"})
        git(top, "add", "other.js")
        assert "changed outside this folder: 1 file(s) elsewhere in the repository, not in the scope" in scope(web, "shop")

    with tempfile.TemporaryDirectory() as two:  # in a terminal of the Herdr app: the neighbour's agent runs in a terminal of its own
        global PAUSE, LOOKS
        two = os.path.realpath(two)
        web, api, cfg, bin_ = (os.path.join(two, n) for n in ("web", "api", "cfg", "bin"))
        hc_state = os.path.join(two, "hc.json")
        write(two, {"web/.ai/features/track/SPEC.md": "---\nfeature: track\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n",
                    "api/.ai/.language": "en\n", "bin/claude": "#!/bin/sh\n", "bin/hc": FAKE_HC,
                    "cfg/projects/api/go-session.jsonl": '{"type":"permission-mode","permissionMode":"acceptEdits"}\n'})
        for b in ("claude", "hc"):
            os.chmod(os.path.join(bin_, b), 0o755)
        hc_set = lambda **kw: open(hc_state, "w").write(json.dumps(kw))
        hc_log = lambda: json.loads(read(hc_state))["log"]
        path_was, PAUSE, LOOKS = os.environ.get("PATH", ""), 0, 3
        os.environ.update(CLAUDE_CONFIG_DIR=cfg, CLAUDE_CODE_SESSION_ID="go-session", PATH=bin_ + os.pathsep + path_was, FAKE_HC=hc_state)
        assert step(web, "track", peek=True, home=api)[-1].startswith("launch: agent — this session's permission mode is acceptEdits"), "outside herdr: claude -p alone"
        os.environ["HC_TERMINAL_ID"] = "t1"
        assert step(web, "track", peek=True, home=api)[-1] == "launch: session", "in herdr any permission mode: the user answers its prompts there"
        out = step(web, "track", home=api)
        sid = next(l for l in out if l.startswith("launch: session ")).split()[-1]
        cmd = next(l for l in out if l.startswith("command: "))[9:]
        assert cmd == f"{shlex.quote(sys.executable)} {shlex.quote(os.path.abspath(__file__))} session {sid} --root {web} --feature track", cmd
        rec = read(os.path.join(web, ".ai/.runs/track/launched")).split()
        term = rec[-1]
        assert rec[5] == "acceptEdits" and re.fullmatch(r"sdd-plan-[0-9a-f]{6}", term), rec
        assert launched(web, "track")[sid][3:] == (".ai/.runs/track/plan.md", "acceptEdits", rec[6], term, "")
        run_md, brief_md = os.path.join(web, ".ai/.runs/track/plan.md"), os.path.join(web, ".ai/.runs/track/plan.brief")
        start = {"reason": "status", "status": "idle", "turn": 0}  # herdr-core's wait returns while the session starts
        hc_set(waits=[start, {"reason": "timeout", "turn": 0}, {"reason": "status", "status": "done", "turn": 1, "write": {run_md: "## Outcome\nplanned\n"}}])
        assert session(web, "track", sid) == ["session: done · .ai/.runs/track/plan.md"]
        log = hc_log()
        assert log[0][:8] == ["run", "--bg", "--json", "--no-notify", "--name", term, "--cwd", web], log[0]
        assert log[0][log[0].index("--") + 1:] == [os.path.join(bin_, "claude"), "--agent", "sdd:planner", "--model", "opus", "--effort", "high",
                                                     "--permission-mode", "acceptEdits", "--plugin-dir", PLUGIN, "--session-id", sid, read(brief_md)], log[0]
        assert [w for w in log if w[0] == "wait"] == [["wait", term, "--timeout", "1800", "--json"]] * 3 and log[-2:] == [["kill", term], ["rm", term]], log
        hc_set(waits=[{"reason": "status", "status": "blocked", "turn": 1}])
        blocked = session(web, "track", sid, again=True)  # its run file written, then a permission: not done
        assert blocked == [f"session: waits for you in herdr — a permission or a question on its screen; terminal {term}, under this session in the app",
                           f"then: {cmd} --wait"], blocked
        hc_set(statuses=["blocked", "blocked", "working"], waits=[{"reason": "status", "status": "working", "turn": 1},
                                                                  {"reason": "status", "status": "done", "turn": 1, "write": {run_md: "## Outcome\nafter it\n"}}])
        assert session(web, "track", sid, again=True) == ["session: done · .ai/.runs/track/plan.md"], "never done mid-turn"
        assert [w[0] for w in hc_log()][:5] == ["get", "get", "get", "wait", "wait"], "waiting again: held while the dialog it reported is open"
        os.remove(run_md)
        hc_set(waits=[{"reason": "status", "status": "blocked", "turn": 0}])
        assert "trusting the folder" in session(web, "track", sid, again=True)[0], "its first start: the folder's trust question"
        hc_set(waits=[{"reason": "exit", "exit_code": 0, "ended": True}])
        assert session(web, "track", sid, again=True) == [f"session: closed — its terminal {term} ended before .ai/.runs/track/plan.md was written"]
        hc_set(waits=[{"reason": "status", "status": "done", "turn": 1}] * (LOOKS + 1))
        assert session(web, "track", sid, again=True)[0].startswith("session: done · .ai/.runs/track/plan.md not written"), "stopped without it"
        hc_set(waits=[start, {"reason": "status", "status": "done", "turn": 1, "write": {run_md: "Needs you.\n>>> QUESTION\nQ1. Which? (Recommended) a\n"}}])
        assert session(web, "track", sid, again=True) == ["session: done · .ai/.runs/track/plan.md"]
        assert not any(w[0] == "kill" for w in hc_log()), "a question: the same session takes the answer"
        answer = shlex.quote(os.path.join(web, ".ai/.runs/track/answer.md"))
        assert pending(web, "track", sid, ".ai/.runs/track/plan.md")[1] == f'resume: {cmd} --answer "$(cat {answer} 2>/dev/null)"'
        assert session(web, "track", sid, "") == ["session: unknown — no answer to send: .ai/.runs/track/answer.md is empty"], "never an empty answer"
        write(web, {".ai/.runs/track/answer.md": "Answer: a\n"})
        assert answered(web, "track")[1].startswith("recorded: A-") and not os.path.exists(os.path.join(web, ".ai/.runs/track/answer.md"))
        hc_set(waits=[{"reason": "status", "status": "done", "turn": 2, "write": {run_md: "## Outcome\nanswered after the record\n"}}])
        assert session(web, "track", sid, "") == ["session: done · .ai/.runs/track/plan.md"], "answered before the resume: the answer kept aside"
        assert hc_log()[1] == ["send", term, "Answer: a"], hc_log()
        write(web, {".ai/.runs/track/plan.md": "Needs you.\n>>> QUESTION\nQ1. Which? (Recommended) a\n"})
        pending(web, "track", sid, ".ai/.runs/track/plan.md")
        assert not os.path.exists(os.path.join(web, ".ai/.runs/track/answered.md")), "a new question: the last answer never goes to it"
        assert session(web, "track", sid, "")[0].startswith("session: unknown — no answer to send"), "nor through the resume line"
        hc_set(status="")
        drop_terminals(web, "track", herdr(), ".ai/.runs/track/other.md")
        assert not [w for w in json.loads(read(hc_state)).get("log", []) if w[0] in ("kill", "rm")], "another run file's terminal stays"
        hc_set(status="")
        drop_terminals(web, "track", herdr(), ".ai/.runs/track/plan.md", keep="sdd-new")
        assert [w for w in hc_log() if w[0] in ("kill", "rm")] == [["kill", term], ["rm", term]], "an earlier session on the same run file: its terminal goes"
        hc_set(status="done", waits=[{"reason": "status", "status": "done", "turn": 1},  # its last turn, before the answer reached it
                                     {"reason": "status", "status": "done", "turn": 2, "write": {run_md: "## Outcome\nplanned with the answer\n"}}])
        assert session(web, "track", sid, "Answer: a") == ["session: done · .ai/.runs/track/plan.md"]
        log = hc_log()
        assert log[1] == ["send", term, "Answer: a"] and log[-2:] == [["kill", term], ["rm", term]], log
        hc_set(status="blocked")
        held = session(web, "track", sid, "Answer: a")
        assert held[0].startswith("session: waits for you in herdr") and held[1] == f"then: {cmd} --answer 'Answer: a' --wait", "never typed into a dialog"
        hc_set(statuses=["blocked", "done", "done"], waits=[{"reason": "status", "status": "done", "turn": 2, "write": {run_md: "## Outcome\nheld, then answered\n"}}])
        assert session(web, "track", sid, "Answer: a", again=True) == ["session: done · .ai/.runs/track/plan.md"]
        assert [w[0] for w in hc_log()][:4] == ["get", "get", "get", "send"], "sent again: held while the dialog is open, then typed in"
        hc_set(waits=[{"reason": "status", "status": "error", "turn": 2}])
        assert session(web, "track", sid, again=True)[0].startswith("session: waits for you in herdr — an error on its screen"), "an error ends the wait"
        hc_set(waits=[{"reason": "status", "status": "done", "turn": 3, "write": {run_md: "## Outcome\nbulleted\n"}}])
        session(web, "track", sid, "- a")
        assert hc_log()[1] == ["send", term, " - a"], "a bulleted answer never reads as a flag"
        os.remove(run_md)
        hc_set(waits=[{"reason": "status", "status": "idle", "turn": 0}] * (LOOKS * 10 + 1))
        assert session(web, "track", sid, again=True)[0].startswith("session: closed — its session never started"), "a start that never comes"
        hc_set(gone=True, waits=[{"reason": "status", "status": "done", "turn": 1, "write": {run_md: "## Outcome\nresumed\n"}}])
        assert session(web, "track", sid, "Answer: b") == ["session: done · .ai/.runs/track/plan.md"]
        again = hc_log()[1]  # its terminal ended with go's session: the same conversation, resumed in a new terminal
        new = launched(web, "track")[sid][6]
        assert new != term and again[again.index("--name") + 1] == new and again[-3:] == ["--resume", sid, "Answer: b"], again
        stamp_ = lambda m: f"2000-01-02T00:{m}:00.000Z"
        write(cfg, {f"projects/web/{sid}.jsonl": "\n".join(json.dumps(x) for x in (
            {"type": "user", "timestamp": stamp_("00"), "message": {"content": "Plugin: /p"}},
            {"type": "assistant", "timestamp": stamp_("05"), "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Write", "input": {"file_path": "/x/plan.md"}}]}})) + "\n"})
        clock = datetime.datetime(2000, 1, 2, 0, 20, tzinfo=datetime.timezone.utc)
        hc_set(status="blocked")
        assert f"  waits for you in herdr: a permission or a question on its screen (terminal {new})" in pulse(web, "track", clock), pulse(web, "track", clock)
        hc_set(gone=True)
        os.makedirs(os.path.join(cfg, "projects/api/go-session"))  # go's own transcript folder: "none" is known, not "unknown"
        assert pulse(web, "track", clock)[0] == "agents running: none", pulse(web, "track", clock)
        for k in ("HC_TERMINAL_ID", "FAKE_HC", "CLAUDE_CONFIG_DIR"):
            os.environ.pop(k)
        os.environ["PATH"], PAUSE, LOOKS = path_was, 1.0, 60

    with tempfile.TemporaryDirectory() as two:  # the close across projects: records, their commits, no path of this computer
        two = os.path.realpath(two)
        web, api, plain, f, _, api_start = three_projects(
            two, {"api/.ai/.language": "it\n", "api/.ai/memory/api.md": "# Api\n"}, {".ai/.gitignore": "projects.local.yml\n.current-feature\n"})
        rec = f + "RECORD.md"
        write(api, {"src/a.js": "api 2\n"})
        commit(api, "task 02")
        write(web, {f + "REVIEW.md": "---\nfeature: shop\nstatus: x\n---\n**Findings**: ?\n"})
        verdict(web, "shop")
        closing = step(web, "shop", peek=True)
        assert closing[0] == "step: close", closing
        assert f"record: api · {api}/{rec} · language it" in closing and f"record: plain · {plain}/{rec} · language en" in closing, closing

        completed = lambda: frontmatter(read(os.path.join(web, f + "SPEC.md")))["completed"]
        tip = lambda p: git(p, "rev-parse", "HEAD").strip()
        assert "no record for api" in refused(lambda: handover(web, "shop"))
        write(plain, {rec: "plain part\n"})
        write(api, {rec: "api part\nsee ../web-admin and ../api-gateway\n\n## Local changes\n", "notes.txt": "the user's\n",
                    ".ai/memory/api.md": f"# Api\n\n## Gotchas\n\n- **x**: run it in {web}/src\n"})
        git(api, "add", "notes.txt")
        # a path of an involved project in what would be committed stops it, naming file and line, before anything is written
        write(web, {f + "tasks/01-a.md": task() + "see ../api/src/a.js\n"})
        said = refused(lambda: close(web, "shop"))
        assert f"web: {f}tasks/01-a.md:5" in said and "api: .ai/memory/api.md:5" in said and "RECORD" not in said, said
        assert completed() == "false" and tip(api) != api_start and git(api, "log", "-1", "--format=%s").strip() == "task 02"
        write(web, {f + "tasks/01-a.md": task()})
        write(api, {".ai/memory/api.md": "# Api\n\n## Gotchas\n\n- **x**: run it in web, src\n"})
        # a path already in the last commit of a file the feature did not write does not stop it
        write(web, {".ai/BACKLOG.md": f"### B-1 · open\n**What**: look at {api}\n"})
        git(web, "add", ".ai/BACKLOG.md")
        git(web, "commit", "-qm", "an older item", "--", ".ai/BACKLOG.md")
        verdict(web, "shop")

        said = handover(web, "shop")[0]
        sha = git(api, "rev-parse", "--short", "HEAD").strip()
        assert f"record: api · committed {sha} on feature/shop" in said, said
        assert f"integrate: api · {api} · branch feature/shop · base main" in said, said
        assert "record: plain · written, no commit: not a git repository" in said and not any("integrate: plain" in l for l in said), said
        assert sorted(git(api, "show", "--name-only", "--format=", "HEAD").split()) == [rec, ".ai/memory/api.md"], "the flow's files alone"
        assert git(api, "diff", "--cached", "--name-only").split() == ["notes.txt"], "the user's staged file stays out"
        assert step(web, "shop", peek=True)[0] == "step: close", "its own commit is not one the review never saw"

        # a close killed mid-commit: its marks are written and the last commit holds none, so every project is still handed over
        kept = {n: read(os.path.join(web, f + n)) for n in ("SPEC.md", "projects.txt")}
        write(web, {f + "SPEC.md": kept["SPEC.md"].replace("completed: false", "completed: true"),
                    f + "projects.txt": f"api: feature/shop {api_start} done\nplain: - done\n"})
        cut = step(web, "shop", peek=True)
        assert cut[0] == "step: close" and any(l.startswith("record: api · ") for l in cut), cut
        assert any(l.startswith("integrate: api · ") for l in handover(web, "shop")[0])
        write(web, {f + n: text for n, text in kept.items()})
        assert handover(web, "shop")[0][0] == f"record: api · already committed on feature/shop", handover(web, "shop")[0]

        lock = os.path.join(web, ".git/index.lock")  # the starting project's commit fails: it stays open, the others done
        open(lock, "w").close()
        refused(lambda: close(web, "shop"))
        os.remove(lock)
        assert completed() == "false" and read(os.path.join(web, f + "projects.txt")) == f"api: feature/shop {api_start}\nplain: -\n"
        assert step(web, "shop", peek=True)[0] == "step: close", step(web, "shop", peek=True)
        assert memory_changes(web, "shop")[-3:] == ["project: api", ".ai/memory/api.md", "+ - **x**: run it in web, src"], memory_changes(web, "shop")
        assert close(web, "shop").splitlines()[-1] == git(web, "rev-parse", "--short", "HEAD").strip()
        assert read(os.path.join(web, f + "projects.txt")) == f"api: feature/shop {api_start} done\nplain: - done\n"
        assert step(web, "shop", peek=True)[0] == "step: done"

        # reopened: a new branch there, the starting commit kept; the merged and deleted one is not asked for
        git(api, "reset", "-q")
        os.remove(os.path.join(api, "notes.txt"))
        git(api, "switch", "-q", "main")
        git(api, "merge", "-q", "feature/shop")
        assert "name a new one" in refused(lambda: take_branch(web, "shop", "api", "feature/shop"))
        git(api, "branch", "-qd", "feature/shop")
        write(web, {f + "SPEC.md": read(os.path.join(web, f + "SPEC.md")).replace("completed: true", "completed: false")})
        commit(web, "reopened")
        verdict(web, "shop")
        git(api, "commit", "-qm", "someone else's", "--allow-empty")
        assert step(web, "shop", peek=True) == ["step: close", "why: the review approved every task"], "a concluded project is nobody's to watch"
        assert handover(web, "shop") == ([], []), "nothing built there since: no record to rewrite"
        write(web, {f + "tasks/04-d.md": task("api"), f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n03-c: DONE\n04-d: TODO\n",
                    f + "SPEC.md": read(os.path.join(web, f + "SPEC.md")).replace("completed: true", "completed: false")})
        r = step(web, "shop", peek=True)
        assert r[:2] == ["step: branch", "why: task 04-d lives in api, where the feature has no branch yet"], r
        said = take_branch(web, "shop", "api", "fix/shop")
        assert said[0].endswith(f"from {api_start[:8]}"), said
        assert read(os.path.join(web, f + "projects.txt")) == f"api: fix/shop {api_start}\nplain: - done\n", "one line per project"
        assert step(web, "shop", peek=True)[0] == "step: dev 04-d", step(web, "shop", peek=True)

        # closed again: the record is rewritten, the lines of the changes made there stay
        write(api, {rec: "api part\n\n## Local changes\n\n- page size: local-paging\n"})
        commit(api, "a local change")
        write(web, {f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n03-c: DONE\n04-d: DONE\n"})
        commit(web, "task 04")
        verdict(web, "shop")
        write(api, {rec: "api part, again\n\n## Local changes\n"})
        assert "- page size: local-paging" in refused(lambda: handover(web, "shop"))
        write(api, {rec: "api part, again\n\n## Local changes\n\n- page size: local-paging\n"})
        said = handover(web, "shop")[0]
        assert said[0].startswith("record: api · committed ") and not any("plain" in l for l in said), "nothing new in plain: " + str(said)

        # `.ai/` ignored there: written, kept on this computer, and said so; another folder of this repository: in the close's commit
        git(api, "rm", "-rq", "--cached", ".ai")
        write(api, {".gitignore": ".ai/\n"})
        commit(api, "ignore .ai")
        verdict(web, "shop")
        write(api, {rec: "local only\n\n## Local changes\n\n- page size: local-paging\n"})
        said = handover(web, "shop")[0]
        assert "record: api · .ai/ is ignored by git there: the record and memory stay on this computer" in said, said
        write(web, {".ai/projects.yml": "projects:\n  api:\n  plain:\n  admin:\n", "admin/x.js": "x\n",
                    f + "tasks/05-e.md": task("admin"), f + "progress.txt": "# Task Progress - shop\n\n01-a: DONE\n02-b: DONE\n03-c: DONE\n04-d: DONE\n05-e: DONE\n"})
        record(web, "admin", os.path.join(web, "admin"))
        commit(web, "task 05")
        verdict(web, "shop")
        write(web, {"admin/" + rec: "admin part\n"})
        assert "record: admin · goes in this project's close commit" in handover(web, "shop")[0]
        close(web, "shop")
        assert "admin/" + rec in git(web, "show", "--name-only", "--format=", "HEAD").split(), "committed with the close"

        # an answer of the user naming a folder is kept with the project's name instead
        runs = os.path.join(web, ".ai/.runs/shop")
        write(web, {".ai/.runs/shop/dev-01.md": f">>> QUESTION\nThe call in {api}/src/a.js or the page in {web}?\n"})
        pending(web, "shop", "agent-1", ".ai/.runs/shop/dev-01.md")
        write(web, {".ai/.runs/shop/answer.md": "The one in ../api, not ../api-gateway\n"})
        answered(web, "shop")
        log = read(os.path.join(web, f + "ANSWERS.md"))
        assert "The call in api/src/a.js or the page in web?" in log and "The one in api, not ../api-gateway" in log, log

    with tempfile.TemporaryDirectory() as two:  # a commit that lands in another project while a record's hook runs
        two = os.path.realpath(two)
        web, api, plain, f, _, _ = three_projects(two)
        git(plain, "init", "-qb", "main")
        commit(plain, "base")
        write(api, {"src/a.js": "api 2\n"})
        commit(api, "task 02")
        write(web, {f + "REVIEW.md": "---\nfeature: shop\nstatus: x\n---\n**Findings**: ?\n"})
        verdict(web, "shop")
        for p in (api, plain):
            write(p, {f + "RECORD.md": "part\n"})
        write(api, {".git/hx/pre-commit": "#!/bin/sh\nunset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE\n"
                                          f"git -C {shlex.quote(plain)} commit -qm meanwhile --allow-empty\n"})
        os.chmod(os.path.join(api, ".git/hx/pre-commit"), 0o755)
        git(api, "config", "core.hooksPath", ".git/hx")
        handover(web, "shop")
        assert step(web, "shop", peek=True)[0] == "step: review", "the commit the review never saw"

    with tempfile.TemporaryDirectory() as two:  # a record: where it comes from, the spec reopened there, the changes made here
        two = os.path.realpath(two)
        web, api = (os.path.join(two, n) for n in ("web", "api"))
        f, rec = ".ai/features/shop/", ".ai/features/shop/RECORD.md"
        spec = lambda done: f"---\nfeature: shop\nstatus: approved\ncompleted: {done}\n---\n- REQ-1: x\n"
        write(two, {"web/" + f + "SPEC.md": spec("true"), "web/src/a.js": "a\n",
                    "web/.ai/.gitignore": "projects.local.yml\n.current-feature\n", "api/.ai/.gitignore": "projects.local.yml\n.current-feature\n",
                    "api/" + rec: "---\nfeature: shop\nfrom: web\nfrom-repo: acme/web\n---\n\n# Shop\n\n## Local changes\n"})
        for p in (web, api):
            git(p, "init", "-qb", "main")
            git(p, "remote", "add", "origin", f"git@github.com:acme/{os.path.basename(p)}.git")
            commit(p, "base")
        r = step(api, "shop")
        assert r == ["step: record", "why: this project's part of a feature specified in web", f"from: web · {web} · closed"], r
        assert step(api, "shop", reported=True) == r + ["reported: ignored — a record's spec is in another project"]
        assert not os.path.exists(os.path.join(api, ".ai/.runs")) and not git(api, "status", "--porcelain").strip(), "no agent, nothing written"
        write(web, {f + "SPEC.md": spec("false")})
        assert step(api, "shop", peek=True)[-1] == f"from: web · {web} · open", "reopened: go carries on there"
        os.remove(os.path.join(web, f + "SPEC.md"))
        assert step(api, "shop", peek=True)[-1] == f"from: web · {web} · no spec on the branch checked out there"
        os.makedirs(os.path.join(two, "away"))
        os.rename(web, os.path.join(two, "away", "web"))
        assert step(api, "shop", peek=True)[-1] == "from: web · not found on this computer"
        os.rename(os.path.join(two, "away", "web"), web)
        git(web, "checkout", "-q", "--", ".")

        # the spec reopened from the other project's session: never a branch over the user's changes there
        write(web, {"src/a.js": "mine\n"})
        assert "uncommitted changes" in refused(lambda: take_branch(web, "shop", ".", "feat/shop-2"))
        assert read(os.path.join(web, "src/a.js")) == "mine\n" and checked_out(web) == "main", "nothing moved"
        commit(web, "mine")
        assert "not a name for a new branch" in refused(lambda: take_branch(web, "shop", ".", "main"))
        assert take_branch(web, "shop", ".", "feat/shop-2") == ["branch: feat/shop-2 created in this project"]
        assert checked_out(web) == "feat/shop-2" and not git(web, "status", "--porcelain").strip(), "nothing recorded"
        assert take_branch(web, "shop", ".", "feat/shop-2") == ["branch: feat/shop-2 already checked out"]
        git(web, "switch", "-q", "main")
        assert "not a name for a new branch" in refused(lambda: take_branch(web, "shop", ".", "feat/shop-2")), "taken: another name"

        # a local change: a feature of its own here; its close adds one line to the record, and only there
        g = ".ai/features/paging/"
        base = git(api, "rev-parse", "HEAD").strip()
        write(api, {g + "SPEC.md": f"---\nfeature: paging\nstatus: approved\nbase: {base}\nrecord: shop, nope\ncompleted: false\n---\n\n# Page size\n",
                    g + "progress.txt": "# Task Progress - paging\n\n01-a: DONE\n", g + "tasks/01-a.md": "# Task 01\n"})
        commit(api, "task 01")
        write(api, {g + "REVIEW.md": "---\nfeature: paging\nstatus: x\n---\n**Findings**: ?\n"})
        verdict(api, "paging")
        web_head, before = git(web, "rev-parse", "HEAD"), read(os.path.join(api, rec))
        lock = os.path.join(api, ".git/index.lock")
        open(lock, "w").close()
        refused(lambda: close(api, "paging"))
        os.remove(lock)
        assert read(os.path.join(api, rec)) == before, "a failed commit leaves the record as it was"
        said = close(api, "paging").splitlines()
        line = f"- paging ({datetime.date.today()}): Page size"
        assert said[:2] == ["record: shop · line added", "record: nope · no RECORD.md on this branch: no line added"], said
        assert read(os.path.join(api, rec)).endswith(f"## Local changes\n\n{line}\n"), read(os.path.join(api, rec))
        assert rec in git(api, "show", "--name-only", "--format=", "HEAD").split() and not git(api, "status", "--porcelain").strip()
        assert git(web, "rev-parse", "HEAD") == web_head and not git(web, "status", "--porcelain").strip(), "the origin is not touched"
        write(api, {g + "SPEC.md": read(os.path.join(api, g + "SPEC.md")).replace("completed: true", "completed: false")})
        commit(api, "reopened")
        verdict(api, "paging")
        close(api, "paging")
        assert read(os.path.join(api, rec)).count("- paging (") == 1, "cited once"

    print("selftest ok")
    return 0


FAKE_HC = '''#!/usr/bin/env python3
import json, os, sys
path = os.environ["FAKE_HC"]
st = json.load(open(path))
st.setdefault("log", []).append(sys.argv[1:])
cmd, out, code = sys.argv[1], {}, 0
if cmd == "run":
    out = {"address": "t9", "name": sys.argv[sys.argv.index("--name") + 1]}
elif cmd == "get":
    code = 3 if st.get("gone") else 0
    now = st["statuses"].pop(0) if st.get("statuses") else st.get("status", "done")
    out = {} if code else {"state": "live", "status": {"state": now}}
elif cmd == "send":
    code = 9 if st.get("status") == "blocked" else 0
    out = {} if code else {"started": True}
elif cmd == "wait":
    item = st["waits"].pop(0) if st.get("waits") else {"reason": "exit", "exit_code": 0, "ended": True}
    for name, text in item.pop("write", {}).items():
        open(name, "w").write(text)
    out = item
json.dump(st, open(path, "w"))
print(json.dumps(out))
sys.exit(code)
'''


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
