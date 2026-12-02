#!/usr/bin/env python3
"""Hooks that turn the phase agents' mechanical prohibitions into checks (hooks/hooks.json).

    guard.py pre    PreToolUse on Write|Edit|NotebookEdit: blocks (exit 2, the reason on stderr for the agent) a
                    write the agent's role forbids — the developer editing progress.txt by hand (it goes through
                    `flow.py set`), the reviewer writing outside REVIEW.md, the memory, the run recipe and its run
                    file, or setting REVIEW.md to DRAFT (the developer's `flow.py address` does).
    guard.py stop   SubagentStop: sends a phase agent back once when its brief names a `Run file:` that it did
                    not write during this run (agent-protocol.md § Closing message) — since go's last message to
                    it when go resumed it with an answer: the file written for the question does not count.
    guard.py --selftest

Silent (exit 0) for the main session, for any agent that is not `sdd:*`, outside a project with `.ai/`, and on
anything it cannot read: a guard that breaks the loop costs more than the slip it catches. Writes through Bash
(`sed -i`) are not seen: the prohibition lines stay in the agent files as the guide, this is the sensor.
"""
import datetime
import json
import os
import re
import sys

REVIEWER_WRITES = re.compile(r"^(\.ai/features/.+/REVIEW\.md|\.ai/memory(\.local)?/.+|\.ai/\.runs/.+|\.claude/skills/verify/SKILL\.md)$")
PROGRESS = re.compile(r"^\.ai/features/.+/progress\.txt$")
DRAFT = re.compile(r"^status:\s*DRAFT\s*$", re.M)


def pre(d):
    """The reason to block this write, or None."""
    agent, root, inp = d.get("agent_type") or "", d.get("cwd") or "", d.get("tool_input") or {}
    path = inp.get("file_path") or inp.get("notebook_path")
    if not agent.startswith("sdd:") or not path or not os.path.isdir(os.path.join(root, ".ai")):
        return None
    rel = os.path.relpath(os.path.abspath(os.path.join(root, path)), os.path.abspath(root))
    if rel.startswith(".."):
        return None
    if agent == "sdd:developer" and PROGRESS.match(rel):
        return f"{rel} changes only through `flow.py set NN STATUS` (developer.md §1): run it instead of editing the file."
    if agent == "sdd:reviewer":
        if not REVIEWER_WRITES.match(rel):
            return (f"The reviewer is read-only on the project: it writes REVIEW.md, the memory, the run recipe and its run "
                    f"file, not {rel} (reviewer.md § Principles). Report the problem as a finding instead.")
        text = inp.get("content") or inp.get("new_string") or ""
        if text.startswith("---\n"):  # a whole file: only its frontmatter sets the status
            text = text.split("\n---", 1)[0]
        if rel.endswith("REVIEW.md") and DRAFT.search(text):
            return "DRAFT belongs to the developer's `flow.py address`: write the findings, then let `flow.py verdict` set the status."
    return None


def brief(transcript):
    """(Project, Run file, start as epoch seconds) from the agent's first message, or None."""
    try:
        with open(transcript, encoding="utf-8") as f:
            first = json.loads(f.readline())
    except (OSError, ValueError):
        return None
    content = (first.get("message") or {}).get("content")
    if isinstance(content, list):
        content = "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    run = re.search(r"^Run file:\s*(\S+)", content or "", re.M)
    if not run:
        return None
    project = re.search(r"^Project:\s*(.+)$", content, re.M)
    try:
        start = datetime.datetime.fromisoformat(first["timestamp"].replace("Z", "+00:00")).timestamp()
    except (KeyError, ValueError, AttributeError):
        start = 0
    return (project.group(1).strip() if project else first.get("cwd") or ""), run.group(1), max(start, resumed(transcript))


def resumed(transcript):
    """Epoch seconds of the last message go sent into the agent (an answer to its question), 0 when there is none."""
    last = 0
    try:
        with open(transcript, encoding="utf-8") as f:
            for line in f:
                if '"coordinator"' not in line:
                    continue
                d = json.loads(line)
                if (d.get("origin") or {}).get("kind") == "coordinator":
                    last = max(last, datetime.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp())
    except (OSError, ValueError, KeyError, AttributeError):
        pass
    return last


