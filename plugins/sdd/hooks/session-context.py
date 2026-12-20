#!/usr/bin/env python3
"""SessionStart hook: re-inject the sdd workflow state into a fresh context.

Runs `scripts/state.py` in the project directory and prints its
report on stdout, which Claude Code adds to the session context. Its reason to
exist is the `compact` matcher: after a compaction Claude Code re-attaches only
the first ~5k tokens of each skill, so the active feature, its phase and the
next command have to come back from outside the skill files — and /sdd:go,
whose loop reads its next step from disk, picks the feature up from there.

It also prints the language of `.ai/.language`, which otherwise lives only in
go's text. The memory indexes are not its job: the `@` imports of the protocol
block in the project's AGENTS.md bring them to every session and every subagent
(_shared/memory-protocol.md); a block from an older release imports nothing
until the next `memory.py init` replaces it, which go points out at start
(`memory.py check`).

Silent — and exit 0 — whenever there is nothing to say: no `.ai/` directory
(the project does not use the workflow), no active feature, no open epic and no
language other than English, or a script that fails or hangs. A hook that talks in projects that never asked for
it is worse than no hook at all.
"""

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


def session_text(root):
    lines = workflow_state(root)
    # The language otherwise lives only in go's §0, which a compaction can drop: said even with no feature, since
    # go's interview runs before one exists.
    lang = read(os.path.join(root, ".ai", ".language"))
    if lang and lang != "en":
        lines.append(f"Language: {lang} — write every chat message and artifact prose in this language.")
    text = "\n".join(lines)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS].rsplit("\n", 1)[0] + "\n… (truncated — run /sdd:status)"
    return text


def selftest():
    os.environ.pop("CLAUDE_PROJECT_DIR", None)  # the session running the selftest may set it
    with tempfile.TemporaryDirectory() as tmp:
        bare = os.path.join(tmp, "bare")
        os.makedirs(bare)
        assert workflow_state(bare) == [] and session_text(bare) == "", "no active feature, nothing else to say"
        os.makedirs(os.path.join(bare, ".ai", "memory"))
        with open(os.path.join(bare, ".ai", "memory", "MEMORY.md"), "w", encoding="utf-8") as f:
            f.write("# Memory index\n\n- [Dates](dates.md): due dates\n")
        assert session_text(bare) == "", "the memory indexes come from AGENTS.md's imports, never from the hook"
        with open(os.path.join(bare, ".ai", ".language"), "w", encoding="utf-8") as f:
            f.write("it\n")
        assert session_text(bare).startswith("Language: it"), "the language survives a compaction with no feature (go's interview)"
        plan = os.path.join(bare, ".ai", "features", "shop", "EPIC.md")
        os.makedirs(os.path.dirname(plan))
        with open(plan, "w", encoding="utf-8") as f:
            f.write("---\nepic: shop\nversion: 1.0\nstatus: draft\n---\n")
        assert "  shop → draft — resume with /sdd:go shop" in workflow_state(bare), "open epic without an active feature"
        out = session_text(bare)
        assert "shop" in out and out.rstrip().endswith("in this language."), "the language line follows the state"
    print("session-context selftest ok")
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    from guard import project
    root = project({"cwd": os.getcwd()})
    if not root:
        return 0

    text = session_text(root)
    if text:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
