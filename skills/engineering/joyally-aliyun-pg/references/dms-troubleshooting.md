# DMS troubleshooting and readback

Start with the failing check in the DMS ticket. The public-cloud Standard Data Change precheck reports SQL splitting, statement type, permissions, SQL review, and scanned rows. Open the SQL for that check and record the statement group, failing token and location, and the execution status. A precheck result and a PostgreSQL execution result refer to different stages. [DMS standard data change tickets](https://www.alibabacloud.com/help/en/dms/change-regular-data)

| Case | How to work through it |
| --- | --- |
| A script backfills a new column and then sets `NOT NULL`; precheck flags the trailing constraint or scanned-row check. | Check how DMS grouped the script. Split it into leading DDL, backfill DML, a separate read-only count of remaining nulls, and trailing DDL. Apply the constraint after verifying the backfill. For a unique key or foreign key, check duplicates or missing parent rows before the trailing DDL. |
| DMS highlights `IF`, `NOT`, or `ON`, and the statement works on PostgreSQL. | Inspect the exact statement and ticket type. Compare the parser result for `ALTER TABLE IF EXISTS`, `WHERE NOT EXISTS`, or `INSERT ... SELECT ... ON CONFLICT` only if it appears in the failing SQL. These are diagnostic examples; support varies by statement form and target rules. |
| A retry or rewrite needs to remain safe. | Reread schema and pending rows before preparing the next run. If a verified prerequisite guarantees a table exists and the ticket rejects an existence clause, a plain `ALTER TABLE` may express the intended step. For a missing-row backfill, an anti-join on a non-null key can select absent rows if the task accepts it, but concurrent writers still need a database uniqueness constraint and a conflict or retry plan. |
| A ticket reports success. | Query the target database again. Check the changed columns, defaults, nullability, constraints and indexes, and quantify the expected data outcome. Record results per environment. For an index deployed through a separate ticket, confirm the predicate and index validity when relevant. |

Keep a fresh-schema bootstrap separate from a migration of an existing database. A generated create-table script can describe the end state but does not carry out backfills or transition existing constraints.
