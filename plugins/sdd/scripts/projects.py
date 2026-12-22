#!/usr/bin/env python3
"""The other projects of the work, by name: the only code that goes from a name to its folder.

    projects.py [--root DIR] list                   every project: name · repository · description · folder
    projects.py [--root DIR] resolve [NAME...]      per name: its folder, `ambiguous — a | b`, `missing` or `not listed`;
                                                    a folder found beside the project is remembered
    projects.py [--root DIR] path NAME FOLDER       remember the folder the user named for NAME
    projects.py [--root DIR] add FOLDER [--name NAME] [--description TEXT]
                                                    add or update a project of the shared list
    projects.py --selftest

`.ai/projects.yml` is committed: name, `repo` (`owner/name`, from the git remote) and `description`, never a path.
`.ai/projects.local.yml` is git-ignored: `path` alone, same shape. A list written before this split, with `path` in
the shared file, is still read; `add` moves those paths to the local file. It also tells a path of this computer
in a text (spellings(), path_pattern(), unpath()): no versioned file holds one. A leaf module: state.py and flow.py
import from it, never the reverse.
"""
import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile

LIST = ".ai/projects.yml"
LOCAL = ".ai/projects.local.yml"
LINE = re.compile(r"^(\s+)([^\s:#][^:]*?):\s*(.*?)\s*$")
NAME = re.compile(r"""[^\s:#'"][^:#\n]*""")
SLUG = re.compile(r"[\w.~+-]+(?:/[\w.~+-]+)?")  # `owner/name`, or the one segment an address may have


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def git(root, *args):
    try:  # no stdin and a timeout: a credential or signing prompt fails instead of hanging the loop
        # quotePath off and UTF-8: git otherwise prints `città.js` as "citt\\303\\240.js", a path no file has
        r = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", *args], capture_output=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.SubprocessError):  # no git binary, or a timeout: as if git failed
        return None
    return r.stdout if r.returncode == 0 else None


# ---------- the two list files ----------

def parse(text):
    """[(name, header line, {key: (line, value)})] of a list file. Flat two-level YAML, no dependency."""
    out, level = [], None
    for i, line in enumerate(text.splitlines()):
        m = LINE.match(line)
        if not m or line.lstrip().startswith("#"):
            continue
        indent, key, value = len(m.group(1)), m.group(2), m.group(3)
        quoted = re.match(r"""^(['"])(.*)\1\s*(?:#.*)?$""", value)
        value = quoted.group(2) if quoted else re.sub(r"(?:^|\s+)#.*$", "", value)  # `path: ../web   # the storefront`
        level = indent if level is None else level
        if indent == level and not value:  # a name is told by its indent: `web.app:` is one, an empty `description:` below is not
            out.append((key, i, {}))
        elif indent > level and out:
            out[-1][2][key] = (i, value)
    return out


def entries(path):
    """{name: {key: value}} of a list file, in its order."""
    return {name: {k: v for k, (_, v) in keys.items()} for name, _, keys in parse(read(path) or "")}


def put(text, name, changes):
    """`text` with the keys of entry `name` set, or dropped on None; every other line stays as it is."""
    lines = ["projects:" if re.fullmatch(r"projects:\s*\{\s*\}", l) else l for l in text.rstrip().splitlines()] or ["projects:"]
    found = [e for e in parse("\n".join(lines)) if e[0] == name]
    if not found:
        listed = parse("\n".join(lines))
        pad = re.match(r"\s*", lines[listed[0][1]]).group() if listed else "  "
        lines.append(f"{pad}{name}:")
        found = [(name, len(lines) - 1, {})]
    _, header, keys = found[0]
    head_pad = re.match(r"\s*", lines[header]).group()
    pad = re.match(r"\s*", lines[min(i for i, _ in keys.values())]).group() if keys else head_pad * 2
    end, added = max([header] + [i for i, _ in keys.values()]), []
    for key, value in changes.items():
        if value is not None:
            value = " ".join(value.split())
            if re.search(r"""^['"\[{&*!|>%@`]|(^|\s)#|:\s|:$""", value):
                value = f'"{value}"'
        if key not in keys:
            added += [] if value is None else [f"{pad}{key}: {value}"]
        elif value is None:
            lines[keys[key][0]] = None
        elif value.strip('"') != keys[key][1]:  # unchanged: the line keeps its comment
            lines[keys[key][0]] = f"{pad}{key}: {value}"
    lines[end + 1:end + 1] = added
    return "\n".join(l for l in lines if l is not None) + "\n"


