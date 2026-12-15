# Documents for readers outside the team

Read by three agents: the planner decides which tasks get these criteria (`agents/planner.md` §2), the developer runs every example before committing (`agents/developer.md` §3, §5), the reviewer reruns them on the final code (`agents/reviewer.md` §3b).

## What counts

A task that produces a document for readers outside the team — other teams, users, operators: a guide, an integration page, a runbook. A README or notes for the developers of the same project is not one: it gets the normal criteria. A feature with no documents has none of these criteria. A guide with a technical section for developers is still one document: the criteria cover all of it.

## Criteria

The planner adds these to the task's acceptance criteria, in the task's own words:

1. **Opening** — the document opens with what to do and one complete example, then the detail tables. A document with one operation opens with it and its example; tables only if they help. The main text names no file of the code and no edge case; a rule the reader must know (when to retry, say) is written as a rule in the main text.
2. **Examples** — every action the document asks of the reader has a complete example, usable as written, with the outcome the reader will see. An optional piece of data (a field, an option) appears in the full example, and the text says what to do when it is missing. An action with no data to send (a delete, a list) still has its example and outcome. An action with a common error (an invalid field) also shows the error outcome.
3. **Credentials** — an example never holds a real credential; it uses a placeholder the reader replaces.

A document with nothing to run (only concepts or rules) takes the opening criterion alone; the task says so in one line.

## Validation

An example is valid only when the real system accepts it exactly as written: nothing added, nothing cut. An example the system refuses, or one missing data the system needs, is invalid.

- **Developer** — before `DONE`, runs every example against the system running locally (`references/reviewer/live-verification.md` §2–§5 for starting it and its boundaries; the protocol's local steps are done alone). A rejected or incomplete example leaves the task open: fix the document or the code. An example that changes data runs only on local test data. App or service won't start → the example is tried against the code's own validation; with none, it goes under Not verified.
- **Reviewer** — reruns every example on the final code, in the full review only. A rejected example, or one the system accepts only with something the document leaves out, is `must-fix` · `bug`, its **Evidence** line `call: {the example} — expected {outcome shown}, saw {outcome}`; a main text that names code files or breaks the opening criterion is a finding too. It uses local test values for tokens or access, and never writes a real credential into REVIEW.md.
- A later task that changes the described behavior updates the document; the review proves the examples on the final code.
