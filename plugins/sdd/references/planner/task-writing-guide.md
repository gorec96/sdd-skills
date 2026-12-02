# Task Writing Guide

Detailed guidance for writing effective, behavior-focused implementation tasks.

## Task Quality Criteria

- **Behavioral**: Describe what the user or system does, not how the code works
- **Verifiable**: Acceptance criteria must be testable without reading the code
- **Complete**: Include all necessary context to understand the goal
- **Sequential**: Each task builds on previous ones
- **Cohesive**: Group related behaviors together, avoid micro-tasks

## Task Sizing

Each task should deliver a coherent piece of functionality.

### Signs a Task Is Too Large

- Covers multiple **unrelated** user capabilities (the demo would jump between contexts)
- Touches more than one functional milestone
- Would take multiple demo sessions to show a stakeholder
- Acceptance criteria exceed ~7, even after deduplication

### Signs of Over-Fragmentation

- Login + logout split into separate tasks
- Save, load, and delete of the same entity spread across tasks
- Splitting what the user perceives as one action into multiple tasks

**Rule of thumb**: prefer fewer, cohesive tasks over many micro-tasks. Drive sizing by *user capability*, not by acceptance-criteria count.

## Merge vs Split — Judgement Calls

Use these triggers when torn between merging and splitting.

### Merge two tasks when

- They share most of the same `REQ-N` references.
- The same UI surface (screen, modal, page) owns both behaviors.
- One cannot be demoed without the other already being in place.
- The combined acceptance criteria stay within ~7 observable checks.

### Split one task when

- Behaviors land on different UI surfaces and different users (e.g. end-user submission vs admin moderation).
- The two behaviors can ship behind different flags or release windows.
- The dependency graph would force the consumer of one half to wait on the other.
- Acceptance criteria exceed ~7 and no merge of similar checks reduces them.

## Anti-Patterns to Avoid

### Implementation Leakage

Do not include:

- File names, class names, method names, or code patterns
- Architecture decisions, data schemas, or technical approaches
- Code snippets or pseudo-code
- Specific tools, libraries, or patterns to use

The developer chooses the best technical solution.

### Technical Jargon

| Bad (implementation-focused) | Good (behavior-focused) |
|------------------------------|------------------------|
| "Add Alpine.js module for tabs" | "Users can switch between tabs to view different content sections" |
| "Create migration for users table" | "The system can store and retrieve user accounts" |
| "Implement REST endpoint for search" | "Users can search and see filtered results" |

### Vague Tasks

| Bad | Good |
|-----|------|
| "Implement feature X" | "Users can perform [specific action] and see [specific result]" |
| "Set up the backend" | "The system can accept and validate user registrations" |
| "Handle errors" | "Users see clear messages for invalid credentials, rate limits, etc." |

### Circular Dependencies

Every task must have a clear ordering. If Task A needs Task B and Task B needs Task A, merge them or restructure.

## Thinking Like a Product Person

When writing tasks, consider:

- What does the user need to be able to do?
- In what order do capabilities need to appear?
- How would this be demoed to a stakeholder?
- What behavior would QA test?

## Dependency Mapping

### Identifying Dependencies

For each task, ask:

1. What must already work for this task to be demonstrable?
2. Does this task introduce something other tasks rely on?
3. Can this task be verified independently?

### Dependency Notation

In the task file, list dependencies explicitly:

```markdown
## Depends on

- Task 01 (user registration must exist before login)
```

Use "None" for tasks with no dependencies (typically only the first task).

## Acceptance Criteria Guidelines

### Writing Effective Criteria

Each criterion must be:

- **Observable**: Describes something visible or measurable
- **Binary**: Either passes or fails, no ambiguity
- **Independent**: Testable on its own
- **Short**: ≤ 25 words — one check, one sentence; longer means two criteria or an edge case in disguise

### Good vs Bad Criteria

| Bad | Good |
|-----|------|
| "Works correctly" | "Submitting a valid form saves the data and shows a success message" |
| "Handles edge cases" | "Submitting an empty form shows validation errors for all required fields" |
| "Is performant" | "Search results appear within 2 seconds for queries up to 1000 results" |

### Limit Per Task

Aim for **3–7** acceptance criteria per task. Fewer than 3 usually means the task is trivially small and could be merged with a neighbour. More than 7 (after deduplication) signals the task covers more than one capability and should be split — see "Merge vs Split" above.

## The `## Notes from implementation` Section

Task files have one section the planner does **not** own. The developer appends `## Notes from implementation` while coding, to record discoveries that break the spec: a `REQ-N` that turned out wrong, an edge case the spec never covered, a downstream design choice settled with the user, an AC met only partially. It is the reason those decisions survive the conversation they were made in — the reviewer reads them and does not file a finding against a requirement everyone agreed to supersede.

Two consequences for the planner:

- **Never write the section**, not even as an empty placeholder. An empty one signals "nothing was discovered", which is a claim only the developer can make.
- **Never drop it on a re-run.** For a slug that survives the new breakdown, copy the section verbatim into the rewritten file. Those bullets came from reading real code; nothing regenerates them.

Keep writing Acceptance Criteria as the spec intends them, not as the code turned out. The notes record the delta — they are not a reason to soften a criterion.
