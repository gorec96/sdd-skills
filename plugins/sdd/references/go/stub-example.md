---
epic: returns
epic-version: 1.0
feature: return-photo
status: stub
---

# Stub: return-photo

## Mission

A customer sends a photo of a damaged item with the return request, and the warehouse operator sees it.

## Depends on

None — first in the plan's order. (Otherwise the features of this plan the row needs.)

## Inherited Context

A feature of the **`returns`** plan. Before the interview, read `.ai/features/returns/EPIC.md` for:

- Vision and actors (the customer and the warehouse operator).
- Boundaries — image resizing and long-term archival are out of scope.
- The shared parts this feature uses: the return request and its states.

## Open Questions Carried Over

- Max accepted photo size and rejected-format behavior — resolve during this feature's interview.

## Notes for the interview

The plan is settled: do not relitigate it. Focus the interview on this feature. A decision that crosses the plan's boundaries or takes over another row is tagged `[EPIC-DRIFT]`.
