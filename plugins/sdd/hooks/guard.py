#!/usr/bin/env python3
"""Hooks that turn the phase agents' mechanical prohibitions into checks (hooks/hooks.json).

    guard.py pre    PreToolUse on Write|Edit|NotebookEdit: blocks (exit 2, the reason on stderr for the agent) a
                    write the agent's role forbids — any phase agent writing a feature's ANSWERS.md (the user's
                    answers, appended only by `flow.py answered`), the developer editing progress.txt by hand (it goes through
                    `flow.py set`), the reviewer writing outside REVIEW.md, the memory, the run recipe and its run
                    file — outside the project too, satellite repositories included, except scratch files in the
                    system's temporary folder outside any project or git repository —, or setting REVIEW.md to
                    DRAFT (the developer's `flow.py address` does).
    guard.py stop   SubagentStop: sends a phase agent back once when its brief names a `Run file:` that it did
                    not write during this run (agent-protocol.md § Closing message) — since go's last message to
                    it when go resumed it with an answer: the file written for the question does not count.
    guard.py launch PreToolUse on Agent and on the Bash command that starts an agent's session: sends go back once when it
                    launches an agent without having written the step's `say:` line in chat (flow.py say()).
    guard.py --selftest

Silent (exit 0) for the main session (but `launch`, which is for it alone), for any agent that is not `sdd:*`, for a write to no project's file from a
session in none (no `.ai/` above either), and on
anything it cannot read: a guard that breaks the loop costs more than the slip it catches. Writes through Bash
(`sed -i`) are not seen: the prohibition lines stay in the agent files as the guide, this is the sensor.
"""
import datetime
import json
import os
import re
import sys
import tempfile
import time

REVIEWER_WRITES = re.compile(r"^(\.ai/features/.+/REVIEW\.md|\.ai/memory(\.local)?/.+|\.ai/\.runs/.+|\.claude/skills/verify/SKILL\.md)$")
PROGRESS = re.compile(r"^\.ai/features/.+/progress\.txt$")
ANSWERS = re.compile(r"^\.ai/features/.+/ANSWERS\.md$")
SAY = re.compile(r"^say: (▶ .+)$", re.M)  # flow.py say()
SESSION = re.compile(r" --agent sdd:|flow\.py session ")  # the `command:` of flow.py session_launch(), outside herdr and in it
RESUMED = re.compile(r" -r | --(answer|wait)\b")  # its `resume:` and `then:` start no agent
UNSAID = "The user has not been told of this launch."
WAIT = 3  # seconds
DRAFT = re.compile(r"^status:\s*DRAFT\s*$", re.M)


def project(d):
    """The project's root: CLAUDE_PROJECT_DIR, where the session started, when it holds `.ai/`, else the hook's `cwd`.
    `cwd` follows the agent's `cd`: alone, a `cd src` would leave the guard looking for `.ai/` in `src/`."""
    for root in (os.environ.get("CLAUDE_PROJECT_DIR"), d.get("cwd")):
        if root and os.path.isdir(os.path.join(root, ".ai")):
            return root
    return ""


def owner(path, mark=".ai"):
    """The nearest folder above `path` that holds `mark`, or "": with `.ai`, the project a written file belongs to;
    with `.git` (a folder, or a file in a worktree), its repository."""
    d = os.path.dirname(path)
    while not os.path.exists(os.path.join(d, mark)):
        if d == os.path.dirname(d):
            return ""
        d = os.path.dirname(d)
    return d


