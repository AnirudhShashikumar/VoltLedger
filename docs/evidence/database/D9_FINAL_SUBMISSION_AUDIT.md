# D9 intermediate submission audit

**6 December 2026. D9 passed. The intermediate database package is technically ready for submission.** The staged SQL completed the clean replay, and all five package entries passed the release audit. The team number, official Drive location and exact deadline remain administrative handoff items. [Submission folder](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/) · [Artifact inventory](D9_FINAL_ARTIFACT_INVENTORY.tsv)

## Consolidated SQL and supported execution

`04_VoltLedger_Complete_SQL.sql` is 96,849 bytes in UTF-8, with eight numbered sections. Its SHA-256 is `e32ed642da2670ace29064cbc8cd0d523ac352eead0b87817b3020ca78e394c3`. It contains the exact D2 migration, D4 seed, D4 SQL reconciliation and eight D5 modules. O01 retains the fixed query and changes only the CREATE and DROP index targets from a qualified test table to the selected schema's `payments` table. No trial index is declared in the baseline schema. [Consolidated SQL](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/04_VoltLedger_Complete_SQL.sql)

Start a fresh MySQL 8.4 connection with a non-root account scoped to an empty evaluation schema. Grant SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX and REFERENCES in that schema. D9 reserves `voltledger_replay` and `voltledger_replay@localhost`. Use a new connection for the whole script. It sets UTF-8, UTC, strict SQL mode, ONLY_FULL_GROUP_BY, and enabled FK and uniqueness checks for the session. The nonmutating preflight rejected `voltledger_test` with error 3141 after displaying the reason. The script fails fast on a missing, protected or nonempty target.

For Workbench, select the empty default schema, open artifact 04, enable **Run → Stop on Error** and run the entire script in one session. For the local D9 CLI connection, run this command from the repository root. Preserve the exit status and output.

```sh
mysql --login-path=voltledger-d9-replay --database=voltledger_replay \
  --default-character-set=utf8mb4 --batch --raw --skip-force --skip-reconnect \
  < 'submission-staging/TXX_Electricity Bill Management System/04_VoltLedger_Complete_SQL.sql' \
  > replay.stdout.tsv 2> replay.stderr.txt
```

On an error, stop and inspect the disposable schema before any retry. MySQL index and table DDL commits implicitly. The script has a fresh-schema contract, loads the seed in a transaction, rolls back Q01–Q03 and drops the O01 index before the final checks. The staged file contains all SQL needed for execution. The independent D2 and D4 checks were run after the script completed.

## Actual clean replay

The configured `voltledger-d9-replay` login authenticated as `voltledger_replay@localhost` to `voltledger_replay` on MySQL 8.4.13 over the local socket. The account had global `USAGE` and a schema-level `ALL PRIVILEGES` grant for `voltledger_replay`. With `partial_revokes=OFF`, the unescaped underscore in the stored grant is a pattern. The account saw only `voltledger_replay` among current application schemas and had no active roles. The replay schema had zero tables, views, routines and scheduled events before execution. The launcher verified the staged file hash immediately before streaming it to the fail-fast MySQL client. The process exited **0**, stderr contained **0 bytes**, and the last SQL result was `final_verification = PASS`. [Replay setup](D9_REPLAY_SETUP.md) · [Actual MySQL transcript](D9_REPLAY_EXECUTION.tsv)

