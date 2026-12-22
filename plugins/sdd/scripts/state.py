#!/usr/bin/env python3
"""Workflow state of the sdd feature cycle, read from `.ai/` — the deterministic half of /sdd:status.

    state.py [project] [feature] [--all]        run from a project, or from a folder that lists several

Single-project mode (no `.ai/projects.yml` in cwd): report on `[feature]` or on `.ai/.current-feature`;
`--all` lists every feature. With a list: the project's own active or named feature, else the overview of every
listed project (with the project's own line, backlog and open epics when it has work of its own); `[project]` → that project's report (the `[feature]` / `--all` slot then applies inside it).
A feature across projects is reported once, where it started, naming the others (`involved()`).
Every project-level output lists the open epics (`EPIC.md` plans) of that project, before its `Next:` line when
it has one; `[feature]` naming an epic prints its line instead of a phase.
Read-only: prints and exits. Also the library of flow.py: `move()` is the only copy of /sdd:go's next move, so
/sdd:status shows the step go would take. Self-check: `state.py --selftest` runs the fixtures under
../skills/status/evals/files.
"""
import json
import os
import re
import sys
import tempfile

from projects import folder, git, read, registry

DONE_PHASES = {"done", "close"}  # the move once the review approved every task: close is a commit away
SHA = re.compile(r"[0-9a-f]{7,40}")  # base: and head: reach git only in this shape: never an option, never a revision expression
RECIPE = ".claude/skills/verify"  # the live check's run recipe: the review's own file, never the feature's code
RECORD = "RECORD.md"  # in .ai/features/{feature}/ of another project of a feature: its part, written at that feature's close


def frontmatter(text):
    """`key: value` pairs between the leading `---` fences, lowercased values kept verbatim."""
    fm = {}
    if not text or not text.startswith("---"):
        return fm
    end = text.find("\n---", 3)
    for line in text[3:end if end > 0 else 400].splitlines():
        m = re.match(r"^([\w-]+):\s*(.*?)\s*(?:#.*)?$", line)
        if m:
            fm[m.group(1)] = m.group(2)
    return fm


def progress_counts(text):
    counts = {"TODO": 0, "IN_PROGRESS": 0, "DONE": 0}
    slugs = []
    for line in (text or "").splitlines():
        m = re.match(r"^([\w./-]+):\s*(TODO|IN_PROGRESS|DONE)\b", line)
        if m:
            counts[m.group(2)] += 1
            slugs.append(m.group(1))
    return counts, slugs


def open_findings(text):
    """Open `### F-N · severity · …` headings (no `[ADDRESSED]` or `[WITHDRAWN]`; `[DISPUTED]` stays open), by severity, plus their ids."""
    by = {"must-fix": 0, "should-fix": 0, "nit": 0}
    ids = []
    for line in (text or "").splitlines():
        if not line.startswith("### F-") or "[ADDRESSED]" in line or "[WITHDRAWN]" in line:
            continue
        parts = [p.strip() for p in line[4:].split("·")]
        if len(parts) > 1 and parts[1] in by:
            by[parts[1]] += 1
        ids.append(parts[0])
    return by, ids


ANY_FINDING = re.compile(r"(?m)^#+[ \t]*F-?\d.*$")
FINDING = re.compile(r"### F-\d+ · (?:must-fix|should-fix|nit)(?:\s.*)?")


def unreadable_findings(text):
    """Finding headings `open_findings` would skip or misread (`### F-1 · Must-fix`, `### F1`, `#### F-1`): counted as
    nothing open, they would approve and close the feature."""
    return [l for l in ANY_FINDING.findall(text or "") if not FINDING.fullmatch(l)]


def disputed(review):
    """Severity of each [DISPUTED] finding: open for the verdict, but waiting on the reviewer, not on the developer."""
    return [l.split("·")[1].strip() for l in (review or "").splitlines() if FINDING.fullmatch(l) and "[DISPUTED]" in l]


def finding_blocks(review):
    """The text of every `### F-N` finding, its heading first."""
    return re.findall(r"(?ms)^### F-.*?(?=^#{2,3} |\Z)", review or "")


def addressed_files(review):
    """(what its **Repo** line names or "", path) for each path in the **File** line of an [ADDRESSED] or [DISPUTED] finding."""
    out = []
    for block in finding_blocks(review):
        lines = block.splitlines()
        if "[ADDRESSED]" in lines[0] or "[DISPUTED]" in lines[0]:
            out += [(repo_of(block), p.split(":")[0]) for line in lines if line.startswith("**File**:")
                    for p in re.findall(r"`([^`]+)`", line) if not p.startswith(":")]  # `:117` is a line of the path before it
    return out


# ---------- the feature's other projects ----------

REPO = re.compile(r"^\*\*Repo\*\*:[ \t]*(\S.*?)[ \t]*$", re.M)
# in the feature folder, versioned, written by flow.py alone (branch, close): `NAME: BRANCH COMMIT`, `NAME: -` without git,
# ` done` at the end once a close concluded it
STARTS = "projects.txt"
START = re.compile(r"^([^:\n]+): (\S+)(?: (?!done$)(\S+))?( done)?$", re.M)


def repo_of(text):
    """What a `**Repo**:` line — a task's, a finding's — names: the project its code lives in; "" without one."""
    m = REPO.search(text or "")
    return m.group(1).strip("`") if m else ""


def starts(d):
    """{project: (branch, starting commit)} of every other project the feature started in; ("", "") without git."""
    return {n: ("", "") if b == "-" else (b, c) for n, b, c, _ in START.findall(read(os.path.join(d, STARTS)) or "")}


def concluded(d):
    """The projects whose start a close concluded: the feature has no branch there until new work starts one. A close cut
    short wrote its marks and committed nothing: then only those the last commit holds count."""
    marked = lambda text: {n for n, _, _, done in START.findall(text or "") if done}
    out = marked(read(os.path.join(d, STARTS)))
    spec = os.path.join(d, "SPEC.md")
    if out and frontmatter(read(spec)).get("completed") == "true" and close_cut_short(d, spec):
        out &= marked(git(d, "show", f"HEAD:./{STARTS}"))
    return out


