#!/usr/bin/env python3
"""Project memory (`.ai/memory/`): the mechanical half of the memory agent.

  init ROOT [--settings]       folders, indexes, AGENTS.md block, @AGENTS.md import, .gitignore line;
                               --settings (only the memory agent): autoMemoryEnabled false in .claude/settings.json
  check ROOT                   one line for go's context: `outdated — …` when AGENTS.md holds an older release's
                               protocol (init rewrites it), else `current` or `none`
  index DIR                    rebuild DIR/MEMORY.md from the area files; DIR is .ai/memory or .ai/memory.local
  lint DIR                     warnings, never errors, on every entry of DIR longer than its guide (what to do with
                               each: _shared/memory.md § Size)
  automem ROOT                 list Claude Code's auto-memory files for ROOT: the `autoMemoryDirectory` the settings
                               name, or else under CLAUDE_CONFIG_DIR (~/.claude when unset), kept per repository: a
                               worktree or a subfolder reads the main checkout's
  --selftest

Format and rules: _shared/memory.md and memory-protocol.md.
"""

import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROTOCOL = os.path.join(HERE, "..", "_shared", "memory-protocol.md")
BEGIN, END = "<!-- sdd:memory -->", "<!-- /sdd:memory -->"
DIRS = (".ai/memory", ".ai/memory.local")
IGNORE = ".ai/memory.local/"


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


def with_block(text):
    """AGENTS.md's text with the current protocol between its markers (exactly one pair, in order)."""
    head, rest = text.split(BEGIN, 1)
    return head + block().rstrip("\n") + rest.split(END, 1)[1]


def check(root):
    """One line for go's context: `outdated — …` when AGENTS.md holds the protocol of an older release (the one `init`
    would rewrite), `current`, or `none` (no block, or markers `init` refuses)."""
    try:
        text = read(os.path.join(root, "AGENTS.md")) or ""
    except UnicodeDecodeError:
        text = ""
    if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
        print("none")
    elif with_block(text) != text:
        held = text[text.index(BEGIN):text.index(END)].splitlines()
        effect = ("sessions outside go follow its older rules on writing the memory" if "@.ai/memory/MEMORY.md" in held
                  else "agents start without the project memory's indexes")
        print(f"outdated — AGENTS.md holds the memory protocol of an older release of the plugin, so {effect} "
              "until it is updated: `/sdd:go update the memory block` does it once")
    else:
        print("current")
    return 0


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
        updated = with_block(text)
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
    for name, title, scope, _ in areas(d):  # no terms: every session loads the index; `grep '^### '` finds them
        lines.append(f"- [{title or name[:-3]}]({name})" + (f": {scope}" if scope else ""))
    write(os.path.join(d, "MEMORY.md"), "\n".join(lines) + "\n")


# ---------- lint ----------

# Characters, whitespace collapsed; a term's `_Avoid_` lines apart. Set on a real memory (303 entries, 2026-12): they
# flag about the longest quarter of the terms and the longest tenth of the bullets. A guide, never a limit.
TERM_GUIDE, BULLET_GUIDE = 600, 500
RULES = os.path.normpath(os.path.join(HERE, "..", "_shared", "memory.md"))


def entries(text):
    """Every entry of an area file, as dicts: kind (term / bullet), title, start and end line, body (a term's
    definition, without its `_Avoid_` lines; a bullet whole) and text (all of it). A term runs from its `### ` heading
    to the next heading, a bullet outside a term from its `- ` line to a blank line, the next bullet or a heading."""
    out, cur, fence, term = [], None, False, False
    lines = text.splitlines()

    def close(end):
        if cur:
            cur["end"] = end
            out.append(cur)
    for n, line in enumerate(lines, 1):
        toggle = line.lstrip().startswith("```")
        inside = fence or toggle
        fence = fence != toggle
        heading = not inside and line.startswith("#")
        bullet = not inside and not term and line.startswith("- ")
        if heading or bullet or (cur and cur["kind"] == "bullet" and not inside and not line.strip()):
            close(n - 1)
            cur = None
        if heading:
            term = line.startswith("### ")
            if term:
                cur = {"kind": "term", "title": line[4:].strip(), "start": n, "body": [], "text": [line], "avoid": False}
        elif bullet:
            bold = re.match(r"- \*\*(.+?)\*\*", line)
            cur = {"kind": "bullet", "title": bold.group(1) if bold else line[2:42].strip(), "start": n,
                   "body": [line[2:]], "text": [line]}
        elif cur:
            cur["text"].append(line)
            if cur["kind"] == "term" and line.startswith("_Avoid_"):
                cur["avoid"] = True
            if not cur.get("avoid"):
                cur["body"].append(line)
    close(len(lines))
    return out


def lint(d):
    """The warnings on the entries of `d` past their guide."""
    out = []
    for name, *_ in areas(d):
        for e in entries(read(os.path.join(d, name)) or ""):
            size, guide = len(" ".join(" ".join(e["body"]).split())), TERM_GUIDE if e["kind"] == "term" else BULLET_GUIDE
            if size > guide:
                out.append(f"{name}:{e['start']}: {e['kind']} \"{e['title']}\": {size} characters "
                           f"(guide {guide}{', _Avoid_ apart' if e['kind'] == 'term' else ''})")
    return out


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


# ---------- selftest ----------

