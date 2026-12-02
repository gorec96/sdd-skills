# Codebase Analysis Guide

Practical guidance for exploring an existing codebase to make informed architectural decisions.

## Goal

You need to understand the codebase well enough to answer: *For each task, which files do I touch, and which patterns do I follow?* For a low-risk task that's it. For a high-risk one (the triage of `planner.md` §6) it is half the job — `impact-analysis.md` adds *what can this change break?* You don't need to read everything — you need to read the right things.

## What to Read

### Always Read First

1. **`CLAUDE.md`** — This is the single most important file. It captures the project's explicit conventions: architecture, naming, tools, patterns, decisions already made. Read it fully before exploring source files.

2. **Top-level directory structure** — Understand the project's layout at a glance. Where is business logic? Where are views? Where are tests?

3. **Config files** (`composer.json`, `package.json`, `pyproject.toml`, etc.) — Know the stack and key dependencies. This tells you what tools and patterns are available.

### Then Read Representative Source Files

Don't read everything — read *examples* of each layer that's relevant to the feature. For each area the feature touches, find 1-2 existing files that represent the established pattern, and read them.

**For a web application, typical layers to check:**
- Routing configuration (how routes are registered)
- Controllers/handlers (request handling pattern)
- Services/use cases (business logic layer)
- Models/entities (data layer pattern)
- Views/templates (rendering pattern)
- Tests (testing conventions and patterns)

**For a frontend application:**
- Component structure (how components are organized and written)
- State management (how state flows through the app)
- Routing (page/view navigation pattern)
- API calls (how data fetching is done)
- Styling (CSS conventions)

### What to Look For in Each File

When reading a representative file, extract:

- **Naming conventions**: How are classes, methods, variables, files named?
- **Structure**: How is the file organized? What's the typical top-to-bottom layout?
- **Patterns**: What design patterns are in use? (Repository, Service, Observer, etc.)
- **Dependencies**: What does this layer depend on? How are dependencies injected or imported?
- **Error handling**: How are errors caught and surfaced?
- **Shared utilities**: What helpers, base classes, or traits are reused?

## Calibrating Your Depth

### Stop When You Know

You've done enough analysis when you can answer for each task:
- "These are the files I'd modify."
- "This is the pattern I'd follow (with this existing file as the example)."
- "Any risk I met while mapping is noted." (A high-risk task's risks come from `impact-analysis.md`, not from here.)

If you can answer those questions, stop mapping: high-risk tasks go on to `impact-analysis.md`, the rest straight to design.

### Signs You're Going Too Deep

- You're reading implementation details you'll never reference in the architecture plan
- You're reading files unrelated to the feature's scope
- On a low-risk task, you're thinking about method bodies instead of file organization
- You've read more than 15-20 files for the map of a typical feature (a high-risk task's impact reads are budgeted by `impact-analysis.md`'s checklist, not by file count)

### Signs You Haven't Gone Deep Enough

- You're writing "follow existing patterns" without being able to name which file shows that pattern
- You're uncertain which layer a new piece of functionality belongs in
- You don't know whether something should be a new file or an addition to an existing one
- You're changing a function, table, field or contract and can't name who else calls or reads it

## Identifying Reusable Building Blocks

Before proposing new components, always ask: *Does something like this already exist?*

Search for:
- **Similar features already built**: If the app has one list/detail/edit flow, find it — your feature probably follows the same structure
- **Base classes or interfaces**: Look for abstract classes, interfaces, or traits the developer should extend
- **Shared utilities**: Helper functions, formatters, validators, API clients that are already in use
- **Established patterns**: If one controller uses a certain response format, they all should

When you find a reusable building block, note the file path so the developer can read it as a reference.

## Anti-Patterns to Avoid

### Prescribing Code

The architect names files and patterns. The architect does NOT write code.

| OK (architect) | Not OK (architect) |
|----------------|-------------------|
| "Modify `UserService` following the `getUser()` pattern" | "Add `public function getTeam(int $id): Team { return Team::findOrFail($id); }`" |
| "Create a new controller following `UserController`" | "The controller should have `index()`, `show()`, and `store()` methods" |
| "Use the existing `ValidationException` pattern from `app/Exceptions/`" | "Throw `new ValidationException(['name' => 'required'])`" |

If you find yourself writing method signatures, variable names, or code blocks — stop. You've crossed from architecture into implementation.

### Generic Guidance

Avoid guidance that could apply to any project on the planet. Good guidance is specific to *this* codebase.

| Bad (generic) | Good (specific) |
|---------------|----------------|
| "Follow MVC pattern" | "Follow the pattern in `app/Http/Controllers/UserController.php`" |
| "Add proper validation" | "Use the `FormRequest` pattern — see `app/Http/Requests/StoreUserRequest.php`" |
| "Handle errors appropriately" | "Return errors via the `ApiResponse::error()` helper used throughout `app/Http/Controllers/`" |

### Ignoring Existing Code

If you recommend creating something new that already exists, you're creating technical debt. Before proposing any new utility, service, or component, verify it doesn't already exist.

### Speculative Generality (YAGNI)

Design for the requirements in front of you, not imagined future ones. Don't propose a plugin system, a config flag, an interface "in case we need another implementation", or a generic base class when the spec describes exactly one case. Concrete signals you've over-engineered: an abstraction with a single implementation, a parameter no task sets, an extension point no `REQ-N` references. The rule: every file-to-create and every key decision must trace to a `REQ-N` or a spec edge case. Future needs go to the backlog, not the technical map.

### Overloading Tasks

Each per-task section should focus on the decisions for *that* task. If you find yourself writing the same pattern in 3 or more task sections, pull it up to "Shared Concerns" in the Technical Approach section.

## Pattern Recognition Shortcuts

### "Is there already one of these?"

The fastest way to identify the right pattern is to look for existing instances of the same type:
- Building a new form → find another form in the codebase
- Adding a new API endpoint → find an existing endpoint
- Creating a new background job → find an existing job
- Adding a new database query → find how queries are written elsewhere

### The "most similar existing thing" principle

For each new file the feature needs, find the most similar existing file. That's the pattern to follow. Reference it by path so the developer can read it directly.

## Working With the Feature Artifacts

### Reading the SPEC

Look for:
- **Data model changes**: New tables, fields, or relationships → which model/migration files to touch
- **API endpoints**: New routes → where routes are registered, which controller pattern to follow
- **UI components**: New views → which template pattern to follow, what existing components to reuse
- **Business rules**: Complex logic → whether a service layer exists and how to use it

### Reading the Tasks

Each task represents a user-visible capability. Map it to the codebase:
- What does the user do in this task? → What UI layer is involved?
- What data does this task create or read? → What data layer is involved?
- What logic does this task execute? → What business logic layer is involved?
- What other tasks depend on this one? → What shared foundation does this task establish?

The dependency chain in the tasks usually maps to a dependency chain in the code (e.g., Task 01 creates the model that Tasks 02-04 all build on top of).
