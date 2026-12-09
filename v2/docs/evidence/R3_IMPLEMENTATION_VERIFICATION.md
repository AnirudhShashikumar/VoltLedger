# R3 implementation verification

**9 December 2026. R3 complete.** The full migration and guarded routines were applied to `voltledger_v2_test` on persistent Homebrew MySQL 8.4.13. The test suite passed before the same files were applied to `voltledger_v2`. Both schemas contain the same seven tables and routines, and all seven tables in each schema have zero records after cleanup. [Physical verification](../database/PHYSICAL_SCHEMA_VERIFICATION.md)

## Execution order and accounts

R1.1 and R2 were approved first. The original probe server had already been retired. R3 reran the complete suite on a fresh, socket-only disposable server as a preflight. One early test harness run could not observe both definer sessions while they waited. The final harness observes the two known connection IDs through both scoped identities. The disposable rerun and the persistent test each passed all 138 checks. The disposable instance shut down and removed its temporary files.

The administrator provisioned four local non-root login paths. The R3 runner authenticated each account and checked its exact grants and active roles. `partial_revokes` was OFF and the grant patterns used escaped underscores. All four accounts could access only their own application schema and received MySQL 1044 for all three V1 schemas and the other V2 schema. Runtime accounts had SELECT and EXECUTE. The tests rejected direct tariff, reading and payment mutation, while procedure calls succeeded. Schema-owner grants support installation and assessment. Neither ordinary migration nor tests used root. [Access evidence](R3_ACCESS.tsv) · [Local provisioning](../R3_LOCAL_PROVISIONING.md)

```sh
PYTHONDONTWRITEBYTECODE=1 python3 v2/database/tests/verify_r3.py /tmp/voltledger-r3
```

[Initial schema](../../database/migrations/001_initial_schema.sql) · [Guarded operations](../../database/migrations/002_guarded_operations.sql) · [Verification runner](../../database/tests/verify_r3.py) · [Test cases](../../database/tests/r3_cases.py) · [Persistent test results](R3_CONSTRAINT_TEST_RESULTS.tsv) · [Disposable test results](R3_ISOLATED_TEST_RESULTS.tsv)

## Physical scope and generated date

Both catalogs have 7 InnoDB base tables, 42 columns, 7 primary keys, 6 alternate keys, 13 unconditional candidate keys, 8 FKs and 23 enforced CHECKs. The 17 indexes comprise 13 unique and 4 nonunique indexes. There are seven stored procedures, of which one is a read-only helper, and zero triggers or views. Test/development metadata snapshots and their SHOW CREATE TABLE output matched byte-for-byte. [Metadata summary](R3_METADATA_SUMMARY.tsv) · [Test snapshot](R3_METADATA_TEST.tsv) · [Development snapshot](R3_METADATA_DEV.tsv)

`bill.closing_month` remained a stored nonnullable DATE with the R1.1 expression. The actual composite indexes and FK actions matched the diagrams. The tests covered missing opening and closing readings, readings present only on another meter, duplicate monthly bills, late and pinned reading corrections, an attempted generated-value override, invalid due date, and restrictive deletes. December 2023 closed on 1 January 2024. February 2024 closed on 1 March 2024. [Exact column metadata](R3_METADATA_TEST.tsv) · [Actual table DDL](R3_SHOW_CREATE_TEST.tsv)

## Billing and integrity results

| Usage (kWh) | Posted INR | Usage (kWh) | Posted INR |
| ---: | ---: | ---: | ---: |
| 0 | 0.00 | 300 | 1,350.00 |
| 50 | 150.00 | 350 | 1,725.00 |
| 100 | 300.00 | 400 | 2,100.00 |
| 150 | 525.00 | 0.005 | 0.02 |
| 200 | 750.00 | 100.010 | 300.05 |
| 250 | 1,050.00 | 0.009 on the rounding schedule | 0.02 |

The academic tariff is used directly by the database procedures. The 0.009 kWh rounding schedule yields two raw INR 0.005 line charges. Rounding each charge before summing produces INR 0.02. The test rejected absent and invalid schedules, duplicate breakpoint, backward register change, and overprecise operation inputs. An approved later schedule left the earlier bill applicable tariff and posted amount unchanged.

