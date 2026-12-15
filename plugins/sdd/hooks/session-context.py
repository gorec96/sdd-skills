#!/usr/bin/env python3
"""SessionStart hook: re-inject the sdd workflow state into a fresh context.
With --subagent, the SubagentStart hook: the memory indexes for the phase agents in MEMORY_AGENTS.

Runs `scripts/state.py` in the project directory and prints its
report on stdout, which Claude Code adds to the session context. Its reason to
exist is the `compact` matcher: after a compaction Claude Code re-attaches only
the first ~5k tokens of each skill, so the active feature, its phase and the
next command have to come back from outside the skill files — and /sdd:go,
whose loop reads its next step from disk, picks the feature up from there.

It also prints the two project-memory indexes (`.ai/memory/MEMORY.md`,
committed, and `.ai/memory.local/MEMORY.md`, personal), so every session starts
knowing which areas the memory covers and which terms are settled
(_shared/memory.md).

Silent — and exit 0 — whenever there is nothing to say: no `.ai/` directory
(the project does not use the workflow), no active feature, no open epic and no memory, or a
script that fails or hangs. A hook that talks in projects that never asked for
it is worse than no hook at all.

SessionStart output never reaches a subagent, and the phase agents' instructions don't load the memory, so
`--subagent` reads the hook's JSON on stdin and hands the same indexes to the agents that plan, write and judge
code (`additionalContext`). `subagent_context(root)` is the text, which the eval runner reuses.
"""

import json
import os
import subprocess
import sys
import tempfile

MAX_LINES = 40  # a hub overview with many projects is capped, not dumped
MAX_CHARS = 9000  # Claude Code swaps hook output past 10,000 chars for a file path nobody reads


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def workflow_state(root):
    state = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "state.py")
    if not os.path.exists(state):
        return []
    try:
        done = subprocess.run(
            [sys.executable or "python3", state],
            cwd=root, capture_output=True, text=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    out = done.stdout.strip()
    if done.returncode != 0 or not out or (out.startswith("No active feature") and "\nEpics (" not in out):
        return []
    lines = out.splitlines()
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES] + [f"… ({len(out.splitlines()) - MAX_LINES} more lines — run /sdd:status)"]
    return ["sdd workflow state (from /sdd:status — orientation only, no action implied):"] + lines


def memory(root):
    out = []
    # Personal first: it is short, and a truncation then cuts the project index, which the note below points to.
    for rel, label in ((".ai/memory.local", "personal, git-ignored"), (".ai/memory", "project, committed")):
        entries = [l for l in read(os.path.join(root, rel, "MEMORY.md")).splitlines() if l.startswith("- ")]
        if entries:
            out += ["", f"Project memory index — {rel}/MEMORY.md ({label}); read an area file before working on that area:"] + entries
    return out


MEMORY_AGENTS = ("sdd:planner", "sdd:developer", "sdd:reviewer", "sdd:integrator")


def subagent_context(root):
    mem = memory(root)
    if not mem:
        return ""
    text = "\n".join([f"Memory of {root} — your brief's `Project:` is another folder → read that project's indexes instead "
                      "(agent-protocol.md § The brief). Before you start, open the area files of the areas your job touches "
                      "and keep to their Decisions and Gotchas; an entry the code disproves is fixed per AGENTS.md."] + mem)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS].rsplit("\n", 1)[0] + "\n… (truncated — read .ai/memory/MEMORY.md)"
    return text


def subagent(raw):
    try:
        d = json.loads(raw)
    except ValueError:
        return ""
    from guard import project  # beside this file: one lookup of the project's root for every hook
    root = project(d)
    if d.get("agent_type") not in MEMORY_AGENTS or not root:
        return ""
    text = subagent_context(root)
    # ensure_ascii=False: an escaped accent takes six characters and would push the output past the 10,000 limit
    return json.dumps({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": text}}, ensure_ascii=False) if text else ""


def selftest():
    os.environ.pop("CLAUDE_PROJECT_DIR", None)  # the session running the selftest may set it
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "bare"))
        assert workflow_state(os.path.join(tmp, "bare")) == []  # no active feature, nothing else to say
        plan = os.path.join(tmp, "bare", ".ai", "features", "shop", "EPIC.md")
        os.makedirs(os.path.dirname(plan))
        with open(plan, "w", encoding="utf-8") as f:
            f.write("---\nepic: shop\nversion: 1.0\nstatus: draft\n---\n")
        assert "  shop → draft — resume with /sdd:go shop" in workflow_state(os.path.join(tmp, "bare")), "open epic without an active feature"
        bare = os.path.join(tmp, "bare")
        start = lambda agent: subagent(json.dumps({"cwd": bare, "agent_type": agent}))
        assert start("sdd:developer") == "", "no memory, nothing to inject"
        os.makedirs(os.path.join(bare, ".ai", "memory"))
        with open(os.path.join(bare, ".ai", "memory", "MEMORY.md"), "w", encoding="utf-8") as f:
            f.write("# Memory index\n\n- [Dates](dates.md): due dates · terms: Due date\n")
        out = json.loads(start("sdd:developer"))["hookSpecificOutput"]
        assert out["hookEventName"] == "SubagentStart" and "- [Dates](dates.md)" in out["additionalContext"]
        assert "- [Dates](dates.md)" in json.loads(start("sdd:integrator"))["hookSpecificOutput"]["additionalContext"], "the umbrella's live check"
        assert start("sdd:scanner") == "" and start("Explore") == "" and start(None) == "", "only the phase agents in MEMORY_AGENTS"
        assert subagent("not json") == ""
        os.makedirs(os.path.join(bare, "src"))
        os.environ["CLAUDE_PROJECT_DIR"] = bare
        moved = subagent(json.dumps({"cwd": os.path.join(bare, "src"), "agent_type": "sdd:planner"}))
        assert "- [Dates](dates.md)" in moved, "after `cd src` in the main session: the indexes still reach the agent"
        os.environ.pop("CLAUDE_PROJECT_DIR")
        with open(os.path.join(bare, ".ai", "memory", "MEMORY.md"), "w", encoding="utf-8") as f:
            f.write("".join(f"- [Àrea {i}](a{i}.md): perché è così · terms: Città\n" for i in range(400)))
        assert len(start("sdd:reviewer")) < 10000, "accents stay one character: the output fits Claude Code's limit"
    print("session-context selftest ok")
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if sys.argv[1:] == ["--subagent"]:
        out = subagent(sys.stdin.read())
        if out:
            print(out)
        return 0
    from guard import project
    root = project({"cwd": os.getcwd()})
    if not root:
        return 0

    lines = workflow_state(root)
    mem = memory(root)
    if not lines and not mem:
        return 0

    # The language otherwise lives only in go's §0, which a compaction can drop.
    # It goes before the memory lines, so a truncation never cuts it.
    lang = read(os.path.join(root, ".ai", ".language"))
    if lang and lang != "en":
        lines.append(f"Language: {lang} — write every chat message and artifact prose in this language.")
    lines = lines + mem

    text = "\n".join(lines).lstrip("\n")
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS].rsplit("\n", 1)[0] + "\n… (truncated — read .ai/memory/MEMORY.md)"
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
