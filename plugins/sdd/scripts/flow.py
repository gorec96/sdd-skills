#!/usr/bin/env python3
"""The mechanical steps of /sdd:go and its phase agents, done by code instead of prose.

    flow.py step     [--root DIR] [--feature NAME] [--continue]
    flow.py scope    [--root DIR] [--feature NAME] [--full]
    flow.py verdict  [--root DIR] [--feature NAME]
    flow.py next     [TASK] [--root DIR] [--feature NAME]
    flow.py set      TASK TODO|IN_PROGRESS|DONE [--root DIR] [--feature NAME]
    flow.py findings [--root DIR] [--feature NAME]
    flow.py address  F-N... [--root DIR] [--feature NAME]
    flow.py dispute  F-N REASON... [--root DIR] [--feature NAME]
    flow.py close    [PATH...] [--root DIR] [--feature NAME]
    flow.py memory   [--root DIR] [--feature NAME]
    flow.py pulse    [--root DIR] [--feature NAME]
    flow.py --selftest

step     /sdd:go's next move, read from disk: spec, plan, dev TASK, fix, review, ask-continue, close or done,
         with the model and effort the phase agent runs on (high on Opus, medium on Sonnet) and how many reviews in a
         row did not approve; it creates .ai/.runs/{feature}/ (git-ignored) for the agents' messages. Fix comes before any TODO task, and before a review when findings are open; three reviews in a
         row without APPROVED make it ask-continue, until --continue records the user's go-ahead. A fix prints an
         `open:` line, the findings left to fix: the same line on two fix steps in a row means the pass between them
         fixed nothing, and go stops there. Its `timer:` line is how often go writes where things stand while an
         agent works: the minutes in .ai/.pulse (missing or unreadable: 10; over 30: 30; 0: off, the agents run in the foreground).
         On `done`, a `contract:` line when the hub's umbrella moved past the version the feature was built on — its own
         `umbrella-version`, or its epic's (`— through epic NAME`): go asks whether to reopen it. state.py's test, not a copy.
         A REVIEW.md finding heading the parser cannot read (`### F-1 · Must-fix`, `### F1`, `#### F-1`) exits 1 with
         `step: stop` and the headings, before any write: go reports it instead of reviewing or closing.
scope    the review's file list: on a DRAFT REVIEW.md the delta since its `head:` (plus the
         files of [ADDRESSED] findings and the tasks finished since), otherwise the diff since the
         SPEC's `base:` (branch diff when absent), then the feature-window commits when that diff is
         empty or over 150 files. A `base:` or `head:` that is not a 7-40 character hex hash is named "not a
         commit" and never reaches git; `changed lines: unknown (git failed)` when git cannot count them.
         Everything under .ai/ and every path gone from disk is dropped. Paths are
         relative to the project folder; when it sits below the repository's top, what changed elsewhere in the
         repository is counted on a `changed outside this folder` line and left out.
         Read-only. Judgement stays with the skill: a list dominated by unrelated work, and the
         non-git fallbacks of references/reviewer/scope-cascade.md.
verdict  after REVIEW.md is written: counts the open findings, sets `status:`, `reviewed:`, `head:`
         and the `**Findings**:` line, and on APPROVED with every task DONE flips SPEC.md to
         `completed: true`; any other status reopens a completed feature. A rerun on the REVIEW.md it wrote, at the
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
close    commits the closing REVIEW.md, SPEC.md's `completed: true`, the memory the review wrote, the backlog
         items the user picked and each PATH given (the set-up files `memory.py init` reported), with `-m MSG` as
         its message (default `chore({feature}): close after approved review`); prints the short sha, or nothing to commit. Then it
         deletes the agents' closing messages (.ai/.runs/{feature}/): the feature is closed. A `git add` or
         `git commit` that fails (a pre-commit hook, a merge in progress, a lock) exits 1 with git's message and
         deletes nothing: `step` keeps saying close; so does a `git status` that fails in a repository (a corrupt
         index, dubious ownership, a timeout). Outside a repository it closes with nothing to commit. The commit has
         no time limit, a hook may run the whole suite.
memory   the project-memory lines (`.ai/memory/*.md`, the derived MEMORY.md left out) added (`+`) or removed (`-`) since
         the SPEC's `base:`, per area file, new untracked files included: what the feature puts into every later
         session, for go's closing report. Read-only; run it before close. A memory git does not track (an ignored
         `.ai/`) or a `base:` git cannot resolve prints one line saying so.
pulse    where things stand while an agent works, for go to answer "a che punto siamo?": one line per agent still
         running in this session and the feature's (who, since when, tool calls), then what it waits on — every call
         without a result yet, the oldest with its minutes: a call waiting for long is a stall — or how long ago its
         last line was; then the tasks done, the last commit and step's `timer:` line. From Claude Code's transcripts; of a call only its
         tool name, file name or, for Bash and Agent, description is printed, never its input. Read-only, writes nothing; works without
         a feature folder (an audit before its SPEC, a maintenance agent). An agent waiting for the agents it
         launched is said so, not counted as a waiting call. A run cut short (the session killed) is never
         marked finished: it stays listed, its wait growing, for 12 hours.

--root is the project ({ROOT} in hub mode; default: cwd), --feature defaults to .ai/.current-feature. A feature name
that is not lowercase kebab-case with at most one category prefix (backend/user-auth) exits 1 before anything is read.
Parsing is state.py's, so /sdd:status and the reviewer count the same findings.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../skills/status/scripts"))
from state import contract, disputed, facts, frontmatter, open_findings, owes_spec, progress_counts, read, unreadable_findings  # noqa: E402

MAX_FILES = 150
SHA = re.compile(r"[0-9a-f]{7,40}")  # base: and head: reach git only in this shape: never an option, never a revision expression
FEATURE = re.compile(r"[a-z0-9][a-z0-9-]*(/[a-z0-9][a-z0-9-]*)?")  # a folder under .ai/features: never `..`, never absolute
OPUS, SONNET = "opus", "sonnet"
EFFORT = {OPUS: "high", SONNET: "medium"}  # ponytail: effort follows the model; xhigh only once an eval measures a gain


def launch(model):
    return [f"model: {model}", f"effort: {EFFORT[model]}"]


def runs_dir(root, feature, create=False):
    """The agents' closing messages and the review verdicts of a feature: kept until the close, never committed."""
    d = os.path.join(root, ".ai/.runs", feature)
    if create:
        os.makedirs(d, exist_ok=True)
        ignore = os.path.join(root, ".ai/.runs/.gitignore")
        if not os.path.exists(ignore):
            with open(ignore, "w", encoding="utf-8") as f:
                f.write("*\n")  # ignores the whole folder, itself included: no project file to edit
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