def others(root, d):
    """The other projects of the feature — those with a start, then those a task names — as {name: (folder, None when
    not on this computer; its start, None when none was recorded)}."""
    recorded = starts(d)
    tasks = os.path.join(d, "tasks")
    named = [repo_of(read(os.path.join(tasks, t))) for t in sorted(os.listdir(tasks))] if os.path.isdir(tasks) else []
    out, seen = {}, {os.path.realpath(root)}
    for value in dict.fromkeys([*recorded, *filter(None, named)]):
        where, _, _, name = folder(root, value)
        if where:
            if os.path.realpath(where) in seen:
                continue
            seen.add(os.path.realpath(where))
        out.setdefault(name, (where, recorded.get(name)))
    return out


def same_repo(root, where):
    """True for the feature's own folder or another one of its repository: its commits are the ones `head:` and `base:`
    name, and the feature's branch is already the one there."""
    top = lambda p: os.path.realpath(out.strip()) if (out := git(p, "rev-parse", "--show-toplevel")) else None
    return os.path.realpath(root) == os.path.realpath(where) or (top(where) is not None and top(where) == top(root))


def other_heads(root, d):
    """{project: commit} a review sees outside this repository: the tip of the feature's branch there, its HEAD without
    a recorded start. A project without git, not on this computer, or whose start a close concluded has no entry."""
    out, over = {}, concluded(d)
    for name, (where, start) in others(root, d).items():
        if where and name not in over and not same_repo(root, where):
            ref = f"refs/heads/{start[0]}" if start and start[0] else "HEAD"
            sha = (git(where, "rev-parse", "--verify", "-q", ref) or "").strip()
            if sha:
                out[name] = sha
    return out


def reviewed_heads(review):
    """The `project-heads:` flow.py verdict writes beside `head:`: {project: the commit the review saw there}."""
    try:
        out = json.loads(frontmatter(review).get("project-heads") or "{}")
    except ValueError:
        return {}
    return out if isinstance(out, dict) else {}


NITS_DONE = "nits-done"  # in .ai/.runs/{feature}/: the tasks DONE when flow.py verdict marked a review nits-only


def done_since(root, d, head):
    """Tasks flipped to DONE since `head`: the `+NN-slug: DONE` lines of progress.txt's diff. None when git does not
    track progress.txt, so it cannot tell."""
    prog = os.path.relpath(os.path.join(d, "progress.txt"), root)
    if git(root, "ls-files", "--error-unmatch", prog) is None:
        return None
    return re.findall(r"^\+([\w./-]+):\s*DONE\b", git(root, "diff", head, "--", prog) or "", re.M)


def changed_since(where, anchor):
    """Files changed since `anchor` in `where`, deleted and untracked ones included, .ai/ and the run recipe left out;
    None when git cannot tell."""
    changed = git(where, "diff", "--name-only", "--relative", anchor)
    new = git(where, "ls-files", "--others", "--exclude-standard")
    if changed is None or new is None:
        return None
    return {p for p in (changed + new).splitlines() if p.strip() and not p.startswith((".ai/", RECIPE + "/"))}


def beyond_nits(root, d, review, head):
    """Files changed since the review's `head:` — in another project (as `NAME: path`), since the commit the review saw
    there — that no [ADDRESSED] or [DISPUTED] finding of that project names, plus every task finished since (a task added
    after the review: its code was never reviewed, whatever files it wrote): [] lets the fixes of a review that left only
    nits go to a light verification. When git does not track progress.txt (.ai/ ignored), the tasks DONE when the verdict
    marked the review (the `nits-done` list flow.py verdict wrote in .ai/.runs/{feature}/) stand in for the diff. None when
    git cannot tell (another project without git included) and nothing stands in: then a full review."""
    if not head or not SHA.fullmatch(head) or git(root, "cat-file", "-e", head + "^{commit}") is None:
        return None
    changed = changed_since(root, head)
    done = done_since(root, d, head)
    if done is None:
        marked = read(os.path.join(root, ".ai/.runs", os.path.relpath(d, os.path.join(root, ".ai/features")), NITS_DONE))
        done = None if marked is None else [t for t, s in progress_lines(d) if s == "DONE" and t not in marked.split()]
    if changed is None or done is None:
        return None
    other, seen, named, there = others(root, d), reviewed_heads(review), set(addressed_files(review)), []
    for name, (where, _) in other.items():
        if name in concluded(d):
            continue
        anchor = where and (head if same_repo(root, where) else seen.get(name))
        files = changed_since(where, anchor) if anchor and SHA.fullmatch(anchor) else None
        if files is None:
            return None
        there += [f"{name}: {p}" for p in sorted(files) if (name, p) not in named]
    here = changed - {p for repo, p in named if repo not in other}
    return sorted(here) + there + [f"task {t}" for t in done]


def backlog_open(root):
    text = read(os.path.join(root, ".ai/BACKLOG.md"))
    if text is None:
        return None
    return len(re.findall(r"^### B-\d+ · open", text, re.M))


def git_head(root):
    """`git rev-parse HEAD` in root, None outside a repository or when git fails: then nothing tells a review is stale."""
    return (git(root, "rev-parse", "HEAD") or "").strip() or None


def close_cut_short(root, spec_path):
    """SPEC.md says `completed: true` and the last commit does not: a close killed mid-commit, or a 1.0.3 verdict that flipped
    it before its close. Clean, git-ignored, no repository or git failing: False, the SPEC on disk is the truth."""
    status = git(root, "status", "--porcelain", "--", spec_path)
    if not status:
        return False
    if status.startswith("??"):
        return True
    rel = os.path.relpath(spec_path, root).replace(os.sep, "/")
    return frontmatter(git(root, "show", f"HEAD:./{rel}")).get("completed") != "true"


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
    """The developer's task selection: tasks/ and progress.txt must agree, then TASK (number or slug), else the
    IN_PROGRESS task(s) to resume, else the first TODO; a `Depends on` task not DONE blocks it. One line."""
    d = os.path.join(root, ".ai/features", feature)
    prog = progress_lines(d)
    status = dict(prog)
    slugs = [s for s, _ in prog]
    tasks = os.path.join(d, "tasks")
    files = sorted(x[:-3] for x in os.listdir(tasks) if x.endswith(".md")) if os.path.isdir(tasks) else []
    only_files, only_prog = sorted(set(files) - set(slugs)), sorted(set(slugs) - set(files))
    if only_files or only_prog:
        return (f"incoherent: task files without a progress line: {', '.join(only_files) or 'none'}; "
                f"progress lines without a task file: {', '.join(only_prog) or 'none'}")
    if not slugs:
        return "none: no task in progress.txt"
    if want:
        found = match(slugs, want)
        if len(found) != 1:
            return f"no single task matches '{want}'" + (f": {', '.join(found)}" if found else "")
        pick = found[0]
    else:
        busy = [s for s in slugs if status[s] == "IN_PROGRESS"]
        if busy:
            return f"in progress: {', '.join(busy)}"
        todo = [s for s in slugs if status[s] == "TODO"]
        if not todo:
            return "none: no TODO task left"
        pick = todo[0]
    waiting = [f"{s} ({status[s]})" for s in depends_on(d, pick, slugs) if status[s] != "DONE"]
    if waiting:
        return f"blocked: {pick} depends on {', '.join(waiting)}"
    return f"next: {pick} ({status[pick]}) · tasks/{pick}.md"


