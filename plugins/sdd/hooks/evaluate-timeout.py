#!/usr/bin/env python3
"""PreToolUse hook on the plugin's browser_evaluate: no evaluate can hang the agent that calls it.

Playwright's page.evaluate has no timeout, and @playwright/mcp's --timeout-* flags don't cover it: a function whose
Promise never settles (a throw inside a setTimeout callback before `resolve`) keeps the MCP call, and the reviewer,
waiting forever. The hook rewrites `tool_input.function` into a wrapper that returns the function's result, its
error as text, or a timeout message after 20 s — whichever comes first.

    evaluate-timeout.py              reads the hook JSON on stdin, prints the updated input
    evaluate-timeout.py --selftest

`function` may also be a bare expression (`document.title`), which Playwright evaluates as a value: the wrapper calls
it only when it is a function. `...args` carries the element Playwright passes when a target is given.
"""
import json
import shutil
import subprocess
import sys

MARKER = "/*sdd-evaluate-guard*/"
TIMEOUT_MS = 20000


def wrap(fn):
    if fn.lstrip().startswith(MARKER):
        return fn
    # newlines around the original: a trailing // comment can't swallow the closing parenthesis
    return (f"{MARKER} async (...args) => {{\n"
            f"  const userFn = (\n{fn.strip().rstrip(';')}\n);\n"
            "  const run = (async () => { try { return await (typeof userFn === 'function' ? userFn(...args) : userFn); }"
            " catch (e) { return 'sdd-guard: browser_evaluate threw: ' + ((e && e.message) || e); } })();\n"
            f"  const timeout = new Promise(r => setTimeout(() => r('sdd-guard: browser_evaluate gave no result within "
            f"{TIMEOUT_MS // 1000}s; make the function resolve on every path'), {TIMEOUT_MS}));\n"
            "  return Promise.race([run, timeout]);\n"
            "}")


def hook(d):
    inp = d.get("tool_input") or {}
    fn = inp.get("function")
    if not isinstance(fn, str) or fn.lstrip().startswith(MARKER):
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": {**inp, "function": wrap(fn)}}}


def selftest():
    out = hook({"tool_input": {"function": "() => 1", "target": "e5", "element": "button"}})["hookSpecificOutput"]
    assert "permissionDecision" not in out, "the user's permission settings decide"
    assert out["updatedInput"]["target"] == "e5", "other fields kept"
    once = out["updatedInput"]["function"]
    assert once.startswith(MARKER) and wrap(once) == once and hook({"tool_input": {"function": once}}) is None, "wrapped once"
    assert hook({"tool_input": {}}) is None and hook({}) is None
    node = shutil.which("node")
    if node:  # Playwright runs eval(`(${function})`) and calls the result: do the same, timeout shortened
        cases = {
            "incident": ("() => new Promise(r => setTimeout(() => { const b = [].find(x => x); b.click(); r('ok') }, 10))", "no result within"),
            "throws": ("() => { throw new Error('boom') }", "threw: boom"),
            "value": ("() => document.title", "T"),
            "expression": ("document.title", "T"),
            "element": ("(el) => el.id", "x"),
            "comment": ("() => 2 // trailing", "2"),
        }
        for name, (fn, want) in cases.items():
            src = wrap(fn).replace(str(TIMEOUT_MS), "300")
            js = (f"globalThis.document = {{title: 'T'}}; process.on('uncaughtException', () => {{}});"
                  f"Promise.resolve(eval({json.dumps('(' + src + ')')})({{id: 'x'}})).then(v => console.log(String(v)))")
            got = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=10).stdout.strip()
            assert want in got, f"{name}: {got!r}"
    print("evaluate-timeout selftest ok" + ("" if node else " (no node: wrapper not executed)"))
    return 0


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    try:
        out = hook(json.loads(sys.stdin.read()))
    except ValueError:
        return 0
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