def git(root, *args):
    try:  # no stdin and a timeout: a credential or signing prompt fails instead of hanging the loop
        # quotePath off and UTF-8: git otherwise prints `città.js` as "citt\303\240.js", a path no file has
        r = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", *args], capture_output=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL, timeout=60)
    except subprocess.TimeoutExpired:
        return None
    return r.stdout if r.returncode == 0 else None


def lines(out):
    return [l for l in (out or "").splitlines() if l.strip()]


def diff_files(root, anchor):
    """Files changed since `anchor`, working tree included: git diff misses new files nobody added yet."""
    out = git(root, "diff", "--name-only", "--relative", "--diff-filter=d", anchor)  # --relative: root may sit below the repository's top
    return None if out is None else lines(out) + lines(git(root, "ls-files", "--others", "--exclude-standard"))


RECIPE = ".claude/skills/verify"  # the live check's run recipe: the review's own file, never the feature's code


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


def outside(root, anchor):
    """How many files changed since `anchor` outside the project folder, when it sits below the repository's top
    (a monorepo app, a hub in one repository): they are never in the scope, so the count has to be said."""
    if not (git(root, "rev-parse", "--show-prefix") or "").strip():
        return 0
    return len(lines(git(root, "diff", "--name-only", anchor))) - len(lines(git(root, "diff", "--name-only", "--relative", anchor)))


def addressed_files(review):
    """Paths in the **File** line of every [ADDRESSED] or [DISPUTED] finding."""
    out, on = [], False
    for line in (review or "").splitlines():
        if line.startswith("### "):
            on = line.startswith("### F-") and ("[ADDRESSED]" in line or "[DISPUTED]" in line)
        elif on and line.startswith("**File**:"):
            out += [p.split(":")[0] for p in re.findall(r"`([^`]+)`", line) if not p.startswith(":")]  # `:117` is a line of the path before it
    return out


def satellites(d):
    tasks = os.path.join(d, "tasks")
    out = []
    for name in sorted(os.listdir(tasks)) if os.path.isdir(tasks) else []:
        m = re.search(r"^\*\*Repo\*\*:\s*`?([^`\s]+)", read(os.path.join(tasks, name)) or "", re.M)
        if m:
            out.append(f"{name[:-3]} ({m.group(1)})")
    return out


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
        if (kept or satellites(d)) and len(kept) <= MAX_FILES:  # a satellite-only feature has an empty local diff
            return out + report(root, label, kept, ai, gone, anchor, d)
        out.append(f"primary rejected: {label} has {len(kept)} files" + (" (over 150)" if kept else " after the filter"))

    since = lines(git(root, "log", "--diff-filter=A", "--format=%H", "-1", "--", f".ai/features/{feature}/SPEC.md"))
    if since:
        kept, ai, gone = keep(root, lines(git(root, "log", "--name-only", "--relative", "--pretty=format:", f"{since[0]}..HEAD")))
        if kept and len(kept) <= MAX_FILES:
            return out + report(root, "feature-window commits (fallback A)", kept, ai, gone, since[0], d)
        out.append(f"fallback A rejected: feature-window commits have {len(kept)} files" + (" (over 150)" if kept else ""))
    return out + ["source: none from git — continue the cascade at fallback B (references/scope-cascade.md)"]


def delta(root, d, review, head):
    kept, ai, gone = keep(root, diff_files(root, head) or [])
    fixed = [p for p in addressed_files(review) if p not in kept and os.path.exists(os.path.join(root, p))]
    prog = os.path.relpath(os.path.join(d, "progress.txt"), root)
    if git(root, "ls-files", "--error-unmatch", prog) is None:
        done = "progress.txt not tracked by git: check every DONE task"
    else:
        added = re.findall(r"^\+([\w./-]+):\s*DONE\b", git(root, "diff", head, "--", prog) or "", re.M)
        done = ", ".join(added) or "none"
    n_addr = sum(1 for l in (review or "").splitlines() if l.startswith("### F-") and "[ADDRESSED]" in l)
    n_disp = len(disputed(review))
    head_lines = [f"addressed findings: {n_addr}" + (f", disputed: {n_disp}" if n_disp else "")
                  + (f" (their unchanged files added: {', '.join(fixed)})" if fixed else ""),
                  f"tasks finished since: {done}"]
    return report(root, f"delta since review head {head[:8]}", sorted(set(kept + fixed)), ai, gone, head, d, head_lines)


