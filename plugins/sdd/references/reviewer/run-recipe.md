# Run recipe

**Consult this file when**: the live check needs to start the app and reads, writes or fixes the project's **recipe** — `{root}/.claude/skills/verify/SKILL.md`, how to start, reach and stop the app. Everything project-specific lives there, never in the plugin.

## Which recipe

One recipe per project that starts: with exchanges to try, each project involved has its own, at `.claude/skills/verify/SKILL.md` in its folder. Another project's existing recipe is used as it is, not even the frontmatter line added; a missing one is written in the check's scratch folder, never in that project (`live-exchanges.md` §3). The bullets below are about `{root}`'s.

- **One exists** (written by hand, or by an earlier review) → use it as it is, never rewrite it. Its frontmatter lacks `disable-model-invocation: true` → add that line, nothing else: Claude must never run it on its own.
- **None, and there is an app** → write it now, without asking, from what the project says. Read only what tells how it runs: the scripts of `package.json` (and its workspaces), `compose.yaml`/`docker-compose.yml`, `Makefile`, `Procfile`, the framework's own entry point, the run section of `README` and `CLAUDE.md`, `.env.example` for the port and the external services, the seed data for the test users.

## Skeleton

Headings as below, prose in `.ai/.language`. Read it with `Read`, never invoke it as a skill.

```markdown
---
name: verify
description: How to start, reach and stop this app locally, for the live check of /sdd:go's review. Run by hand with /verify.
disable-model-invocation: true
---

# Verify

## Start
1. `{command}` — {what it starts}; ready when {the address answers | a log line}.
(one step per process — a frontend and a backend started apart are two steps, in order)

## Address
{http://localhost:{port}} · reloads on code changes: {yes | no — restart after a change}

## Test users
- {role}: `{seed file}:{line}`{ · password from `{VARIABLE}`, when the seed reads it from the environment}
(none in the seed data → say so: protected pages are not verified)

## Fake services
- {mail, payments, webhooks…}: {how it is faked locally — a local catcher, a log driver, a mock}
(none declared → say so: actions with effects outside this machine are skipped)

## App data
- `{path}` — {what the app writes there: a database file, logs, uploads}
(none → say so: nothing is restored after the check)

## Stop
- `{command}` | stop the background task that started it.
```

- **Address**: local or private network only (`localhost`, `127.0.0.1`, a `10.`/`172.16–31.`/`192.168.` host). A public or staging address found in the project is not written.
- **Test users**: cite where the seed defines them (`file:line`) and, when the seed reads a password from an environment variable, that variable's name; never copy a password into the recipe, never invent one.
- **Fake services**: only what the project shows (a compose service, an env value such as a log mail driver). Unclear → none declared.
- **App data**: only the files or folders the project shows the app writing (a SQLite path in `.env.example` or the config, a log or upload folder), never a source file: the live check restores exactly these.

## When the app doesn't start

The recipe was followed and the address never answered: read its error output and the project again, fix **the recipe only** — no other file of the project, even if the app would start after editing it — and try once more. A second failure → no third attempt, one line with the reason, and the review continues in full. Another project's recipe (`live-exchanges.md`) stays as it is: the fix goes in a copy of it in that check's scratch folder.

## Committing it

A recipe written or fixed stays uncommitted until go closes the feature: its `{flow} close` commits it with the closing files. When git ignores it (`git -C {root} check-ignore -q .claude/skills/verify/SKILL.md` succeeds) it stays local: one line saying it won't be committed.
