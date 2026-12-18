#!/usr/bin/env python3
"""Workflow state of the sdd feature cycle, read from `.ai/` — the deterministic half of /sdd:status.

    state.py [project] [feature] [--all]        run from the project (single-project) or from a hub

Single-project mode (no `.ai/projects.yml` in cwd): report on `[feature]` or on `.ai/.current-feature`;
`--all` lists every feature. Hub mode: no argument → cross-project overview with the umbrella rollup;
`[project]` → that project's report (the `[feature]` / `--all` slot then applies inside it).
Every project-level output lists the open epics (`EPIC.md` plans) of that project, before its `Next:` line when
it has one; `[feature]` naming an epic prints its line instead of a phase. A contract that moved in the hub is told on
the feature that builds on it, also through its epic (`contract()`): a closed one included.
Read-only: prints and exits. Also the library of flow.py: `move()` is the only copy of /sdd:go's next move, so
/sdd:status shows the step go would take. Self-check: `state.py --selftest` runs the fixtures under
../skills/status/evals/files.
"""
import os
import re
import subprocess
import sys
import tempfile

DONE_PHASES = {"done", "close"}  # the move once the review approved every task: close is a commit away
SHA = re.compile(r"[0-9a-f]{7,40}")  # base: and head: reach git only in this shape: never an option, never a revision expression
RECIPE = ".claude/skills/verify"  # the live check's run recipe: the review's own file, never the feature's code


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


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


def addressed_files(review):
    """Paths in the **File** line of every [ADDRESSED] or [DISPUTED] finding."""
    out, on = [], False
    for line in (review or "").splitlines():
        if line.startswith("### "):
            on = line.startswith("### F-") and ("[ADDRESSED]" in line or "[DISPUTED]" in line)
        elif on and line.startswith("**File**:"):
            out += [p.split(":")[0] for p in re.findall(r"`([^`]+)`", line) if not p.startswith(":")]  # `:117` is a line of the path before it
    return out


NITS_DONE = "nits-done"  # in .ai/.runs/{feature}/: the tasks DONE when flow.py verdict marked a review nits-only


def done_since(root, d, head):
    """Tasks flipped to DONE since `head`: the `+NN-slug: DONE` lines of progress.txt's diff. None when git does not
    track progress.txt, so it cannot tell."""
    prog = os.path.relpath(os.path.join(d, "progress.txt"), root)
    if git(root, "ls-files", "--error-unmatch", prog) is None:
        return None
    return re.findall(r"^\+([\w./-]+):\s*DONE\b", git(root, "diff", head, "--", prog) or "", re.M)


def beyond_nits(root, d, review, head):
    """Files changed since the review's `head:` — deleted and untracked ones included, .ai/ and the run recipe left out —
    that no [ADDRESSED] or [DISPUTED] finding names, plus every task finished since (a task added after the review: its
    code was never reviewed, whatever files it wrote): [] lets the fixes of a review that left only nits go to a light
    verification. When git does not track progress.txt (.ai/ ignored), the tasks DONE when the verdict marked the review
    (the `nits-done` list flow.py verdict wrote in .ai/.runs/{feature}/) stand in for the diff. None when git cannot tell
    and no such list exists: then a full review."""
    if not head or not SHA.fullmatch(head) or git(root, "cat-file", "-e", head + "^{commit}") is None:
        return None
    changed = git(root, "diff", "--name-only", "--relative", head)
    new = git(root, "ls-files", "--others", "--exclude-standard")
    done = done_since(root, d, head)
    if done is None:
        marked = read(os.path.join(root, ".ai/.runs", os.path.relpath(d, os.path.join(root, ".ai/features")), NITS_DONE))
        done = None if marked is None else [t for t, s in progress_lines(d) if s == "DONE" and t not in marked.split()]
    if changed is None or new is None or done is None:
        return None
    named = set(addressed_files(review))
    files = {p for p in (changed + new).splitlines() if p.strip() and not p.startswith((".ai/", RECIPE + "/")) and p not in named}
    return sorted(files) + [f"task {t}" for t in done]


def backlog_open(root):
    text = read(os.path.join(root, ".ai/BACKLOG.md"))
    if text is None:
        return None
    return len(re.findall(r"^### B-\d+ · open", text, re.M))