def ignore(root, *names):
    """`names` in `.ai/.gitignore`, each added once; an existing file keeps its other lines."""
    path = os.path.join(root, ".ai/.gitignore")
    text = read(path) or ""
    missing = [n for n in names if n not in text.split()]
    if not missing:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(("" if not text or text.endswith("\n") else "\n") + "".join(n + "\n" for n in missing))


def record(root, name, where):
    """The folder of `name` on this computer; the file is ignored by git before it holds anything."""
    ignore(root, os.path.basename(LOCAL))
    path = os.path.join(root, LOCAL)
    write(path, put(read(path) or "", name, {"path": where}))


# ---------- repositories and folders ----------

def repo_id(url):
    """`owner/name` of a network address: the last two segments, so no host, user, password or token survives.
    None for a folder of this computer: its path is never written."""
    url = url.strip().split("?")[0].split("#")[0]
    m = (re.match(r"(?i)^(?:ssh|https?|git|git\+ssh|ssh\+git)://[^/]*/(.*)$", url)
         or (None if "://" in url else re.match(r"^(?![A-Za-z]:[\\/])[^/:\\]+:(?!:)(.*)$", url)))  # `host:owner/name`, not `C:\`
    if not m:
        return None
    parts = [p for p in m.group(1).split("/") if p]
    if parts:
        parts[-1] = re.sub(r"\.git$", "", parts[-1])
    out = "/".join(parts[-2:])
    return out if SLUG.fullmatch(out) and not {".", ".."} & set(out.split("/")) else None


def listed_repo(value):
    """A `repo:` value as `owner/name`: written by hand it may be a whole address."""
    if value and SLUG.fullmatch(value) and not {".", ".."} & set(value.split("/")):
        return value
    return repo_id(value or "")


def remotes(folder):
    """The repositories a folder's git remotes name, `origin` first: [] without git or a network remote."""
    found = [l.split("\t", 1) for l in (git(folder, "remote", "-v") or "").splitlines() if "\t" in l and " (fetch)" in l]
    found.sort(key=lambda r: r[0] != "origin")
    return [i for i in (repo_id(url.rsplit(" (fetch)", 1)[0]) for _, url in found) if i]


def same(folder, repo):
    """`folder` exists and, when the project has a repository, is a clone of it: HTTPS, SSH or a host alias alike."""
    return os.path.isdir(folder) and (not repo or repo.lower() in [r.lower() for r in remotes(folder)])


def at(root, path):
    return os.path.normpath(os.path.join(root, os.path.expanduser(path)))


def beside(root):
    """The folders next to the project: in the one that holds it and in the one that holds its repository."""
    own = os.path.realpath(root)
    top = os.path.realpath((git(root, "rev-parse", "--show-toplevel") or "").strip() or own)
    out = []
    for parent in dict.fromkeys((os.path.dirname(own), os.path.dirname(top))):
        try:
            names = sorted(os.listdir(parent))
        except OSError:
            continue
        out += [os.path.join(parent, n) for n in names if not n.startswith(".")]
    return [d for d in dict.fromkeys(out) if os.path.isdir(d) and d not in (own, top)]


