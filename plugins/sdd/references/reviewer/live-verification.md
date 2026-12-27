# Live verification

**Consult this file when**: `reviewer.md` §3b sends you here, or `reported-problems.md` §2 (§2–§5, on one problem).

The live check starts the app in the background, tries the acceptance criteria and edge cases of the finished tasks the way a user would, and stops what it started. It adds to the reviewer's reading of the diff (`reviewer.md` §3), never replaces it. When the SPEC has `## Exchanges`, start, boundaries and clean-up (§2–§4) hold for every project involved, each with its own recipe, folder, env file and `git status` (`live-exchanges.md`). Two rules outrank everything below:

- **The project's files stay untouched**: no edit, no format, no commit; only the recipe (`run-recipe.md`) is written, and the git-ignored values of an exchange check (`live-exchanges.md`). The local app's data is fair game: create and change test data freely.
- **Every obstacle is one line with its reason, never a question**, and the review continues in full: the reviewer never asks, nobody is there to answer, and a denied permission (starting the app, downloading the browser) is an obstacle like any other.

## 1. What to try

- **First pass**, or a `DRAFT` pass that fell back to a full one: every acceptance criterion and every `## Edge Cases` row of the tasks `DONE` in `progress.txt` — an edge case is where a build that passes its happy path breaks; try it with the input or state the row names. Below, a *criterion* is either. `TODO` and `IN_PROGRESS` tasks are not tried.
- **`DRAFT` pass**: the criteria and edge cases of the tasks on the `tasks finished since:` line, plus the `[ADDRESSED]` findings whose **Evidence** opens with a live medium (§5).
- **Medium, per criterion** — the one closest to the user: something a page shows → the browser; an API answer or a command's output → a direct call (`curl` to the local address, or the command); nothing visible from outside (an internal refactor, a type, a log line) → not tried, listed in one line. A migration or a setting with a visible effect is tried as visible. A project with no web interface and no local page (§2) never opens the browser. A task mixing both → only its visible criteria.
- **Design** — the SPEC's `Project Context` names a design: every page or screen a finished task touches is also compared with it, on every size and in every state the design shows (menus, dropdowns and dialogs open; empty and error states). Resize the browser, take a screenshot of the page, open the design through the means the bullet names, and look at both. Each visible difference — an element missing or extra, order, position, size, colour, type, something open that hides behind other content — that no edge-case row allows is an `F-N` · `must-fix` · `bug` on the design's `REQ-N`. The design can't be opened → that requirement is not verified, one line: reading the code never approves it.

## 2. Start the app

1. **Recipe** — `run-recipe.md` says which one to use, when to write it and when there is no app (one line, no live check). A local page needs none: § Local pages below.
2. **Address** — local or private network only (`localhost`, `127.0.0.1`, `*.localhost`, `10.`, `172.16–31.`, `192.168.`). Anything else in the recipe → `"Live check skipped: {address} is not local."`
3. **Before starting** — note `git -C {root} status --porcelain`: §4 restores from it.
4. **Already answering** (`curl -s -o /dev/null -w '%{http_code}' {address}` gets an answer) → use it as it is and leave it on, whoever started it. When the recipe says it doesn't reload code, it may run old code: its failures go under `## Runtime observations`, never become findings. An answer that is not this app (another program on the port) → `"Live check skipped: {address} is taken by another program."`
5. **Otherwise start it** — each Start step of the recipe through `Bash` with `run_in_background: true`, then poll the address until it answers, 120 seconds at most. No answer → stop what you started (§4), then the recipe's one fix and one retry (`run-recipe.md`); a second failure → one line with the reason. The app starts only if a project file is edited → never edit it: one line, no live check.

### Local pages

A criterion about an HTML page meant to be opened as a file (an offline site, a generated report): the browser refuses `file://`, so serve the page's folder for the length of the check, app or no app. No recipe is read or written for it.

1. **Folder** — the smallest one holding the page and the files it loads. `find {folder} -type l` lists a symbolic link leading outside it → don't serve: the server would follow it; its criteria are not verified, one line.
2. **Serve** — `python3 -u -m http.server 0 --bind 127.0.0.1 --directory {folder}` through `Bash` with `run_in_background: true`. Always `--bind`: without it the whole network can read the folder. Port 0 takes a free one, printed on the first output line. No server → one line with the reason, never `file://` by another tool.
3. **Try** — open `http://127.0.0.1:{port}/{page}` and try the criteria as in §3. For one that says the page works offline, `browser_network_requests` with `static: true` (without it, loaded scripts, styles and fonts are left out) right after the page loads: a request to any other address breaks it, a CDN or font included.
4. **What the server hides** — these work served and fail from a file: `fetch` or `XMLHttpRequest` on a neighbouring file, `<script type="module" src>`, `import` of a file, a path starting with `/`. Search the page and its scripts for them. One is used → a criterion that says the page opens as a file (a double-click, no server) is not verified live, one line naming it; §3 of `reviewer.md` judges it from the code. None → the served page counts for it.
5. **Stop** — `TaskStop` on the server, with the rest of §4.

## 3. Try the criteria