def git(root, *args):
    try:  # no stdin and a timeout: a credential or signing prompt fails instead of hanging the loop
        # quotePath off and UTF-8: git otherwise prints `città.js` as "citt\303\240.js", a path no file has
        r = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", *args], capture_output=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError):  # no git binary, or a timeout: as if git failed
        return None
    return r.stdout if r.returncode == 0 else None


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
    f["spec"] = frontmatter(spec) if spec is not None else None
    # Where the origin keys (`umbrella:`, `epic:`) live. A slice planned as an epic keeps them in EPIC.md, the STUB beside it is its seed.
    f["head"] = f["spec"] if spec is not None else {**stub_fm, **frontmatter(read(os.path.join(d, "EPIC.md")))}
    f["umbrella"] = (f["spec"] or {}).get("umbrella") or stub_fm.get("umbrella")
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
    # An APPROVED review closes only the code it saw: a commit after it (a task re-done, a re-plan) needs another review.
    if (f["review"] or {}).get("status") == "APPROVED":
        head = git_head(root)
        f["fresh"] = head is None or f["review"].get("head") == head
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
    spec · done (close when completed: true is on disk but not committed, with REVIEW.md APPROVED and every task DONE) · fix (open findings
    first, before any task) · plan · dev TASK · stop · close · verify (the fixes of a review that left only nits, nothing beyond
    their files changed since) · review."""
    spec, review = f["spec"], f["review"] or {}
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
    """Every task DONE, or closed — the `waiting:` threshold for cross-project dependencies."""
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
        if any(a in os.listdir(d) for a in ("SPEC.md", "STUB.md", "UMBRELLA.md", "EPIC.md", "progress.txt")):
            subs = [name]
        else:
            subs = [f"{name}/{c}" for c in sorted(os.listdir(d)) if os.path.isdir(os.path.join(d, c))]
        names += [n for n in subs if os.path.exists(os.path.join(fdir, n, "EPIC.md")) == epics]
    return names


def epic(root, slug):
    """(line, open, next feature) of the epic `slug`: open until every feature is `completed: true` (and, for the slice
    of an umbrella, the plan is on the hub's current contract), or `status: done` is written by hand; next = first row not closed, None for a draft or an unknown table."""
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
    moved = contract(root, facts(root, slug))  # the slice of an umbrella: the plan itself owes the contract's changes
    if moved:
        notes.append(f"{moved[0]} — /sdd:go {slug}")
    line, nxt = rollup(slug, rows, state, notes, "features")
    return (line or f"  {slug} → closed (every feature completed)"), line is not None, nxt


def epic_block(root):
    """The `Epics (N open):` lines of every project-level output (before its `Next:` line when it has one); none without an open epic."""
    lines = [line for line, is_open, _ in (epic(root, e) for e in feature_names(root, epics=True)) if is_open]
    return ["", f"Epics ({len(lines)} open):"] + lines if lines else []


def req_count(spec):
    """The distinct REQ-N of the Functional Requirements section (the whole SPEC without one)."""
    m = re.search(r"^## Functional Requirements[^\n]*\n(.*?)(?=^## |\Z)", spec or "", re.M | re.S)
    return len(set(re.findall(r"REQ-\d+", m.group(1) if m else spec or "")))


def report(root, feature):
    if os.path.exists(os.path.join(root, ".ai/features", feature, "EPIC.md")):
        return f"Epic:    {epic(root, feature)[0].strip()}\n\nNext:    /sdd:status <feature> for a feature of the plan · /sdd:go {feature} to revise the plan"
    f = facts(root, feature)
    if f is None:
        return "\n".join([f"Feature '{feature}' not found under .ai/features/.", f"Available: {', '.join(feature_names(root)) or '(none)'}"] + epic_block(root))
    verb, arg, why = f["move"]
    out = [f"Feature: {feature}" + (f"  (from umbrella: {f['umbrella']})" if f["umbrella"] else ""),
           f"Phase:   {verb}" + (f" {arg}" if verb == "dev" else "") + (f" — {why}" if verb != "done" else ""), ""]
    moved = contract(root, f)
    if moved:
        out.append(f"Umbrella: {moved[0]} — /sdd:go {moved[1] or feature} absorbs the changes")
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
           "done": "/sdd:go  (describe the next feature — this cycle is closed)"}[verb]
    if verb == "done" and f["head"].get("epic"):  # the epic the feature names, never a search: several may be open
        after = epic(root, f["head"]["epic"])[2]
        if after:
            nxt = f"/sdd:go {after}  (next feature of epic {f['head']['epic']})"
    part = next_part(root, f) if verb == "done" else None
    if part:  # one part of a feature across projects closed: the next one is built from this same session
        nxt = f"/sdd:go  (next part of {f['umbrella'] or f['head'].get('epic')}: {part[0]}, in {part[1]})"
    if moved and verb == "done":  # closed is not settled: never "describe the next feature" over a contract that moved
        nxt = f"/sdd:go {moved[1] or feature}  (absorbs the contract that changed after this feature closed)"
    out += epic_block(root) + ["", f"Next:    {nxt}"]
    return "\n".join(out)