def report(root, label, kept, ai, gone, anchor, d, extra=()):
    n = changed_lines(root, anchor)
    out = [f"source: {label}", *extra,
           f"kept: {len(kept)} files · excluded: {ai} under .ai/" + (f", {gone} gone from disk" if gone else ""),
           f"changed lines: {'unknown (git failed)' if n is None else n}"]
    dl = deleted_files(root, anchor)
    if dl:
        out.append(f"deleted: {', '.join(dl)}")
    n = outside(root, anchor)
    if n:
        out.append(f"changed outside this folder: {n} file(s) elsewhere in the repository, not in the scope")
    sat = satellites(d)
    if sat:
        out.append(f"satellite tasks (add their repo per _shared/satellite-repos.md): {', '.join(sat)}")
    return out + ["files:"] + [f"  {p}" for p in kept]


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
    text = set_keys(review, [("status", status), ("reviewed", datetime.date.today().isoformat()), ("head", head)])
    counts = f"{by['must-fix']} must-fix · {by['should-fix']} should-fix · {by['nit']} nit"
    text = re.sub(r"^\*\*Findings\*\*:[^\n]*", f"**Findings**: {counts}", text, count=1, flags=re.M)
    write(path, text)
    out = [f"status: {status} · {counts} open"]
    # The same REVIEW.md at the same commit is the review already counted, not one more in the streak.
    seen = os.path.join(runs_dir(root, feature, create=True), "last-verdict")
    again = read(seen) == f"{head} {digest(review)}"
    with open(seen, "w", encoding="utf-8") as f:
        f.write(f"{head} {digest(text)}")
    if not again:
        with open(os.path.join(runs_dir(root, feature), "verdicts"), "a", encoding="utf-8") as f:
            f.write(status + "\n")
    if status != "APPROVED":
        return reopen(d) + out  # a closed feature with open findings is not done
    p, _ = progress_counts(read(os.path.join(d, "progress.txt")))
    left = p["TODO"] + p["IN_PROGRESS"]
    spec_path = os.path.join(d, "SPEC.md")
    spec = read(spec_path) or ""
    if left or not p["DONE"]:
        return out + [f"feature stays open: {left} task(s) not DONE"]
    if frontmatter(spec).get("completed") == "true":
        return out + ["feature already closed (completed: true)"]
    write(spec_path, set_keys(spec, [("completed", "true")], after="status"))
    return out + ["feature closed: SPEC.md completed: true"]


def progress_lines(d):
    return re.findall(r"^([\w./-]+):\s*(TODO|IN_PROGRESS|DONE)\b", read(os.path.join(d, "progress.txt")) or "", re.M)


def match(slugs, want):
    """Task by 2-digit number, slug, or full name."""
    want = want.zfill(2) if want.isdigit() else want
    return [s for s in slugs if s == want or s.split("-", 1)[0] == want or s.split("-", 1)[-1] == want]


def depends_on(d, slug, slugs):
    m = re.search(r"^## Depends on\s*\n(.*?)(?=^## |\Z)", read(os.path.join(d, "tasks", slug + ".md")) or "", re.M | re.S)
    # Only what a line opens with, before its reason: `- Task 01 (Task 05 reuses this parser)` depends on 01 alone,
    # `Task 02 (drafts), Task 03 (fields) — they add the strings` on both, a line of prose on nothing.
    text = re.sub(r"\([^)]*\)", "", m.group(1) if m else "")
    refs = " ".join(re.split(r" — | – | - |: |\. ", l, 1)[0] for l in (x.lstrip(" -*`[") for x in text.splitlines())
                    if re.match(r"Task \d|\d{2}-", l))
    nums = re.findall(r"\bTask (\d+)|(?<![\d-])\b(\d{2})-[\w-]+", refs)
    return [s for n in nums for s in match(slugs, (n[0] or n[1]).zfill(2)) if s != slug]


def next_task(root, feature, want=None):
    d = os.path.join(root, ".ai/features", feature)
    prog = progress_lines(d)
    status = dict(prog)
    slugs = [s for s, _ in prog]
    tasks = os.path.join(d, "tasks")
    files = sorted(x[:-3] for x in os.listdir(tasks) if x.endswith(".md")) if os.path.isdir(tasks) else []
    only_files, only_prog = sorted(set(files) - set(slugs)), sorted(set(slugs) - set(files))
    if only_files or only_prog:
        return [f"incoherent: task files without a progress line: {', '.join(only_files) or 'none'}; "
                f"progress lines without a task file: {', '.join(only_prog) or 'none'}"]
    if not slugs:
        return ["none: no task in progress.txt"]
    if want:
        found = match(slugs, want)
        if len(found) != 1:
            return [f"no single task matches '{want}'" + (f": {', '.join(found)}" if found else "")]
        pick = found[0]
    else:
        busy = [s for s in slugs if status[s] == "IN_PROGRESS"]
        if busy:
            return [f"in progress: {', '.join(busy)}"]
        todo = [s for s in slugs if status[s] == "TODO"]
        if not todo:
            return ["none: no TODO task left"]
        pick = todo[0]
    waiting = [f"{s} ({status[s]})" for s in depends_on(d, pick, slugs) if status[s] != "DONE"]
    if waiting:
        return [f"blocked: {pick} depends on {', '.join(waiting)}"]
    return [f"next: {pick} ({status[pick]}) · tasks/{pick}.md"]