**Browser** — load its tools in one `ToolSearch` call: `select:mcp__plugin_sdd_playwright__browser_navigate,mcp__plugin_sdd_playwright__browser_snapshot,mcp__plugin_sdd_playwright__browser_click,mcp__plugin_sdd_playwright__browser_type,mcp__plugin_sdd_playwright__browser_fill_form,mcp__plugin_sdd_playwright__browser_select_option,mcp__plugin_sdd_playwright__browser_press_key,mcp__plugin_sdd_playwright__browser_wait_for,mcp__plugin_sdd_playwright__browser_console_messages,mcp__plugin_sdd_playwright__browser_network_requests,mcp__plugin_sdd_playwright__browser_handle_dialog,mcp__plugin_sdd_playwright__browser_resize,mcp__plugin_sdd_playwright__browser_take_screenshot,mcp__plugin_sdd_playwright__browser_close`. The browser is headless with a throw-away profile: it never opens a window nor touches the user's own.

- Tools missing (no Node on the machine, the server not running) → `"Browser unavailable: {reason}. Direct calls only."`
- The browser itself not installed — the first navigation fails naming the install command → run it once through `Bash`, with the package version `{plugin}/.mcp.json` pins (`npx -y @playwright/mcp@{version} install-browser {browser}`), then go on. The download fails or is denied, or the browser won't start (missing system libraries) → the same one line, direct calls only. Never `sudo`, never install system packages.

**Boundaries**, for every action:

- **Addresses** — check the URL before and after every navigation: the tool does not stop redirects. Landing outside the local addresses of §2 → go no further; the criteria behind it are not verified.
- **Credentials** — the test users the recipe cites from the seed data. A seed that reads a user's password from an environment variable (`process.env.ADMIN_PASSWORD`, `env('ADMIN_PASSWORD')`) → that variable alone, as the env file the recipe's start command loads sets it (one `grep '^NAME='`, never the whole file); unset there → the seed's own default. None, or one without the rights a criterion needs → prepare one in the app's local data with the app's own means (its sign-up, its seed command), touching no project file. No way to → those criteria are not verified. A password, read or chosen, goes into no recipe, finding, run file or message. Never ask for a credential, never read one from anywhere else.
- **Effects outside this machine** (mail, payment, webhook, a third-party API) — only towards a service the recipe declares fake, and only when the current configuration points to it. Recipe silent, or configuration pointing to the real one → the action is skipped, its criterion not verified.
- **Dialogs** — a criterion that goes through a `confirm`, `prompt` or `alert` ("Delete" → "Are you sure?") is tried to the end: read the dialog's message, answer it with `browser_handle_dialog` as the criterion says, then check what the page shows. When the criterion states what cancelling does, try that first. Accept only when what follows stays in the local app's data: the *Effects outside this machine* rule above holds for what a dialog confirms too. Any other dialog that opens is dismissed, and its criterion is not verified.
- **Evidence is text** — what the page shows, a console line, `METHOD /path → status`. A screenshot is how you look at a design (§1), never the evidence: the finding says in words what differs (`browser: /members at 390px — design shows cards, page shows a table`).

**Noise** — never a finding: dev-server and hot-reload chatter, per-module requests, a missing `favicon.ico` or source map, deprecation warnings from dependencies, font and CDN requests, console output whose stack sits wholly outside the project (a browser extension, a third-party library). The same message repeated on one page or across pages is one signal.

## 4. Stop and clean up

Every time — after the last criterion, after an obstacle, after the 120-second timeout:

- Stop only what this pass started: the recipe's Stop command, or `TaskStop` on its background task when that fails. An app found already running stays on. Close the browser (`browser_close`).
- Compare `git -C {root} status --porcelain` with the note of §2: a file under the recipe's **App data** that was clean before goes back — `git -C {root} checkout -- {file}` when tracked, deleted when it appeared — with one line naming them. Any other file changed during the check stays as it is, named in one line: the user may be editing while the review runs. A file already changed before the check, and the recipe, stay as they are.

## 5. From signal to finding

An interaction that fails twice is abandoned: its criterion is not verified. The app dying mid-check → the criteria left are not verified, one line. For each signal that survives the noise filter, read the code it points to — the diagnosis comes from the code, never from the symptom alone — and route it:

| Signal | Outcome |
|---|---|
| A criterion fails, and the cause is code inside the review scope (`reviewer.md` §2) | `F-N` · `must-fix` · `bug` (`security` for a response leaking data or a protected page left open) |
| A console error or a failed request with no visible effect, caused by code in scope | `F-N` · `should-fix` · `bug` |
| Caused by code outside the scope, or failing before the feature too (code untouched since `base`) | `## Runtime observations`, no `F-N` |
| A criterion a boundary or an obstacle left untried | `## Runtime observations`, as *not verified* — never as satisfied, never as broken |

One finding per cause: the same error on several pages, or repeated on one, is one `F-N`. Its **Evidence** line opens with the medium, in English whatever `.ai/.language` says, so a later pass knows it came from the live check: `{browser|call|command}: {the step} — expected {x}, saw {y}`, e.g. `browser: /tasks, click "Complete" — expected the task to leave the overdue list, saw it still listed`. No test user's name or password in it, nor anywhere in REVIEW.md or the chat.

`## Runtime observations` holds one bullet per observation; nothing to observe → the section is left out (a gate already red on `base` still adds its bullets).

## 6. The closing line

One line, in the `**Runtime**` line of REVIEW.md and in the closing message (`reviewer.md` §7): `Live check: {N} criteria tried ({media}) · {F} findings · {U} not verified{: why}`, e.g. `Live check: 6 criteria tried (browser, call) · 1 finding · 2 not verified: no test user in the seed data`. Nothing tried → the reason instead: `Live check skipped: {reason}.` A skip is said once: in this line, never also as a message while the check runs.