def pre(d):
    """The reason to block this write, or None."""
    agent, inp = d.get("agent_type") or "", d.get("tool_input") or {}
    path = inp.get("file_path") or inp.get("notebook_path")
    if not agent.startswith("sdd:") or not path:
        return None
    home = project(d)
    # a relative path is relative to where the agent is, not to the project's root
    target = os.path.abspath(os.path.join(d.get("cwd") or home, path))
    # the written file's own project rules it: an agent's session may run elsewhere, in a project with `.ai/` or without
    root = owner(os.path.realpath(target)) or home
    if not root:
        return None
    # real paths on both sides: the session may start from a link to the project, and the agent write the real path
    real, ai = os.path.realpath(target), os.path.realpath(os.path.join(root, ".ai"))
    if real.startswith(ai + os.sep):  # .ai may link to another checkout: its real path is still the project's .ai/
        rel = os.path.join(".ai", os.path.relpath(real, ai))
    else:
        rel = os.path.relpath(real, os.path.realpath(root))
    if rel == ".." or rel.startswith(".." + os.sep):
        if agent == "sdd:reviewer":
            # scratch files: the temporary folder at its real path, outside every project (owner() above) and repository
            if real.startswith(os.path.realpath(tempfile.gettempdir()) + os.sep) and not owner(real, ".git"):
                return None
            return (f"The reviewer is read-only outside the project too, satellite repositories included: not {target}. "
                    f"Its scratch files go in the system's temporary folder, outside any project or repository "
                    f"(reviewer.md § Principles). Report the problem as a finding instead.")
        return None  # the developer writes a satellite task's code in its own repository
    if ANSWERS.match(rel):
        return (f"{rel} records the user's own answers and is appended only by go's `flow.py answered`: an agent never "
                f"writes it. Record the outcome in the task's ## Notes from implementation instead.")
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


def brief(transcript, main=False):
    """(Project, Run file, start as epoch seconds) from the agent's first message, or None. `main`: the transcript of
    an agent go launched as a session of its own (`claude -p --agent`), whose first lines are session records."""
    try:
        with open(transcript, encoding="utf-8") as f:
            first = json.loads(f.readline())
            while main and first.get("type") != "user":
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
    return (project.group(1).strip() if project else first.get("cwd") or ""), run.group(1), max(start, resumed(transcript, main))


def resumed(transcript, main=False):
    """Epoch seconds of the last message go sent into the agent (an answer to its question), 0 when there is none.
    `main`: a session of its own, resumed with `claude -p -r`: the answer is a plain prompt there."""
    last = 0
    try:
        with open(transcript, encoding="utf-8") as f:
            for line in f:
                if '"coordinator"' not in line and not (main and '"user"' in line):
                    continue
                d = json.loads(line)
                prompt = main and d.get("type") == "user" and isinstance((d.get("message") or {}).get("content"), str)
                if prompt or (d.get("origin") or {}).get("kind") == "coordinator":
                    last = max(last, datetime.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp())
    except (OSError, ValueError, KeyError, AttributeError):
        pass
    return last


def stop(d):
    """The reason to send the agent back, or None."""
    if not (d.get("agent_type") or "").startswith("sdd:") or d.get("stop_hook_active"):
        return None
    main = not d.get("agent_transcript_path")  # Stop of an agent run as a session of its own: its transcript is the session's
    b = brief(d.get("agent_transcript_path") or d.get("transcript_path") or "", main)
    if not b:
        return None
    where, run, start = b
    path = os.path.abspath(os.path.join(where or project(d) or d.get("cwd") or "", run))  # abspath: .ai may be a symlink
    if os.path.isfile(path) and os.path.getmtime(path) >= start - 1:
        return None
    return (f"Your brief's run file {run} was not written in this run. Write your closing message whole to it "
            f"(agent-protocol.md § Closing message), then end with the same text.")


def launch(d):
    """The reason to send go back before a launch it has not announced, or None. Once per launch: a second try goes through."""
    inp = d.get("tool_input") or {}
    command = inp.get("command") or ""
    starts = (inp.get("subagent_type") or "").startswith("sdd:") or (SESSION.search(command) and not RESUMED.search(command))
    if not starts or (d.get("agent_type") or "").startswith("sdd:"):
        return None
    until = time.monotonic() + WAIT
    while True:
        line = unsaid(d.get("transcript_path") or "", d.get("tool_use_id"))
        if line is not None or time.monotonic() > until:
            break
        time.sleep(0.1)
    return line and (f"{UNSAID} Write this line in chat as text of yours, in the user's language, then launch again exactly as before: {line}")


def unsaid(transcript, call):
    """The last step's `▶` line when nothing after it announced a launch, "" when one did or no step printed any; None while
    `call` is not in the transcript: Claude Code writes it with a delay, so the text before that call may be missing too."""
    line, arrived = "", False
    try:
        with open(transcript, encoding="utf-8") as f:
            for raw in f:
                try:
                    d = json.loads(raw)
                except ValueError:  # its last line, still being written
                    continue
                content = (d.get("message") or {}).get("content")
                if d.get("isSidechain") or not isinstance(content, list):
                    continue
                for b in content:
                    if b.get("type") == "tool_result":
                        c = b.get("content") or ""
                        text = c if isinstance(c, str) else "\n".join(x.get("text") or "" for x in c)
                        said = SAY.findall(text)
                        line = "" if UNSAID in text else said[-1] if said else line
                    elif b.get("type") == "text" and d.get("type") == "assistant" and "▶" in b["text"]:
                        line = ""
                    arrived = arrived or (b.get("type") == "tool_use" and b.get("id") == call)
    except (OSError, AttributeError, TypeError, KeyError):
        return ""
    return line if arrived else None


