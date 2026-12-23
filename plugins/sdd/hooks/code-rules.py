#!/usr/bin/env python3
"""SessionStart and SubagentStart hook: gives the code rules (_shared/code-rules.md) to every session and subagent.

They are for the code written outside /sdd:go, in any project. The phase agents (`sdd:*`) never get them, as a subagent
or as a session of their own: their files hold their rules. The plugin option `code_rules` turns them off.
Silent, exit 0, on anything it cannot read.

    code-rules.py            the hook, its input on stdin
    code-rules.py --selftest
"""
import json
import os
import sys

RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_shared", "code-rules.md")


def output(d, option):
    """The hook's JSON answer, or None to stay silent."""
    if (d.get("agent_type") or "").startswith("sdd:") or (option or "").strip().lower() in ("false", "0"):
        return None
    try:
        with open(RULES, encoding="utf-8") as f:
            text = f.read().strip()
    except OSError:
        return None
    return {"hookSpecificOutput": {"hookEventName": d.get("hook_event_name") or "SessionStart", "additionalContext": text}}


def selftest():
    def text(d, option=None):
        return ((output(d, option) or {}).get("hookSpecificOutput") or {}).get("additionalContext", "")
    session, sub = {"hook_event_name": "SessionStart"}, {"hook_event_name": "SubagentStart", "agent_type": "general-purpose"}
    assert text(session).startswith("# Code rules") and text(session, "true"), "on by default, in a project without .ai/ too"
    assert len(text(session)) < 9000, "Claude Code swaps hook output past 10,000 chars for a file path"
    assert output(sub, None)["hookSpecificOutput"]["hookEventName"] == "SubagentStart", "the answer names its own event"
    assert not text({**sub, "agent_type": "sdd:developer"}), "a phase agent has its own rules"
    assert not text({**session, "agent_type": "sdd:developer"}), "also when go launches it as a session of its own"
    assert not text(session, "false") and not text(sub, "false"), "the option turns them off everywhere"
    print("code-rules selftest ok")
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    try:
        d = json.load(sys.stdin)
    except ValueError:
        return 0
    out = output(d if isinstance(d, dict) else {}, os.environ.get("CLAUDE_PLUGIN_OPTION_CODE_RULES"))
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