def facts(root, feature):
    """Everything the report and the next move need, for one feature directory."""
    d = os.path.join(root, ".ai/features", feature)
    if not os.path.isdir(d):
        return None
    f = {"feature": feature, "dir": d}
    spec = read(os.path.join(d, "SPEC.md"))
    f["stub"] = os.path.exists(os.path.join(d, "STUB.md"))
    stub_fm = frontmatter(read(os.path.join(d, "STUB.md"))) if f["stub"] else {}
    part = read(os.path.join(d, RECORD))
    f["record"] = frontmatter(part) if part is not None and spec is None and not f["stub"] else None
    f["spec"] = frontmatter(spec) if spec is not None else None
    f["head"] = f["spec"] if spec is not None else stub_fm  # where the plan the feature belongs to (`epic:`) is named
    f["req"] = req_count(spec)
    tasks_dir = os.path.join(d, "tasks")
    task_files = sorted(x[:-3] for x in os.listdir(tasks_dir) if x.endswith(".md")) if os.path.isdir(tasks_dir) else []
    f["tasks"] = len(task_files)
    prog = read(os.path.join(d, "progress.txt"))
    f["progress"], slugs = progress_counts(prog)
    f["mismatch"] = (sorted(set(task_files) - set(slugs)), sorted(set(slugs) - set(task_files))) if (task_files or slugs) else ([], [])
    arch = read(os.path.join(d, "ARCHITECTURE.md"))
    f["arch"] = frontmatter(arch) if arch is not None else None
    review = read(os.path.join(d, "REVIEW.md"))
    f["review"] = frontmatter(review) if review is not None else None
    f["open"], f["open_ids"] = open_findings(review)
    held = disputed(review)
    # what the developer has to fix: the open findings minus the disputed ones, which wait on the reviewer
    f["fix_ids"] = [i for i in f["open_ids"] if not re.search(rf"(?m)^### {re.escape(i)} ·.*\[DISPUTED\]", review or "")]
    f["fix_must"] = f["open"]["must-fix"] - held.count("must-fix")
    f["next"] = next_task(root, feature)
    # An APPROVED review closes only the code it saw: a commit after it (a task re-done, a re-plan), here or in another
    # project of the feature, needs another review.
    if (f["review"] or {}).get("status") == "APPROVED":
        head = git_head(root)
        f["fresh"] = (head is None or f["review"].get("head") == head) and other_heads(root, d) == reviewed_heads(review)
    else:
        f["fresh"] = False
    # the fixes of a review that left only nits (`nits-only: true`, written by flow.py verdict), handed back in DRAFT
    rfm = f["review"] or {}
    light = rfm.get("status") == "DRAFT" and rfm.get("nits-only") == "true"
    f["beyond"] = beyond_nits(root, d, review, rfm.get("head")) if light else None
    f["unclosed"] = (f["spec"] or {}).get("completed") == "true" and close_cut_short(root, os.path.join(d, "SPEC.md"))
    f["move"] = move(f)
    f["phase"] = f["move"][0]
    return f


def move(f):
    """/sdd:go's next move on a feature, read from its files: (verb, argument, why). The only copy of the order:
    flow.py step adds the model, the streak and the stall check, /sdd:status prints it.
    record (a folder holding only another project's record: never a feature to specify or finish) · spec · done (close
    when completed: true is on disk but not committed, with REVIEW.md APPROVED and every task DONE) · fix (open findings
    first, before any task) · plan · dev TASK · stop · close · verify (the fixes of a review that left only nits, nothing
    beyond their files changed since) · review."""
    spec, review = f["spec"], f["review"] or {}
    if f["record"] is not None:
        return "record", "", f"this project's part of a feature specified in {f['record'].get('from', 'another project')}"
    if spec is None or owes_spec(spec):
        return "spec", "", ("SPEC.md not approved" if spec is not None else "a stub to write the spec from" if f["stub"] else "no SPEC.md")
    if spec.get("completed") == "true":
        # the flip passed the close's own test (or a 1.0.3 verdict's): APPROVED and every task DONE, not a fresh head —
        # a project that never committed .ai/ has a stale review by construction
        if f["unclosed"] and review.get("status") == "APPROVED" and f["next"].startswith("none: no TODO"):
            return "close", "", "SPEC.md completed: true is not committed yet: a close cut short"
        return "done", "", "closed"
    status = review.get("status")
    if status in ("NEEDS-CHANGES", "APPROVED-WITH-NITS") and f["fix_ids"]:
        return "fix", ", ".join(f["fix_ids"]), ("a must-fix is open" if f["fix_must"] > 0 else "only should-fix and nits open")
    nxt = f["next"]
    if nxt.startswith(("none: no task", "incoherent")):
        return "plan", "", nxt
    m = re.match(r"(?:next|in progress): ([\w./-]+)", nxt)
    if m:
        return "dev", m.group(1), nxt
    if not nxt.startswith("none: no TODO"):
        return "stop", "", nxt  # blocked: a task waits on one that is not DONE
    if status == "APPROVED" and f["fresh"]:
        return "close", "", "the review approved every task"
    if status == "APPROVED":
        return "review", "", "REVIEW.md is APPROVED, but older than the last commit"
    if f["beyond"] == []:
        return "verify", "", "the review left only nits and the fixes touched only their files"
    if f["beyond"]:
        return "review", "", f"REVIEW.md is {status}; changed beyond the nits' files: {', '.join(f['beyond'])}"
    return "review", "", "first review" if f["review"] is None else f"REVIEW.md is {status}"