| Check | Observed result |
| --- | --- |
| Structure | 13 InnoDB tables, 88 columns, 30 unconditional candidate keys (13 PKs and 17 AKs), 21 FKs with restrictive NO ACTION, 21 enforced CHECKs and eight scoped unique indexes. The replay metadata matched D2 byte for byte, including column collations, index expressions and FK actions. |
| Identity and enrollment | `consumers` 18, `user_accounts` 17, `enrollment_invitations` 18. |
| Meters and tariffs | `meters` 18, `meter_readings` 54, `tariff_versions` 2, `tariff_slabs` 8. The tariff tables are configuration. The two versions and eight bands cover both billed months. |
| Ledger | `bills` 36, `bill_items` 118, `payments` 32. INR 43,319.96 billed, INR 21,387.54 paid and INR 21,932.42 outstanding. |
| Service and audit | `complaints` 18, `complaint_events` 49, `audit_events` 144. |
| Fixture | 532 rows and 13 content fingerprints matched D4. The combined SHA-256 was `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. The approved independent D4 verifier ran all 759 assertions across 33 groups with zero violations. |
| Cleanup | Zero `CV-D5-CRUD` records, zero trial index entries, FK checks enabled, strict SQL mode and ONLY_FULL_GROUP_BY active. Final ledger totals matched D4. |

The replay and D2 metadata SHA-256 is `a1ad1487feeb805ef2451739486091c07257374b01f4982ed823f4e5b1e1a2ed`. [D2 metadata](D2_SCHEMA_METADATA.tsv) · [Replay fingerprints and all integrity checks](D9_REPLAY_FIXTURE.tsv)

### Assessed query comparison

| Query | Actual result |
| --- | --- |
| Q01 | One row inserted with the ACTIVE default. The fresh target assigned ID 19. |
| Q02 | One phone number updated for ID 19. Both values matched D5. |
| Q03 | Four zero dependency counts, one eligible deletion and zero remaining demo rows. The transaction rolled back. |
| Q04 | 36 billing rows. |
| Q05 | 20 outstanding bills. |
| Q06 | Seven qualifying November bills. The cohort average was 250.125 kWh. |
| Q07 | Eight consumers with unresolved complaints. |
| Q08 | Five consumers with qualifying November usage, including the 340.000 kWh two-meter result. |

All result values and ordering matched D5. The comparison allowed the auto-generated demo ID to differ while confirming Q01 and Q02 used the same replay ID. [D5 reference grids](D5_TEST_RUN_1.tsv) · [Replay grids](D9_REPLAY_EXECUTION.tsv)

### O01 optimization

| Phase | Access type | Selected key | Estimated rows | Actual access rows | Payments | INR collected |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Before | `ALL` | `NULL` | 32 | 32 | 2 | 931.04 |
| After | `range` | `ix_payments_posted_at` | 2 | 2 | 2 | 931.04 |

The same half-open UTC interval represented 20 November 2026 in Asia/Kolkata in both phases. MySQL selected the index naturally, and the access iterator emitted 93.75% fewer rows. The comparison returned `MATCH`, and the script dropped the index before the final checks. The row reduction describes this fixture and query. [Replay plans](D9_REPLAY_EXECUTION.tsv) · [D6 original experiment](D6_OPTIMIZATION_RESULTS.md)

## Faculty compliance matrix

For artifact 03, this table uses the report's printed page numbers. Artifacts 01 and 02 use physical PDF pages. The SQL uses its numbered section headings.

| Item | Staged location | Audit finding |
| --- | --- | --- |
| A1 Entities, attributes and primary keys | 01 pp. 2–4, 03 §§2.1–2.2 pp. 2–3 and §3.4 p. 7 | 13 named types, conceptual identifiers, attributes and physical PK markings. |
| A2 Relationships, cardinality and participation | 01 p. 1, 03 §§2.3–2.4 pp. 4–5 | 22 named links with endpoint bounds and identifying relationships. |
| A3 ER diagram drawn in an approved tool | 01 pp. 1–4 | Native draw.io source and verified four-page export. |
| A4 Mapping to at least six relations | 02 pp. 1–3, 03 §3 pp. 6–7 | Complete mapping to 13 relations and 88 physical columns. |
| A5 3NF and worked example | 03 §§4–6 pp. 8–14 | One full billing example through UNF, 1NF, 2NF and 3NF, and all 13 relation proofs. |
| A6 FK-to-PK diagram | 02 pp. 1–3, 03 §8.3 p. 24 | 21 physical arrows with exact child and parent targets. |
| A7 Keys and constraints | 03 §§7–8 pp. 15–25, 04 §03 | Physical constraints and defaults with effective FK actions and guarded operation boundaries. |
| A8 Table descriptions | 03 §7 pp. 15–22 | Tables 7.1–7.13 describe every column and its type and constraints. |
| B1 MySQL implementation | 04 §§02–03 and §08 | Exact staged DDL executed on the empty replay schema and matched all D2 metadata. |
| B2 Meaningful sample data | 04 §§04–05 | Replay preserved 532 approved rows and every D4 fingerprint. Each main relation has at least 15 records. |
| B3 Six to eight assessed outputs | 04 §06 and 05 Q01–Q08 | Eight queries executed, matched D5 grids and correspond to the authentic staged Workbench images. |
| B4 INSERT, UPDATE and DELETE | 04 §06 Q01–Q03 and 05 Q01–Q03 | Safe disposable profile in one rollback sequence, including immediate affected-row verification. |
| B5 At least two JOIN queries | 04 §06 Q04–Q05 and 05 Q04–Q05 | Multi-table INNER JOIN and LEFT JOIN with pre-aggregated payments. |
| B6 At least two subqueries | 04 §06 Q06–Q07 and 05 Q06–Q07 | Scalar AVG and correlated EXISTS. |
| B7 GROUP BY and HAVING | 04 §06 Q08 and 05 Q08 | November usage aggregates with a consumer-level threshold. |
| B8 Index optimization | 04 §07 and 05 O01_01–O01_04 | D9 reproduced D6 and D7 index selection and result parity. Both actual row counts are in the replay transcript. |
| B9 Optional advanced SQL | Faculty notice B9 | Optional work remains deferred. The mandatory D5 rollback sequence is included. |

[D8 page crosswalk](D8_DOCUMENT_VERIFICATION.md) · [D2 metadata](D2_SCHEMA_METADATA.tsv) · [D4 fixture evidence](D4_SEED_VERIFICATION.md) · [D5 assessed grids](D5_TEST_RUN_1.tsv) · [D6 execution](D6_OPTIMIZATION_RESULTS.md) · [D7 screenshot evidence](D7_SCREENSHOT_CAPTURE_RESULTS.md)

## Preservation and handoff

Before and after replay, read-only checks of `voltledger` and `voltledger_test` matched the original D2 metadata and all 13 D4 fingerprints. Both retained 532 rows, the original financial totals, zero `CV-D5-CRUD` records and zero O01 index entries. The three staged PDFs retained 4, 3 and 29 pages and their approved checksums. Their text extracted, the diagrams were reopened for visual review, and all 12 2940 × 1846 PNGs matched D7. Finder metadata was moved out of the package. The 16 staged artifacts, the original faculty reference fingerprints and `git diff --check` all passed. [Artifact inventory](D9_FINAL_ARTIFACT_INVENTORY.tsv)

The tariff, identity and ledger records are synthetic. The schema enforces the approved row and referential constraints. Operations that depend on authorization, chronology, tariff publication and cross-row balances remain separately guarded requirements. The measured optimization is specific to the demonstration query and fixture.

1. Confirm the actual team number, the exact deadline and timezone for Monday, 7 December 2026, and the official Google Drive location and access.
2. Rename `TXX` to the confirmed team number. Check that the folder still contains precisely artifacts 01–05 and reopen them from the submission copy.
3. Upload through the authorized handoff. Verify the uploaded listing and retain the receipt or equivalent Drive confirmation.
