# D2 physical schema verification

**Complete on 6 December 2026.** The same [initial migration](../../database/migrations/001_initial_schema.sql) ran first in `voltledger_test`. All isolated cases passed before it ran in the empty `voltledger` development schema. Structural metadata matched byte-for-byte. Exact row counts were zero in every development table after migration and every test table after rollback. Re-running the migration in test stopped on the first existing table with MySQL error 1050 and left metadata identical. MySQL DDL commits statement by statement. Preserve existing schemas and inspect a partial failure before attempting a forward repair. [Execution evidence](../evidence/database/D2_MIGRATION_EXECUTION.txt) · [MySQL implicit commits](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)

## Environment and isolation

MySQL 8.4.13 Homebrew on Darwin ARM64 authenticated through `/tmp/mysql.sock`. The server reported `127.0.0.1:3306`, InnoDB, `utf8mb4_0900_ai_ci`, strict transaction SQL mode, `REPEATABLE-READ` and `foreign_key_checks=1`. D2 sessions set `time_zone` to `+00:00`. Business month and due-date calculations retain Asia/Kolkata. The server default is `SYSTEM` and its system timezone was `IST`.

`anirudh@localhost` has schema privileges on `voltledger`. `voltledger_test@localhost` has schema privileges on `voltledger_test`. Each account was denied a connection to the other's schema with error 1044. Both grants are `ALL PRIVILEGES` on the individual schema and `USAGE` globally. These are development and test identities. The later application identity requires separate restricted grants. [Authenticated session and grant evidence](../evidence/database/D2_AUTHENTICATED_PREFLIGHT.txt)

## Expected versus observed schema

| Item | Approved or specified | Observed in each schema |
| --- | ---: | ---: |
| InnoDB business tables | 13 | 13 |
| Visible logical columns | 88 | 88 |
| Primary keys | 13 | 13 |
| Alternate keys | 17 | 17 |
| Unconditional candidate keys | 30 | 30 |
| Scoped unique indexes | 8 | 8 |
| Foreign-key paths | 21 | 21 |
| Named support indexes | 11 in D2 migration | 11 |
| Enforced CHECK constraints | 21 in D2 migration | 21 |
| Non-NULL business defaults | 2 | 2 |

The metadata matched approved column order, type, precision, nullability, defaults and collation. All FKs target local primary keys and report `NO ACTION` on delete and update. The negative delete case confirmed immediate restriction. There are 20 nullable fields with `DEFAULT NULL`, 11 generated surrogate IDs, and two composite PKs. Only the operational and access states have non-NULL business defaults (`ACTIVE` and `ENABLED`). A zero FK, alternate-key or scoped-index count below means that constraint type is inapplicable to that relation. [Dictionary](DATA_DICTIONARY.md) · [Key register](KEYS_AND_CONSTRAINTS.md) · [Metadata rows](../evidence/database/D2_SCHEMA_METADATA.tsv) · [SHOW CREATE TABLE](../evidence/database/D2_SHOW_CREATE.txt) · [SHOW INDEX](../evidence/database/D2_SHOW_INDEX.tsv) · [MySQL foreign-key actions](https://dev.mysql.com/doc/refman/8.4/en/constraint-foreign-key.html)

| Relation | Columns | PK | AK | FK | CHECK | Scoped unique | Status in test and development |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `consumers` | 5 | 1 | 1 | 0 | 2 | 0 | Verified |
| `user_accounts` | 6 | 1 | 2 | 1 | 2 | 1 | Verified |
| `enrollment_invitations` | 9 | 1 | 1 | 2 | 1 | 2 | Verified |
| `meters` | 6 | 1 | 1 | 2 | 1 | 1 | Verified |
| `meter_readings` | 6 | 1 | 1 | 1 | 2 | 1 | Verified |
| `tariff_versions` | 6 | 1 | 1 | 0 | 2 | 1 | Verified |
| `tariff_slabs` | 6 | 1 | 1 | 1 | 1 | 0 | Verified |
| `bills` | 9 | 1 | 4 | 4 | 2 | 0 | Verified |
| `bill_items` | 4 | 1 | 0 | 2 | 1 | 2 | Verified |
| `payments` | 8 | 1 | 3 | 2 | 2 | 0 | Verified |
| `complaints` | 7 | 1 | 1 | 3 | 2 | 0 | Verified |
| `complaint_events` | 7 | 1 | 0 | 2 | 2 | 0 | Verified |
| `audit_events` | 9 | 1 | 1 | 1 | 1 | 0 | Verified |

The scoped indexes use four nullable `UNIQUE` keys for an account's consumer link, a retained invitation verifier, a meter predecessor and the `(bill_id, slab_id)` energy allocation. Four functional unique indexes enforce one redeemed invitation per consumer, one baseline per meter, one published tariff per effective month and one fixed line per bill. Each expression returns its key for an in-scope row and `NULL` otherwise. MySQL manages these functional key parts as hidden virtual columns. The visible column set and the approved 3NF proof are unchanged. [Metadata comparison](../evidence/database/D2_SCHEMA_COMPARISON.tsv) · [Normalization proof](FUNCTIONAL_DEPENDENCIES.md) · [MySQL functional indexes](https://dev.mysql.com/doc/refman/8.4/en/create-index.html)

## Executed cases and deferred rules

The isolated SQL suite passed **8 positive cases and 50 expected negative cases**. The runner matched each negative case to the actual error number and named constraint or field. Observed error numbers include 1062 for duplication, 1364 for a missing required field, 1451 and 1452 for FK restrictions, 3819 for CHECK violations and 1264 for decimal overflow. Positive cases exercised both business defaults, exact decimals and microseconds, nullable uniqueness, both observation roles, all three complaint paths, eligible deletion and retained historical audit descriptors. Fixture writes were rolled back. [SQL cases](../../database/tests/schema_constraint_tests.sql) · [Runner](../../database/tests/run_schema_tests.py) · [All observed outcomes](../evidence/database/D2_CONSTRAINT_TEST_RESULTS.tsv)

Guarded transactions still own enrollment authority, meter ownership and replacement consistency, chronological readings, pinned bill-input roles, tariff publication and immutability, complete bill allocation and totals, payment balance and authority, complaint ownership and transitions, required children and retention. Published slab lower-bound uniqueness, continuity and a sole final open band depend on the parent tariff's publication state and the ordered sibling rows. D2 enforces each band's bounds and rate. The draft schema deliberately permits incomplete candidates for the later publication check. [Enforcement matrix](CONSTRAINT_ENFORCEMENT_MATRIX.md)

## Reproduce verification

From the repository root, run the rollback suite against the empty test schema and compare read-only snapshots. The commands use the existing named local login paths.

```sh
python3 database/tests/run_schema_tests.py
voltledger_snapshots=$(mktemp -d)
mysql --login-path=voltledger-d2-test --database=voltledger_test --batch --raw --skip-column-names \
  < database/verification/verify_schema.sql > "$voltledger_snapshots/test.tsv"
mysql --login-path=voltledger-d2-dev --database=voltledger --batch --raw --skip-column-names \
  < database/verification/verify_schema.sql > "$voltledger_snapshots/dev.tsv"
python3 database/verification/verify_physical_schema.py "$voltledger_snapshots/test.tsv" "$voltledger_snapshots/dev.tsv"
```

The updated diagram shows the verified MySQL 8.4.13 physical schema. The tariff slab lower bound no longer carries a declarative unique badge. draw.io Desktop exported all three pages, and each was visually inspected and checked against native labels. [Editable source](diagrams/drawio/VoltLedger_Relational_Schema.drawio) · [Staged relational PDF](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf)
