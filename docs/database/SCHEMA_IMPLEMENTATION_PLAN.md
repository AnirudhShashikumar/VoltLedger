# M4 schema implementation plan

This is preparation only. M4 requires explicit approval. The recorded dev environment is local MySQL 8.4.13 with InnoDB at 127.0.0.1:3306. M3 has not connected to it. Confirm runtime values with authorized non-root access when M4 starts.

## Proposed environment and privileges

- Create a local development schema and a separate test schema, suggested names voltledger_dev and voltledger_test. Verify target and environment on every migration/test run. Test writes and resets only against approved isolated targets. Use InnoDB and utf8mb4/utf8mb4_0900_ai_ci, with the per-column exact comparison rules in the dictionary.
- Configure dedicated local-only migration and per-environment application identities. Use an authorized setup capability for account provisioning; the application and ordinary migrations never need root or GRANT OPTION. Give the migration identity only approved schema DDL/DML and metadata scope. Assign the test identity only its disposable schema. Separate development and test credentials and ensure either identity cannot write to the other.
- M4 may provision restricted runtime read access. Extend runtime write rights only alongside approved guarded operations in M5/M7. Prefer scoped EXECUTE where routines become authoritative; granted direct writes must not bypass invariants. No global privileges, file access, server configuration or account administration in runtime.
- Supply secrets externally through the authorized local environment; commit only placeholders and variable names. Do not log credentials, invitation verifiers, tokens or sensitive reports. Test with synthetic data only.
- Use identical strict SQL mode and UTC handling for sessions used to create and run the schema. M1 business periods remain Asia/Kolkata. Check precision at the original input boundary rather than relying on storage rounding.

## Migration sequence

1. Preflight server/collation/mode, endpoint, account and target. Confirm existing schemas and whether the target is empty. Capture expected DDL capability checks in a disposable test schema first.
2. Initialize approved schemas/privilege setup as a separate authorized operation. Prepare a version/checksum ledger as infrastructure, outside the 13 domain relations if adopted. Keep migrations ordered, reviewable and repeatable with checksum validation and no silent data reset.
3. Create consumers and user_accounts, then enrollment_invitations. Create meters with its self reference, then meter_readings. Create tariff_versions and tariff_slabs.
4. Create bills and bill_items; then payments, complaints, complaint_events and audit_events. Create named FK support indexes before or with their FKs so InnoDB need not keep redundant indexes.
5. Verify CHECKs with FK defaults, all functional uniqueness expressions including out-of-scope NULL rows, and FK actions. Keep foreign_key_checks enabled. Record actual server introspection; settle any version-specific syntax issue before promoting migrations.
6. Verify clean installation, second-run behavior, isolated failure/recovery and privileges. Deliver the migration and verified M4 scope before any routine or app implementation. Seed, runtime workflows and M5 transaction guards remain separate.

PK names use MySQL PRIMARY. Use fk_child_role, uq_relation_purpose, ck_relation_domain and ix_relation_access naming (schema-unique CHECK/FK names, concise and within engine limits); see named registers. Record the expected target and prerequisite versions with each migration.

## Planned metadata queries (M4 only)

The following read-only examples belong to the next authorized verification. Use a bound schema placeholder in the verification client where supported. Inspect results against the dictionary and FK registry.

    SELECT VERSION(), @@SESSION.sql_mode, @@SESSION.time_zone, @@SESSION.foreign_key_checks;
    SELECT TABLE_NAME, ENGINE, TABLE_COLLATION FROM information_schema.TABLES WHERE TABLE_SCHEMA = ?;
    SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT
      FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = ? ORDER BY TABLE_NAME, ORDINAL_POSITION;
    SELECT TABLE_NAME, CONSTRAINT_NAME, CONSTRAINT_TYPE, ENFORCED
      FROM information_schema.TABLE_CONSTRAINTS WHERE TABLE_SCHEMA = ?;
    SELECT TABLE_NAME, CONSTRAINT_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
      FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA = ? ORDER BY CONSTRAINT_NAME, ORDINAL_POSITION;
    SELECT TABLE_NAME, CONSTRAINT_NAME, UPDATE_RULE, DELETE_RULE
      FROM information_schema.REFERENTIAL_CONSTRAINTS WHERE CONSTRAINT_SCHEMA = ?;
    SELECT TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX, NON_UNIQUE, COLUMN_NAME, EXPRESSION
      FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = ? ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;
    SHOW GRANTS FOR CURRENT_USER;

Review SHOW CREATE TABLE for both bill reading refs, branch XOR and each conditional UQ. Separately design isolated negative DML probes for duplicate baselines/slots and nullable combinations, unsafe deletes and effect-free rollback. Transactional invariants beyond M4 declarations are future M5 tests. Use before/after state and assert the reason for each rejection rather than assuming any error demonstrates the target constraint.

## Failure, rollback and recovery

Most MySQL DDL statements cause implicit commits. An individual atomic DDL statement does not give a multi-statement migration a general rollback. Checkpoint each completed migration, capture the failing statement and schema inventory before repair, and use a reviewed forward fix or authorized restore. Do not drop an existing schema after a mismatch. Reverse dependence order only in separately approved test cleanup. Rehearse exports/restores on isolated synthetic data and verify table/constraint counts and reconstructed sample totals. [MySQL 8.4 implicit commits](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html).