def selftest():
    global CEILING
    with tempfile.TemporaryDirectory() as root:
        CEILING = os.path.dirname(root)  # whatever instruction file sits above the temp folder is not this test's business
        write(os.path.join(root, "CLAUDE.md"), "# Project\n")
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
        write(os.path.join(root, ".ai", "memory", "billing.md"),
              "# Billing\n\nPayments.\n\n## Terms\n\n### Account\nThe payer.\n\n## Decisions\n\n- **Stripe**: one provider. Why: cost.\n")
        index(os.path.join(root, ".ai", "memory"))
        assert parse_area(read(os.path.join(root, ".ai", "memory", "billing.md"))) == ("Billing", "Payments.", ["Account"])
        assert read(os.path.join(root, ".ai", "memory", "MEMORY.md")) == "# Memory index\n\n- [Billing](billing.md): Payments.\n"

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

        # the index: the scope is the line under the title, never a term's definition or a bullet
        assert parse_area("# Billing\n\n## Terms\n\n### Wallet\nThe token balance.\n")[1] == ""
        assert parse_area("# Sign-in\n\n## Gotchas\n\n- **Cookie**: lost on preview hosts.\n")[1] == ""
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

        # lint: a term's definition without its _Avoid_ lines, a bullet whole, a fence never a heading
        long, short = "word " * 130, "A short one."
        area = (f"# Jobs\n\nPostings.\n\n## Terms\n\n### Posting\n{long}\n\n_Avoid_: {long}\n\n### Draft\n{short}\n"
                f"- a list inside a term stays the term's\n\n```\n### not a term\n```\n_Avoid_: {long}\n\n"
                f"## Decisions\n\n- **Long one**: {long}\n- **Flyer**: printed. Why: shops.\n")
        got = entries(area)
        assert [(e["kind"], e["title"]) for e in got] == [("term", "Posting"), ("term", "Draft"), ("bullet", "Long one"),
                                                         ("bullet", "Flyer")], got
        assert "not a term" in "\n".join(got[1]["text"]) and "a list inside" in " ".join(got[1]["body"]), got[1]
        lr = os.path.join(root, "lint")
        mem = os.path.join(lr, ".ai", "memory")
        write(os.path.join(mem, "jobs.md"), area)
        warned = lint(mem)
        assert warned == ['jobs.md:7: term "Posting": 649 characters (guide 600, _Avoid_ apart)',
                          'jobs.md:23: bullet "Long one": 663 characters (guide 500)'], warned
        code, said = out_of(main, ["lint", mem])
        assert code == 0 and said.startswith("memory lint of") and "§ Size" in said, said
        assert out_of(main, ["index", mem]) == (0, ""), "index rebuilds, says nothing"
        assert out_of(main, ["lint", mem + "/.."])[0] == 2
        write(os.path.join(mem, "jobs.md"), "# Jobs\n\nPostings.\n")
        assert out_of(main, ["lint", mem]) == (0, "memory lint: ok\n")

        # check: go's context line on the block, the same comparison init writes with
        ck = os.path.join(root, "check")
        os.makedirs(ck)
        assert out_of(check, ck) == (0, "none\n"), "no AGENTS.md"
        write(os.path.join(ck, "AGENTS.md"), f"# Rules\n\n{BEGIN}\n**Read.** At the start of every session read both indexes.\n{END}\n")
        said = out_of(main, ["check", ck])[1]
        assert said.startswith("outdated — ") and "/sdd:go update the memory block" in said, said
        assert "without the project memory's indexes" in said, said
        init(ck)
        assert out_of(check, ck) == (0, "current\n"), "init brings it up to date"
        fresh = read(os.path.join(ck, "AGENTS.md"))
        write(os.path.join(ck, "AGENTS.md"), fresh.replace("**Keep it true.**", "**Keep it.**"))
        said = out_of(check, ck)[1]
        assert said.startswith("outdated — ") and "older rules" in said and "indexes" not in said, said
        write(os.path.join(ck, "AGENTS.md"), f"{END}\n{BEGIN}\n")
        assert out_of(check, ck) == (0, "none\n"), "markers init refuses: nothing to suggest"
    print("memory.py selftest: ok")
    return 0


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if argv[:1] == ["init"] and argv[2:] == ["--settings"]:
        return init(argv[1], settings=True) or 0
    cmds = {"init": 1, "check": 1, "index": 1, "lint": 1, "automem": 1}
    if not argv or argv[0] not in cmds or len(argv) != cmds[argv[0]] + 1:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "init":
        return init(args[0]) or 0
    if cmd == "check":
        return check(args[0])
    if cmd in ("index", "lint"):
        # abspath, never realpath: `.ai` may be a symlink, and its target's name says nothing
        if "/".join(os.path.abspath(args[0]).split(os.sep)[-2:]) not in DIRS:
            print(f"not a memory folder: {args[0]} — {cmd} reads .ai/memory or .ai/memory.local", file=sys.stderr)
            return 2
        if not os.path.isdir(args[0]):  # init creates the folders; a mistyped path here would only grow an empty index
            print(f"no such folder: {args[0]}", file=sys.stderr)
            return 2
        if cmd == "index":
            return index(args[0]) or 0
        warnings = lint(args[0])
        if not warnings:
            print("memory lint: ok")
            return 0
        print(f"memory lint of {args[0]}: {len(warnings)} warning(s), not errors — what to do with each: {RULES} § Size")
        print("\n".join(warnings))
        return 0
    return automem(args[0]) or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