def list_all(root):
    current = (read(os.path.join(root, ".ai/.current-feature")) or "").strip()
    names = feature_names(root)
    out = [f"Features ({len(names)}):"]
    w = max((len(n) for n in names), default=0)
    for n in names:
        f = facts(root, n)
        p = f["progress"]
        detail = f"{p['DONE']}/{sum(p.values())} tasks" if sum(p.values()) else "no tasks yet"
        rev = f"REVIEW: {f['review'].get('status')}" if f["review"] is not None else "REVIEW: none"
        out.append(f"  {'*' if n == current else ' '}{n.ljust(w)}  → {f['phase']} ({detail}, {rev})")
    b = backlog_open(root)
    if b:
        out.append(f"Backlog: {b} open deferred item(s)")
    return "\n".join(out + epic_block(root))


def registry(hub):
    """`.ai/projects.yml` → ordered [(name, abs_path, description)]. Flat two-level YAML, no dependency."""
    text = read(os.path.join(hub, ".ai/projects.yml")) or ""
    projects, level = [], None
    for line in text.splitlines():
        m = re.match(r"^(\s+)([^\s:#][^:]*?):\s*(.*?)\s*$", line)
        if not m or line.lstrip().startswith("#"):
            continue
        indent, key, value = len(m.group(1)), m.group(2), m.group(3)
        quoted = re.match(r"""^(['"])(.*)\1\s*(?:#.*)?$""", value)
        value = quoted.group(2) if quoted else re.sub(r"(?:^|\s+)#.*$", "", value)  # `path: ../web   # the storefront`
        level = indent if level is None else level
        if indent == level and not value:  # a name is told by its indent: `web.app:` is one, an empty `description:` below is not
            projects.append([key, "", ""])
        elif indent > level and key in ("path", "description") and projects:
            projects[-1][1 if key == "path" else 2] = value
    out = []
    for n, p, d in projects:
        out.append((n, os.path.normpath(p if os.path.isabs(p) else os.path.join(hub, p)), d))
    return out


def hub_of(root):
    """The nearest parent folder whose `.ai/projects.yml` registers `root`, or None."""
    root = os.path.realpath(root)
    d = os.path.dirname(root)
    while d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, ".ai/projects.yml")):
            return d if any(os.path.realpath(p) == root for _, p, _ in registry(d)) else None
        d = os.path.dirname(d)
    return None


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


def home(root, head):
    """The folder whose `.ai/features/` holds the UMBRELLA.md a slice (its SPEC, STUB or EPIC frontmatter) builds on:
    its `umbrella-home`, a path relative to `root`; without the key, the hub that registers `root`. None when neither."""
    if not head.get("umbrella"):
        return None
    rel = head.get("umbrella-home")
    return os.path.normpath(os.path.join(os.path.realpath(root), rel)) if rel else hub_of(root)


def umbrella_of(root, f):
    """(the frontmatter holding `f`'s origin keys, the epic it goes through or None, the umbrella's home and its UMBRELLA.md
    path, both None without one)."""
    head, via = f["head"], None
    if not head.get("umbrella") and head.get("epic"):
        via = head["epic"]
        head = frontmatter(read(os.path.join(root, ".ai/features", via, "EPIC.md")))
    hub = home(root, head)
    return head, via, hub, os.path.join(hub, ".ai/features", head["umbrella"], "UMBRELLA.md") if hub else None


def contract(root, f):
    """(`contract vX, umbrella vY in {UMBRELLA.md}`, the epic it goes through or None) once the hub's contract moved past the
    version `f` builds on: its own `umbrella-version`, or the one of the EPIC.md its `epic:` names. None otherwise.
    The only copy of this test inside a project: /sdd:status prints it, flow.py step reads it for a closed feature."""
    head, via, _, path = umbrella_of(root, f)
    if not path:
        return None
    sv, uv = head.get("umbrella-version"), frontmatter(read(path)).get("version")
    return (f"contract v{sv}, umbrella v{uv} in {path}", via) if older(sv, uv) else None


