---
name: joyally-aliyun-pg
description: Design, migrate, and verify Alibaba Cloud ApsaraDB RDS for PostgreSQL with Data Management (DMS) and Prisma. Use for instance and application database verification, TLS, role privileges, DMS prechecks, DDL and data backfills, schema design, timestamps, or soft deletion.
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Aliyun PG

Use the Alibaba Cloud RDS console for instance configuration, DMS for its governed SQL workflow, and the deployed application for its connection evidence. An instance version label, a successful DMS query, an ORM model, and a successful application connection answer different questions.

## Verify an environment

1. Confirm the intended instance, region, endpoint, database, deployment environment, and database major version. Read the RDS configuration for TLS and server certificate policy.
2. In the deployed application, query the business session with the [read-only probes](references/session-checks.md). If the application has no suitable diagnostic endpoint, use the deployed client and injected configuration from an authorized runtime to open a short connection, then close it. Keep credentials inside the runtime.
3. Record the actual database name, server version, login and effective roles, TLS, schema rights, and relevant table rights. Compare separate environments and deployments. Record the sample size and whether the evidence is from an existing session or a new probe connection.
4. Check each hop when a database proxy is present. PostgreSQL reports encryption on the connection it receives. Verify application-to-proxy encryption and hostname validation at the client separately. Budget connections across replicas, workers, and deployment overlap.

See [RDS for PostgreSQL TLS configuration](https://www.alibabacloud.com/help/en/rds/apsaradb-rds-for-postgresql/configure-ssl-encryption-for-an-apsaradb-rds-for-postgresql-instance).

## Plan a DMS migration

This workflow applies to Alibaba Cloud DMS, including the public-cloud console. In a public-cloud Standard Data Change ticket, find RDS PostgreSQL targets by schema name and confirm the instance and database before submitting any change.

1. Read the target schema and data before writing SQL. Identify table state, defaults, nullability, duplicates, and missing foreign key targets. Generate separate plans when environments differ.
2. Choose a ticket type supported by the target database and its DMS security rules. Keep statements independently reviewable. For a populated table with a backfill, split nullable-column DDL, backfill DML, verification queries, and final constraints into separately ordered stages. Run verification queries in a read-only console.
3. Keep PostgreSQL validation and DMS precheck separate. If DMS fails before execution, inspect the actual grouped SQL, token, and relative line. Check the ticket type and parser support for that statement shape before rewriting. Preserve the intended constraints and data dependencies.
4. After an authorized execution, verify the ticket outcome and reread the database. Compare columns, defaults, constraints and index definitions, plus backfill counts, duplicates, or orphan rows as applicable. Report precheck, execution, and database readback separately.

See [DMS standard data change tickets](https://www.alibabacloud.com/help/en/dms/change-regular-data) and [DMS schema versions and supported databases](https://www.alibabacloud.com/help/en/dms/manage-schema-versions). Apply the target instance's ticket support, security rules, and approval policy. Treat parser exceptions observed in another deployment as troubleshooting leads to verify against the current ticket.

For failed prechecks or migrations with several stages, read [DMS troubleshooting and readback](references/dms-troubleshooting.md) for worked cases.

## Design for PostgreSQL and Prisma

Read [field design and lifecycle](references/modeling.md) when choosing defaults, timestamps, lifecycle fields, or a soft-delete contract.

- Start with business lifecycle, write paths, and access patterns. Put primary keys and required uniqueness, foreign keys, and checks in PostgreSQL. Treat Prisma mappings and migration SQL as two representations to verify against the database.
- A mutable business entity usually benefits from `created_at` and `updated_at`. Use `timestamptz` for instants and choose precision intentionally. Event, ingestion, and expiry times get their own columns when they carry different business meaning.
- `@default(now())` maps to a database default for inserts. `@updatedAt` is maintained by Prisma. If SQL jobs or other services write the same column, agree on which writes advance it and choose a mechanism all writers follow. For database-generated UUIDs use matching DDL `DEFAULT gen_random_uuid()` and Prisma `@default(dbgenerated("gen_random_uuid()"))`.
- Add `deleted_at` when the entity needs recoverable deletion. Define filtering, related records, restoration, and final cleanup. When a business key can be reused after deletion, enforce active-row uniqueness with a PostgreSQL partial unique index and handle conflicts on restore. Verify nested operations and raw SQL explicitly when using a Prisma extension.

See [Prisma Schema API](https://www.prisma.io/docs/orm/v7/reference/prisma-schema-reference), [PostgreSQL date and time types](https://www.postgresql.org/docs/current/datatype-datetime.html), and [PostgreSQL partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html).