def dev_complete(f):
    """Every task DONE, or closed — the `waiting:` threshold between the features of a plan (`rollup()`)."""
    total = sum(f["progress"].values())
    return f["phase"] in DONE_PHASES or (total > 0 and f["progress"]["DONE"] == total)


def feature_names(root, epics=False):
    """Feature directories under `.ai/features` — with `epics`, the epic ones (holding `EPIC.md`) instead;
    category dirs (`backend/`, `frontend/`) hold them one level down."""
    fdir = os.path.join(root, ".ai/features")
    names = []
    for name in sorted(os.listdir(fdir)) if os.path.isdir(fdir) else []:
        d = os.path.join(fdir, name)
        if not os.path.isdir(d):
            continue
        if any(a in os.listdir(d) for a in ("SPEC.md", "STUB.md", "EPIC.md", "progress.txt", RECORD)):
            subs = [name]
        else:
            subs = [f"{name}/{c}" for c in sorted(os.listdir(d)) if os.path.isdir(os.path.join(d, c))]
        names += [n for n in subs if os.path.exists(os.path.join(fdir, n, "EPIC.md")) == epics]
    return names


def epic(root, slug):
    """(line, open, next feature) of the epic `slug`: open until every feature is `completed: true`, or `status: done`
    is written by hand; next = first row not closed, None for a draft or an unknown table."""
    text = read(os.path.join(root, ".ai/features", slug, "EPIC.md")) or ""
    fm = frontmatter(text)
    if fm.get("status") == "done":
        return f"  {slug} → closed (status: done)", False, None
    if fm.get("status") == "draft":
        return f"  {slug} → draft — resume with /sdd:go {slug}", True, None
    rows = table(text, "Features", 3)
    if not rows:
        return f"  {slug} → features: unknown (no Features table)", True, None
    state, notes = {}, []
    for feat, _ in rows:
        f = facts(root, feat)
        if f is None:
            state[feat] = None
            notes.append(f"{feat}: missing")
        elif f["head"].get("epic") != slug:
            state[feat] = None
            notes.append(f"{feat}: name-collision")
        else:
            state[feat] = f
            # A feature built on an older plan: its spec has to absorb the revision. A closed one is history.
            if f["phase"] not in DONE_PHASES and older(f["head"].get("epic-version"), fm.get("version")):
                notes.append(f"{feat}: plan v{f['head']['epic-version']}, epic v{fm['version']} — /sdd:go {feat}")
    line, nxt = rollup(slug, rows, state, notes)
    return (line or f"  {slug} → closed (every feature completed)"), line is not None, nxt


def epic_block(root):
    """The `Epics (N open):` lines of every project-level output (before its `Next:` line when it has one); none without an open epic."""
    lines = [line for line, is_open, _ in (epic(root, e) for e in feature_names(root, epics=True)) if is_open]
    return ["", f"Epics ({len(lines)} open):"] + lines if lines else []


def req_count(spec):
    """The distinct REQ-N of the Functional Requirements section (the whole SPEC without one)."""
    m = re.search(r"^## Functional Requirements[^\n]*\n(.*?)(?=^## |\Z)", spec or "", re.M | re.S)
    return len(set(re.findall(r"REQ-\d+", m.group(1) if m else spec or "")))


def involved(root, d):
    """The feature's other projects as /sdd:status names them: the name, its branch there, a folder missing here."""
    out = []
    for name, (where, start) in others(root, d).items():
        notes = ([start[0]] if start and start[0] else []) + ([] if where else ["not found on this computer"])
        out.append(name + (f" ({', '.join(notes)})" if notes else ""))
    return out


def report(root, feature):
    if os.path.exists(os.path.join(root, ".ai/features", feature, "EPIC.md")):
        return f"Epic:    {epic(root, feature)[0].strip()}\n\nNext:    /sdd:status <feature> for a feature of the plan · /sdd:go {feature} to revise the plan"
    f = facts(root, feature)
    if f is None:
        return "\n".join([f"Feature '{feature}' not found under .ai/features/.", f"Available: {', '.join(feature_names(root)) or '(none)'}"] + epic_block(root))
    verb, arg, why = f["move"]
    out = [f"Feature: {feature}",
           f"Phase:   {verb}" + (f" {arg}" if verb == "dev" else "") + (f" — {why}" if verb != "done" else ""), ""]
    if f["spec"] is not None:
        out.append(f"Spec:    {f['req']} REQ-N · status: {f['spec'].get('status', '?')} · completed: {f['spec'].get('completed', 'false')}")
    p = f["progress"]
    if f["tasks"] or sum(p.values()):
        out.append(f"Tasks:   {p['DONE']}/{sum(p.values())} done · {p['IN_PROGRESS']} in_progress · {p['TODO']} TODO")
    if f["arch"] is not None:
        drift = f["spec"] and f["arch"].get("spec-version") and f["arch"].get("spec-version") != f["spec"].get("version")
        out.append(f"Arch:    status: {f['arch'].get('status', '?')}" + (f"  (stale: spec v{f['spec'].get('version')} vs arc v{f['arch'].get('spec-version')})" if drift else ""))
    if f["review"] is not None:
        o = f["open"]
        out.append(f"Review:  status: {f['review'].get('status', '?')} · {o['must-fix']} must-fix · {o['should-fix']} should-fix · {o['nit']} nit open")
    spread = involved(root, f["dir"])
    if spread:
        out.append(f"Projects: {', '.join(spread)}")
    b = backlog_open(root)
    if b:
        out.append(f"Backlog: {b} open deferred item(s) (project-wide)")
    missing, extra = f["mismatch"]
    if missing or extra:
        out.append(f"Warning: tasks/ and progress.txt diverge — task files without a progress line: {', '.join(missing) or 'none'}; progress lines without a task file: {', '.join(extra) or 'none'}")
    nxt = {"spec": f"/sdd:go {feature}  (" + ("writes the spec from the stub)" if f["spec"] is None else "resumes the interview)"),
           "plan": "/sdd:go  (plans the tasks, then builds and reviews them)",
           "dev": f"/sdd:go  (builds task {arg})",
           "fix": f"/sdd:go  (fixes {arg} first)",
           "review": "/sdd:go  (reviews the feature)",
           "verify": "/sdd:go  (checks the fixes of the nits, without another full review)",
           "close": "/sdd:go  (closes the feature: report, backlog, close commit)",
           "stop": f"/sdd:go  (stops first: {why})",
           "record": f"/sdd:go {feature} {{the change}}  (a change to this project's part)",
           "done": "/sdd:go  (describe the next feature — this cycle is closed)"}[verb]
    if verb == "done" and f["head"].get("epic"):  # the epic the feature names, never a search: several may be open
        after = epic(root, f["head"]["epic"])[2]
        if after:
            nxt = f"/sdd:go {after}  (next feature of epic {f['head']['epic']})"
    out += epic_block(root) + ["", f"Next:    {nxt}"]
    return "\n".join(out)


