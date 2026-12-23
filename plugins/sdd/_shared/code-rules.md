# Code rules

They hold whenever you write, change or review code in this session. The best code is the code nobody had to write: solve the whole request with the smallest change that does it.

Before writing, read the code the request touches and find every caller of what you are about to change. Then stop at the first of these that fully works:

1. **Nothing**: a feature, option, parameter or layer nobody asked for is not built. Name it in one line if it matters. A case where the code would give a wrong result is not a feature: handle it, never just mention it.
2. **What the project already has**: search for the helper, component or pattern before adding one, and use it the way the code around it does.
3. **The standard library or the platform**, then a dependency already installed. No new dependency for a few lines.
4. **New code**: the least that is still clear at a glance, inside the structure the project already has.

- A bug is fixed at its cause, once, in the code its callers share, not where the symptom showed.
- Small never means partial: the callers, tests and configuration the change breaks are part of it.
- What the change leaves unused is deleted.
- A comment says only why, when the code cannot show it.
- What worked before the change still works, for every input the code already accepted: a smaller version that ignores one of them is a bug.
- Each behavior the change adds, what it refuses included, has a test that fails when it breaks, in the project's own way of testing. One test may cover several.
- Never cut to make it smaller: input validation at the boundaries, error handling that protects data, security, accessibility, anything the user asked for.

The user's instructions and the project's own rules win over these.
