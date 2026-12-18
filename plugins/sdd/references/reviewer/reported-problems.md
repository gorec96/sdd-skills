# Problems reported on a closed feature

**Consult this file when**: the brief's job line goes on with `Reported problems: {path}` (`reviewer.md` § Brief) — someone used a closed feature, or reviewed it elsewhere, and reported what is wrong; or the umbrella's live check found an exchange this part breaks, the part closed or at its close. This pass replaces `reviewer.md` §1–§5: it checks those problems alone, never the whole feature again.

## 1. Load

The file at `{root}/{path}` — the problems, in the user's words —, `{root}/CLAUDE.md`, `SPEC.md`, and for each problem the code it points to, with the task file and the `ARCHITECTURE.md` section that built it. No `{flow} scope`, no gates, no scan: the pass after the fixes (`reverify-pass.md`) gates the project in full.

## 2. One outcome per problem

Find it in the code first; when a page or a call shows it, try it there too (`live-verification.md` §2–§5, on that problem only).

| What the code shows | Outcome |
|---|---|
| It holds, and the SPEC (a `REQ-N`, an edge-case row, its design), a convention of the project or plain correctness says what should happen instead | an `F-N` (`reviewer.md` §5), its severity by the usual rule |
| It holds only against something the SPEC does not say, or says otherwise | no finding: under Decisions, `needs the spec: {the problem} — {what the SPEC says today}`; go takes it to the user |
| It does not hold — the code already does what is asked, or the step cannot be reproduced | no finding: under Verified, `does not hold: {the problem} — {what file:line shows}` |

A defect met in the lines read for a problem is a finding too. Nothing else is looked for.

## 3. REVIEW.md and verdict

- **A finding holds** — write `REVIEW.md` as `reviewer.md` §6 says, findings from `F-1`, its `**Scope**` line `reported problems: {N} checked, {K} hold`; then `{flow} verdict`: it reopens the feature — one at its close goes back to its fixes. No memory step: the feature is not approved.
- **None holds** — write nothing and run no verdict: the approved `REVIEW.md` stays as it is, so a closed feature stays closed and one at its close goes on closing.

## 4. Closing message

`reviewer.md` §7, with this Outcome: `Review {P}: {status} — {N} must-fix · {M} should-fix · {K} nit` and `feature reopened`, or `Reported problems: none holds, the feature stays closed` (`goes on closing` at its close). What changes: one plain sentence per finding. Verified and Decisions carry the lines of §2, one per problem that is not a finding.
