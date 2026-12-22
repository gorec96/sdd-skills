# Record template — what another project keeps

**Consult this file when**: `closing.md` §2b — `step: close` printed a `record:` line. Write the file that line names, one per project, in the language it names; the frontmatter keys and the headings stay English.

Sources only, nothing from memory of this session: `SPEC.md`, the task files with their `## Notes from implementation` and `ANSWERS.md`. Write for someone who works in that project tomorrow and does not have the spec. Another project is its name plus a path inside its repository, never a folder of this computer.

```markdown
---
feature: {feature}
from: {the starting project's name}
from-repo: {its owner/name; no network remote → leave the key out}
---

# {the SPEC's title}

This project's part of a feature specified in {the starting project's name}. What projects exchange is decided in that spec.

## Why

[≤ 3 sentences: the problem the feature solves, and what this project does for it.]

## Requirements

- REQ-N: [only the ones whose tasks live here or that this project takes part in, as the implementation notes left them]

## Exchanges

[The rows of the SPEC's `## Exchanges` table this project is in, under its header. None → leave the section out.]

## Decisions

- [A decision that shaped this project's code, with its reason; one the user did not make is marked. None → leave the section out.]

## Local changes
```

`## Local changes` gets its lines from the close of a change made in that project: none is written here.

The file is already there (the feature was closed before) → rewrite everything above `## Local changes` and keep that section's lines: the close refuses a record that lost one.