def next_part(root, f):
    """(project, its root) of another project's part of the same umbrella that comes before going on here: for a closed
    feature, the umbrella's first part still open (go builds them one after the other from one session); for an open
    one, the first part it depends on that is not built yet. None otherwise."""
    head, _, hub, path = umbrella_of(root, f)
    text = read(path) if path else None
    if not text or frontmatter(text).get("status") in ("draft", "done"):
        return None
    roots = {n: p for n, p, _ in registry(hub)}
    found = slices(head["umbrella"], text, roots)
    if not found:
        return None
    rows, state, notes = found
    if f["phase"] == "done":  # not on close: its own close comes first
        nxt = rollup(head["umbrella"], rows, state, notes, "slices")[1]
    else:  # still open: the first part this one depends on that is not built yet
        mine = [deps for name, deps in rows if name in roots and os.path.realpath(roots[name]) == os.path.realpath(root)]
        nxt = next((d for d in (mine[0] if mine else []) if state.get(d) and not dev_complete(state[d])), None)
    return (nxt, roots[nxt]) if nxt and os.path.realpath(roots[nxt]) != os.path.realpath(root) else None


def umbrella_check(root, f):
    """(its UMBRELLA.md, [(project, its root)] of every part in table order) when `f` is the last part of an umbrella to
    close: `f` owes its close (for a part planned as an epic, the plan's last open feature does), every other part is
    closed on the umbrella's current version, and two or more registered projects hold a part. Then every part runs
    together for a live check before that close; None otherwise. The only copy of this test: flow.py step reads it."""
    if f["phase"] != "close":
        return None
    head, _, hub, path = umbrella_of(root, f)
    text = read(path) if path else None
    if not text or frontmatter(text).get("status") != "approved":
        return None
    roots = {n: p for n, p, _ in registry(hub)}
    found = slices(head["umbrella"], text, roots)
    if not found or found[2] or len(found[0]) < 2:  # a note: a project outside the registry, a part on an older contract
        return None
    rows, state, _ = found
    mine = [n for n, _ in rows if os.path.realpath(roots[n]) == os.path.realpath(root)]
    if len(mine) != 1 or state[mine[0]]["phase"] not in DONE_PHASES:
        return None
    if any(state[n]["phase"] != "done" for n, _ in rows if n != mine[0]):
        return None
    return path, [(n, roots[n]) for n, _ in rows]


