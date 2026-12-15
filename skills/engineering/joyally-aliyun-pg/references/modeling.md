# PostgreSQL and Prisma field design

For each table, identify who writes to it, which predicates and joins matter, and what needs to be retained or restored. Document field semantics, nullability, default generation, and the write path responsible for changes. Use PostgreSQL constraints for invariants that every writer must follow.

| Field | When and how to use it |
| --- | --- |
| `id` | Choose a stable primary key. UUID suits identities created or exchanged across systems; bigint identity is a compact option for identities assigned within one database. Align SQL and Prisma defaults. |
| `created_at`, `updated_at` | Usually keep both on mutable business entities. Use `timestamptz(3)` when millisecond precision suits the application. For “last write,” initialize both at insert; for “first edit after creation,” leave `updated_at` nullable until the first edit. |
| `occurred_at`, `recorded_at`, `expires_at` | Use separate timestamps if business occurrence, ingestion, and expiry have independent meanings. An append-only event often needs no update timestamp. |
| `created_by`, `updated_by`, `deleted_by` | Add when actor attribution matters. Use a stable subject ID and decide whether automated writes have an explicit actor. |
| `status`, `version` | Define `status` for a business state machine. Add `version` when optimistic concurrency is needed, checking the old value and incrementing it in the same update. |
| `tenant_id`, `owner_id`, `source`, `external_id` | Use these for real ownership, scoping, or synchronization. Include the scope in the relevant query and uniqueness constraints. |
| `deleted_at` | Add for recoverable deletion, with `NULL` for active rows. Define who can restore and when records can be purged. |

Use database defaults that everyone inserting the row should receive. For example, SQL `DEFAULT gen_random_uuid()` maps to Prisma `@default(dbgenerated("gen_random_uuid()"))`; Prisma `uuid()` generates the value in the client. `DEFAULT now()` initializes a timestamp on insert. For subsequent writes, use Prisma `@updatedAt` when Prisma owns the write path or define a shared update mechanism for SQL jobs and other services.

For soft deletion, define active queries, related records, authorization, and restoration in the data access layer. Confirm nested operations and raw SQL separately. When eligible business keys can be reused, enforce active-row uniqueness with a PostgreSQL partial unique index and handle restore collisions. Use stable primary keys for references to records. Verify the index predicate and validity after migration.

See [Prisma Schema API](https://www.prisma.io/docs/orm/v7/reference/prisma-schema-reference), [PostgreSQL UUID functions](https://www.postgresql.org/docs/current/functions-uuid.html), and [partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html).