def locate(root, named=None):
    """[{name, description, repo, path, how, choices}] of the shared list, in its order. `how`: local (remembered),
    listed (a `path` still in the shared file), self, found (beside the project), ambiguous (`choices`) or missing;
    `path` is None for the last two. `named`: {name: repo} read as if it were listed here. Writes nothing."""
    root = os.path.abspath(root)
    shared, local = entries(os.path.join(root, LIST)), entries(os.path.join(root, LOCAL))
    for name, repo in (named or {}).items():
        shared[name] = {**shared.get(name, {}), **({"repo": repo} if repo else {})}
    repos = {n: listed_repo(e.get("repo")) for n, e in shared.items()}
    mine = {r.lower() for r in remotes(root)} if any(repos.values()) else set()
    ours = [n for n, r in repos.items() if r and r.lower() in mine]  # several in a repository holding several projects
    around, out = None, []
    for name, entry in shared.items():
        repo, known, old = repos[name], local.get(name, {}).get("path"), entry.get("path")
        path, how, choices = None, "missing", []
        if known and same(at(root, known), repo):
            path, how = at(root, known), "local"
        elif old and (not repo or same(at(root, old), repo)):  # without a repository nothing tells it is another one
            path, how = at(root, old), "listed"
        elif repo:
            around = beside(root) if around is None else around
            named = [d for d in around if os.path.basename(d) == name]
            if name in ours and (name == os.path.basename(os.path.realpath(root)) or len(ours) == 1 and not named):
                path, how = root, "self"
            else:
                # a folder of this same repository has no .git of its own: its name is all that tells it apart
                pool = named if name in ours else [d for d in around if os.path.exists(os.path.join(d, ".git"))]
                choices = [d for d in pool if same(d, repo)]
                if len(choices) == 1:
                    path, how = choices[0], "found"
                elif choices:
                    how = "ambiguous"
        out.append({"name": name, "description": entry.get("description", ""), "repo": repo, "path": path, "how": how,
                    "choices": choices})
    return out


def find(root, name, repo):
    """(folder or None, the folders to choose from when several are it) of a project another one wrote down by name and `owner/name` (a record's `from:`), listed
    here or not. Never this project itself. Writes nothing."""
    repo = listed_repo(repo)
    alike = [n for n, e in entries(os.path.join(root, LIST)).items() if repo and (listed_repo(e.get("repo")) or "").lower() == repo.lower()]
    # listed under another name: only when one is, and not in a repository holding several projects
    if len(alike) == 1 and name not in alike and repo.lower() not in [r.lower() for r in remotes(root)]:
        name = alike[0]
    found = next(p for p in locate(root, {name: repo}) if p["name"] == name)
    if found["path"] and os.path.realpath(found["path"]) == os.path.realpath(root):
        return None, []
    return found["path"], [] if found["path"] else found["choices"]


def registry(root):
    """[(name, folder or None, description)] of `.ai/projects.yml`; None: not found on this computer."""
    return [(p["name"], p["path"], p["description"]) for p in locate(root)]


def folder(root, value):
    """(folder or None, how, choices, name) of the project a task's `**Repo**:` line names: a listed name, or — in a plan
    written before names — a path relative to the project; words after either are ignored. `how` as in locate(), or
    `path`, or `unlisted`: neither."""
    rows = {p["name"]: p for p in locate(root)}
    for word in dict.fromkeys([value] + [w.strip("`") for w in value.split()[:1]]):
        if word in rows:
            return rows[word]["path"], rows[word]["how"], rows[word]["choices"], word
        if word and os.path.isdir(at(root, word)):
            return at(root, word), "path", [], word
    return None, "unlisted", [], value


# ---------- paths of this computer ----------

def spellings(folders):
    """{how a file could write it: folder} for each of `folders`: absolute (as given and resolved), `~/`, and, from one
    of them to another, the relative path that leaves the folder (`../web`)."""
    home, real, out = os.path.realpath(os.path.expanduser("~")), {f: os.path.realpath(f) for f in folders}, {}
    for f in folders:
        for path in (os.path.abspath(f), real[f]):
            out[path] = f
            if path.startswith(home + os.sep):
                out["~" + path[len(home):]] = f
        for other in folders:
            rel = os.path.relpath(real[f], real[other])
            parts = rel.split(os.sep)
            if parts[0] == ".." and set(parts) != {".."}:
                out[rel] = f
    return out


def path_pattern(known):
    """Matches any of `known` (spellings) as a whole path: `../api` is not in `../api-gateway` nor in `../../api`."""
    alts = [(r"(?<![\w./~-])" if s.startswith("..") else r"(?<![\w.~-])") + re.escape(s) for s in sorted(known, key=len, reverse=True)]
    return re.compile(rf"(?:{'|'.join(alts)})(?![\w-]|\.\w)")


def unpath(text, names):
    """`text` with every way of writing one of the folders of `names` ({folder: project name}) replaced by the name."""
    known = spellings(list(names))
    return path_pattern(known).sub(lambda m: names[known[m.group(0)]], text) if known else text