def selftest():
    global WAIT
    os.environ.pop("CLAUDE_PROJECT_DIR", None)  # the session running the selftest may set it
    tmp = os.path.realpath(tempfile.gettempdir())
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, ".ai/features/f"))
        os.makedirs(os.path.join(root, "src"))
        w = lambda agent, path, **inp: pre({"agent_type": agent, "cwd": root, "tool_input": {"file_path": path, **inp}})
        assert w("sdd:developer", ".ai/features/f/progress.txt"), "developer by hand"
        assert w("sdd:developer", os.path.join(root, ".ai/features/back/f/progress.txt")), "absolute path, category prefix"
        assert w("sdd:planner", ".ai/features/f/progress.txt") is None, "the planner writes it"
        assert w(None, ".ai/features/f/progress.txt") is None, "go, the main session"
        assert w("sdd:developer", "src/a.js") is None
        for agent in ("sdd:developer", "sdd:planner", "sdd:reviewer"):
            assert w(agent, ".ai/features/f/ANSWERS.md", content="x"), f"{agent} writing the user's answers"
        assert w(None, ".ai/features/f/ANSWERS.md") is None, "go, the main session"
        assert w("sdd:reviewer", "src/a.js"), "reviewer on code"
        for ok in (".ai/features/f/REVIEW.md", ".ai/memory/dates.md", ".ai/memory.local/x.md", ".ai/.runs/f/review-1.md",
                   ".claude/skills/verify/SKILL.md"):
            assert w("sdd:reviewer", ok, content="x") is None, ok
        assert w("sdd:reviewer", os.path.join(tmp, "x.js"), content="x") is None, "reviewer: the temporary folder, outside every project"
        assert w("sdd:reviewer", "../sibling/x.js", content="x") is None, "reviewer: a folder beside the project, in the temporary folder"
        outside = os.path.join(os.path.dirname(tmp), "x.js")
        assert w("sdd:reviewer", outside, content="x"), "reviewer outside the project and the temporary folder"
        for agent in ("sdd:developer", "sdd:planner"):
            assert w(agent, os.path.join(tmp, "x.js")) is None and w(agent, outside) is None, f"{agent}: unchanged outside"
        assert w("sdd:developer", "../sibling/x.js") is None, "the developer writes a satellite task's code"
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", content="---\nfeature: f\nstatus: DRAFT\n---\n"), "DRAFT"
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", content="---\nstatus: APPROVED\n---\nstatus: DRAFT\n") is None, "body"
        assert w("sdd:reviewer", ".ai/features/f/REVIEW.md", old_string="status: DRAFT", new_string="status: APPROVED") is None
        assert w("Explore", "src/a.js") is None and w("general-purpose", "src/a.js") is None
        nb = lambda agent: pre({"agent_type": agent, "cwd": root, "tool_input": {"notebook_path": "notebooks/a.ipynb", "new_source": "x"}})
        assert nb("sdd:reviewer") and nb("sdd:reviewer") == w("sdd:reviewer", "notebooks/a.ipynb"), "NotebookEdit: same rule as Write"
        assert nb("sdd:developer") is None
        with tempfile.TemporaryDirectory() as bare:  # a session in a project without .ai/: a task's code lives there
            away = lambda agent, path: pre({"agent_type": agent, "cwd": bare, "tool_input": {"file_path": path, "content": "x"}})
            assert away("sdd:reviewer", "a") is None and away("sdd:developer", "a") is None, "no .ai/"
            assert away("sdd:developer", os.path.join(root, ".ai/features/f/progress.txt")), "the flow's files are guarded from there too"
            assert away("sdd:developer", os.path.join(root, ".ai/features/f/ANSWERS.md"))
            assert away("sdd:developer", os.path.join(root, ".ai/features/f/tasks/01-a.md")) is None
        os.environ["CLAUDE_PROJECT_DIR"] = root
        moved = lambda agent, path: pre({"agent_type": agent, "cwd": os.path.join(root, "src"), "tool_input": {"file_path": path}})
        assert moved("sdd:reviewer", os.path.join(root, "src/a.js")), "after `cd src`: the guard still finds the project"
        assert moved("sdd:reviewer", "a.js"), "after `cd src`: a relative path is resolved from there"
        assert moved("sdd:developer", "../.ai/features/f/progress.txt"), "after `cd src`: progress.txt still guarded"
        assert moved("sdd:reviewer", "../.ai/features/f/REVIEW.md") is None, "after `cd src`: REVIEW.md still allowed"
        os.environ["CLAUDE_PROJECT_DIR"] = os.path.join(root, "nope")
        assert w("sdd:reviewer", "src/a.js"), "CLAUDE_PROJECT_DIR without .ai/: the cwd is used"
        os.environ.pop("CLAUDE_PROJECT_DIR")

        with tempfile.TemporaryDirectory() as two:  # a neighbour project with its own .ai/, built from this session
            os.makedirs(os.path.join(two, "a/.ai"))
            os.makedirs(os.path.join(two, "b/.ai/features/f"))
            n = lambda agent, rel: pre({"agent_type": agent, "cwd": os.path.join(two, "a"),
                                        "tool_input": {"file_path": os.path.join(two, "b", rel), "content": "x"}})
            assert n("sdd:reviewer", ".ai/features/f/REVIEW.md") is None, "the neighbour's REVIEW.md"
            assert n("sdd:reviewer", "src/a.js"), "the neighbour's code: the reviewer stays read-only"
            assert n("sdd:developer", ".ai/features/f/progress.txt"), "the neighbour's progress.txt"
            assert n("sdd:developer", "src/a.js") is None
            os.makedirs(os.path.join(two, "sat/.git"))  # a satellite repository without .ai/, in the temporary folder
            assert n("sdd:reviewer", "../sat/x.js"), "a git repository in the temporary folder: the reviewer stays read-only"
            assert n("sdd:developer", "../sat/x.js") is None, "the developer writes a satellite task's code"
            os.symlink(os.path.join(root, "src"), os.path.join(two, "to-project"))
            assert n("sdd:reviewer", "../to-project/a.js"), "a link in the temporary folder into a project: its real path rules"

        with tempfile.TemporaryDirectory() as linked:  # .ai linked to another checkout's folder
            os.makedirs(os.path.join(linked, "real-ai/features/f"))
            os.symlink(os.path.join(linked, "real-ai"), os.path.join(linked, ".ai"))
            real = lambda agent, rel: pre({"agent_type": agent, "cwd": linked,
                                           "tool_input": {"file_path": os.path.join(linked, "real-ai", rel), "content": "x"}})
            assert real("sdd:reviewer", "features/f/REVIEW.md") is None, "REVIEW.md through .ai's real path"
            assert real("sdd:developer", "features/f/progress.txt"), "progress.txt through .ai's real path"
        with tempfile.TemporaryDirectory() as lnk:  # the session started from a link to the project
            os.makedirs(os.path.join(lnk, "real/.ai/features/f"))
            os.symlink(os.path.join(lnk, "real"), os.path.join(lnk, "link"))
            via = lambda agent, path: pre({"agent_type": agent, "cwd": os.path.join(lnk, "link"),
                                           "tool_input": {"file_path": path, "content": "x"}})
            assert via("sdd:reviewer", os.path.join(lnk, "real/.claude/skills/verify/SKILL.md")) is None, "recipe, real path"
            assert via("sdd:reviewer", os.path.join(lnk, "link/.claude/skills/verify/SKILL.md")) is None, "recipe, link path"
            assert via("sdd:reviewer", os.path.join(lnk, "real/src/a.js")), "code, real path"
            assert via("sdd:developer", os.path.join(lnk, "real/.ai/features/f/progress.txt")), "progress.txt, real path"
        with tempfile.TemporaryDirectory() as alias:  # the temporary folder is a link to another folder (macOS: /var → /private/var)
            os.makedirs(os.path.join(alias, "real"))
            os.symlink(os.path.join(alias, "real"), os.path.join(alias, "tmp"))
            saved, tempfile.tempdir = tempfile.tempdir, os.path.join(alias, "tmp")
            try:
                for path in ("tmp/x.js", "real/x.js"):
                    assert w("sdd:reviewer", os.path.join(alias, path), content="x") is None, f"aliased temporary folder: {path}"
            finally:
                tempfile.tempdir = saved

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
        # an agent go launched as a session of its own: Stop (not SubagentStop), the session's transcript, records first
        mt = os.path.join(root, "session.jsonl")
        with open(mt, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "agent-setting", "agentSetting": "sdd:developer"}) + "\n" + json.dumps({"type": "user", "timestamp": now.isoformat().replace("+00:00", "Z"),
                    "message": {"role": "user", "content": f"Plugin: /p\nProject: {root}\nRun file: .ai/.runs/f/dev-02.md\n\nTask: 02-b"}}) + "\n")
        m = lambda: stop({"hook_event_name": "Stop", "agent_type": "sdd:developer", "transcript_path": mt, "cwd": root})
        assert m() and "dev-02.md" in m(), "session agent: run file missing"
        run2 = os.path.join(root, ".ai/.runs/f/dev-02.md")
        with open(run2, "w") as f:
            f.write("## Outcome\n")
        assert m() is None, "session agent: written in this run"
        with open(mt, "a", encoding="utf-8") as f:  # resumed with claude -p -r: the answer is a plain prompt
            f.write(json.dumps({"type": "user", "timestamp": later, "message": {"role": "user", "content": "Answer: x"}}) + "\n")
        assert m(), "session agent: after the answer the run file must be written again"
        assert stop({"hook_event_name": "Stop", "transcript_path": mt, "cwd": root}) is None, "go's own session: no agent type"
        assert stop({"agent_type": "sdd:scanner", "agent_transcript_path": "/nope"}) is None, "no brief"
        assert stop({"agent_type": "Explore", "agent_transcript_path": tr}) is None

        # go's launches: announced in chat after the step that printed the line
        gt, WAIT = os.path.join(root, "go.jsonl"), 0
        result = lambda text: ("user", {"type": "tool_result", "content": text})
        said = lambda text: ("assistant", {"type": "text", "text": text})
        call = ("assistant", {"type": "tool_use", "id": "t1", "name": "Agent", "input": {}})
        step = result("step: review\nsay: ▶ Review 1 · opus, high")

        def go(*blocks, agent=None, tail="", **inp):
            with open(gt, "w", encoding="utf-8") as f:
                f.write("".join(json.dumps({"type": t, "message": {"content": [b]}}) + "\n" for t, b in blocks) + tail)
            return launch({"agent_type": agent, "transcript_path": gt, "tool_use_id": "t1", "tool_input": inp or {"subagent_type": "sdd:reviewer"}})

        assert go(said("▶ Plan"), step, call).endswith(": ▶ Review 1 · opus, high"), "the line of an earlier launch is not this one's"
        assert go(result([{"type": "text", "text": "say: ▶ Review 1"}]), said("Ecco."), call), "a text without the line"
        assert go(step, said("▶ Revisione 1 · opus, high"), call) == "", "said, in the user's language"
        assert go(step, call, result("PreToolUse hook error: " + go(step, call)), call) == "", "sent back once"
        assert go(step) is None, "the call is not in the transcript yet: never a block on a guess"
        assert go(step, call, tail='{"type": "ass'), "a last line half written"
        assert not go(call), "no step printed a line: an audit, the maintenance"
        session = 'cd /api && /bin/claude -p "$(cat x.brief)" --agent sdd:developer --session-id 1'
        assert go(step, call, command=session) and go(step, call, command="python3 /p/flow.py session 1 --root /w")
        for other in (session.replace("--session-id 1", "-r 1"), "python3 /p/flow.py session 1 --answer x", "python3 /p/flow.py session 1 --wait", "npm test"):
            assert go(step, call, command=other) is None, other
        assert go(step, call, subagent_type="Explore") is None and go(step, call, agent="sdd:reviewer", subagent_type="sdd:scanner") is None
        assert launch({"transcript_path": "/nope", "tool_use_id": "t1", "tool_input": {"subagent_type": "sdd:planner"}}) == ""
    print("guard selftest ok")
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:] not in (["pre"], ["stop"], ["launch"]):
        print(__doc__)
        return 0
    try:
        d = json.loads(sys.stdin.read())
    except ValueError:
        return 0
    reason = {"pre": pre, "stop": stop, "launch": launch}[sys.argv[1]](d)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
