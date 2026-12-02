#!/usr/bin/env python3
"""Deterministic surgery on .ai/BACKLOG.md — parse, stats, dump, flip statuses, archive.

The file runs to hundreds of items and 200 KB+; hand-editing it with Edit calls is
slow and loses items. Every write here rebuilds the file from the parsed items, so
nothing outside the touched headings can drift.

Usage:
  backlog.py stats   <BACKLOG.md>
  backlog.py dump    <BACKLOG.md> [--status open]          -> those items, verbatim
  backlog.py apply   <BACKLOG.md> <decisions.json>         -> flip statuses in place
  backlog.py archive <BACKLOG.md>                          -> move the closed items to BACKLOG-archive.md
  backlog.py --selftest

apply and archive write nothing (exit 1, the lines listed) while a `### B-N` heading is not in the form
`### B-N · status`: the parser would read that item as text of the one above and move it along.
archive moves picked-up, dropped and done (closed and withdrawn become dropped); an item with any other
status stays in the live file and is named.
"""
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

HEAD = re.compile(r"(?m)^### B-(\d+) · (\S+)[ \t]*$")
CLOSING = {"dropped": "Dropped", "done": "Done"}
KNOWN = set(CLOSING) | {"open", "picked-up"}  # picked-up is written by go's interview, never here
ALIASES = {"closed": "dropped", "withdrawn": "dropped"}
CLOSED = KNOWN - {"open"}
ANY_HEAD = re.compile(r"(?m)^### B-\d+\b.*$")


def rd(p):
    with open(p, encoding="utf-8") as f:  # LF in memory whatever the file used
        return f.read()


def wr(p, text):
    """UTF-8 whatever the locale; CRLF kept when the file on disk uses it."""
    try:
        crlf = b"\r\n" in Path(p).read_bytes()
    except OSError:
        crlf = False
    with open(p, "w", encoding="utf-8", newline="\r\n" if crlf else None) as f:
        f.write(text)


def malformed(text):
    """`### B-N` lines the parser does not see as items: each would ride inside the item above it."""
    return [l for l in ANY_HEAD.findall(text) if not HEAD.fullmatch(l)]


def refuse_malformed(text, name):
    bad = malformed(text)
    if bad:
        sys.exit(f"{name}: {len(bad)} heading(s) not in the form `### B-N · status`, nothing written. "
                 "Fix them by hand, then run again:\n" + "\n".join(f"  {b}" for b in bad))


def parse(text):
    """-> (header, [ {id, status, body} ]) where body keeps its trailing blank lines."""
    ms = list(HEAD.finditer(text))
    if not ms:
        return text, []
    items = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        items.append({"id": int(m.group(1)), "status": m.group(2), "body": text[m.end():end]})
    return text[: ms[0].start()], items


def render(header, items):
    out = [header.rstrip("\n"), "\n\n"]
    for it in items:
        out.append(f"### B-{it['id']} · {it['status']}\n{it['body'].strip()}\n\n")
    return "".join(out).rstrip("\n") + "\n"


def cmd_stats(path):
    text = rd(Path(path))
    header, items = parse(text)
    by, byb = Counter(), Counter()
    months = Counter()
    for it in items:
        by[it["status"]] += 1
        byb[it["status"]] += len(it["body"])
        if it["status"] == "open":
            m = re.search(r"\*\*From\*\*:.*?(\d{4}-\d{2})", it["body"])
            months[m.group(1) if m else "?"] += 1
    total = sum(byb.values())
    print(f"items {len(items)}  |  {total/1024:.0f} KB  |  last id B-{max((i['id'] for i in items), default=0)}")
    for st, n in by.most_common():
        flag = "  <- not in enum" if st not in KNOWN else ""
        print(f"  {st:12} {n:4}  {byb[st]/1024:6.1f} KB{flag}")
    print("open by month: " + "  ".join(f"{k} {v}" for k, v in sorted(months.items())))
    for bad in malformed(text):
        print(f"  malformed heading (apply and archive refuse to write until it is fixed): {bad}")