def table(text, title, deps_col, names=None):
    """Rows of the `## {title}` table → [(name in column 2, [dependencies in column `deps_col + 1`])], in table order.
    A dependency is a whole name among `names` (default: the table's own) — `app` never matches inside `app-b`."""
    m = re.search(rf"^## {title}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return None
    rows = [r for r in m.group(1).splitlines() if r.startswith("|") and not re.match(r"^\|\s*(#|-)", r)]
    rows = [cells for cells in ([c.strip().strip("`") for c in r.strip("|").split("|")] for r in rows) if len(cells) > deps_col]
    names = names or [cells[1] for cells in rows]
    out = []
    for cells in rows:
        deps = [n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", cells[deps_col])] if cells[deps_col].lower() != "none" else []
        out.append((cells[1], deps))
    return out or None


def rollup(slug, rows, state, notes, unit):
    """(`  {slug} → done/total {unit} · next or waiting · notes`, next row) for a plan whose rows map to `state`
    (facts, None when anomalous); (None, None) once every row is `done` and nothing is anomalous: nobody has to say so."""
    if not notes and all(f and f["phase"] in DONE_PHASES for f in state.values()):  # close: approved, go's close commit still owed
        return None, None
    done = sum(1 for f in state.values() if f and f["phase"] in DONE_PHASES)
    line, nxt = f"  {slug} → {done}/{len(rows)} {unit}", None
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


def slices(slug, text, roots):
    """(rows of the umbrella's Slices table, {project: facts or None when anomalous}, notes), or None without the table."""
    version_now = frontmatter(text).get("version")
    rows = table(text, "Slices", 4, list(roots))
    if not rows:
        return None
    state, notes = {}, []
    for proj, _ in rows:
        if proj not in roots:
            state[proj] = None
            notes.append(f"{proj}: unregistered")
            continue
        sd = os.path.join(roots[proj], ".ai/features", slug)
        if not os.path.isdir(sd):
            state[proj] = None
            notes.append(f"{proj}: missing")
            continue
        f = facts(roots[proj], slug)
        head = f["head"]
        if head.get("umbrella") != slug:
            state[proj] = None
            notes.append(f"{proj}: name-collision")
            continue
        state[proj] = f
        planned = os.path.exists(os.path.join(sd, "EPIC.md"))  # the slice is an epic: open as long as its plan is
        if planned:
            f["phase"] = "epic" if epic(roots[proj], slug)[1] else "done"
        # A slice built on an older contract: its spec, or its plan, has to absorb the umbrella's changes.
        if older(head.get("umbrella-version"), version_now):
            notes.append(f"{proj}: contract v{head['umbrella-version']}, umbrella v{version_now} — /sdd:go {slug + ' ' if planned else ''}in {proj}")
    return rows, state, notes


def umbrella_block(hub):
    """Every `.ai/features/{slug}/UMBRELLA.md` of this folder still open: not every slice closed on the umbrella's
    current version (a `status: done` written by hand closes it too)."""
    roots = {n: p for n, p, _ in registry(hub)}
    fdir = os.path.join(hub, ".ai/features")
    umb = []
    for slug in sorted(os.listdir(fdir)) if os.path.isdir(fdir) else []:
        text = read(os.path.join(fdir, slug, "UMBRELLA.md"))
        if text is None:
            continue
        status = frontmatter(text).get("status", "")
        if status == "done":
            continue
        if status == "draft":
            umb.append(f"  {slug} → draft — resume with /sdd:go")
            continue
        found = slices(slug, text, roots)
        if not found:
            umb.append(f"  {slug} → slices: unknown (no Slices table)")
            continue
        line = rollup(slug, found[0], found[1], found[2], "slices")[0]
        if line:
            umb.append(line)
    return ["", f"Umbrellas ({len(umb)} open):"] + umb if umb else []


def overview(hub):
    reg = registry(hub)
    names = [n for n, _, _ in reg]
    roots = {n: p for n, p, _ in reg}
    out = [f"Projects: {len(reg)}", ""]
    w = max((len(n) for n in names), default=0)
    for n, p, _ in reg:
        cf = (read(os.path.join(p, ".ai/.current-feature")) or "").strip()
        f = facts(p, cf) if cf else None
        if f is None:
            out.append(f"  {n.ljust(w)}  → (no active feature)")
            continue
        pr = f["progress"]
        tasks = f"{pr['DONE']}/{sum(pr.values())} tasks" if sum(pr.values()) else "no tasks"
        rev = f"{f['open']['must-fix']} must-fix open" if f["review"] is not None and f["open"]["must-fix"] else ("REVIEW: " + (f["review"].get("status", "?") if f["review"] is not None else "none"))
        line = f"  {n.ljust(w)}  → {f['phase'].ljust(16)} {cf} ({tasks} · {rev})"
        dep = (f["spec"] or {}).get("umbrella-depends-on")
        if dep and "/" in dep:
            dp, df = dep.split("/", 1)
            other = facts(roots[dp], df) if dp in roots else None
            if other is None or not dev_complete(other):
                line += f" · waiting: {dp}"
        b = backlog_open(p)
        if b:
            line += f" · backlog: {b}"
        out.append(line)
    out += umbrella_block(hub)
    out += ["", "Next: /sdd:status <project> for detail · /sdd:go for a feature across these projects, or to go on with an open one"]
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
        if match:
            root, args = match[0], args[1:]
        elif (args and facts(cwd, args[0])) or (own and not args and not flags):
            # a project that lists its neighbours: its own report, then the features it shares with them
            print("\n".join([report(cwd, args[0] if args else own)] + umbrella_block(cwd)))
            return 0
        elif not args and not (flags and feature_names(cwd)):  # --all in a project with features of its own lists them
            print(overview(cwd))
            return 0
        elif not args:
            root = cwd
        else:
            print(f"'{args[0]}' is neither a registered project nor a feature here. Registry: {', '.join(n for n, _, _ in reg) or '(empty)'}")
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
    assert "Projects: 2" in o and "plan" in a and "billing" in a and "app-b  → (no active feature)" in o and "Umbrellas" not in o, o
    with tempfile.TemporaryDirectory() as tmp:  # umbrella closes by itself; an older contract keeps it open
        def put(path, text):
            os.makedirs(os.path.dirname(os.path.join(tmp, path)), exist_ok=True)
            with open(os.path.join(tmp, path), "w") as f:
                f.write(text)
        put("hand/.ai/projects.yml", "projects:\n  # the two apps\n  web.app:   # storefront\n    path: ../web   # the storefront\n    description:\n"
                                     "  api:\n    path: 'apps/api'  # quoted\n    description: \"Orders: the API\"\n")
        hand = os.path.join(tmp, "hand")
        assert registry(hand) == [("web.app", os.path.normpath(os.path.join(hand, "../web")), ""), ("api", os.path.join(hand, "apps/api"), "Orders: the API")], registry(hand)
        put("hub/.ai/projects.yml", "projects:\n  a:\n    path: a\n  b:\n    path: ../b\n")  # one inside the hub, one beside it
        slices_md = "## Slices\n| # | Project | Mission | Owns | Depends on |\n|---|---|---|---|---|\n| 1 | a | x | x | none |\n| 2 | b | x | x | a |\n"
        for slug, va, vb in (("closed", "1.1", "1.1"), ("drift", "1.0", "1.1"), ("legacy", None, None)):
            put(f"hub/.ai/features/{slug}/UMBRELLA.md", f"---\numbrella: {slug}\nversion: 1.1\nstatus: approved\n---\n{slices_md}")
            for p, v in (("a", va), ("b", vb)):
                put(f"{'hub/' if p == 'a' else ''}{p}/.ai/features/{slug}/SPEC.md", f"---\nfeature: {slug}\nstatus: approved\ncompleted: true\numbrella: {slug}\n"
                    + (f"umbrella-version: {v}\n" if v else "") + "---\n- REQ-1: x\n")
        o = overview(os.path.join(tmp, "hub"))
        assert "Umbrellas (1 open):" in o and "closed →" not in o and "legacy →" not in o, o
        assert "drift → 2/2 slices · a: contract v1.0, umbrella v1.1 — /sdd:go in a" in o, o
        assert f"Umbrella: contract v1.0, umbrella v1.1 in {os.path.realpath(os.path.join(tmp, 'hub'))}" in report(os.path.join(tmp, "hub/a"), "drift")
        assert "Umbrella:" not in report(os.path.join(tmp, "hub/a"), "closed") and hub_of(os.path.join(tmp, "b")) is None
        # A slice planned as an epic: the contract version lives in its EPIC.md (the hub's STUB beside it is only the seed).
        put("hub2/.ai/projects.yml", "projects:\n  a:\n    path: a\n  b:\n    path: b\n")
        put("hub2/.ai/features/relay/UMBRELLA.md", f"---\numbrella: relay\nversion: 1.1\nstatus: approved\n---\n{slices_md}")
        put("hub2/b/.ai/features/relay/SPEC.md", "---\nfeature: relay\nstatus: approved\ncompleted: true\numbrella: relay\numbrella-version: 1.1\n---\n")
        h2, a2 = os.path.realpath(os.path.join(tmp, "hub2")), os.path.join(tmp, "hub2/a")
        feats = "## Features\n| # | Feature | Mission | Depends on |\n|---|---|---|---|\n| 1 | relay-in | x | none |\n| 2 | relay-out | x | none |\n"
        relay = "---\nepic: relay\nversion: {0}\nstatus: approved\numbrella: relay\numbrella-version: {0}\n---\n" + feats
        closed = "---\nfeature: {0}\nstatus: {1}\ncompleted: {2}\nepic: relay\nepic-version: {3}\n---\n- REQ-1: x\n"
        put("hub2/a/.ai/features/relay/EPIC.md", relay.format("1.0"))
        put("hub2/a/.ai/features/relay/STUB.md", "---\numbrella: relay\numbrella-version: 1.0\nfeature: relay\nstatus: stub\nproject: a\n---\n")
        for n in ("relay-in", "relay-out"):
            put(f"hub2/a/.ai/features/{n}/SPEC.md", closed.format(n, "approved", "true", "1.0"))
            put(f"hub2/a/.ai/features/{n}/REVIEW.md", "---\nstatus: APPROVED\n---\n")
            put(f"hub2/a/.ai/features/{n}/progress.txt", "01-a: DONE\n")
        moved = f"contract v1.0, umbrella v1.1 in {h2}/.ai/features/relay/UMBRELLA.md — /sdd:go relay"
        r = report(a2, "relay-in")  # closed, and the contract moved under its epic
        assert "Phase:   done" in r and f"Umbrella: {moved} absorbs the changes" in r, r
        assert r.endswith("Next:    /sdd:go relay  (absorbs the contract that changed after this feature closed)"), r
        assert f"Epics (1 open):\n  relay → 2/2 features · {moved}" in r, r  # every feature closed, the epic still owes the contract
        assert report(a2, "relay").startswith(f"Epic:    relay → 2/2 features · {moved}\n"), report(a2, "relay")
        assert "relay → 1/2 slices · next: a (epic) · a: contract v1.0, umbrella v1.1 — /sdd:go relay in a" in overview(h2), overview(h2)
        # The epic absorbed it (the STUB still says 1.0): the flag clears; the closed feature the user confirmed goes back to its spec.
        put("hub2/a/.ai/features/relay/EPIC.md", relay.format("1.1"))
        put("hub2/a/.ai/features/relay-in/SPEC.md", closed.format("relay-in", "draft", "false", "1.0"))
        r = report(a2, "relay-in")
        assert "Phase:   spec" in r and "Umbrella:" not in r and r.endswith("Next:    /sdd:go relay-in  (resumes the interview)"), r
        assert "  relay → 1/2 features · next: relay-in (spec) · relay-in: plan v1.0, epic v1.1 — /sdd:go relay-in" in r, r
        assert "Umbrella:" not in report(a2, "relay-out") and "Phase:   done" in report(a2, "relay-out"), "untouched: history"
        assert "relay → 1/2 slices · next: a (epic)" in overview(h2) and "contract" not in overview(h2), overview(h2)
        put("hub2/a/.ai/features/relay-in/SPEC.md", closed.format("relay-in", "approved", "true", "1.1"))
        assert "Umbrellas" not in overview(h2) and "Epics" not in report(a2, "relay-in"), overview(h2)  # the epic closed: so did its slice
        # A part planned as an epic: the live check comes with the close of the plan's last open feature.
        put("hub2/a/.ai/features/relay-out/SPEC.md", closed.format("relay-out", "approved", "false", "1.1"))
        put("hub2/a/.ai/features/relay-out/tasks/01-a.md", "# Task 01\n")
        out_check = lambda: umbrella_check(a2, facts(a2, "relay-out"))
        assert out_check() == (f"{h2}/.ai/features/relay/UMBRELLA.md", [("a", os.path.join(h2, "a")), ("b", os.path.join(h2, "b"))]), out_check()
        put("hub2/a/.ai/features/relay-in/SPEC.md", closed.format("relay-in", "approved", "false", "1.1"))
        assert out_check() is None, "another feature of the plan still open: not the part's last close"
        put("hub2/a/.ai/features/relay-in/SPEC.md", closed.format("relay-in", "approved", "true", "1.1"))
        put("hub2/a/.ai/features/relay-out/SPEC.md", closed.format("relay-out", "approved", "true", "1.0"))
        os.remove(os.path.join(tmp, "hub2/a/.ai/features/relay-out/tasks/01-a.md"))
        # No hub: the contract lives in the project the work started from (web), which lists itself and its neighbour.
        put("web/.ai/projects.yml", "projects:\n  web:\n    path: .\n  api:\n    path: ../api\n")
        track = "## Slices\n| # | Project | Mission | Owns | Depends on |\n|---|---|---|---|---|\n| 1 | api | x | x | none |\n| 2 | web | x | x | api |\n"
        put("web/.ai/features/track/UMBRELLA.md", "---\numbrella: track\nversion: 1.1\nstatus: approved\n---\n" + track)
        part = "---\nfeature: track\nstatus: approved\ncompleted: {0}\numbrella: track\numbrella-version: {1}\numbrella-home: {2}\n---\n- REQ-1: x\n"
        put("web/.ai/features/track/SPEC.md", part.format("false", "1.1", "."))  # the starting project's part: same folder as the contract
        put("api/.ai/features/track/SPEC.md", part.format("true", "1.0", "../web"))
        web, api = os.path.realpath(os.path.join(tmp, "web")), os.path.realpath(os.path.join(tmp, "api"))
        r = report(api, "track")
        assert f"Umbrella: contract v1.0, umbrella v1.1 in {web}/.ai/features/track/UMBRELLA.md" in r, r  # found through umbrella-home
        put("api/.ai/features/track/SPEC.md", part.format("true", "1.1", "../web"))
        r = report(api, "track")
        assert next_part(api, facts(api, "track")) == ("web", web) and r.endswith(f"Next:    /sdd:go  (next part of track: web, in {web})"), r
        assert "  track → 1/2 slices · next: web (plan)" in "\n".join(umbrella_block(web)), umbrella_block(web)
        put("web/.ai/features/track/SPEC.md", part.format("true", "1.1", "."))
        assert next_part(web, facts(web, "track")) is None and next_part(api, facts(api, "track")) is None and umbrella_block(web) == []
        put("api/.ai/features/track/SPEC.md", part.format("false", "1.1", "../web"))
        assert next_part(web, facts(web, "track")) == ("api", api), "the other way round"
        put("web/.ai/features/track/SPEC.md", part.format("false", "1.1", "."))
        assert next_part(web, facts(web, "track")) == ("api", api) and next_part(api, facts(api, "track")) is None, "open: web waits on api, api on nobody"
        # The last part reaching its close, every other part closed on the current contract: every part runs together first.
        put("api/.ai/features/track/SPEC.md", part.format("true", "1.1", "../web"))
        owed = {"progress.txt": "01-a: DONE\n", "tasks/01-a.md": "# Task 01\n", "REVIEW.md": "---\nstatus: APPROVED\n---\n"}
        for n, t in owed.items():
            put(f"web/.ai/features/track/{n}", t)
        check = lambda p: umbrella_check(p, facts(p, "track"))
        assert facts(web, "track")["phase"] == "close" and check(web) == (f"{web}/.ai/features/track/UMBRELLA.md", [("api", api), ("web", web)]), check(web)
        assert check(api) is None, "a closed part: its own close already ran"
        put("api/.ai/features/track/SPEC.md", part.format("true", "1.0", "../web"))
        assert check(web) is None, "a part closed on an older contract: this is not the last close yet"
        put("api/.ai/features/track/SPEC.md", part.format("false", "1.1", "../web"))
        assert check(web) is None, "another part still open"
        put("api/.ai/features/track/SPEC.md", part.format("true", "1.1", "../web"))
        put("web/.ai/features/track/UMBRELLA.md", "---\numbrella: track\nversion: 1.1\nstatus: approved\n---\n" + track.replace("| 1 | api |", "| 1 | crm |"))
        assert check(web) is None, "one registered project: the other system is outside, nothing to start together"
        put("web/.ai/features/track/UMBRELLA.md", "---\numbrella: track\nversion: 1.1\nstatus: approved\n---\n" + track)
        for n in owed:
            os.remove(os.path.join(web, ".ai/features/track", n))
        put("api/.ai/features/track/SPEC.md", part.format("false", "1.1", "../web"))
        put("web/.ai/.current-feature", "track\n")
        import contextlib, io
        def run(*argv):
            buf, here = io.StringIO(), os.getcwd()
            os.chdir(web)
            try:
                with contextlib.redirect_stdout(buf):
                    main(list(argv))
            finally:
                os.chdir(here)
            return buf.getvalue()
        assert run().startswith("Feature: track") and "Umbrellas (1 open):" in run(), run()  # its own report, then the shared features
        assert run("api", "track").startswith("Feature: track") and "Phase:   plan" in run("api", "track"), run("api", "track")  # a neighbour by name
        assert run("track").startswith("Feature: track") and "neither a registered project" in run("nope")
        assert "track" in run("--all") and "Projects: 2" not in run("--all"), "--all lists this project's features, not the overview"
        os.remove(os.path.join(web, ".ai/.current-feature"))
        assert run().startswith("Projects: 2"), run()  # nothing of its own open: the overview
        for status in ("superseded\nsuperseded-by: relay-out", "draft"):  # closed stays closed whatever its status
            put("hub2/a/.ai/features/relay-in/SPEC.md", closed.format("relay-in", status, "true", "1.1"))
            assert "Phase:   done" in report(a2, "relay-in"), report(a2, "relay-in")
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
    deps = dict(table("## Slices\n| # | Project | M | O | Depends on |\n| 1 | app | x | x | none |\n| 2 | app-b | x | x | none |\n"
                      "| 3 | c | x | x | `app-b` slice |\n", "Slices", 4, ["app", "app-b", "c"]))
    assert deps["c"] == ["app-b"], deps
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
    print("selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