RISK = re.compile(r"^(?:- )?\*\*Risk:?\*\*:?[ \t]*(high|low)\b", re.M | re.I)  # `**Risk**: high — …` or `**Risk:** low`, never prose


def task_model(d, slug):
    """Opus for a task whose map section the planner marked `**Risk**: high`, Sonnet for `low`. A section without
    the line (a plan older than the marker, a planner that forgot it) is read the careful way: any `Watch out for`
    → Opus. A low-risk task keeps its `Watch out for` block and still runs on Sonnet."""
    arch = read(os.path.join(d, "ARCHITECTURE.md")) or ""
    num = slug.split("-", 1)[0]
    m = re.search(rf"^### Task {num}\b.*?(?=^### Task |^## |\Z)", arch, re.M | re.S)
    risk = RISK.search(m.group(0)) if m else None
    if risk:
        return (OPUS, "marked high-risk in its technical map") if risk.group(1).lower() == "high" else (SONNET, "marked low-risk in its technical map")
    return (OPUS, "Watch out for in its technical map, no Risk line") if m and "Watch out for" in m.group(0) else (SONNET, "no risk flagged")


def step(root, feature, cont=False):
    d = os.path.join(root, ".ai/features", feature)
    spec = read(os.path.join(d, "SPEC.md"))
    fm = frontmatter(spec or "")
    if spec is None or owes_spec(fm):  # state.py's test: a closed SPEC stays closed whatever its status
        return ["step: spec", "why: no approved SPEC.md"]
    review = read(os.path.join(d, "REVIEW.md"))
    refuse_unreadable(review, "step: stop\nwhy: ")  # before any write, any review or close
    if cont:
        with open(os.path.join(runs_dir(root, feature, create=True), "verdicts"), "a", encoding="utf-8") as f:
            f.write("continue\n")
    if fm.get("completed") == "true":
        if os.path.isdir(runs_dir(root, feature)):
            return ["step: close", "why: the review closed the feature (completed: true)"]
        moved = contract(root, facts(root, feature))  # state.py's test: closed on a contract the hub has revised since
        return ["step: done", "why: closed"] + ([f"contract: {moved[0]}" + (f" — through epic {moved[1]}" if moved[1] else "")] if moved else [])
    runs_dir(root, feature, create=True)  # every move from here on launches an agent that writes its message there
    record_session(root, feature)
    n = streak(root, feature)
    tail = [timer(root), f"reviews not approved in a row: {n}"]
    if n >= 3:
        return ["step: ask-continue", f"why: {n} reviews in a row did not approve"] + tail
    status = frontmatter(review or "").get("status")
    if review and status in ("NEEDS-CHANGES", "APPROVED-WITH-NITS"):
        by, ids = open_findings(review)
        held = disputed(review)
        mine = {k: by[k] - held.count(k) for k in by}
        if sum(mine.values()):
            model = (OPUS, "a must-fix is open") if mine["must-fix"] else (SONNET, "only should-fix and nits open")
            todo = [l[4:].split(" ·")[0] for l in review.splitlines() if l.startswith("### F-") and "[DISPUTED]" not in l]
            # go stops when two fix passes in a row get the same list: the first one fixed nothing
            return ["step: fix", *launch(model[0]), f"why: {model[1]}", f"open: {', '.join(i for i in todo if i in ids)}"] + tail
    nxt = next_task(root, feature)[0]
    if nxt.startswith(("none: no task", "incoherent")):
        return ["step: plan", *launch(OPUS), f"why: {nxt}"] + tail
    m = re.match(r"(?:next|in progress): ([\w./-]+)", nxt)
    if m:
        model = task_model(d, m.group(1))
        return [f"step: dev {m.group(1)}", *launch(model[0]), f"why: {model[1]}"] + tail
    if nxt.startswith(("blocked", "no single")):
        return ["step: stop", f"why: {nxt}"] + tail
    return ["step: review", *launch(OPUS), "why: " + ("first review" if not review else f"REVIEW.md is {status}")] + tail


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
    """Commit the closing REVIEW.md, SPEC.md's `completed: true`, the memory and the run recipe the review wrote and
    the `extra` paths (the memory set-up files), plus `.ai/.current-feature` when the spec save moved it; short sha, or "" when nothing was committed."""
    def run(*args, **kw):  # a failure raises before any delete: the run files stay until the feature's files are committed
        try:
            r = subprocess.run(["git", "-C", root, *args], capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, **kw)
        except subprocess.TimeoutExpired:
            r = subprocess.CompletedProcess(args, 1, "", f"timed out after {kw['timeout']} s")
        # LC_ALL=C: git's own words; a `.git` pointing nowhere says "not a git repository: …", a failure, not no repository
        if r.returncode == 0 or (args[0] == "status" and "not a git repository (or any" in r.stderr):
            return r.stdout
        raise SystemExit(f"close failed: `git {args[0]}` did not go through, nothing was deleted. Fix what git reports, "
                         f"then run close again.\n{(r.stderr or r.stdout).strip() or '(git printed nothing: usually a pre-commit hook that refused)'}")

    # Only the paths with a change: an ignored or unchanged one would make `git add` fail and leave the rest staged.
    paths = [p for p in (os.path.join(".ai/features", feature), ".ai/.current-feature", ".ai/memory", ".ai/BACKLOG.md", RECIPE, *extra)
             if os.path.exists(os.path.join(root, p)) and run("status", "--porcelain", "--", p, timeout=60, env={**os.environ, "LC_ALL": "C"}).strip()]
    sha = ""
    if paths:  # else clean, ignored, or not a git repo
        # No timeout here: a pre-commit hook may run the project's whole suite, and killing git mid-commit leaves index.lock.
        run("add", "--", *paths)
        run("commit", "-m", message or f"chore({feature}): close after approved review", "--", *paths)
        sha = (git(root, "rev-parse", "--short", "HEAD") or "").strip()
    shutil.rmtree(runs_dir(root, feature), ignore_errors=True)
    return sha

