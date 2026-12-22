# Request to a project followed by others

**Consult this file when**: `spec.md` — a requirement depends on a project others follow. The request is `REQUEST-{project}.md` in the feature's folder, one per such project; the user hands it over as it is.

Its reader knows neither the feature nor this project: no `REQ-N`, no task, no path or file name of either codebase. It follows `{plugin}/_shared/outside-docs.md` § Criteria; its examples describe what nobody provides yet, so they are not run. Prose in that project's `.ai/.language` when it has one, else this one's.

```markdown
# {What we need, in one line}

{Two to four sentences: who needs it, what they will be able to do, and what to provide.}

## Example

{One complete example, usable as written — what we send or ask and what we expect back. Placeholders for credentials.}

## Details

| {Data} | {Meaning} | {Required} | {When it is missing} |
|--------|-----------|------------|----------------------|

## When it fails

| {Case} | {What we expect to receive} | {What we do then} |
|--------|-----------------------------|-------------------|
```
