# Live exchanges — the projects running together

**Consult this file when**: `reviewer.md` §3b sends you here: the SPEC has a `## Exchanges` section.

Every row of that table gets one outcome: tried live, read in the code, or not verified with its reason. The rules of `live-verification.md` hold here **for every project involved** (`{p}` below: `{root}` or another project's folder): its start (§2), its browser and boundaries (§3), its stop and clean-up (§4). Where this file says otherwise, this file wins.

- **One run with the criteria check**: §1 comes before any app starts, the criteria of `live-verification.md` §1 are tried while the apps are up, and §5 follows both.
- **Local only.** An address or a credential of a shared environment (cloud, demo, staging, production) is never used, even when a local file of a project holds it: the exchanges that would need it are read in the code (§4).
- **No question, ever**: a local value you neither find nor can generate is one more reason to read the exchange in the code.
- **Secrets** follow `{plugin}/_shared/agent-protocol.md` § Boundaries: generated inside the command that writes them, only in files git ignores, named without their value everywhere.

## 1. Before anything — the record

The scratch folder is `{tmp}/sdd-exchange-check/{feature}/`, readable by you alone (`mkdir -p -m 700`; `{tmp}`: `python3 -c "import tempfile; print(tempfile.gettempdir())"`). Its `ledger` lists, as you go, everything §5 undoes: each process you start (its background task or pid and the recipe's Stop step), each file the check writes (its path, then `created` or the path of its copy). **A ledger already there was left by a check cut short: do its §5 first**, then start a new one — even when this pass has no exchange to try.

- Before any app starts, write `git -C {p} status --porcelain --ignored` of every project involved to a file of its own in the scratch folder, beside the `ledger`: a §5 done after a check cut short has nothing else to tell the user's files from the check's.
- Before the first write to a file, the app's own writes included, copy it into the scratch folder and record it: each local file of §3 and each path under a recipe's **App data**, ignored or not. One that did not exist is recorded as `created`. A file the user had already changed is copied as it is now: §5 puts back that state, not git's.

## 2. Which exchanges, which projects

- **First pass**, or a `DRAFT` pass that fell back to a full one: every row. **`DRAFT` pass**: the rows touched by a fix or by a task finished since the verdict (a side's code is in this pass's scope, or a finding on the row is `[ADDRESSED]` or `[DISPUTED]`), and the rows the previous REVIEW.md lacks; every other row keeps its previous outcome line. None touched → nothing to start: after §1, go to §6.
- The projects involved are those the rows to try name. `this project:` in `{flow} scope` is `{root}`; every other name → `python3 {plugin}/scripts/projects.py --root {root} resolve {name}`.
- **A project followed by others** (`REQUEST-{project}.md` in the feature's folder) is never started or written: read this feature's side, and the row is *not verified*, waiting on that request.
- A project not on this computer → read the side you have; the row is *not verified*.
- Another project whose folder is not on the feature's branch (its line in `projects.txt`, against `git -C {p} branch --show-current`; a line ending ` done` names no branch any more: what is checked out there is read) → never switch it, never start it: its side is read from that branch (`git -C {p} show {branch}:./{path}`).

## 3. Start and connect

1. **Start** — every project involved, producers first, from its recipe, as `live-verification.md` §2 does, its steps run in `{p}`. Another project with no recipe: write one per `run-recipe.md` **in the scratch folder**, never in that project. An app that does not start is down: one line, the rows that touch it go to §4's code reading, the others are still tried.
2. **Connect** — each consumer reaches its producer's local address, and both sides of a row share any local secret it needs (a signing key, a token between services). Read in the code which setting each side reads. Pass it as an environment variable on the start command; only when the app cannot take it from there, write it from Bash in the local file it loads, and only one git ignores (`git -C {p} check-ignore -q {file}` succeeds) — recorded as §1 says first. A line there that points to a shared environment is replaced for the check and comes back at §5. The only place is a tracked file, or the connection needs a cloud credential → not connected: read in the code. An app already running that would have to restart to read a new value is not restarted: read in the code.

## 4. Every exchange gets an outcome

In table order:

- **Live** — trigger it as the **When** column says, from the side that starts it (a direct call, the command, or the page), then look for the effect on the other side: its answer, its data read through its own API or a read-only query, its log. Its **On failure** column too, when the failure can be caused locally without touching code (the other side stopped, a malformed value sent by a direct call). An asynchronous exchange (a queue, an event, a job): poll for the effect for 120 seconds at most; none by then → *not verified*, with what was sent and where you looked.
- **Read in the code** — it cannot be tried (an app down, no local connection, a cloud credential, an effect outside this machine towards a service no recipe declares fake): read both sides — what one sends (`file:line`) and what the other accepts and does with it (`file:line`) — against the row: names, format, direction, failure behavior. A reading never counts as tried.
- **Not verified** — neither is possible, or only one side could be read: why, in one line.

**What does not match** — read the code the signal points to before judging, as `live-verification.md` §5 does:

- **A local configuration problem** — the row holds once a local value, a port, a start order or a local service is set right, no code changing: set it locally (§3's rules) and go on. Then record it in the memory of `{root}`, on any verdict, per `{plugin}/_shared/memory.md`: `python3 {plugin}/scripts/memory.py init {root}`, a Gotcha in the area about running the projects together (what goes wrong, in which project, how to set it — a secret by its name), then `memory.py index {root}/.ai/memory`. The same problem already there → that entry is updated.
- **A broken exchange** — a side sends, accepts or does on failure something other than its row says: an `F-N` · `must-fix` · `bug` on the **responsible project**, the side that differs (both differ → one each), with its `**Repo**:` line (`{plugin}/_shared/satellite-repos.md` § Reviewer), even when the line at fault is older than the feature. Its **Evidence** opens `call:`, `browser:` or `command:` and names the row: `call: exchange web → api, {the step} — expected {x}, saw {y}`. Found by reading alone → the same finding, without **Evidence**. Not sure whether it is code or configuration → it is code.

## 5. Put everything back — every time

After the last row, and after any obstacle that ends the check:

- Stop what you started, as `live-verification.md` §4 does; what was already running stays on. Close the browser.
- Each file of the ledger goes back: its copy over it, or deleted when `created`. An app left running keeps its App data: name it.
- `git -C {p} status --porcelain --ignored` against the file §1 wrote for it, every project: what the start or an exchange created (logs, caches, build output, app data) is deleted; anything else that changed is named, never touched — the user may be working there.
- Delete the scratch folder, ledger included.

## 6. Where the outcomes go

- REVIEW.md: under `**Runtime**`, an `**Exchanges**:` line with one line per row of the SPEC, in table order: `- {From → To}: live — {what was sent and what the other side did}`, `- {From → To}: read in code — {name} \`path:line\` → {name} \`path:line\`; {why it was not tried}`, or `- {From → To}: not verified — {why}`. Paths are relative to their project, never a folder of this computer.
- Every row that is read in code or not verified also gets a bullet under `## Runtime observations`, as *not verified*, and a line under Not verified in your closing message.
- Closing message: Verified carries one line per row tried live; Decisions each local value set (a secret by its name) and each memory entry.