def cmd_dump(path, status=None):
    """Items of one status, verbatim — the only way to pull multi-line items out (grep can't)."""
    _, items = parse(rd(Path(path)))
    sel = [i for i in items if status is None or i["status"] == status]
    sys.stdout.write(render(f"# {len(sel)} {status or 'all'} item(s)", sel))


def cmd_apply(path, decisions_path):
    """decisions.json: [{"id": 45, "status": "dropped", "note": "superseded by B-201"}]"""
    p = Path(path)
    refuse_malformed(rd(p), p.name)
    header, items = parse(rd(p))
    decisions = {d["id"]: d for d in json.loads(rd(Path(decisions_path)))}
    twice = sorted(i for i, n in Counter(it["id"] for it in items).items() if n > 1 and i in decisions)
    if twice:  # two branches each appended the same id: closing "the first one" would close the wrong item half the time
        sys.exit(f"{p.name}: " + ", ".join(f"B-{i}" for i in twice) + " appears twice, nothing written. "
                 "Take those decisions out and run again; renumbering one of the two is the user's.")
    today = date.today().isoformat()
    applied, skipped = [], []
    for it in items:
        d = decisions.pop(it["id"], None)
        if not d:
            continue
        if it["status"] != "open":
            skipped.append(f"B-{it['id']} already {it['status']}")
            continue
        st = ALIASES.get(d["status"], d["status"])
        if st not in CLOSING:
            sys.exit(f"B-{it['id']}: unknown target status {d['status']!r}")
        it["status"] = st
        bullet = "- " if re.search(r"(?m)^- \*\*", it["body"]) else ""  # the item's own style: real backlogs hold both
        it["body"] = it["body"].rstrip() + f"\n{bullet}**{CLOSING[st]}** ({today}): {d['note'].strip()}\n"
        applied.append(f"B-{it['id']} -> {st}")
    wr(p, render(header, items))
    print(f"applied {len(applied)}: " + ", ".join(applied))
    for s in skipped:
        print("  skipped: " + s)
    if decisions:
        print("  not found: " + ", ".join(f"B-{i}" for i in decisions))


def cmd_archive(path):
    p = Path(path)
    arc = p.with_name("BACKLOG-archive.md")
    refuse_malformed(rd(p), p.name)
    header, items = parse(rd(p))
    for it in items:  # normalise status drift before splitting
        it["status"] = ALIASES.get(it["status"], it["status"])
    move = [i for i in items if i["status"] in CLOSED]
    odd = [i for i in items if i["status"] not in KNOWN]  # `Open`, `in-progress`: not known to be closed, so they stay
    if arc.exists():
        arc_header, arc_items = parse(rd(arc))
    else:
        arc_header, arc_items = (
            "# Backlog — archive\n\nClosed `B-N` items moved out of `BACKLOG.md` by the backlog agent. "
            "Numbering is shared with the live file and never reused.\n", [])
    tail = [f"  left in {p.name}: B-{i['id']} · {i['status']} — status outside open / picked-up / dropped / done" for i in odd]
    tail.append(f"next B-N = {max((i['id'] for i in items + arc_items), default=0) + 1} (max across BOTH files — see _shared/backlog.md)")
    if not move:
        print("\n".join(["nothing to archive"] + tail))
        return
    archived = {i["id"]: i for i in arc_items}
    moved, collisions = [], []
    for it in move:
        prior = archived.get(it["id"])
        if prior is None:
            moved.append(it)
            archived[it["id"]] = it
        elif (prior["status"], prior["body"].strip()) != (it["status"], it["body"].strip()):
            collisions.append(it)  # same id, different item: moving it would overwrite one of the two
        # else: already archived verbatim (a run interrupted between the two writes) — just drop it from live
    keep = [i for i in items if i["status"] not in CLOSED or any(i is c for c in collisions)]
    arc_items += moved
    arc_items.sort(key=lambda i: i["id"])
    if moved:
        wr(arc, render(arc_header, arc_items))
    wr(p, render(header, keep))
    print(f"archived {len(moved)} item(s) -> {arc.name}; {len(keep)} item(s) left in {p.name}")
    for it in collisions:
        print(f"  kept in {p.name}: B-{it['id']} · {it['status']} — the archive already holds a different B-{it['id']}; "
              "renumber the live one to the next free B-N (below) with a note, then re-run")
    print("\n".join(tail))