def list_all(root):
    current = (read(os.path.join(root, ".ai/.current-feature")) or "").strip()
    names = feature_names(root)
    out = [f"Features ({len(names)}):"]
    w = max((len(n) for n in names), default=0)
    for n in names:
        f = facts(root, n)
        if f["record"] is not None:
            out.append(f"  {'*' if n == current else ' '}{n.ljust(w)}  → record (from {f['record'].get('from', 'another project')})")
            continue
        p = f["progress"]
        detail = f"{p['DONE']}/{sum(p.values())} tasks" if sum(p.values()) else "no tasks yet"
        rev = f"REVIEW: {f['review'].get('status')}" if f["review"] is not None else "REVIEW: none"
        out.append(f"  {'*' if n == current else ' '}{n.ljust(w)}  → {f['phase']} ({detail}, {rev})")
    b = backlog_open(root)
    if b:
        out.append(f"Backlog: {b} open deferred item(s)")
    return "\n".join(out + epic_block(root))


def version(v):
    """`1.10` → (1, 10), so versions compare as numbers; anything else → None (unknown, never drift)."""
    return tuple(int(x) for x in str(v).split(".")) if v and re.fullmatch(r"\d+(\.\d+)*", str(v)) else None


def owes_spec(spec):
    """A SPEC (frontmatter) that sends go and /sdd:status back to the spec, whatever was built: not `approved` and not closed.
    A closed one (`completed: true`) stays closed whatever its status (`superseded`, a draft); a reopening writes `completed: false`."""
    return spec.get("status") != "approved" and spec.get("completed") != "true"


def older(built_on, current):
    """A version behind another; an unknown one is never behind."""
    return bool(version(built_on) and version(current) and version(built_on) < version(current))


