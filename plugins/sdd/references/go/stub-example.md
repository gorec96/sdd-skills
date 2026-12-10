---
umbrella: return-photo-sync
umbrella-version: 1.0
umbrella-home: ../storefront
feature: return-photo-sync
status: stub
project: shop-backend
---

# Stub: return-photo-sync — shop-backend slice

## Mission

Expose an authenticated endpoint that accepts a photo of a damaged item from the storefront app and stores it against the customer's return request, then notify the warehouse dashboard.

## Owns (contract side)

- **C1 consumer** — receives the uploaded photo + order ref from `storefront`.
- **C2 producer** — emits a `return-photo-received` event the warehouse dashboard consumes.

## Depends on

None — first in topological order: this slice exposes the endpoint the other side consumes. (When a slice depends on another project's slice, this section reads `{project}/{feature}` and go's interview carries it into the SPEC frontmatter as `umbrella-depends-on`.)

## Inherited Context

This slice is part of the **`return-photo-sync`** cross-project umbrella. Before the interview, read the umbrella at `../storefront/.ai/features/return-photo-sync/UMBRELLA.md` (relative to this project — the project the work started from) for:

- Vision and actors (the customer and the warehouse operator).
- Boundaries — note that image resizing and long-term archival are out of scope.
- The full **Integration Contract**. This slice owns **C1 (consumer)** and **C2 (producer)**:
  - **C1**: `storefront` → `shop-backend`, the photo + order ref, sync upload on the customer's "send return request"; on failure the storefront retries with backoff, this side must be idempotent on the order-ref + attempt key.
  - **C2**: `shop-backend` → warehouse dashboard, a `return-photo-received` event, async on successful store.
- Cross-cutting: requests are trusted via the shared service token; uploads are idempotent on `(orderRef, attempt)`.

## Open Questions Carried Over

- Max accepted photo size and rejected-format behavior — resolve during this project's interview.

## Notes for the interview

Vision, boundaries, and the contract are settled at the umbrella level. Do not relitigate them. Focus the interview on **this project's** side: the upload endpoint's validation and storage, idempotency handling, and the `return-photo-received` event payload and emission rules. If a decision would change what crosses the wire, tag it `[CONTRACT-DRIFT]` — it affects `storefront` too.
