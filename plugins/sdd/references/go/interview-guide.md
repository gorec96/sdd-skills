# Interview Guide

Detailed strategies for conducting effective requirements interviews.

## Question Strategies by Domain

### Web Applications

- Authentication and authorization model?
- Session management approach?
- Multi-tenancy considerations?
- Responsive/mobile requirements?

### API Development

- RESTful conventions or GraphQL?
- Versioning strategy?
- Rate limiting requirements?
- Pagination approach?

### Data-Heavy Features

- Expected data volume?
- Query patterns and indexing needs?
- Caching strategy?
- Data retention and archival?

### User-Facing Features

- Accessibility requirements?
- Internationalization needs?
- Offline behavior?
- Loading states and feedback?

### Authentication & Authorization

- Identity source: local credentials, SSO/OAuth, enterprise IdP (SAML)?
- Password policy: length, complexity, rotation, breach-check?
- MFA: required, optional, per-role? Channels (TOTP, SMS, hardware)?
- Session lifetime, idle timeout, remember-me?
- Token format: JWT (signed/encrypted), opaque + introspection?
- Role model: flat roles, RBAC, ABAC, per-resource ACL?
- Account recovery flow and abuse prevention (rate limit, captcha)?

### Payments & Billing

- Provider: Stripe, Adyen, Braintree, internal?
- Charge model: one-off, subscription, metered, hybrid?
- Currencies and tax handling (VAT, sales tax, reverse charge)?
- Refund and chargeback policy?
- Webhook handling: idempotency, retry, signature verification?
- PCI scope: hosted fields, redirect, full vault?
- Invoicing, receipts, dunning?

### Search

- Source of truth and indexing latency tolerance?
- Engine: SQL `LIKE`, Postgres FTS, Meilisearch, Elasticsearch, vector DB?
- Query types: prefix, fuzzy, semantic, faceted, ranked?
- Filters and sort dimensions?
- Pagination model (offset, cursor) and result-count expectations?
- Empty-state and zero-result UX?
- Permission filtering — must results respect per-user visibility?

### File Upload

- Allowed MIME types and max size?
- Storage backend: local disk, S3-compatible, CDN-backed?
- Virus/malware scan: inline, async, none?
- Image variants / transcoding required?
- Direct-to-storage (signed URL) vs through the application server?
- Retention, soft-delete, lifecycle?
- Access control on download (signed URL TTL, auth check)?

### Notifications

- Channels: in-app, email, SMS, push, webhook?
- Per-channel preference and opt-out granularity?
- Delivery guarantees: best-effort, at-least-once, ordered?
- Templating, localization, per-tenant branding?
- Throttling, batching, quiet hours?
- Audit trail of sent notifications?
- Bounce / failure handling and retry policy?

## Handling Vague Answers

Four techniques in `../../_shared/vague-answers.md` — reframe with examples, offer options, reference existing patterns, ask for the negative.

## Providing Recommended Answers

Covered by the `spec.md` principle **"Always recommend"**. Format: "I'd recommend [X] because [reason]. Does that align with your thinking?" When uncertain, still recommend but flag confidence.

## Knowing When to Stop

The interview is complete when:

- All main user flows are documented
- Integration points with existing code are identified
- Edge cases and error scenarios are covered
- The user confirms there's nothing else to add
- Sufficient detail exists to write acceptance criteria
- Every branch of the design tree has been explored to a concrete decision

Signs the interview is going too deep:

- Discussing implementation details (specific algorithms, database queries)
- Debating code structure (which class, which method)
- Defining pixel-perfect UI details

These belong in task-level specifications, not the feature spec.

## Handling Scope Creep

If the user introduces requirements beyond the original scope during the interview:

1. Acknowledge the idea
2. Ask if it should be part of this feature or a separate one
3. If separate, note it in the "Out of Scope" section **and note it as a backlog candidate** — the user decides at the close (`closing.md` §2) whether it enters the backlog
4. Keep the interview focused on the original feature

The same reflex applies to scope **you** surface, not just the user's. The "Always recommend" principle invites you to propose answers — but when a capability you'd recommend isn't needed now (extra configurability, generality "in case", a mode nobody asked for), don't walk it to a `REQ-N`: note it as a backlog candidate instead. A requirement earns its place only by a present, concrete need (YAGNI).

## Interview Anti-Patterns

Beyond the `spec.md` principles (one question at a time, always recommend, explore before asking — not restated here):

- **Leading questions**: "You want REST, right?" — instead ask "What API style fits best?"
- **Assuming answers**: Do not fill in gaps without confirming with the user. (Providing a *recommended* answer to accept or reject is encouraged — silently assuming and moving on is not.)
- **Ignoring context**: If CLAUDE.md or project structure answers a question, skip it