def add(root, where_given, name=None, description=None):
    """Adds or updates the folder `where_given` in the shared list, and moves every path still there to the local file."""
    where = os.path.abspath(os.path.expanduser(where_given))
    if not os.path.isdir(where):
        sys.exit(f"projects.py: no such folder: {where_given}")
    listing = os.path.join(root, LIST)
    shared, local = entries(listing), entries(os.path.join(root, LOCAL))
    repo = next(iter(remotes(where)), None)
    if not name:  # already listed under another name than its folder's: that one
        real = os.path.realpath(where)
        name = next((n for n, p, _ in registry(root) if p and os.path.realpath(p) == real), os.path.basename(where))
    if not NAME.fullmatch(name):
        sys.exit(f"projects.py: `{name}` cannot be a project name (no `:` or `#`): pass --name")
    other = listed_repo(shared.get(name, {}).get("repo"))
    if other and not same(where, other):  # the test `locate` puts a folder to
        sys.exit(f"projects.py: `{name}` is already {other}, not {repo or 'a folder with no remote repository'}: pass --name")
    text = read(listing) or ""
    for n, entry in shared.items():
        old, value = entry.get("path"), listed_repo(entry.get("repo"))
        changes = {"repo": value} if "repo" in entry else {}
        if old is not None:
            changes["path"] = None
            known = local.get(n, {}).get("path")
            if old:  # an empty `path:` would name this project's own folder
                value = value or next(iter(remotes(at(root, old))), None)  # or a colleague could not find it any more
                if not (known and same(at(root, known), value)):
                    record(root, n, at(root, old))
            changes["repo"] = value
        if changes:
            text = put(text, n, changes)
    changes = {"repo": repo} if repo and not other else {}  # a fork matched by another remote keeps the listed one
    if description is not None:
        changes["description"] = description
    write(listing, put(text, name, changes))
    record(root, name, where)
    print(f"{name}: listed · {repo or other or 'no remote'}")


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    opts, args, i = {}, [], 0
    while i < len(argv):
        if argv[i] in ("--root", "--name", "--description") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    root = os.path.abspath(opts.get("root") or os.getcwd())
    cmd, rest = (args[0], args[1:]) if args else ("", [])
    if cmd == "add" and len(rest) == 1:
        add(root, rest[0], opts.get("name"), opts.get("description"))
    elif cmd == "list" and not rest:
        rows = locate(root)
        for p in rows:
            print(f"{p['name']} · {p['repo'] or 'no remote'} · {p['description'] or '-'} · {p['path'] or 'not found'}")
        if not rows:
            print("no project listed")
    elif cmd == "resolve":
        rows = {p["name"]: p for p in locate(root)}
        for name in rest or rows:
            p = rows.get(name)
            if p is None:
                print(f"{name}: not listed")
                continue
            if p["how"] == "found":
                record(root, name, p["path"])
            print(f"{name}: " + (p["path"] or (f"ambiguous — {' | '.join(p['choices'])}" if p["choices"] else "missing")))
    elif cmd == "path" and len(rest) == 2:
        name, where = rest[0], os.path.abspath(os.path.expanduser(rest[1]))
        shared = entries(os.path.join(root, LIST))
        if name not in shared:
            sys.exit(f"projects.py: {name} is not listed: `add` its folder")
        repo = listed_repo(shared[name].get("repo"))
        if not os.path.isdir(where):
            sys.exit(f"projects.py: no such folder: {rest[1]}")
        if not same(where, repo):
            sys.exit(f"projects.py: {where} is {', '.join(remotes(where)) or 'no clone of a remote repository'}, not {repo}")
        record(root, name, where)
        print(f"{name}: {where}")
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