def selftest():
    import tempfile
    src = ("# Backlog\n\nintro\n\n"
           "### B-1 · open\nfoo `a.ts`\n**From**: f (interview, 2026-06-01)\n\n"
           "### B-2 · closed\nbar\n**From**: g (dev task 01, 2026-07-02)\n\n"
           "### B-3 · open\nbaz\n**From**: h (interview, 2026-07-03)\n")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "BACKLOG.md"
        p.write_text(src)
        dec = Path(d) / "dec.json"
        dec.write_text(json.dumps([{"id": 1, "status": "dropped", "note": "superseded by B-3"}]))
        cmd_apply(str(p), str(dec))
        t = p.read_text()
        assert "### B-1 · dropped" in t and "**Dropped** (" in t, t
        assert "### B-3 · open" in t and "baz" in t, t
        assert t.count("### B-") == 3, t
        cmd_archive(str(p))
        live, arc = p.read_text(), (Path(d) / "BACKLOG-archive.md").read_text()
        assert live.count("### B-") == 1 and "### B-3 · open" in live, live
        assert "### B-1 · dropped" in arc and "### B-2 · dropped" in arc, arc  # closed -> dropped
        cmd_archive(str(p))  # idempotent: no live non-open left
        assert (Path(d) / "BACKLOG-archive.md").read_text() == arc
        # the id trap: the highest id now lives only in the archive, so an appender
        # reading the live file alone would reuse B-3 -- hence the both-files rule.
        dec.write_text(json.dumps([{"id": 3, "status": "done", "note": "fixed in passing"}]))
        cmd_apply(str(p), str(dec))
        cmd_archive(str(p))
        live = p.read_text()
        assert "### B-" not in live, live
        assert max(i["id"] for i in parse((Path(d) / "BACKLOG-archive.md").read_text())[1]) == 3

    import contextlib
    import io

    def archive_out(path):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_archive(str(path))
        return buf.getvalue()

    with tempfile.TemporaryDirectory() as d:
        p, arc = Path(d) / "BACKLOG.md", Path(d) / "BACKLOG-archive.md"
        # next id after an earlier run archived the max: B-3 lives only in the archive now
        p.write_text("# Backlog\n\n### B-1 · open\na\n\n### B-2 · open\nb\n\n### B-3 · dropped\nc\n")
        archive_out(p)
        p.write_text(p.read_text().replace("### B-1 · open", "### B-1 · done"))
        out = archive_out(p)
        assert "next B-N = 4" in out, out
        # same id, different item: the live one stays put, the archived one is untouched
        arc.write_text(arc.read_text() + "\n### B-2 · done\nan older item renumbered to 2\n")
        before = arc.read_text()
        p.write_text(p.read_text().replace("### B-2 · open", "### B-2 · done"))
        out = archive_out(p)
        assert "kept in BACKLOG.md: B-2" in out, out
        assert "### B-2 · done\nb" in p.read_text(), p.read_text()
        assert arc.read_text() == before, arc.read_text()
        # same id, same item (a run interrupted between the two writes): dropped from live, not duplicated
        p.write_text("# Backlog\n\n### B-3 · dropped\nc\n")
        archive_out(p)
        assert "### B-" not in p.read_text(), p.read_text()
        assert arc.read_text().count("### B-3 ") == 1, arc.read_text()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_stats(str(p))  # the header-only file an archive leaves: the agent's next first command
        assert "items 0" in buf.getvalue() and "last id B-0" in buf.getvalue(), buf.getvalue()
        assert "nothing to archive\nnext B-N = 4" in archive_out(p)

    with tempfile.TemporaryDirectory() as d:
        p, arc = Path(d) / "BACKLOG.md", Path(d) / "BACKLOG-archive.md"
        # a status outside the enum is not known to be closed: it stays, named
        p.write_text("# Backlog\n\n### B-1 · Open\na\n\n### B-2 · in-progress\nb\n\n### B-3 · picked-up\nc\n\n### B-4 · open\nd\n")
        out = archive_out(p)
        assert "archived 1 item(s)" in out and "left in BACKLOG.md: B-1 · Open" in out and "left in BACKLOG.md: B-2 · in-progress" in out, out
        assert [i["id"] for i in parse(p.read_text())[1]] == [1, 2, 4] and [i["id"] for i in parse(arc.read_text())[1]] == [3]
        # a heading typed by hand hides its item inside the closed one above: neither writer touches the files
        src = "# Backlog\n\n### B-1 · done\na\n\n### B-2 - open\nb\n\n### B-3 · open (blocked)\nc\n\n### B-4 · open\nd\n"
        p.write_text(src)
        before = arc.read_text()
        dec = Path(d) / "dec.json"
        dec.write_text(json.dumps([{"id": 4, "status": "done", "note": "x"}]))
        for write in (lambda: cmd_archive(str(p)), lambda: cmd_apply(str(p), str(dec))):
            try:
                write()
                raise AssertionError("a malformed heading must stop the write")
            except SystemExit as e:
                assert "### B-2 - open" in str(e) and "### B-3 · open (blocked)" in str(e) and "B-4" not in str(e), e
            assert p.read_text() == src and arc.read_text() == before, "nothing written"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_stats(str(p))
        assert "malformed heading" in buf.getvalue() and "### B-2 - open" in buf.getvalue(), buf.getvalue()
        # the closing line takes the item's own style, and an id held twice stops the write
        src = "# Backlog\n\n### B-1 · open\n- **What**: a.\n- **From**: f (interview, 2026-06-01)\n\n### B-2 · open\n**What**: b.\n\n### B-3 · open\nc\n\n### B-3 · open\nd\n"
        p.write_text(src)
        dec.write_text(json.dumps([{"id": 1, "status": "done", "note": "x"}, {"id": 2, "status": "dropped", "note": "y"}]))
        with contextlib.redirect_stdout(io.StringIO()):
            cmd_apply(str(p), str(dec))
        t = p.read_text()
        assert "\n- **Done** (" in t and "\n**Dropped** (" in t and "\n- **Dropped**" not in t, t
        p.write_text(src)
        dec.write_text(json.dumps([{"id": 3, "status": "done", "note": "x"}]))
        try:
            cmd_apply(str(p), str(dec))
            raise AssertionError("an id held by two items must stop the write")
        except SystemExit as e:
            assert "B-3 appears twice" in str(e) and p.read_text() == src, e
        # a non-UTF-8 locale and a CRLF file: accents and `·` survive, every CRLF stays, a bad target status writes nothing
        src = "# Backlog — città\n\n### B-1 · open\nperché · così\n\n### B-2 · open\nb\n"
        p.write_bytes(src.replace("\n", "\r\n").encode("utf-8"))
        dec.write_text(json.dumps([{"id": 1, "status": "done", "note": "è fatto"}]))
        import os, subprocess
        r = subprocess.run([sys.executable, "-X", "utf8=0", __file__, "apply", str(p), str(dec)], capture_output=True,
                           env={**os.environ, "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONIOENCODING": "ascii"})
        raw = p.read_bytes()
        assert r.returncode == 0, r.stderr
        assert raw.count(b"\n") == raw.count(b"\r\n") > 5 and "perché · così".encode() in raw and "è fatto".encode() in raw, raw
        before = p.read_bytes()
        dec.write_text(json.dumps([{"id": 2, "status": "bogus", "note": "x"}]))
        try:
            cmd_apply(str(p), str(dec))
            raise AssertionError("an unknown target status must stop the write")
        except SystemExit as e:
            assert "unknown target status 'bogus'" in str(e) and p.read_bytes() == before, e
    print("selftest ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if a[0] == "--selftest":
        selftest()
    elif a[0] == "stats":
        cmd_stats(a[1])
    elif a[0] == "dump":
        cmd_dump(a[1], a[3] if len(a) > 3 and a[2] == "--status" else None)
    elif a[0] == "apply":
        cmd_apply(a[1], a[2])
    elif a[0] == "archive":
        cmd_archive(a[1])
    else:
        sys.exit(f"unknown command {a[0]!r}\n{__doc__}")
