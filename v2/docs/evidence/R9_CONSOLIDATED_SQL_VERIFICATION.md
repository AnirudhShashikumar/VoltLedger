# R9 consolidated SQL verification

**11 December 2026, Asia/Kolkata. R9 complete.** The exact staged SQL passed a clean MySQL 8.4.13 replay on `voltledger_v2_replay` as `voltledger_v2_replay@localhost`. The final package passed the 16-file and ZIP extraction audits. [Replay provisioning](../R9_REPLAY_PROVISIONING.md) · [Final release report](V2_FINAL_SUBMISSION_REPORT.md)

## Staged SQL

The staged `04_Complete_SQL_Script.sql` is **78,229 bytes** with SHA-256 `d430e7c6b97d545303ac26203ebee365dee722d6ebc49556533a0060a5a74376`. The builder preserves the R3 table and procedure definitions, the R4 fixture body and read-only audit, and all eight R5 modules verbatim. It replaces release-specific schema restrictions in the original launch guards with checks against the evaluator's selected schema. O01 retains the R6 date predicate and aggregate, refreshes statistics, shows both optimizer plans, compares the result and removes the experimental index. [Staged SQL](../../submission-staging/T05_Electricity%20Bill%20Management%20System/04_Complete_SQL_Script.sql) · [Reproducible builder](../../database/verification/build_r9_submission.py)

The source comparison found exactly seven table definitions, seven approved procedures and one execution of each assessed query. The SQL contains no private paths, credentials, explicit routine definers or resets. It requires MySQL 8.4, a non-root connection with statement error handling enabled, and a new schema with `utf8mb4_0900_ai_ci`. The nonwriting guard prefix returned `Selected schema is not empty` and MySQL error 3141 on the occupied V2 test target. This was a prefix-only check. The exact-file repeat-execution test is reserved for the dedicated replay environment.

## Before-replay observations

- All three V1 live databases matched their D9 inventories and fingerprints. All 16 V1 submission artifacts and the original ZIP matched the approved baseline.
- Both existing V2 schemas matched the R3 catalog and R4 canonical fingerprints. The test-owner CLI path authenticated successfully, and the restored owner read all 111 metadata rows, including stored procedure body hashes. The complete test catalog SHA-256 is `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22`.
- The three approved PDF hashes and all 12 R7 PNG hashes matched. All PDFs opened with searchable text and each PNG passed its format validation.
- The original intermediate notice requires a team folder and the five submission items. The student names, USNs and guide name appear in the separate full report template. The original intermediate instructions leave those fields outside the normalization deliverable's stated requirements. [Intermediate faculty notice](../../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [Full report template](../../../docs/references/dbms-report-format.pdf)

## Exact replay and isolation

After the administrator provisioned the fresh replay account, its only direct grants were global `USAGE` and the nine required privileges on the exact schema with escaped underscores. `CURRENT_ROLE()` returned `NONE`. The account received 1044 on attempted schema selection for all five protected databases. The replay target had zero tables, views and routines. No scheduled events or triggers were visible. The exact staged file was hashed immediately before it was streamed to the CLI without force-continue or reconnection.

| Check | Actual result |
| --- | --- |
| Execution window | 00:12:44.451–00:12:44.553, Asia/Kolkata |
| Initial replay | Exit **0**, stderr **0 bytes**, final SQL result `PASS` |
| Diagnostics | **0 SQL errors, 0 warnings**, two informational MySQL code 1003 notes showing rewritten EXPLAIN statements |
| Catalog | All **111 rows** matched R3 byte for byte, SHA-256 `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22` |
| Full table definitions | Matched R3 after normalizing populated `AUTO_INCREMENT` counters. All seven routine definitions and creation SQL modes matched. Local routine definers are the replay account. |
| Fixture | **300 rows**, all seven table fingerprints matched. Combined SHA-256 `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`. |
| Independent integrity | **126** freshly executed checks with **0 violations**, including a new Python Decimal comparison of **72 bills** and **288 slab calculations** against the SQL outputs. The 72 tariff selections before and after the January schedule append matched. |
| Assessed portfolio | All eight queries executed. Three mutations affected one row each, and the five analytical result grids matched R5 across all **135 rows**. Seven additional CRUD and control grid rows matched the replay oracle. |
| Optimization | `ALL` with 54 actual rows, then `range` with one actual row using the trial index. Both returned receipt `VL-R4-R021` and **INR 3,024.83**. |
| Final cleanup | No trial index entries and no reserved demo row. Original catalog retained 17 indexes, of which 13 are unique. |
| Exact repeat on occupied replay | Exit **1**, expected guard error **3141** at line 46 after `Selected schema is not empty`. Every canonical row, all metadata, table definitions and sequence counters matched before and after. |

The captured CLI output shows both executions, the actual optimizer plans and the final status. Live follow-up verification used the approved R3 catalog and R4 snapshot and Decimal checks. Query comparisons reused the R5 independent grid oracle and checked the staged result values and ordering against the retained R5 execution. The restoration check used only the dedicated replay schema. [Execution transcript](R9_REPLAY_EXECUTION.txt) · [Catalog](R9_REPLAY_METADATA.tsv) · [Fixture fingerprints](R9_REPLAY_FINGERPRINTS.tsv) · [Assertions](R9_REPLAY_ASSERTIONS.tsv) · [Query comparison](R9_REPLAY_QUERY_COMPARISON.tsv) · [Optimization evidence](R9_REPLAY_O01.tsv)

## Reproducibility

The builder is an internal convenience for inspecting how the standalone SQL is assembled. Rebuild to a scratch filename and compare it with artifact 04.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 v2/database/verification/build_r9_submission.py /tmp/voltledger-r9-rebuild.sql
cmp /tmp/voltledger-r9-rebuild.sql 'v2/submission-staging/T05_Electricity Bill Management System/04_Complete_SQL_Script.sql'
```

For a clean evaluation, connect a scoped non-root account to a new selected schema. Workbench uses **Run → Stop on Error** for the whole script. A CLI replay can use the following command with the evaluator's own account and empty schema.

```sh
mysql --user=your_user --password --database=academic_billing \
  --default-character-set=utf8mb4 --batch --raw --show-warnings \
  --skip-force --skip-reconnect < 04_Complete_SQL_Script.sql
```

The script has a fresh-schema contract. MySQL DDL commits implicitly, the fixture commits separately and the demonstration transaction rolls back. If an unexpected execution error interrupts the script, inspect the partially initialized target before using another authorized empty schema.
