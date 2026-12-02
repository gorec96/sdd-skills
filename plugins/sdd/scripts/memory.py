#!/usr/bin/env python3
"""Project memory (`.ai/memory/`): the mechanical half of the memory agent.

  init ROOT [--settings]       folders, indexes, AGENTS.md block, @AGENTS.md import, .gitignore line;
                               --settings (only the memory agent): autoMemoryEnabled false in .claude/settings.json
  index DIR                    rebuild DIR/MEMORY.md from the area files; DIR is .ai/memory or .ai/memory.local
  split-context ROOT MAP.json  move every .ai/CONTEXT.md term into area files, then delete CONTEXT.md; a term the
                               memory already defines otherwise stops it, nothing written
  automem ROOT                 list Claude Code's auto-memory files for ROOT: the `autoMemoryDirectory` the settings
                               name, or else under CLAUDE_CONFIG_DIR (~/.claude when unset), kept per repository: a
                               worktree or a subfolder reads the main checkout's
  engram ROOT OUT.json         export ROOT's engram observations, minus the noise, to OUT.json: those of its sessions,
                               and by ROOT's folder name those of no session in another folder of this computer
  show OUT.json ID...          print the full content of those observations
  --selftest

Format and rules: _shared/memory.md and memory-protocol.md.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROTOCOL = os.path.join(HERE, "..", "_shared", "memory-protocol.md")
BEGIN, END = "<!-- sdd:memory -->", "<!-- /sdd:memory -->"
LEGACY = ("<!-- ncore:memory -->", "<!-- /ncore:memory -->")  # the plugin's former name: init renames them
DIRS = (".ai/memory", ".ai/memory.local")
IGNORE = ".ai/memory.local/"
NOISE_TYPES = {"session_summary"}
NOISE_TITLE = re.compile(r"(?i)^\s*(release|rilascio|bump|merged?|mergiato|pr #)")


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except OSError:
        return None


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


# ---------- init ----------

def block():
    return f"{BEGIN}\n{read(PROTOCOL).strip()}\n{END}\n"


CEILING = None  # the selftest's fence: the folder above which no instruction file is looked for


def imports(text, folder):
    """The files a CLAUDE.md imports with `@path` on a line or a list item of its own, outside code: the forms Claude
    Code's documentation shows. A relative path resolves against the folder of the file that holds it."""
    text = re.sub(r"`[^`\n]*`", "", re.sub(r"(?s)```.*?```", "", text))
    paths = (os.path.expanduser(m) for m in re.findall(r"(?m)^[ \t]*(?:[-*][ \t]+)?@(\S+)[ \t\r]*$", text))
    return {os.path.realpath(p if os.path.isabs(p) else os.path.join(folder, p)) for p in paths}