def selftest():
    def cli(root, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                main(["--root", root, *args])
            except SystemExit as e:
                print(e)
        return out.getvalue().strip()

    for url, want in (("https://user:token@host.tld/o/r.git", "o/r"), ("https://ghp_abc@github.com/o/r", "o/r"),
                      ("git@github.com:o/r.git", "o/r"), ("work-alias:o/r", "o/r"), ("ssh://git@host:22/o/r.git/", "o/r"),
                      ("https://host/group/sub/r.git?token=x", "sub/r"), ("https://host/r.git", "r"),
                      ("https://user:to/ken@host/r", None), ("/srv/git/r.git", None), ("../r.git", None),
                      ("file:///srv/git/r.git", None), ("C:\\repos\\r", None), ("C:/repos/r", None), ("codecommit::eu://r", None)):
        assert repo_id(url) == want, (url, repo_id(url))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)

        def repo(path, url=None):
            full = os.path.join(tmp, path)
            os.makedirs(full, exist_ok=True)
            git(full, "init", "-q")
            if url:
                git(full, "remote", "add", "origin", url)
            return full

        def put_file(path, text):
            write(os.path.join(tmp, path), text)

        shop = repo("a/shop", "git@github.com:acme/shop.git")
        billing = repo("a/billing-clone", "https://bob:s3cret@github.com/acme/billing.git")
        local_only = repo("elsewhere/tool", "/srv/git/tool.git")
        listing, local = os.path.join(shop, LIST), os.path.join(shop, LOCAL)

        # a project added to the list: name, owner/name and description, no path; the local file is ignored at once
        assert cli(shop, "add", billing, "--name", "billing", "--description", "Invoices: and VAT") == "billing: listed · acme/billing"
        assert read(listing) == 'projects:\n  billing:\n    repo: acme/billing\n    description: "Invoices: and VAT"\n', read(listing)
        assert entries(local) == {"billing": {"path": billing}}, read(local)
        status = git(shop, "status", "--porcelain", "-uall")
        assert "projects.yml" in status and "projects.local.yml" not in status, status
        assert cli(shop, "add", billing).startswith("billing: listed") and list(entries(listing)) == ["billing"], "its listed name"
        assert entries(listing)["billing"]["description"] == "Invoices: and VAT", "an update without one keeps it"
        copy = repo("elsewhere/copy")  # no remote: `locate` would ignore it, so it is not remembered
        assert "is already acme/billing" in cli(shop, "add", copy, "--name", "billing") and entries(local) == {"billing": {"path": billing}}, read(local)

        # a remote that is a folder of this computer: the name alone, the path asked once
        assert cli(shop, "add", local_only) == "tool: listed · no remote"
        assert entries(listing)["tool"] == {} and "srv" not in read(listing) and "elsewhere" not in read(listing), read(listing)
        os.remove(local)
        assert cli(shop, "resolve", "tool") == "tool: missing"
        assert cli(shop, "path", "tool", local_only) == f"tool: {local_only}" == cli(shop, "resolve", "tool")

        # a clone beside the project is found by its repository and remembered, whatever the protocol
        assert cli(shop, "resolve", "billing") == f"billing: {billing}" and entries(local)["billing"]["path"] == billing
        put_file("a/shop/.ai/projects.yml", read(listing) + "  mail:\n    repo: acme/mail\n  shop:\n    repo: ACME/Shop\n")
        assert registry(shop)[-1] == ("shop", shop, ""), "the project itself, told by its repository"
        assert cli(shop, "resolve", "mail", "nope") == "mail: missing\nnope: not listed"
        far = repo("elsewhere/mail", "ssh://git@gh-alias/acme/mail")
        assert "acme/billing, not acme/mail" in cli(shop, "path", "mail", billing) and "mail" not in entries(local)
        assert cli(shop, "path", "mail", far) == f"mail: {far}" == cli(shop, "resolve", "mail"), "the answer holds"

        # two clones beside: the choice is the user's, then remembered
        second = repo("a/billing-two", "git@github.com:acme/billing")
        os.remove(local)
        assert cli(shop, "resolve", "billing") == f"billing: ambiguous — {billing} | {second}" and not os.path.exists(local)
        cli(shop, "path", "billing", second)
        assert cli(shop, "resolve", "billing") == f"billing: {second}"

        # a remembered folder that is gone, or is another repository, is ignored and searched again
        record(shop, "billing", far)
        os.rename(second, os.path.join(tmp, "moved"))
        assert cli(shop, "resolve", "billing") == f"billing: {billing}" and entries(local)["billing"]["path"] == billing
        record(shop, "billing", os.path.join(tmp, "nowhere"))
        assert cli(shop, "resolve", "billing") == f"billing: {billing}"

        # a list written before: relative paths still read, then moved to the local file on the next update
        hub = repo("b/hub")
        api = repo("b/api", "https://x-token:abc@github.com/acme/api.git")
        repo("b/web")
        put_file("b/hub/.ai/projects.yml", "projects:\n  # the two apps\n  api:\n    path: ../api   # backend\n"
                 "    owner: ann\n  web:\n    path: ../web\n    description: the site\n  self:\n    path: .\n")
        want = [("api", api, ""), ("web", os.path.join(tmp, "b/web"), "the site"), ("self", hub, "")]
        assert registry(hub) == want and not os.path.exists(os.path.join(hub, LOCAL)), registry(hub)
        cli(hub, "add", api, "--description", "the API")
        assert read(os.path.join(hub, LIST)) == ("projects:\n  # the two apps\n  api:\n    owner: ann\n    repo: acme/api\n"
                                                 "    description: the API\n  web:\n    description: the site\n  self:\n"), read(os.path.join(hub, LIST))
        assert registry(hub) == [("api", api, "the API"), ("web", os.path.join(tmp, "b/web"), "the site"), ("self", hub, "")]
        assert "is already acme/api, not acme/shop" in cli(hub, "add", shop, "--name", "api")
        put_file("b/hub/.ai/projects.yml", "projects:\n  api:\n    repo: https://u:t0ken@github.com/acme/api.git\n")
        cli(hub, "add", os.path.join(tmp, "b/web"))
        assert "t0ken" not in read(os.path.join(hub, LIST)) and "repo: acme/api\n" in read(os.path.join(hub, LIST)), "every write"

        # projects that are folders of one repository: told apart by name
        mono = repo("c/mono", "git@github.com:acme/mono.git")
        for d in ("web", "api"):
            os.makedirs(os.path.join(mono, d))
        put_file("c/mono/web/.ai/projects.yml", "projects:\n  web:\n    repo: acme/mono\n  api:\n    repo: acme/mono\n")
        web = os.path.join(mono, "web")
        assert registry(web) == [("web", web, ""), ("api", os.path.join(mono, "api"), "")], registry(web)

        # what a task's `**Repo**:` line holds: a listed name, or the relative path of a plan written before names
        record(shop, "mail", far)
        assert folder(shop, "billing")[:2] == (billing, "local") and folder(shop, "mail")[:2] == (far, "local")
        assert folder(shop, "billing — the invoices")[0] == billing, "words after the name"
        spaced = repo("a/old site")
        assert folder(shop, "../old site")[:2] == (spaced, "path") and folder(shop, "../billing-clone (the form)")[0] == billing
        assert folder(shop, "../nowhere") == (None, "unlisted", [], "../nowhere")
        os.rename(far, os.path.join(tmp, "gone"))
        assert folder(shop, "mail") == (None, "missing", [], "mail")

        # a path of this computer is told whole: `../api` is not in `../api-gateway`
        web, api, gateway = (os.path.join(tmp, "d", n) for n in ("web", "api", "api-gateway"))
        names = {web: "web", api: "api"}
        for text, want in ((f"{api}/src/a.js and ../api.", "api/src/a.js and api."), ("see (../web) and ../api/x", "see (web) and api/x"),
                           ("../api-gateway ../../api ../api.old", "../api-gateway ../../api ../api.old"), (gateway, gateway)):
            assert unpath(text, names) == want, (text, unpath(text, names))
        mine = os.path.join(os.path.expanduser("~"), "work", "api")
        assert unpath("run ~/work/api now", {mine: "api"}) == "run api now"

        # a project another one wrote down by name and repository (a record's `from:`), listed here or not
        here = repo("e/api", "git@github.com:acme/api.git")
        front = repo("e/storefront", "https://github.com/acme/web.git")
        assert find(here, "web", "acme/web") == (front, []), "found beside by its repository, whatever the folder's name"
        assert not os.path.exists(os.path.join(here, LIST)) and not os.path.exists(os.path.join(here, LOCAL)), "nothing written"
        assert find(here, "web", None) == (None, []) and find(here, "web", "acme/other") == (None, [])
        second = repo("e/web-2", "git@github.com:acme/web.git")
        assert find(here, "web", "acme/web") == (None, [front, second]), "two clones: ambiguous"
        put_file("e/api/.ai/projects.yml", "projects:\n  site:\n    repo: acme/web\n")
        record(here, "site", second)
        assert find(here, "web", "acme/web") == (second, []), "listed here under another name"
        assert find(os.path.join(mono, "api"), "web", "acme/mono") == (os.path.join(mono, "web"), []), "another folder of the same repository"
        assert find(os.path.join(mono, "api"), "gone", "acme/mono") == (None, []), "never the project itself"
    print("projects selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
