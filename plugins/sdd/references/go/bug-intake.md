# Bug intake

**Consult this file when**: go §2 classifies the request as a bug — the request describes behavior that exists and is wrong (an error, a wrong result, something that used to work), not a capability that doesn't exist yet.

The SPEC of a bug targets its **cause**, not its symptom. The investigation below replaces most of the interview (`spec.md` §2); the edge-case walk, the name, the draft and its checklist, the approval and the save (`spec.md` §2–§5) stay as they are.

## 1. The symptom, whole

What the user did, what happened, what should have happened, since when, every time or only sometimes. Ask only what the report leaves out, one question at a time. An error message, stack trace or log the user has: ask for it complete, never a paraphrase.

## 2. From the symptom to the code

The tracing goes to the reader (`spec.md` § Principles), one agent given the symptom whole (the error, the trace, the input) and asked for:

- the first frame in this project's code, not the library's;
- what changed: `git -C {root} log --oneline -15 -- {files involved}`, and in the diff of any commit that touched the failing path, the change that could break it — something that used to work usually has a commit that broke it;
- the source of the wrong value: the callers climbed until the place that produces it, where the fix goes, not where it explodes; and every other caller of that place, each in scope when they share the flaw.

Then open the lines it cites for the cause yourself, those lines alone (`spec.md` § Principles), before §3 states it.

## 3. One cause, checked

State it: "the cause is X at `file:line`, because Y". It must explain **every** symptom the user reported, the "only sometimes" included. It doesn't → it isn't the cause: back to §2.

The code alone can't settle it → tell the user what you ruled out and ask for the one piece of data that would decide (the exact input, the environment, a log line). Never draft a SPEC on a guess.

Confirm in plain words with the user: the cause, and what the fix changes for them. Then continue with the edge-case walk.

## 4. The SPEC of a bug

- **Overview** — the symptom in one sentence, the cause with its `file:line` in another. How it was found stays out (the checklist of `spec.md` §4): the hypotheses, the commits read, the dead ends.
- **`REQ-N`** — the correct behavior, never "fix the bug": usually one or two. One more for each other caller §2 found with the same flaw.
- **Edge-case table** — the input that triggers the bug is the first row, then the usual walk.

Every `REQ-N` of a bug is behavior a test can observe, so the planner turns it into a regression test and the developer sees that test fail first (its test-first step). A test that fails for another reason, or passes before the fix, means the cause in the SPEC is wrong — the developer stops on it with a question (its stop trigger on a wrong `REQ-N`).