def table(text, title, deps_col):
    """Rows of the `## {title}` table → [(name in column 2, [dependencies in column `deps_col + 1`])], in table order.
    A dependency is a whole name of the table's own — `app` never matches inside `app-b`."""
    m = re.search(rf"^## {title}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return None
    rows = [r for r in m.group(1).splitlines() if r.startswith("|") and not re.match(r"^\|\s*(#|-)", r)]
    rows = [cells for cells in ([c.strip().strip("`") for c in r.strip("|").split("|")] for r in rows) if len(cells) > deps_col]
    names = [cells[1] for cells in rows]
    out = []
    for cells in rows:
        deps = [n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", cells[deps_col])] if cells[deps_col].lower() != "none" else []
        out.append((cells[1], deps))
    return out or None


def rollup(slug, rows, state, notes):
    """(`  {slug} → done/total features · next or waiting · notes`, next row) for a plan whose rows map to `state`
    (facts, None when anomalous); (None, None) once every row is `done` and nothing is anomalous: nobody has to say so."""
    if not notes and all(f and f["phase"] in DONE_PHASES for f in state.values()):  # close: approved, go's close commit still owed
        return None, None
    done = sum(1 for f in state.values() if f and f["phase"] in DONE_PHASES)
    line, nxt = f"  {slug} → {done}/{len(rows)} features", None
    for name, deps in rows:
        f = state.get(name)
        if f and f["phase"] in DONE_PHASES:
            continue
        if f is None:
            break  # anomalous row: the note below says why, there is no phase to print
        blocked = [d for d in deps if not (state.get(d) and dev_complete(state[d]))]
        if blocked:
            line += f" · waiting: {blocked[0]}"
        else:
            line, nxt = line + f" · next: {name} ({f['phase']})", name
        break
    if notes:
        line += " · " + ", ".join(notes)
    return line, nxt


def listed(hub):
    """The overview's rows: registry(), headed by the folder's own line, under its name, when it has work of its own to say
    and the list does not name it."""
    reg, own = registry(hub), os.path.realpath(hub)
    if (feature_names(hub) or feature_names(hub, epics=True) or backlog_open(hub)) and not any(p and os.path.realpath(p) == own for _, p, _ in reg):
        reg = [(os.path.basename(own), hub, ""), *reg]
    return reg


def overview(hub):
    reg, own = listed(hub), os.path.realpath(hub)
    mine = lambda p: os.path.realpath(p) == own
    names = [n for n, _, _ in reg]
    out = [f"Projects: {len(reg)}", ""]
    w = max((len(n) for n in names), default=0)
    for n, p, _ in reg:
        if p is None:
            out.append(f"  {n.ljust(w)}  → (not found on this computer)")
            continue
        cf = (read(os.path.join(p, ".ai/.current-feature")) or "").strip()
        f = facts(p, cf) if cf else None
        if f is None:
            b = backlog_open(p) if mine(p) else None
            out.append(f"  {n.ljust(w)}  → (no active feature)" + (f" · backlog: {b}" if b else ""))
            continue
        pr = f["progress"]
        tasks = f"{pr['DONE']}/{sum(pr.values())} tasks" if sum(pr.values()) else "no tasks"
        rev = f"{f['open']['must-fix']} must-fix open" if f["review"] is not None and f["open"]["must-fix"] else ("REVIEW: " + (f["review"].get("status", "?") if f["review"] is not None else "none"))
        line = f"  {n.ljust(w)}  → {f['phase'].ljust(16)} {cf} ({tasks} · {rev})"
        spread = involved(p, f["dir"])
        if spread:
            line += f" · with {', '.join(spread)}"
        b = backlog_open(p)
        if b:
            line += f" · backlog: {b}"
        out.append(line)
    out += epic_block(hub) + ["", "Next: /sdd:status <project> for detail · /sdd:go for a feature across these projects"]
    return "\n".join(out)


def no_feature(root):
    return "\n".join(["No active feature. Workflow not started."] + epic_block(root) + ["Next: /sdd:go (describe the work)."])


def main(argv):
    cwd = os.getcwd()
    args = [a for a in argv if not a.startswith("-")]
    flags = [a for a in argv if a.startswith("-")]
    if "--selftest" in flags:
        return selftest()
    if os.path.exists(os.path.join(cwd, ".ai/projects.yml")):
        reg = registry(cwd)
        own = (read(os.path.join(cwd, ".ai/.current-feature")) or "").strip()
        match = [p for n, p, _ in reg if args and n == args[0]]
        if match and match[0] is None:
            print(f"'{args[0]}' is not found on this computer.")
            return 1
        if match:
            root, args = match[0], args[1:]
        elif (args and facts(cwd, args[0])) or (own and not args and not flags):
            print(report(cwd, args[0] if args else own))  # a project that lists its neighbours: its own report
            return 0
        elif args and args[0] in [n for n, _, _ in listed(cwd)]:  # the folder's own line in the overview
            root, args = cwd, args[1:]
        elif not args and not (flags and feature_names(cwd)):  # --all in a project with features of its own lists them
            print(overview(cwd))
            return 0
        elif not args:
            root = cwd
        else:
            print(f"'{args[0]}' is neither a registered project nor a feature here. Registry: {', '.join(n for n, _, _ in listed(cwd)) or '(empty)'}")
            return 1
    else:
        root = cwd
    if any(f.startswith("--all") or f == "-a" for f in flags):
        print(list_all(root))
        return 0
    feature = args[0] if args else (read(os.path.join(root, ".ai/.current-feature")) or "").strip()
    if not feature:
        print(no_feature(root))
        return 0
    print(report(root, feature))
    return 0


def selftest():
    """Runs the /status eval fixtures (plus a selftest-only one) and asserts the load-bearing lines of each expected_output."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../skills/status/evals/files")
    r = report(os.path.join(here, "req-count-format-independent/project"), "mixed-spec")
    assert "Spec:    3 REQ-N · status: approved" in r and "Phase:   plan" in r and "Next:    /sdd:go  (plans" in r and "Tasks:" not in r, r
    assert req_count("## Functional Requirements\n- REQ-1: a\n### REQ-2: b\n\n## Out of Scope\n- REQ-3, REQ-4: not now\n") == 2, "only the requirements section counts"
    r = report(os.path.join(here, "review-needed-with-orphan-in-progress/project"), "checkout-flow")
    assert "Phase:   fix — a must-fix is open" in r and "Tasks:   1/3 done · 1 in_progress · 1 TODO" in r, r
    assert "NEEDS-CHANGES · 1 must-fix · 0 should-fix · 1 nit open" in r and "F-1, F-3" in r, r
    r = report(os.path.join(here, "review-approved-with-open-tasks/project"), "search")
    assert "Phase:   dev 02-empty-state" in r and "Tasks:   1/2 done" in r and "status: APPROVED" in r and "Next:    /sdd:go  (builds" in r, r
    r = report(os.path.join(here, "completed-feature-is-done/project"), "password-reset")
    assert "Phase:   done" in r and "completed: true" in r and "Next:    /sdd:go  (describe" in r, r
    o = overview(os.path.join(here, "hub-cross-project-overview/hub"))
    a = next(l for l in o.splitlines() if l.strip().startswith("app-a"))
    assert "Projects: 2" in o and "plan" in a and "billing" in a and "app-b  → (no active feature)" in o, o
    # Artifacts an earlier release left beside a feature: their extra keys and documents are read by nobody.
    old = os.path.join(here, "earlier-release/project")
    r = report(old, "track")
    assert r.splitlines() == ["Feature: track", "Phase:   dev 02-b — next: 02-b (TODO) · tasks/02-b.md", "",
                              "Spec:    1 REQ-N · status: approved · completed: false", "Tasks:   1/2 done · 0 in_progress · 1 TODO", "",
                              "Epics (1 open):", "  relay → 0/1 features · next: relay-in (spec)", "", "Next:    /sdd:go  (builds task 02-b)"], r
    r = report(old, "shipped")
    assert "Phase:   done" in r and r.endswith("Next:    /sdd:go  (describe the next feature — this cycle is closed)"), r
    assert report(old, "relay").startswith("Epic:    relay → 0/1 features · next: relay-in (spec)\n"), report(old, "relay")
    assert report(old, "photos").endswith("Next:    /sdd:go photos  (writes the spec from the stub)"), report(old, "photos")
    assert feature_names(old) == ["photos", "relay-in", "shipped", "track"] and feature_names(old, epics=True) == ["relay"], feature_names(old)
    with tempfile.TemporaryDirectory() as tmp:
        def put(path, text):
            os.makedirs(os.path.dirname(os.path.join(tmp, path)), exist_ok=True)
            with open(os.path.join(tmp, path), "w") as f:
                f.write(text)
        put("hand/.ai/projects.yml", "projects:\n  # the two apps\n  web.app:   # storefront\n    path: ../web   # the storefront\n    description:\n"
                                     "  api:\n    path: 'apps/api'  # quoted\n    description: \"Orders: the API\"\n")
        hand = os.path.join(tmp, "hand")
        assert registry(hand) == [("web.app", os.path.normpath(os.path.join(hand, "../web")), ""), ("api", os.path.join(hand, "apps/api"), "Orders: the API")], registry(hand)
        # A feature across projects is one feature, in the project it started from, naming the others.
        put("web/.ai/projects.yml", "projects:\n  web:\n    path: .\n  api:\n    path: ../api\n  gone:\n    repo: acme/gone\n")
        put("web/.ai/.current-feature", "shop\n")
        put("web/.ai/features/shop/SPEC.md", "---\nfeature: shop\nstatus: approved\ncompleted: false\n---\n- REQ-1: x\n")
        put("web/.ai/features/shop/projects.txt", "api: feat/shop abc1234\n")
        put("web/.ai/features/shop/progress.txt", "01-a: TODO\n02-b: TODO\n")
        put("web/.ai/features/shop/tasks/01-a.md", "## Context\n**Repo**: api\n")
        put("web/.ai/features/shop/tasks/02-b.md", "## Context\n**Repo**: gone\n")
        put("api/.ai/features/solo/SPEC.md", "---\nfeature: solo\nstatus: approved\n---\n")
        web = os.path.realpath(os.path.join(tmp, "web"))
        with_others = "api (feat/shop), gone (not found on this computer)"
        r = report(web, "shop")
        assert f"Projects: {with_others}" in r.splitlines() and r.count("Feature:") == 1, r
        assert "Projects:" not in report(os.path.join(tmp, "api"), "solo"), "one project: no line"
        o = overview(web)
        assert f"shop (0/2 tasks · REVIEW: none) · with {with_others}" in o and o.count("shop (") == 1, o
        # The shared list carries no path: a clone beside the project is found by its repository, a missing one is said.
        put("lone/shop/.ai/projects.yml", "projects:\n  shop:\n    repo: acme/shop\n  billing:\n    repo: acme/billing\n  gone:\n    repo: acme/gone\n")
        put("lone/invoices/.ai/.current-feature", "vat\n")
        put("lone/invoices/.ai/features/vat/SPEC.md", "---\nfeature: vat\nstatus: approved\n---\n")
        for d, url in (("shop", "git@github.com:acme/shop.git"), ("invoices", "https://github.com/acme/billing")):
            git(os.path.join(tmp, "lone", d), "init", "-q")
            git(os.path.join(tmp, "lone", d), "remote", "add", "origin", url)
        o = overview(os.path.join(tmp, "lone/shop"))
        assert "billing  → plan" in o and "vat" in o, o
        assert "gone     → (not found on this computer)" in o, o
        import contextlib, io
        def run(*argv, at=web):
            buf, here = io.StringIO(), os.getcwd()
            os.chdir(at)
            try:
                with contextlib.redirect_stdout(buf):
                    main(list(argv))
            finally:
                os.chdir(here)
            return buf.getvalue()
        assert run().startswith("Feature: shop"), run()  # its own report
        assert run("api", "solo").startswith("Feature: solo") and "Phase:   plan" in run("api", "solo"), run("api", "solo")  # a neighbour by name
        assert run("shop").startswith("Feature: shop") and "neither a registered project" in run("nope")
        assert "shop" in run("--all") and "Projects: 3" not in run("--all"), "--all lists this project's features, not the overview"
        os.remove(os.path.join(web, ".ai/.current-feature"))
        assert run().startswith("Projects: 3"), run()  # nothing of its own open: the overview
        put("web/.ai/features/big/EPIC.md", "---\nepic: big\nstatus: approved\n---\n## Features\n\n| # | Feature | Mission | Depends on |\n"
                                            "|---|---|---|---|\n| 1 | part | m | none |\n")
        put("web/.ai/BACKLOG.md", "### B-1 · open\n**What**: x\n")
        assert "Epics (1 open):" in run() and "web   → (no active feature) · backlog: 1" in run(), run()
        put("api/.ai/projects.yml", "projects:\n  web:\n    path: ../web\n")  # a project that does not list itself
        o = overview(os.path.realpath(os.path.join(tmp, "api")))
        assert "Projects: 2" in o and "api  → (no active feature)" in o, o
        api = os.path.join(tmp, "api")  # the name of its own line is one /sdd:status takes
        assert run("api", at=api).startswith("No active feature"), run("api", at=api)
        assert run("api", "solo", at=api).startswith("Feature: solo"), run("api", "solo", at=api)
        assert "Registry: api, web" in run("nope", at=api), run("nope", at=api)
        put("api/.ai/features/api/SPEC.md", "---\nfeature: api\nstatus: approved\n---\n")
        assert run("api", at=api).startswith("Feature: api"), run("api", at=api)  # a feature of that name comes first
        for status in ("superseded\nsuperseded-by: other", "draft"):  # closed stays closed whatever its status
            put("p/.ai/features/kept/SPEC.md", f"---\nfeature: kept\nstatus: {status}\ncompleted: true\n---\n")
            assert "Phase:   done" in report(os.path.join(tmp, "p"), "kept"), report(os.path.join(tmp, "p"), "kept")
        os.remove(os.path.join(tmp, "p/.ai/features/kept/SPEC.md"))
        os.rmdir(os.path.join(tmp, "p/.ai/features/kept"))
        # Epics: one open plan with every kind of row, plus plans that must stay out of the block.
        plan = "| # | Feature | Mission | Depends on |\n|---|---|---|---|\n"
        put("p/.ai/features/shop/EPIC.md", "---\nepic: shop\nversion: 1.1\nstatus: approved\n---\n## Features\n" + plan
            + "| 1 | billing | x | none |\n| 2 | billing-export | x | billing |\n| 3 | cart | x | `billing-export` |\n| 4 | ghost | x | cart |\n| 5 | other | x | none |\n")
        spec = "---\nfeature: {0}\nstatus: approved\ncompleted: {1}\nepic: {2}\nepic-version: 1.0\n---\n- REQ-1: x\n"
        put("p/.ai/features/billing/SPEC.md", spec.format("billing", "true", "shop"))
        put("p/.ai/features/billing-export/SPEC.md", spec.format("billing-export", "false", "shop"))  # approved, not yet closed
        put("p/.ai/features/billing-export/REVIEW.md", "---\nstatus: APPROVED\n---\n")
        put("p/.ai/features/billing-export/progress.txt", "01-a: DONE\n")
        put("p/.ai/features/billing-export/tasks/01-a.md", "# Task 01\n")
        put("p/.ai/features/cart/STUB.md", "---\nepic: shop\nepic-version: 1.0\nfeature: cart\nstatus: stub\n---\n")
        put("p/.ai/features/other/SPEC.md", spec.format("other", "false", "elsewhere"))
        put("p/.ai/features/old/EPIC.md", "---\nepic: old\nversion: 1.0\nstatus: done\n---\n## Features\n" + plan + "| 1 | gone | x | none |\n")
        put("p/.ai/features/fin/EPIC.md", "---\nepic: fin\nversion: 1.1\nstatus: approved\n---\n## Features\n" + plan + "| 1 | fin-a | x | none |\n")
        put("p/.ai/features/fin-a/SPEC.md", spec.format("fin-a", "true", "fin"))  # closed on an older plan: history
        put("p/.ai/features/crm/EPIC.md", "---\nepic: crm\nversion: 1.0\nstatus: approved\n---\n## Features\n" + plan + "| 1 | crm-a | x | none |\n")
        put("p/.ai/features/crm-a/STUB.md", "---\nepic: crm\nepic-version: 1.0\nfeature: crm-a\nstatus: stub\n---\n")
        put("p/.ai/features/wip/EPIC.md", "---\nepic: wip\nversion: 1.0\nstatus: draft\n---\n")
        put("p/.ai/features/bare/EPIC.md", "---\nepic: bare\nversion: 1.0\nstatus: approved\n---\n")
        put("p/.ai/features/team/big/EPIC.md", "---\nepic: team/big\nversion: 1.0\nstatus: draft\n---\n")
        p = os.path.join(tmp, "p")
        shop = "  shop → 2/5 features · next: cart (spec) · cart: plan v1.0, epic v1.1 — /sdd:go cart, ghost: missing, other: name-collision"
        block = ["Epics (5 open):", "  bare → features: unknown (no Features table)", "  crm → 0/1 features · next: crm-a (spec)", shop, "  team/big → draft — resume with /sdd:go team/big", "  wip → draft — resume with /sdd:go wip"]
        assert feature_names(p) == ["billing", "billing-export", "cart", "crm-a", "fin-a", "other"], feature_names(p)
        r = report(p, "billing")
        assert "\n".join(block + ["", "Next:    /sdd:go cart  (next feature of epic shop)"]) in r, r  # its own epic, not crm
        assert report(p, "billing").endswith("Next:    /sdd:go cart  (next feature of epic shop)")
        assert report(p, "fin-a").endswith("Next:    /sdd:go  (describe the next feature — this cycle is closed)")  # epic closed
        r2 = report(p, "billing-export")  # the review approved every task, go has not run the close yet: counted as done
        assert "Phase:   close" in r2 and r2.endswith("Next:    /sdd:go  (closes the feature: report, backlog, close commit)"), r2
        assert report(p, "cart").endswith("Next:    /sdd:go cart  (writes the spec from the stub)")
        info = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in r.splitlines() if ":" in l)}
        assert info["Phase"] == "done" and info["Spec"].startswith("1 REQ-N"), info
        for out in (report(p, "nope"), no_feature(p), list_all(p)):
            assert "\n".join(block) in out and "fin →" not in out and "old →" not in out, out
        assert no_feature(p).endswith("\n".join(block) + "\nNext: /sdd:go (describe the work).")
        assert report(p, "shop").startswith(f"Epic:    {shop.strip()}\n") and "Phase" not in report(p, "shop")
        assert report(p, "fin").startswith("Epic:    fin → closed") and report(p, "old").startswith("Epic:    old → closed")
        assert epic(p, "shop")[2] == "cart" and epic(p, "wip")[2] is None
    deps = dict(table("## Features\n| # | Feature | M | Depends on |\n| 1 | billing | x | none |\n| 2 | billing-export | x | none |\n"
                      "| 3 | cart | x | `billing-export` |\n", "Features", 3))
    assert deps == {"billing": [], "billing-export": [], "cart": ["billing-export"]}, deps
    assert version("1.10") > version("1.9") and version("x") is None and version(None) is None
    bad = ["### F-1 · Must-fix · bug · a", "### F1 · must-fix · bug · b", "#### F-2 · nit · dead · c", "### F-3 · minor · x   [ADDRESSED]"]
    good = ["### F-4 · must-fix · bug · d", "### F-5 · should-fix · dup · e   [ADDRESSED]", "### F-6 · nit · dead · f   [DISPUTED]", "## Findings"]
    assert unreadable_findings("\n".join(good + bad)) == bad, unreadable_findings("\n".join(good + bad))
    template = read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../references/reviewer/review-template.md"))
    assert "### F-1 · must-fix" in template and unreadable_findings(template) == [], "the reviewer's own template reads clean"
    with tempfile.TemporaryDirectory() as tmp:  # an open nit is fixed before the next task, as flow.py step does
        def nits(review, progress):
            for name, text in (("SPEC.md", "---\nstatus: approved\n---\n"), ("REVIEW.md", review), ("progress.txt", progress),
                               ("tasks/01-a.md", "# 01\n"), ("tasks/02-b.md", "# 02\n")):
                os.makedirs(os.path.join(tmp, ".ai/features/f/tasks"), exist_ok=True)
                with open(os.path.join(tmp, ".ai/features/f", name), "w") as fh:
                    fh.write(text)
            return facts(tmp, "f")
        todo = "01-a: DONE\n02-b: TODO\n"
        f = nits("---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · x\n", todo)
        assert f["move"] == ("fix", "F-1", "only should-fix and nits open") and not dev_complete(f), f["move"]
        assert nits("---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · x\n", "01-a: DONE\n02-b: IN_PROGRESS\n")["phase"] == "fix"
        assert nits("---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · x   [DISPUTED]\n", todo)["phase"] == "dev", "a dispute waits on the reviewer"
        assert nits("---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · x   [ADDRESSED]\n", todo)["phase"] == "dev"
        assert nits("---\nstatus: APPROVED\n---\n", todo)["phase"] == "dev"
        f = nits("---\nstatus: APPROVED-WITH-NITS\n---\n### F-1 · nit · dead · x\n", "01-a: DONE\n02-b: DONE\n")
        assert f["phase"] == "fix" and dev_complete(f), "every task done: complete, as before"
        f = nits("---\nstatus: DRAFT\nnits-only: true\nhead: abc1234\n---\n### F-1 · nit · dead · x   [ADDRESSED]\n", "01-a: DONE\n02-b: DONE\n")
        assert f["move"] == ("review", "", "REVIEW.md is DRAFT"), "no git to tell what changed since the review: a full one"
    assert disputed("### F-1 – must-fix – bug   [DISPUTED]\n### F-2 · nit · x [DISPUTED]") == ["nit"], "a heading without separators is skipped"
    with tempfile.TemporaryDirectory() as tmp:  # a folder holding only a record: another project's feature, never one to specify
        os.makedirs(os.path.join(tmp, ".ai/features/shop"))
        with open(os.path.join(tmp, ".ai/features/shop/RECORD.md"), "w") as fh:
            fh.write("---\nfeature: shop\nfrom: web\nfrom-repo: acme/web\n---\n# Shop\n")
        f = facts(tmp, "shop")
        assert f["move"] == ("record", "", "this project's part of a feature specified in web") and not dev_complete(f), f["move"]
        r = report(tmp, "shop")
        assert "Phase:   record — this project's part of a feature specified in web" in r and "Next:    /sdd:go shop {the change}" in r, r
        assert "Spec:" not in r and "writes the spec" not in r, r
        assert feature_names(tmp) == ["shop"] and "shop  → record (from web)" in list_all(tmp), list_all(tmp)
    print("selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