| Concurrent case | Observed persistent test outcome |
| --- | --- |
| Publish schedule and issue bill | Both callers reached MySQL before release of the shared lock. Publication won the lock and committed. The bill used the fully published April 2024 schedule and posted INR 125.00. A separate cutoff case rejected publication for an already billed month. |
| Duplicate bill issue | Two qualifying sessions reached MySQL while the shared lock was held. One bill was posted. The second received the duplicate operation error. |
| Competing payments | Two INR 200.00 payments competed against an INR 300.00 bill. The test observed both contenders before releasing the bill row. One payment committed. The second saw the remaining INR 100.00 and failed as overpayment. |
| Competing complaint transitions | Both callers attempted resolution from OPEN. One resolution committed. The second received the stale-state error. |

Payment tests separately settled an INR 1,725.00 bill through INR 600.00 and INR 1,125.00 installments and checked idempotent receipt replay, conflicting receipt reuse, orphan bill, zero, negative and excessive amount rejection. Complaint tests verified exactly one context, both valid ownership paths, rejection of wrong owner or orphan references, and valid status and resolution fields. SQL results are in the BL, TA, SL, PY and CP sections of the [executed cases](R3_CONSTRAINT_TEST_RESULTS.tsv).

## Diagram and V1 preservation

The verification runner matched all 42 executed names and types to the editable R2 schema. It confirmed all eight exact FK paths and restrictive actions. Both staged PDF hashes remain identical to R2 and the relational PDF text includes every executed column/type. The approved diagram files required no edits. [R2 exports and hashes](R2_DIAGRAM_VERIFICATION.md)

Before and after R3, read-only V1 transactions matched the existing D2 metadata and all 13 D9 fixture fingerprints in `voltledger`, `voltledger_test` and `voltledger_replay`. Each held 532 original rows. The before/after output matched byte-for-byte. All 16 original deliverables matched their Git objects, working folder files, ZIP entries and D9 checksums. Git reported no changes to the V1 database files, academic sources, references or evidence. [Before](R3_V1_BEFORE.tsv) · [After](R3_V1_AFTER.tsv) · [Reproducible preservation checks](../../database/tests/verify_v1_preservation.py)

## R4 readiness

R3 has no database blocker. Both V2 schemas are empty and ready for R4's dedicated fictional seed. R4 owns the canonical fixture and independent dataset reconciliation. R5 owns assessed SQL and as-of balance reporting. The trusted runtime's identity, end-user authentication and per-consumer read authorization remain application work. The V2 schema owner remains the controlled direct setup/assessment identity. Those direct privileges can bypass cross-row guards, so ordinary workflow uses the guarded procedures.

## File inventory

| Area | Added or updated deliverables |
| --- | --- |
| Database | [Two migrations](../../database/migrations/) and [test runners and cases](../../database/tests/). |
| V2 technical documentation | [Physical verification and dictionary](../database/), [local provisioning](../R3_LOCAL_PROVISIONING.md), and this implementation report. |
| Evidence | [Access](R3_ACCESS.tsv), [metadata summary](R3_METADATA_SUMMARY.tsv), [test metadata](R3_METADATA_TEST.tsv), [development metadata](R3_METADATA_DEV.tsv), actual DDL for [test](R3_SHOW_CREATE_TEST.tsv) and [development](R3_SHOW_CREATE_DEV.tsv), [persistent](R3_CONSTRAINT_TEST_RESULTS.tsv) and [disposable](R3_ISOLATED_TEST_RESULTS.tsv) checks, and V1 [before](R3_V1_BEFORE.tsv) and [after](R3_V1_AFTER.tsv) snapshots. |
| Planning | Updated the [V2 readme](../../README.md), [V2 milestone status](../MASTER_PLAN.md), [faculty traceability](../REQUIREMENTS_TRACEABILITY.md), [workspace status](../../../docs/planning/PROJECT_STATUS.md) and [decision log](../../../docs/planning/DECISION_LOG.md). |