def instruction_files(root):
    """The files that keep Claude Code from reading AGENTS.md on its own, nearest first: CLAUDE.md, .claude/CLAUDE.md
    and CLAUDE.local.md in the project and in every folder above it; the user's own ~/.claude/CLAUDE.md does not count."""
    out, d, own = [], os.path.realpath(root), os.path.realpath(os.path.expanduser("~/.claude/CLAUDE.md"))
    while True:
        out += [f for f in (os.path.join(d, n) for n in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"))
                if os.path.isfile(f) and os.path.realpath(f) != own]
        if d == os.path.dirname(d) or (CEILING and os.path.realpath(CEILING) == os.path.dirname(d)):
            return out
        d = os.path.dirname(d)


def init(root, settings=False):
    agents = os.path.join(root, "AGENTS.md")
    try:  # every file this run may rewrite is read before the first write: one that is not UTF-8 stops it with nothing changed
        for f in [agents, os.path.join(root, ".gitignore"), os.path.join(root, ".claude", "settings.json"),
                  os.path.join(root, "CLAUDE.md"), os.path.join(root, ".claude", "CLAUDE.md")]:
            read(f)
    except UnicodeDecodeError:
        print(f"{os.path.relpath(f, root)} is not UTF-8: convert it, then run again. Nothing written.", file=sys.stderr)
        return 1
    text, new = read(agents), block()
    original = text
    if text is not None and BEGIN not in text and END not in text:
        text = text.replace(LEGACY[0], BEGIN).replace(LEGACY[1], END)
    marks = (text.count(BEGIN), text.count(END)) if text is not None else (0, 0)
    if marks not in ((0, 0), (1, 1)) or (marks == (1, 1) and text.index(BEGIN) > text.index(END)):
        print(f"AGENTS.md: the {BEGIN} … {END} markers are broken (missing, repeated or out of order): "
              "fix them by hand, nothing written", file=sys.stderr)
        return 1
    done = []
    for d in DIRS:
        idx = os.path.join(root, d, "MEMORY.md")
        if not os.path.exists(idx):
            index(os.path.join(root, d))
            done.append(f"created {d}/MEMORY.md")

    if text is None:
        write(agents, new)
        done.append("created AGENTS.md with the memory protocol")
    elif marks == (1, 1):
        head, rest = text.split(BEGIN, 1)
        updated = head + new.rstrip("\n") + rest.split(END, 1)[1]
        if updated != original:
            write(agents, updated)
            done.append("updated the memory protocol in AGENTS.md")
    else:
        write(agents, text.rstrip("\n") + "\n\n" + new)
        done.append("added the memory protocol to AGENTS.md")

    # No instruction file: Claude Code reads AGENTS.md on its own. With one, here or in a folder above, AGENTS.md is
    # hidden unless one of them imports it (or is the same file: AGENTS.md symlinked to CLAUDE.md).
    hiding, target = instruction_files(root), os.path.realpath(agents)

    def brings(f):  # a file above the project that cannot be read as text imports nothing: it is never ours to refuse on
        try:
            return os.path.realpath(f) == target or target in imports(read(f) or "", os.path.dirname(f))
        except UnicodeDecodeError:
            return False
    if hiding and not any(brings(f) for f in hiding):
        here = [f for f in hiding if os.path.dirname(f) in (os.path.realpath(root), os.path.join(os.path.realpath(root), ".claude"))
                and not f.endswith("CLAUDE.local.md")]
        if here:  # the project's own file: CLAUDE.md first, else .claude/CLAUDE.md, with the path as that file sees it
            line = "@" + os.path.relpath(target, os.path.dirname(here[0])).replace(os.sep, "/")
            write(here[0], line + "\n\n" + read(here[0]))
            done.append(f"added {line} to {os.path.relpath(here[0], os.path.realpath(root))}")
        else:  # what hides it is personal (CLAUDE.local.md) or sits in a folder above: never edited — the project gets its own file
            write(os.path.join(root, "CLAUDE.md"), "@AGENTS.md\n")
            done.append(f"created CLAUDE.md with @AGENTS.md: {hiding[0]} keeps Claude Code from reading AGENTS.md on its own")

    gi = os.path.join(root, ".gitignore")
    text = read(gi) or ""
    linked = os.path.islink(os.path.join(root, ".ai"))  # git does not look past a link: an ignore line under it does nothing
    if IGNORE not in text.split() and not linked and not ignored(root, IGNORE):
        write(gi, (text.rstrip("\n") + "\n" if text.strip() else "") + IGNORE + "\n")
        done.append(f"added {IGNORE} to .gitignore")
    if ignored(root, ".ai/memory/"):
        done.append("note: git ignores .ai/memory/ here, so the project memory stays on this machine and is never committed")

    # Claude Code's own auto-memory is a second, private store no other agent or teammate sees. Only
    # the memory agent turns it off: the other agents call init too, and must not flip a team-wide setting unasked.
    settings = os.path.join(root, ".claude", "settings.json") if settings else None
    text = read(settings) if settings else None
    try:
        conf = json.loads(text) if text and text.strip() else {}
    except ValueError:
        conf = None
    if not settings:
        pass
    elif not isinstance(conf, dict):
        done.append("note: .claude/settings.json is not a JSON object, left as is: add \"autoMemoryEnabled\": false by hand")
    elif "autoMemoryEnabled" not in conf:  # an explicit value, either way, is the team's choice
        conf["autoMemoryEnabled"] = False
        first = re.search(r"(?m)^([ \t]+)\S", text or "")  # keep the file's own indentation, 2 when it has none
        write(settings, json.dumps(conf, indent=first.group(1) if first else 2, ensure_ascii=False) + "\n")
        done.append("set autoMemoryEnabled: false in .claude/settings.json")

    print("\n".join(done) if done else "memory: already set up")
    return 0


def ignored(root, path):
    """True when git ignores `path` in `root` (False outside a git repo or without git)."""
    if os.path.islink(os.path.join(root, ".ai")) and path.startswith(".ai/"):
        path = ".ai"  # under a link git answers nothing: the link itself is what it tracks or ignores
    try:
        return subprocess.run(["git", "-C", root, "check-ignore", "-q", "--no-index", path],
                              capture_output=True, stdin=subprocess.DEVNULL, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


# ---------- index ----------

def parse_area(text):
    title = scope = ""
    terms, fence, body = [], False, False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        elif fence:
            continue
        elif line.startswith("# ") and not title:
            title = line[2:].strip()
        elif line.startswith("### "):
            terms.append(line[4:].strip())
            body = True
        elif line.startswith("#"):
            body = True
        elif title and not scope and not body and line.strip():  # only before the first section: never a term or a bullet
            scope = line.strip()
    return title, scope, terms


def areas(d):
    try:
        names = sorted(n for n in os.listdir(d) if n.endswith(".md") and n != "MEMORY.md")
    except OSError:
        return []
    return [(n, *parse_area(read(os.path.join(d, n)) or "")) for n in names]


def index(d):
    lines = ["# Memory index", ""]
    for name, title, scope, terms in areas(d):
        line = f"- [{title or name[:-3]}]({name})"
        if scope:
            line += f": {scope}"
        if terms:
            line += " · terms: " + ", ".join(terms)
        lines.append(line)
    write(os.path.join(d, "MEMORY.md"), "\n".join(lines) + "\n")


# ---------- CONTEXT.md -> area files ----------

def context_terms(text):
    """({term: block} in file order, problems, preamble): every line after the first term must belong to one."""
    out, cur, problems, preamble, fence = {}, None, [], [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        if cur and (fence or line.lstrip().startswith("```")):  # a `# comment` in a code block is the term's text, no heading
            out[cur].append(line)
        elif line.startswith("### "):
            cur = line[4:].strip()
            if cur in out:
                problems.append(f"term twice in CONTEXT.md: {cur}")
            out[cur] = [line]
        elif re.match(r"#{1,6} ", line):
            cur = None
            if out or not line.startswith("# "):
                problems.append(f"heading outside any term: {line.strip()}")
        elif cur:
            out[cur].append(line)
        elif line.strip() and out:
            problems.append(f"line outside any term: {line.strip()}")
        elif line.strip():
            preamble.append(line.strip())
    return {k: "\n".join(v).rstrip() for k, v in out.items()}, problems, preamble


TERMS = re.compile(r"(?m)^## Terms[ \t\r]*$\n?")


def with_terms(text, title, scope, blocks):
    """The area file's text with the term blocks appended to its `## Terms` section."""
    if text is None:
        text = f"# {title}\n\n{scope}\n"
    if not TERMS.search(text):
        m = re.search(r"(?m)^## ", text)  # Terms comes first, as in the protocol's template
        text = text[:m.start()] + "## Terms\n\n" + text[m.start():] if m else text.rstrip("\n") + "\n\n## Terms\n"
    head, rest = TERMS.split(text, maxsplit=1)
    m = re.search(r"(?m)^## ", rest)
    terms, tail = (rest[:m.start()], rest[m.start():]) if m else (rest, "")
    terms = terms.rstrip("\n") + "\n\n" + "\n\n".join(blocks) + "\n"
    return head + "## Terms\n" + terms.lstrip("\n") + ("\n" + tail if tail else "")


def area_terms(text):
    """{term: block} of an area file, cut by context_terms itself: an interrupted move must compare equal."""
    return context_terms(text or "")[0]


def split_context(root, map_path):
    ctx = os.path.join(root, ".ai", "CONTEXT.md")
    terms, problems, preamble = context_terms(read(ctx) or "")
    plan = json.loads(read(map_path))
    mem = os.path.join(root, ".ai", "memory")
    seen = {}
    have = {}  # terms the memory already holds, in any area: {term: (file, block)}
    for name, *_ in areas(mem):
        for t, block in area_terms(read(os.path.join(mem, name))).items():
            have.setdefault(t, (name, block))
    there = [t for t in terms if t in have and have[t][1] == terms[t]]  # same text: a run that stopped before the delete
    for t in terms:
        if t in have and t not in there:  # never pick a winner: the glossary is deleted at the end, and .ai/ may be out of git
            problems.append(f"already in memory with another definition: {t} ({have[t][0]})")
    for name, area in plan.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.md", name) or name == "MEMORY.md":
            problems.append(f"bad area file name (kebab-case .md): {name}")
        if not os.path.exists(os.path.join(mem, name)) and not area.get("title"):
            problems.append(f"new area without a title: {name}")
        if not os.path.exists(os.path.join(mem, name)) and not (area.get("scope") or "").strip():
            problems.append(f"new area without a scope (the one line its index entry shows): {name}")
        for t in area.get("terms", []):
            seen.setdefault(t, []).append(name)
    for label, items in (("not assigned", [t for t in terms if t not in seen]),
                         ("not in CONTEXT.md", [t for t in seen if t not in terms]),
                         ("assigned twice", [t for t, n in seen.items() if len(n) > 1])):
        if items:
            problems.append(f"{label}: {', '.join(items)}")
    if problems:
        print("\n".join(problems) + "\nnothing written", file=sys.stderr)
        return 1
    files = {os.path.join(mem, n): with_terms(read(os.path.join(mem, n)), a.get("title"), a.get("scope", ""),
                                               [terms[t] for t in a["terms"] if t not in there])
             for n, a in plan.items() if any(t not in there for t in a["terms"])}
    for path, text in files.items():
        write(path, text)
    index(mem)
    os.remove(ctx)
    print(f"moved {len(terms) - len(there)} term(s) into {len(files)} area file(s); removed .ai/CONTEXT.md")
    if there:
        print("already in memory with the same text, left as they are: " + ", ".join(there))
    if preamble:
        print("dropped the text before the first term: " + " ".join(preamble))
    return 0


# ---------- auto-memory ----------

def automem(root):
    root = os.path.abspath(root)
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    custom = None
    # Claude Code's order: the project's local settings, the project's, the user's; policy settings are left out
    for path in (os.path.join(root, ".claude", "settings.local.json"), os.path.join(root, ".claude", "settings.json"),
                 os.path.join(config, "settings.json")):
        try:
            value = json.loads(read(path) or "{}").get("autoMemoryDirectory")
        except (ValueError, AttributeError):  # unreadable or not an object: the next file decides
            continue
        if isinstance(value, str) and value:
            custom = value
            break
    homes = [root]
    try:  # Claude Code keeps one auto-memory per repository: a worktree or a subfolder shares the main checkout's
        common = subprocess.run(["git", "-C", root, "rev-parse", "--git-common-dir"], capture_output=True,
                                text=True, stdin=subprocess.DEVNULL, timeout=30).stdout.strip()
        common = os.path.abspath(os.path.join(root, common)) if common else ""  # relative to root in a plain checkout
        if os.path.basename(common) == ".git" and os.path.dirname(common) != root:
            homes.insert(0, os.path.dirname(common))
    except (OSError, subprocess.TimeoutExpired):
        pass
    found = []
    for d in [os.path.expanduser(custom)] if custom else \
            [os.path.join(config, "projects", re.sub(r"[^A-Za-z0-9-]", "-", home), "memory") for home in homes]:
        files = sorted(n for n in os.listdir(d) if n.endswith(".md") and n != "MEMORY.md") if os.path.isdir(d) else []
        found.append((d, files))
    for d, files in [f for f in found if f[1]] or found[:1]:
        print(f"auto-memory: {d} ({len(files)} file(s))")
        for n in files:
            meta = dict(re.findall(r"(?m)^\s*(type|description):\s*\"?(.*?)\"?\s*$", read(os.path.join(d, n)) or ""))
            print(f"- {n} [{meta.get('type', '?')}] {meta.get('description', '')}")


# ---------- engram ----------

def engram_filter(data, root, dropped=None):
    root = os.path.abspath(root)
    dirs = {s.get("id"): s.get("directory") or "" for s in data.get("sessions", [])}
    name = os.path.basename(root)
    stale = {r["target_id"] for r in data.get("relations", []) if r.get("relation") == "supersedes"}
    keep = []
    for o in data.get("observations", []):
        where = dirs.get(o.get("session_id")) or ""
        # another folder on this computer is another project, whatever its name; a folder that is not here (another
        # machine, a container) or no session leaves it to the folder's name, so a namesake there still mixes in
        if where != root and (os.path.isdir(where) or o.get("project") != name):
            continue
        if o.get("deleted_at") or o.get("type") in NOISE_TYPES:
            continue
        if NOISE_TITLE.match(o.get("title") or ""):  # a release or merge note can still carry a gotcha: listed apart, not lost
            if dropped is not None:
                dropped.append(o)
            continue
        if o.get("sync_id") in stale:
            continue
        keep.append({k: o.get(k) for k in ("id", "type", "scope", "title", "created_at", "content")})
    return keep


def engram(root, out):
    if not shutil.which("engram"):
        print("engram: not installed")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        dump = os.path.join(tmp, "all.json")
        try:
            r = subprocess.run(["engram", "export", dump, "--all"], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            print("engram export gave no answer within 120 s", file=sys.stderr)
            return 1
        if r.returncode != 0 or not os.path.exists(dump):
            print(f"engram export failed: {r.stderr.strip()}", file=sys.stderr)
            return 1
        noise = []
        keep = engram_filter(json.loads(read(dump)), root, noise)
    write(out, json.dumps(keep + noise, ensure_ascii=False, indent=1))
    print(f"engram: {len(keep)} observation(s) kept -> {out}")
    by_type = {}
    for o in keep:
        by_type.setdefault(o["type"], []).append(o)
    for t, items in sorted(by_type.items(), key=lambda kv: -len(kv[1])):
        print(f"\n## {t} ({len(items)})")
        for o in items:
            title = (o["title"] or "").strip().splitlines()[0] if (o["title"] or "").strip() else "(untitled)"
            print(f"- {o['id']} [{o.get('scope') or 'project'}] {title}")
    if noise:
        print(f"\n## release or merge notes ({len(noise)}): open one only when its title names a decision or a gotcha")
        for o in noise:
            print(f"- {o['id']} {(o['title'] or '').strip().splitlines()[0]}")
    return 0


def show(path, ids):
    want = {int(i) for i in ids}
    for o in json.loads(read(path)):
        if o["id"] in want:
            print(f"### {o['id']} · {o['type']} · {o.get('scope')} · {o['created_at']}\n{o['title']}\n\n{o['content']}\n")


# ---------- selftest ----------

def selftest():
    global CEILING
    with tempfile.TemporaryDirectory() as root:
        CEILING = os.path.dirname(root)  # whatever instruction file sits above the temp folder is not this test's business
        write(os.path.join(root, "CLAUDE.md"), "# Project\n")
        write(os.path.join(root, ".ai", "CONTEXT.md"),
              "# Glossary\n\n### Account\nThe payer.\n_Avoid_: customer\n\n### Member\nA person.\n_Avoid_: user\n\n### Wallet\nToken balance.\n_Avoid_: credit\n")
        init(root)
        assert not os.path.exists(os.path.join(root, ".claude"))  # the init of go, its epic planning and the reviewer never touches settings
        init(root, settings=True)
        init(root, settings=True)  # idempotent
        agents = read(os.path.join(root, "AGENTS.md"))
        assert agents.count(BEGIN) == 1 and "## Memory" in agents
        assert read(os.path.join(root, "CLAUDE.md")).startswith("@AGENTS.md\n")
        assert read(os.path.join(root, "CLAUDE.md")).count("@AGENTS.md") == 1
        assert read(os.path.join(root, ".gitignore")).split().count(IGNORE) == 1
        assert json.loads(read(os.path.join(root, ".claude", "settings.json"))) == {"autoMemoryEnabled": False}
        for d in DIRS:
            assert read(os.path.join(root, d, "MEMORY.md")).startswith("# Memory index")

        # a stale protocol is replaced in place, the text around it survives
        write(os.path.join(root, "AGENTS.md"), f"# Rules\n\n{BEGIN}\nold\n{END}\n\n## After\n")
        init(root)
        agents = read(os.path.join(root, "AGENTS.md"))
        assert "\nold\n" not in agents and agents.startswith("# Rules") and agents.rstrip().endswith("## After")

        # a block under the plugin's former name is taken over, not duplicated
        write(os.path.join(root, "AGENTS.md"), f"# Rules\n\n{LEGACY[0]}\nold\n{LEGACY[1]}\n\n## After\n")
        init(root)
        agents = read(os.path.join(root, "AGENTS.md"))
        assert agents.count(BEGIN) == 1 and LEGACY[0] not in agents and LEGACY[1] not in agents, agents
        assert "\nold\n" not in agents and agents.startswith("# Rules") and agents.rstrip().endswith("## After")

        plan = os.path.join(root, "plan.json")
        write(plan, json.dumps({"billing.md": {"title": "Billing", "scope": "Payments.", "terms": ["Account", "Wallet"]}}))
        assert split_context(root, plan) == 1  # Member unassigned: nothing written
        assert os.path.exists(os.path.join(root, ".ai", "CONTEXT.md"))
        assert not os.path.exists(os.path.join(root, ".ai", "memory", "billing.md"))

        write(os.path.join(root, ".ai", "memory", "billing.md"),
              "# Billing\n\nPayments.\n\n## Decisions\n\n- **Stripe**: one provider. Why: cost.\n")
        write(plan, json.dumps({"billing.md": {"title": "Billing", "scope": "Payments.", "terms": ["Account", "Wallet"]},
                                "team.md": {"title": "Team", "scope": "People.", "terms": ["Member"]}}))
        assert split_context(root, plan) == 0
        assert not os.path.exists(os.path.join(root, ".ai", "CONTEXT.md"))
        billing = read(os.path.join(root, ".ai", "memory", "billing.md"))
        assert billing.index("## Terms") < billing.index("## Decisions")
        assert "- **Stripe**" in billing and "_Avoid_: credit" in billing
        assert parse_area(billing) == ("Billing", "Payments.", ["Account", "Wallet"])
        idx = read(os.path.join(root, ".ai", "memory", "MEMORY.md"))
        assert "- [Billing](billing.md): Payments. · terms: Account, Wallet" in idx
        assert "- [Team](team.md): People. · terms: Member" in idx

        data = {
            "sessions": [{"id": "s1", "directory": os.path.abspath(root)}, {"id": "s2", "directory": "/elsewhere"}],
            "observations": [
                {"id": 1, "sync_id": "a", "session_id": "s1", "type": "decision", "title": "Keep", "content": "x"},
                {"id": 2, "sync_id": "b", "session_id": "s1", "type": "session_summary", "title": "S", "content": "x"},
                {"id": 3, "sync_id": "c", "session_id": "s1", "type": "decision", "title": "Release 1.2", "content": "x"},
                {"id": 4, "sync_id": "d", "session_id": "s1", "type": "decision", "title": "Old", "content": "x"},
                {"id": 5, "sync_id": "e", "session_id": "s2", "type": "decision", "title": "Other project", "content": "x"},
                {"id": 6, "sync_id": "f", "session_id": "s1", "type": "gotcha", "title": "Gone", "content": "x", "deleted_at": "t"},
            ],
            "relations": [{"source_id": "a", "target_id": "d", "relation": "supersedes"}],
        }
        noise = []
        assert [o["id"] for o in engram_filter(data, root, noise)] == [1] and [o["id"] for o in noise] == [3]
        # a namesake: another folder on this computer is another project; a folder not here (another machine) or no
        # session at all leaves it to the folder's name
        here, there = os.path.join(root, "qui", "api"), os.path.join(root, "altro", "api")
        os.makedirs(here)
        os.makedirs(there)
        data = {"sessions": [{"id": "s1", "directory": here}, {"id": "s2", "directory": there},
                             {"id": "s3", "directory": "/home/someone/api"}],
                "observations": [{"id": n, "session_id": sid, "project": "api", "type": "decision", "title": "T", "content": "x"}
                                 for n, sid in ((1, "s1"), (2, "s2"), (3, "s3"), (4, None), (5, "gone"))]}
        assert [o["id"] for o in engram_filter(data, here)] == [1, 3, 4, 5], engram_filter(data, here)

    with tempfile.TemporaryDirectory() as root:  # inputs that must refuse or survive untouched
        agents = os.path.join(root, "AGENTS.md")
        for broken in (f"{BEGIN}\n## Mine\n", f"{END}\n{BEGIN}\n", f"{BEGIN}\n{END}\n{BEGIN}\n{END}\n"):
            write(agents, broken)
            assert init(root) == 1 and read(agents) == broken
        os.remove(agents)
        write(os.path.join(root, "CLAUDE.md"), "# P\r\nline\r\n")
        write(os.path.join(root, ".gitignore"), "node_modules\r\n")
        init(root)
        assert read(os.path.join(root, "CLAUDE.md")).endswith("# P\r\nline\r\n")
        assert read(os.path.join(root, ".gitignore")).startswith("node_modules\r\n")
        # settings: an explicit value is kept, other keys survive, a broken file is left alone
        settings = os.path.join(root, ".claude", "settings.json")
        for before, after in (('{"hooks": {}}', {"hooks": {}, "autoMemoryEnabled": False}),
                              ('{"autoMemoryEnabled": true}', {"autoMemoryEnabled": True})):
            write(settings, before)
            init(root, settings=True)
            assert json.loads(read(settings)) == after, read(settings)
        for before, indent in (('{\n    "hooks": {}\n}\n', "    "), ('{\n\t"hooks": {}\n}\n', "\t"), ('{"hooks": {}}', "  ")):
            write(settings, before)
            init(root, settings=True)
            assert read(settings) == json.dumps({"hooks": {}, "autoMemoryEnabled": False}, indent=indent) + "\n", read(settings)
        write(settings, "{broken")
        assert init(root, settings=True) == 0 and read(settings) == "{broken"
        # a repo that already ignores .ai/: no redundant .gitignore line, and a note that the memory stays local
        repo = os.path.join(root, "repo")
        write(os.path.join(repo, ".gitignore"), "/.ai\n")
        subprocess.run(["git", "init", "-q", repo], check=True)
        out = subprocess.run([sys.executable, os.path.abspath(__file__), "init", repo], capture_output=True, text=True).stdout
        assert read(os.path.join(repo, ".gitignore")) == "/.ai\n" and "stays on this machine" in out, out
        assert parse_area("# X\n\n```sh\n### Not a term\n```\nScope.\n### Term\n") == ("X", "Scope.", ["Term"])

        ctx, plan, mem = os.path.join(root, ".ai", "CONTEXT.md"), os.path.join(root, "plan.json"), os.path.join(root, ".ai", "memory")
        write(plan, json.dumps({"a.md": {"title": "A", "scope": "S.", "terms": ["T"]}}))
        for bad in ("# G\n\n### T\nOne.\n\n### T\nTwo.\n", "# G\n\n### T\nOne.\n\n## Notes\nkeep me\n"):
            write(ctx, bad)
            assert split_context(root, plan) == 1 and read(ctx) == bad and not os.path.exists(os.path.join(mem, "a.md"))
        write(ctx, "# G\n### T\nOne.\n")
        write(plan, json.dumps({"a": {"title": "A", "terms": ["T"]}}))
        assert split_context(root, plan) == 1  # not a .md area file
        write(os.path.join(mem, "a.md"), "# A\n\nS.\n\n## Terms of service\n\n- **x**: y.\n\n## Terms")
        write(plan, json.dumps({"a.md": {"terms": ["T"]}}))
        write(ctx, "# G\n\nIntro line.\n\n### T\nOne.\n")
        assert split_context(root, plan) == 0 and not os.path.exists(ctx)
        a = read(os.path.join(mem, "a.md"))
        assert a.count("## Terms\n") == 1 and "## Terms of service" in a and a.rstrip().endswith("### T\nOne.")
        # a term the memory already holds: another definition stops everything, the same text is not written twice
        write(os.path.join(mem, "b.md"), "# B\n\nS.\n\n## Terms\n\n### U\nSharpened at the last interview.\n")
        write(plan, json.dumps({"a.md": {"terms": ["T", "U"]}}))
        write(ctx, "# G\n\n### T\nOne.\n\n### U\nOld.\n")
        assert split_context(root, plan) == 1 and os.path.exists(ctx) and read(os.path.join(mem, "a.md")) == a, "nothing written"
        write(ctx, "# G\n\n### T\nOne.\n\n### U\nSharpened at the last interview.\n\n### V\nNew.\n")
        write(plan, json.dumps({"a.md": {"terms": ["T", "V"]}, "b.md": {"terms": ["U"]}}))
        assert split_context(root, plan) == 0 and not os.path.exists(ctx)
        a, b = read(os.path.join(mem, "a.md")), read(os.path.join(mem, "b.md"))
        assert a.count("### T\n") == 1 and a.rstrip().endswith("### V\nNew.") and b.count("### U\n") == 1, (a, b)

        # auto-memory: a worktree reads the main checkout's folder, and its own when that is the one with files
        import contextlib
        import io
        home, env = os.path.join(root, "home"), dict(os.environ)
        trunk, wt = os.path.join(root, "am-main"), os.path.join(root, "am-wt")
        git = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
        git("init", "-q", trunk)
        git("-C", trunk, "commit", "-q", "--allow-empty", "-m", "base")
        git("-C", trunk, "worktree", "add", "-q", wt)
        slug = lambda p, config=".claude": os.path.join(home, config, "projects", re.sub(r"[^A-Za-z0-9-]", "-", os.path.realpath(p)), "memory")

        def listing(path):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                automem(os.path.realpath(path))
            return buf.getvalue()
        os.environ["HOME"] = home
        os.environ.pop("CLAUDE_CONFIG_DIR", None)  # the runner's own config folder must not leak in
        try:
            write(os.path.join(slug(trunk), "pref.md"), "---\ntype: feedback\ndescription: short answers\n---\n")
            assert "(1 file(s))" in listing(wt) and "- pref.md [feedback] short answers" in listing(wt), listing(wt)
            assert listing(trunk) == listing(wt), "the main checkout reads the same folder"
            assert "(0 file(s))" in listing(os.path.join(root, "repo")), "nothing anywhere: one line, zero files"
            write(os.path.join(slug(wt), "own.md"), "---\ntype: user\n---\n")
            assert "- own.md [user]" in listing(wt) and "- pref.md" in listing(wt), listing(wt)
            # a config folder of its own, then a custom folder named in the settings, `~/` expanded
            os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(home, ".claude-work")
            write(os.path.join(slug(trunk, ".claude-work"), "work.md"), "---\ntype: project\n---\n")
            assert "(1 file(s))" in listing(trunk) and "- work.md [project]" in listing(trunk), listing(trunk)
            write(os.path.join(home, "mem", "user.md"), "---\ntype: user\n---\n")
            write(os.path.join(home, ".claude-work", "settings.json"), '{"autoMemoryDirectory": "~/mem"}')
            assert listing(trunk).startswith(f"auto-memory: {os.path.join(home, 'mem')} (1 file(s))\n- user.md"), listing(trunk)
            write(os.path.join(home, "mem-local", "local.md"), "---\ntype: user\n---\n")
            write(os.path.join(trunk, ".claude", "settings.json"), '{"autoMemoryDirectory": "~/mem-shared"}')
            write(os.path.join(trunk, ".claude", "settings.local.json"), '{"autoMemoryDirectory": "~/mem-local"}')
            assert "- local.md" in listing(trunk), "the local settings come first, as Claude Code reads them"
            write(os.path.join(trunk, ".claude", "settings.local.json"), "not json")
            assert os.path.join(home, "mem-shared") in listing(trunk), "unreadable settings: the next file decides"
        finally:
            os.environ.clear()
            os.environ.update(env)

        def out_of(fn, *a):
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                code = fn(*a)
            return code, buf.getvalue() + err.getvalue()

        # engram: not installed, no answer, a failed export; then an export that works and `show` on its file
        out, dump = os.path.join(root, "engram.json"), {"sessions": [{"id": "s1", "directory": root}], "observations": [
            {"id": 1, "session_id": "s1", "type": "decision", "title": "Keep", "created_at": "t", "content": "Why."},
            {"id": 2, "session_id": "s1", "type": "gotcha", "title": "Trap", "created_at": "t", "content": "How."}]}

        def no_answer(args, **kw):
            raise subprocess.TimeoutExpired(args, 120)

        def exported(args, **kw):
            write(args[2], json.dumps(dump))
            return subprocess.CompletedProcess(args, 0, "", "")
        which, run = shutil.which, subprocess.run
        try:
            shutil.which = lambda name: None
            assert out_of(engram, root, out) == (0, "engram: not installed\n") and not os.path.exists(out)
            shutil.which = lambda name: "/bin/engram"
            for fake, said in ((no_answer, "no answer within 120 s"),
                               (lambda args, **kw: subprocess.CompletedProcess(args, 1, "", "disk full"), "export failed: disk full")):
                subprocess.run = fake
                code, text = out_of(engram, root, out)
                assert code == 1 and said in text and not os.path.exists(out), text
            subprocess.run = exported
            code, text = out_of(engram, root, out)
            assert code == 0 and "2 observation(s) kept" in text and "- 2 [project] Trap" in text, text
        finally:
            shutil.which, subprocess.run = which, run
        assert out_of(main, ["show", out, "2"]) == (0, "### 2 · gotcha · None · t\nTrap\n\nHow.\n\n"), "that one, whole"

        # the index: the scope is the line under the title, never a term's definition or a bullet
        assert parse_area("# Billing\n\n## Terms\n\n### Wallet\nThe token balance.\n")[1] == ""
        assert parse_area("# Sign-in\n\n## Gotchas\n\n- **Cookie**: lost on preview hosts.\n")[1] == ""
        write(ctx, "# G\n\n### W\nOne.\n")
        write(plan, json.dumps({"new-area.md": {"title": "New", "terms": ["W"]}}))
        code, said = out_of(split_context, root, plan)
        assert code == 1 and "new area without a scope" in said and os.path.exists(ctx), said
        # a glossary entry with a commented code block moves whole
        write(ctx, "# G\n\n### Seed\nRun it once.\n```sh\n# run once per environment\npnpm db:seed\n```\n")
        write(plan, json.dumps({"new-area.md": {"title": "New", "scope": "Set-up.", "terms": ["Seed"]}}))
        assert out_of(split_context, root, plan)[0] == 0 and "# run once per environment\npnpm db:seed" in read(os.path.join(mem, "new-area.md"))
        assert out_of(main, ["index", os.path.join(root, ".ai", "memroy")])[0] == 2 and not os.path.exists(os.path.join(root, ".ai", "memroy"))
        # the index lands only in a memory folder: the project root given by mistake gets no MEMORY.md
        code, said = out_of(main, ["index", root])
        assert code == 2 and ".ai/memory" in said and not os.path.exists(os.path.join(root, "MEMORY.md")), said
        link = os.path.join(root, "linked")
        os.makedirs(os.path.join(root, "store", "memory"))
        os.makedirs(link)
        os.symlink(os.path.join(root, "store"), os.path.join(link, ".ai"))  # a symlinked .ai is still the memory folder
        cwd = os.getcwd()
        os.chdir(link)
        try:
            assert out_of(main, ["index", ".ai/memory"])[0] == 0, "relative, as go's interview runs it"
        finally:
            os.chdir(cwd)

        # the import: by the file that hides AGENTS.md, with the path as that file sees it
        def project(name, files):
            d = os.path.join(root, "imp", name)
            for rel, text in files.items():
                write(os.path.join(d, rel), text)
            return d, out_of(init, d)[1]
        d, said = project("dot-claude", {".claude/CLAUDE.md": "# P\n"})
        assert read(os.path.join(d, ".claude/CLAUDE.md")).startswith("@../AGENTS.md\n") and "added @../AGENTS.md to .claude/CLAUDE.md" in said, said
        assert "already set up" in out_of(init, d)[1], "idempotent"
        for form in ("@./AGENTS.md\n", "# P\n\n- @AGENTS.md\n"):
            d, said = project("form-" + str(len(form)), {"CLAUDE.md": form})
            assert read(os.path.join(d, "CLAUDE.md")) == form and "added @" not in said, (form, said)
        d, said = project("quoted", {"CLAUDE.md": "# P\n\nThe import line is `@AGENTS.md`.\n"})
        assert read(os.path.join(d, "CLAUDE.md")).startswith("@AGENTS.md\n"), "a mention in code is no import"
        d, said = project("local-only", {"CLAUDE.local.md": "mine\n"})
        assert read(os.path.join(d, "CLAUDE.local.md")) == "mine\n" and read(os.path.join(d, "CLAUDE.md")) == "@AGENTS.md\n", said
        with open(os.path.join(root, "imp", "mono-CLAUDE.md"), "wb") as f:
            f.write(b"# Monorepo caff\xe8\n")  # above the project, not UTF-8: never edited, never a reason to stop
        os.makedirs(os.path.join(root, "imp", "mono"))
        os.replace(os.path.join(root, "imp", "mono-CLAUDE.md"), os.path.join(root, "imp", "mono", "CLAUDE.md"))
        d, said = project("mono/apps/web", {"src/x.js": "x\n"})
        assert read(os.path.join(d, "CLAUDE.md")) == "@AGENTS.md\n" and "created CLAUDE.md with @AGENTS.md" in said, said
        assert open(os.path.join(root, "imp", "mono", "CLAUDE.md"), "rb").read() == b"# Monorepo caff\xe8\n" and "already set up" in out_of(init, d)[1]
        # not UTF-8: refused before anything is written
        d = os.path.join(root, "imp", "latin")
        os.makedirs(d)
        with open(os.path.join(d, "CLAUDE.md"), "wb") as f:
            f.write("# Caff\xe8\n".encode("latin-1"))
        code, said = out_of(init, d)
        assert code == 1 and "CLAUDE.md is not UTF-8" in said and os.listdir(d) == ["CLAUDE.md"], (said, os.listdir(d))
        # .ai as a link to another checkout's folder: no ignore line under it, and the note when git ignores the link
        shared, linked = os.path.join(root, "imp", "shared-ai"), os.path.join(root, "imp", "linked")
        os.makedirs(shared)
        write(os.path.join(linked, ".gitignore"), ".ai\n")
        git("init", "-q", linked)
        os.symlink(shared, os.path.join(linked, ".ai"))
        said = out_of(init, linked)[1]
        assert read(os.path.join(linked, ".gitignore")) == ".ai\n" and "stays on this machine" in said, said
    print("memory.py selftest: ok")
    return 0


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if argv[:1] == ["init"] and argv[2:] == ["--settings"]:
        return init(argv[1], settings=True) or 0
    cmds = {"init": 1, "index": 1, "split-context": 2, "automem": 1, "engram": 2}
    if not argv or (argv[0] not in cmds and argv[0] != "show") or (argv[0] in cmds and len(argv) != cmds[argv[0]] + 1):
        print(__doc__, file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "init":
        return init(args[0]) or 0
    if cmd == "index":
        # abspath, never realpath: `.ai` may be a symlink, and its target's name says nothing
        if "/".join(os.path.abspath(args[0]).split(os.sep)[-2:]) not in DIRS:
            print(f"not a memory folder: {args[0]} — index rebuilds .ai/memory or .ai/memory.local", file=sys.stderr)
            return 2
        if not os.path.isdir(args[0]):  # init creates the folders; a mistyped path here would only grow an empty index
            print(f"no such folder: {args[0]}", file=sys.stderr)
            return 2
        return index(args[0]) or 0
    if cmd == "split-context":
        return split_context(*args)
    if cmd == "automem":
        return automem(args[0]) or 0
    if cmd == "engram":
        return engram(*args)
    return show(args[0], args[1:]) or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