def stop(d):
    """The reason to send the agent back, or None."""
    if not (d.get("agent_type") or "").startswith("sdd:") or d.get("stop_hook_active"):
        return None
    b = brief(d.get("agent_transcript_path") or "")
    if not b:
        return None
    project, run, start = b
    path = os.path.abspath(os.path.join(project or d.get("cwd") or "", run))  # abspath: .ai may be a symlink
    if os.path.isfile(path) and os.path.getmtime(path) >= start - 1:
        return None
    return (f"Your brief's run file {run} was not written in this run. Write your closing message whole to it "
            f"(agent-protocol.md § Closing message), then end with the same text.")


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, ".ai/features/f"))
        w = lambda agent, path, **inp: pre({"agent_type": agent, "cwd": root, "tool_input": {"file_path": path, **inp}})
        assert w("sdd:developer", ".ai/features/f/progress.txt"), "developer by hand"
        assert w("sdd:developer", os.path.join(root, ".ai/features/back/f/progress.txt")), "absolute path, category prefix"
        assert w("sdd:planner", ".ai/features/f/progress.txt") is None, "the planner writes it"
        assert w(None, ".ai/features/f/progress.txt") is None, "go, the main session"
        assert w("sdd:developer", "src/a.js") is None
        assert w("sdd:reviewer", "src/a.js"), "reviewer on code"
        for ok in (".ai/features/f/REVIEW.md", ".ai/memory/dates.md", ".ai/memory.local/x.md", ".ai/.runs/f/review-1.md",
                   ".claude/skills/verify/SKILL.md", "../sibling/x.js"):
            assert w("sdd:reviewer", ok, content="x") is None, ok
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", content="---\nfeature: f\nstatus: DRAFT\n---\n"), "DRAFT"
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", content="---\nstatus: APPROVED\n---\nstatus: DRAFT\n") is None, "body"
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", old_string="status: DRAFT", new_string="status: APPROVED") is None
        assert w("Explore", "src/a.js") is None and w("general-purpose", "src/a.js") is None
        nb = lambda agent: pre({"agent_type": agent, "cwd": root, "tool_input": {"notebook_path": "notebooks/a.ipynb", "new_source": "x"}})
        assert nb("sdd:reviewer") and nb("sdd:reviewer") == w("sdd:reviewer", "notebooks/a.ipynb"), "NotebookEdit: same rule as Write"
        assert nb("sdd:developer") is None
        assert pre({"agent_type": "sdd:reviewer", "cwd": os.path.join(root, "nope"), "tool_input": {"file_path": "a"}}) is None, "no .ai/"

        tr = os.path.join(root, "agent.jsonl")
        now = datetime.datetime.now(datetime.timezone.utc)
        with open(tr, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "timestamp": now.isoformat().replace("+00:00", "Z"), "message": {
                "role": "user", "content": f"Plugin: /p\nProject: {root}\nRun file: .ai/.runs/f/dev-01.md\n\nTask: 01-a"}}) + "\n")
        s = lambda **k: stop({"agent_type": "sdd:developer", "agent_transcript_path": tr, "cwd": "/", **k})
        assert s() and "dev-01.md" in s(), "run file missing"
        assert s(stop_hook_active=True) is None, "sent back once, never twice"
        run = os.path.join(root, ".ai/.runs/f/dev-01.md")
        os.makedirs(os.path.dirname(run))
        with open(run, "w") as f:
            f.write("## Outcome\n")
        os.utime(run, (now.timestamp() - 3600,) * 2)
        assert s(), "left over from an earlier run"
        os.utime(run, None)
        assert s() is None, "written in this run"
        # go answers the agent's question: the line Claude Code adds to the same transcript (shape copied from a real one)
        later = (now + datetime.timedelta(hours=1)).isoformat().replace("+00:00", "Z")
        with open(tr, "a", encoding="utf-8") as f:
            f.write(json.dumps({"isSidechain": True, "agentId": "a1", "type": "user", "isMeta": True, "timestamp": later,
                                "message": {"role": "user", "content": "The coordinator sent a message while you were working:\nAnswer: x"},
                                "origin": {"kind": "coordinator"}, "userType": "external"}, separators=(",", ":")) + "\n")
        assert s() and "dev-01.md" in s(), "the file holds the question: after the answer it must be written again"
        os.utime(run, (now.timestamp() + 3700,) * 2)
        assert s() is None, "written after the answer"
        assert stop({"agent_type": "sdd:scanner", "agent_transcript_path": "/nope"}) is None, "no brief"
        assert stop({"agent_type": "Explore", "agent_transcript_path": tr}) is None
    print("guard selftest ok")
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:] not in (["pre"], ["stop"]):
        print(__doc__)
        return 0
    try:
        d = json.loads(sys.stdin.read())
    except ValueError:
        return 0
    reason = (pre if sys.argv[1] == "pre" else stop)(d)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