def memory_changes(root, feature):
    """The memory lines added or removed since the SPEC's base, per area file."""
    base = frontmatter(read(os.path.join(root, ".ai/features", feature, "SPEC.md")) or "").get("base", "")
    mem = os.path.join(root, ".ai/memory")
    if git(root, "check-ignore", "-q", "--no-index", ".ai/memory/MEMORY.md") is not None or git(root, "rev-parse", "--git-dir") is None:
        return ["memory not tracked by git: no changes listed"]
    if not SHA.fullmatch(base) or git(root, "cat-file", "-e", base + "^{commit}") is None:
        return [f"memory changes unknown: SPEC.md base '{base}' does not resolve"]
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
    """What an agent's transcript shows: (first timestamp, last one, tool calls, {call id: (timestamp, words)} still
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
            first, last = first or ts, ts
            c = (d.get("message") or {}).get("content")
            blocks = [b for b in c if isinstance(b, dict)] if isinstance(c, list) else []
            if d.get("type") in ("assistant", "user"):  # an agent that stopped ends on a text of its own, no call in it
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
    """How often go writes where things stand while an agent works: `.ai/.pulse` in minutes, 0 to turn it off."""
    raw = (read(os.path.join(root, ".ai/.pulse")) or "").strip()
    n = int(raw) if raw.isdigit() else 10  # every 10 minutes costs one go turn: on API billing about $0.85 each, so it can go off
    n = min(n, 30)  # go's timer is a Monitor, which waits 30 minutes at most
    return f"timer: {n} min" if n else "timer: off"


def pulse(root, feature, clock=None):
    """Who is working now and on what, the tasks done, the last commit. Read-only."""
    clock = clock or datetime.datetime.now(datetime.timezone.utc)
    mins = lambda ts: max(0, int((clock - datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds() // 60))
    sids = [l.split()[0] for l in (read(os.path.join(runs_dir(root, feature), "sessions")) or "").splitlines()] if feature else []
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if sid and sid not in sids:  # no feature yet (an audit, a maintenance agent), or a session `step` has not seen
        sids.append(sid)
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    found = []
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
                lines = [f"{lead}{str(info.get('agentType', 'agent')).split(':')[-1]} · {info.get('description', '')} · "
                         f"running {mins(first)} min · {n} tool call(s)"]
                own = [w for w in waiting.values() if not w[1].startswith("Agent")]  # an agent it launched is a wait, not a stall
                if own:
                    lines.append(f"{lead}  waiting on {len(own)} call(s), the oldest for {mins(min(own)[0])} min: {min(own)[1]}")
                elif waiting:
                    lines.append(f"{lead}  waiting on {len(waiting)} agent(s) it launched")
                else:
                    lines.append(f"{lead}  last line {mins(last)} min ago" + (f", after: {recent}" if recent else ""))
                found.append((first, lines))
            except (OSError, ValueError, AttributeError):  # a transcript or a timestamp out of shape: that agent is skipped
                continue
    out = [l for _, lines in sorted(found) for l in lines]  # by start: a parent before the agents it launched
    out = ["agents running:"] + out if out else ["agents running: none"]
    d = os.path.join(root, ".ai/features", feature) if feature else ""
    if d and os.path.isdir(d):
        p, _ = progress_counts(read(os.path.join(d, "progress.txt")))
        busy = [s for s, st in progress_lines(d) if st == "IN_PROGRESS"]
        if sum(p.values()):
            out.append(f"tasks: {p['DONE']}/{sum(p.values())} done" + (f" · in progress: {', '.join(busy)}" if busy else ""))
    commit = (git(root, "log", "-1", "--format=%h %s (%cr)") or "").strip()
    return out + ([f"last commit: {commit}"] if commit else []) + [timer(root)]


def main(argv):
    if "--selftest" in argv:
        return selftest()
    # --root and --feature leave by position, before or after the command, `--root DIR` or `--root=DIR`: never by value,
    # which dropped a task named like the feature. Every other word stays, dashes or not: a dispute reason may open with a flag.
    given, args, i = {}, [], 0
    while i < len(argv):
        key, eq, value = argv[i].partition("=")
        if key in ("--root", "--feature") and (eq or i + 1 < len(argv)):
            given[key], i = (value, i + 1) if eq else (argv[i + 1], i + 2)
        else:
            args.append(argv[i])
            i += 1
    flag = {"step": "--continue", "scope": "--full"}.get(args[0] if args else "")
    opts = {a for a in args[1:] if a == flag}
    args = [a for a in args if a not in opts]
    cmds = ("step", "scope", "verdict", "next", "set", "findings", "address", "dispute", "close", "memory", "pulse")
    free = {"dispute": 99, "address": 99, "close": 99, "set": 2, "next": 1}  # words a command takes after its name
    if (not args or args[0] not in cmds or len(args) - 1 > free.get(args[0], 0) or (args[0] == "set" and len(args) != 3)
            or (args[0] == "address" and len(args) < 2) or (args[0] == "dispute" and len(args) < 3)):
        print(__doc__)  # a word the command does not take (`step --contine`) is an error, never a silent plain run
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
    out = {"step": lambda: step(root, feature, bool(opts)),
           "scope": lambda: scope(root, feature, bool(opts)),
           "verdict": lambda: verdict(root, feature),
           "next": lambda: next_task(root, feature, rest[0] if rest else None),
           "set": lambda: set_status(root, feature, rest[0], rest[1]),
           "findings": lambda: findings(root, feature),
           "address": lambda: mark(root, feature, rest, "ADDRESSED"),
           "dispute": lambda: mark(root, feature, rest[:1], "DISPUTED", " ".join(rest[1:])),
           "close": lambda: [(close(root, feature, rest[2:], rest[1]) if rest[:1] == ["-m"] and len(rest) > 1
                             else close(root, feature, rest)) or "nothing to commit"],
           "memory": lambda: memory_changes(root, feature)}[cmd]()
    print("\n".join(out))
    return 0


def selftest():
    import contextlib
    import io
    import tempfile

    env = dict(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    os.environ.update(env)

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
        assert r[-3:] == ["  src/a.js", "  src/old.js", "  src/wip.js"], r  # deletion and .ai/ dropped, working tree in
        assert "deleted: src/gone.js" in r, r  # out of the scope, still named: a deleted test is a finding
        assert any("02-b (../other)" in l for l in r), r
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
        assert r[0].startswith("source: diff since base") and "kept: 0 files" in r[1], r  # satellite-only: no fall-through
        assert "changed lines: 0" in r, r  # an empty diff is 0, not a git failure
        assert "changed lines: unknown (git failed)" in report(root, "x", [], 0, 0, "0000000", os.path.join(root, f)), "not 0 when git fails"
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
        assert "addressed findings: 1 (their unchanged files added: src/old.js)" in r and r[-2:] == ["  src/b.js", "  src/old.js"], r
        assert scope(root, "f", full=True)[0].startswith("source: diff since base"), "--full ignores the delta"
        write(root, {f + "REVIEW.md": rv.replace("status: x", "status: DRAFT\nhead: deadbeef")})
        assert "does not resolve" in scope(root, "f")[0]
        write(root, {f + "REVIEW.md": rv.replace("status: x", "status: DRAFT\nhead: --output=x")})
        r = scope(root, "f")
        assert r[0].startswith("full pass: REVIEW.md head --output=x is not a commit") and r[1].startswith("source: diff since base"), r
        assert not os.path.exists(os.path.join(root, "x")), "nothing written"

        # every task DONE, no open finding → closes; a SPEC without the key gets it after status:
        write(root, {f + "REVIEW.md": rv.replace("### F-2 · nit · simplify · b", "### F-2 · nit · simplify · b   [ADDRESSED]"),
                     f + "SPEC.md": "---\nfeature: f\nstatus: approved\n---\n"})
        assert verdict(root, "f")[-1] == "feature closed: SPEC.md completed: true"
        assert read(os.path.join(root, f + "SPEC.md")).startswith("---\nfeature: f\nstatus: approved\ncompleted: true\n---")
        assert verdict(root, "f")[-1] == "feature already closed (completed: true)"
        write(root, {f + "REVIEW.md": rv})  # findings open again on a closed feature → reopened, status line last
        assert verdict(root, "f") == ["reopened: SPEC.md completed: false — the feature was closed",
                                      "status: APPROVED-WITH-NITS · 0 must-fix · 0 should-fix · 1 nit open"]
        assert set_keys("---\nfeature: f\n---\n", [("completed", "true")], after="status") == "---\ncompleted: true\nfeature: f\n---\n"
        assert set_keys("---\nhead: abc\nstatus: x\n---\n", [("head", None)]) == "---\nstatus: x\n---\n"

    with tempfile.TemporaryDirectory() as root:  # the developer: selection, flips, review-fix marks
        f = ".ai/features/f/"
        prog = "# Task Progress - f\n\n01-a: IN_PROGRESS\n02-b: TODO   \n03-c: TODO\n"
        write(root, {f + "SPEC.md": "---\nfeature: f\nstatus: approved\ncompleted: true\n---\n", f + "progress.txt": prog,
                     f + "tasks/01-a.md": "## Depends on\nNone\n", f + "tasks/02-b.md": "## Depends on\n- Task 01\n\n## Edge Cases\n- Task 03 later\n",
                     f + "tasks/03-c.md": "## Depends on\n- 02-b\n"})
        assert next_task(root, "f") == ["in progress: 01-a"]
        assert next_task(root, "f", "2") == ["blocked: 02-b depends on 01-a (IN_PROGRESS)"], "Edge Cases' Task 03 is not a dependency"
        assert next_task(root, "f", "c") == ["blocked: 03-c depends on 02-b (TODO)"]
        assert next_task(root, "f", "x")[0].startswith("no single task")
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
        assert next_task(root, "f") == ["next: 02-b (TODO) · tasks/02-b.md"]
        assert set_status(root, "f", "b", "IN_PROGRESS") == ["02-b: IN_PROGRESS"]
        write(root, {f + "tasks/04-d.md": ""})
        assert next_task(root, "f")[0].startswith("incoherent: task files without a progress line: 04-d;")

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
        assert addressed_files(text) == ["src/a.js"] and disputed(text) == ["must-fix"]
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
        write(root, {f + "REVIEW.md": "z\n"})  # the project's own shape, from the command line
        with contextlib.redirect_stdout(io.StringIO()):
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
        first = lambda: step(root, "g")[0]
        write(root, {f + "SPEC.md": f"---\nfeature: g\nstatus: draft\nbase: {base}\ncompleted: false\n---\n"})
        assert first() == "step: spec", first()
        write(root, {f + "SPEC.md": f"---\nfeature: g\nstatus: approved\nbase: {base}\ncompleted: false\n---\n- REQ-1: x\n",
                     f + "progress.txt": "# Task Progress - g\n"})
        assert step(root, "g")[:3] == ["step: plan", "model: opus", "effort: high"], step(root, "g")
        write(root, {f + "progress.txt": "# Task Progress - g\n\n01-a: DONE\n02-b: TODO\n",
                     f + "tasks/01-a.md": "# Task 01: a\n## Depends on\nNone\n",
                     f + "tasks/02-b.md": "# Task 02: b\n## Depends on\nTask 01\n",
                     f + "ARCHITECTURE.md": "### Task 01: a\n- Watch out for: x\n\n### Task 02: b\nfiles\n"})
        assert step(root, "g")[:3] == ["step: dev 02-b", "model: sonnet", "effort: medium"], step(root, "g")
        write(root, {f + "ARCHITECTURE.md": "### Task 01: a\nfiles\n\n### Task 02: b\n**Watch out for**\n- y\n"})
        assert step(root, "g")[:2] == ["step: dev 02-b", "model: opus"], "no Risk line: a Watch out for block is read the careful way"
        risk = lambda line: (write(root, {f + "ARCHITECTURE.md": f"### Task 01: a\n**Risk**: high — auth\n\n### Task 02: b\n{line}\nA high-risk caller.\n\n**Watch out for:**\n- y\n"}),
                             step(root, "g")[1])[1]
        assert risk("**Risk**: low") == "model: sonnet", "a low-risk task keeps its block and runs on Sonnet"
        assert risk("**Risk:** low") == "model: sonnet" and risk("- **Risk**: low") == "model: sonnet"
        assert risk("**Risk**: high — changes a contract others consume") == "model: opus" and risk("**Risk:** high") == "model: opus"
        assert risk("**Risk**: Low") == "model: sonnet" and risk("**Risk**:\nlow") == "model: opus", "the value sits on the label's line"
        assert risk("**Rischio**: basso") == "model: opus", "a translated label is no marker: back to the careful reading"
        set_status(root, "g", "02", "DONE")
        assert step(root, "g")[:2] == ["step: review", "model: opus"], step(root, "g")
        review = lambda sev: (f"---\nfeature: g\nstatus: DRAFT\n---\n**Findings**: x\n\n## Findings\n\n"
                              f"### F-1 · {sev} · bug · broken thing\n**File**: src/a.js:1\n")
        write(root, {f + "REVIEW.md": review("must-fix")})
        commit(root, "work")
        for n in (1, 2):
            verdict(root, "g")
            assert step(root, "g")[:2] == ["step: fix", "model: opus"] and step(root, "g")[-1].endswith(str(n)), step(root, "g")
            mark(root, "g", ["F-1"], "ADDRESSED")
            assert first() == "step: review", step(root, "g")
            write(root, {f + "REVIEW.md": review("nit" if n == 2 else "must-fix")})
        two = review("must-fix") + "\n### F-2 · nit · dead · unused helper\n**File**: src/a.js:2\n"  # a fix pass leaves the nit unmarked
        saved = read(os.path.join(root, f + "REVIEW.md"))
        write(root, {f + "REVIEW.md": two.replace("status: DRAFT", "status: NEEDS-CHANGES")})
        assert step(root, "g")[:5] == ["step: fix", "model: opus", "effort: high", "why: a must-fix is open", "open: F-1, F-2"], step(root, "g")
        assert mark(root, "g", ["F-1"], "ADDRESSED")[-1].endswith("status: NEEDS-CHANGES"), "one finding is still to fix"
        assert step(root, "g")[:5] == ["step: fix", "model: sonnet", "effort: medium", "why: only should-fix and nits open", "open: F-2"], "another fix, not a review"
        assert mark(root, "g", ["F-2"], "ADDRESSED")[-1].endswith("status: DRAFT") and first() == "step: review"
        write(root, {f + "REVIEW.md": saved})
        verdict(root, "g")  # third review in a row that does not approve: ask before the fix
        assert step(root, "g")[:2] == ["step: ask-continue", "why: 3 reviews in a row did not approve"], step(root, "g")
        assert step(root, "g", cont=True)[:2] == ["step: fix", "model: sonnet"], "go-ahead resets the streak; a nit is Sonnet's"
        mark(root, "g", ["F-1"], "ADDRESSED")
        write(root, {f + "REVIEW.md": "---\nfeature: g\nstatus: DRAFT\n---\n**Findings**: x\n"})
        assert "feature closed: SPEC.md completed: true" in verdict(root, "g")
        assert first() == "step: close", step(root, "g")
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
        assert close(root, "g") and first() == "step: done", step(root, "g")
        assert not os.path.exists(os.path.join(root, ".ai/.runs/g")), "the close deletes the closing messages"
        assert not git(root, "status", "--porcelain"), "the close leaves the tree clean"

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
            sub + "agent-a.jsonl": "\n".join([brief, line("01:00", "assistant", use("t1", "Read", file_path="/x/src/a.js")), line("01:01", "user", res("t1")),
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
                       "timer: 10 min"], out
        with open(os.path.join(cfg, sub + "agent-a.jsonl"), "a") as f:  # the type call returns, the reviewer launches its scanner and waits for it
            f.write(line("03:30", "user", res("t2")) + "\n" + line("04:00", "assistant", use("t4", "Agent", description="group 1", prompt="x")) + "\n")
        assert pulse(root, "", clock)[2] == "  waiting on 1 agent(s) it launched", "a wait on its own agent is no stalled call"
        assert "s3cret" not in "\n".join(out) and sorted(os.walk(root)) == before, "no input of a call, nothing written"
        write(root, {".ai/features/f/progress.txt": "# Task Progress - f\n\n01-a: DONE\n02-b: IN_PROGRESS\n03-c: TODO\n"})
        assert pulse(root, "f", clock)[-2] == "tasks: 1/3 done · in progress: 02-b" and not os.path.exists(os.path.join(root, ".ai/.runs"))
        os.environ["CLAUDE_CODE_SESSION_ID"] = "other"
        assert pulse(root, "", clock) == ["agents running: none", "timer: 10 min"]
        for raw, want in (("0\n", "timer: off"), ("15", "timer: 15 min"), ("ogni 5", "timer: 10 min"), ("-3", "timer: 10 min"), ("45", "timer: 30 min")):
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

        def refused(fn, *args):
            try:
                fn(*args)
            except SystemExit as e:
                return str(e)
            raise AssertionError(f"{fn.__name__} went through")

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
        write(root, {f + "REVIEW.md": rv.format("must-fix").replace("status: NEEDS-CHANGES", "status: APPROVED")})
        write(root, {f + "SPEC.md": spec.replace("false", "true")})
        os.makedirs(runs, exist_ok=True)
        assert step(root, "h")[0] == "step: close", step(root, "h")
        write(root, {f + "REVIEW.md": rv.format("Must-fix")})
        assert refused(step, root, "h").startswith("step: stop"), "no close on a heading nobody counted"
        shutil.rmtree(os.path.join(root, ".ai/.runs"))
        assert refused(step, root, "h").startswith("step: stop"), "nor done"
        write(root, {f + "SPEC.md": spec})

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

    with tempfile.TemporaryDirectory() as hub:  # a closed feature whose contract moved in the hub, on its own or under its epic
        root, fe = os.path.join(hub, "app"), "app/.ai/features/"
        hub = os.path.realpath(hub)
        spec = "---\nfeature: {0}\nstatus: {1}\ncompleted: {2}\n{3}---\n"
        write(hub, {".ai/projects.yml": "projects:\n  app:\n    path: app\n",
                    ".ai/features/relay/UMBRELLA.md": "---\numbrella: relay\nversion: 1.1\nstatus: approved\n---\n",
                    fe + "relay/EPIC.md": "---\nepic: relay\nversion: 1.0\nstatus: approved\numbrella: relay\numbrella-version: 1.0\n---\n",
                    fe + "relay/STUB.md": "---\numbrella: relay\numbrella-version: 1.0\nstatus: stub\n---\n",
                    fe + "relay-in/SPEC.md": spec.format("relay-in", "approved", "true", "epic: relay\nepic-version: 1.0\n"),
                    fe + "solo/SPEC.md": spec.format("solo", "approved", "true", "umbrella: relay\numbrella-version: 1.0\n"),
                    fe + "plain/SPEC.md": spec.format("plain", "approved", "true", "")})
        moved = f"contract: contract v1.0, umbrella v1.1 in {hub}/.ai/features/relay/UMBRELLA.md"
        assert step(root, "relay-in") == ["step: done", "why: closed", moved + " — through epic relay"], step(root, "relay-in")
        assert step(root, "solo") == ["step: done", "why: closed", moved], step(root, "solo")
        assert step(root, "plain") == ["step: done", "why: closed"], "no contract, no line"
        write(hub, {fe + "relay/EPIC.md": "---\nepic: relay\nversion: 1.1\nstatus: approved\numbrella: relay\numbrella-version: 1.1\n---\n"})
        assert step(root, "relay-in") == ["step: done", "why: closed"], "the epic absorbed the contract: nothing owed by version"
        write(hub, {fe + "relay-in/SPEC.md": spec.format("relay-in", "draft", "false", "epic: relay\nepic-version: 1.0\n"),
                    fe + "relay-in/progress.txt": "01-a: DONE\n", fe + "relay-in/REVIEW.md": "---\nstatus: APPROVED\n---\n"})
        assert step(root, "relay-in")[0] == "step: spec", "the feature the revision sent back starts from its spec, whatever was built"
        for status in ("superseded\nsuperseded-by: relay-out", "draft"):  # closed stays closed whatever its status
            write(hub, {fe + "relay-in/SPEC.md": spec.format("relay-in", status, "true", "epic: relay\nepic-version: 1.1\n")})
            assert step(root, "relay-in") == ["step: done", "why: closed"], step(root, "relay-in")

    print("selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
