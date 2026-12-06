# Intermediate submission checklist

This is the database-design and SQL packet due **Monday, 7 December 2026**. The exact time, team number and Google Drive link are pending. Use the [source notice](../references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) for required formats and the [deadline plan](DEADLINE_SUBMISSION_PLAN.md) for execution gates. No upload has been performed.

## D0 acceptance

- [x] Preserve the supplied announcement verbatim and record the due date and three unknown administrative details.
- [x] Inventory M0–M3 source, schema, diagram, normalization, test and environment evidence.
- [x] Map D0–D9 to the original roadmap and reconcile each faculty requirement, including optional work.
- [x] Define eight assessed queries, seed targets, real Workbench and EXPLAIN evidence, packaging and fallback.
- [x] Keep D1–D9 pending authorization/execution and preserve existing sources and milestone records.

## D1 diagram acceptance

- [x] Open both native sources in draw.io Desktop and verify that its XML export retains the individual shapes, labels and connectors. [Chen source](../database/diagrams/drawio/VoltLedger_Chen_ER.drawio) · [relational source](../database/diagrams/drawio/VoltLedger_Relational_Schema.drawio)
- [x] Check all 13 Chen entity types, 78 attributes, 22 relationships and 44 endpoints against M2. Verify the four weak identifiers, both bill-reading roles and the recursive meter roles.
- [x] Check all 13 logical relations, 88 columns and 21 FK-to-PK endpoints against M3. Verify composite primary keys, alternate keys and optional paths.
- [x] Export and visually inspect all seven PDF pages, including notation, labels, arrow endpoints and margins. [01 ER diagram](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) · [02 relational schema](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf)
- [x] Match original reference, evidence and diagram fingerprints and run `git diff --check`.

## Local staging directory

All five submission entries are staged and verified under `TXX`. Apply the confirmed team number at handoff.

    submission-staging/
      TXX_Electricity Bill Management System/
        01_ER_Diagram.pdf
        02_Relational_Schema_Diagram.pdf
        03_Normalisation_and_Table_Descriptions.pdf
        04_VoltLedger_Complete_SQL.sql
        05_Query_Output_Screenshots/
          Q01_INSERT.png
          Q02_UPDATE.png
          Q03_DELETE.png
          Q04_JOIN_BILLING.png
          Q05_JOIN_OUTSTANDING.png
          Q06_SUBQUERY_CONSUMPTION.png
          Q07_SUBQUERY_COMPLAINTS.png
          Q08_GROUP_BY_HAVING.png
          O01_01_EXPLAIN_BEFORE.png
          O01_02_CREATE_INDEX.png
          O01_03_EXPLAIN_AFTER.png
          O01_04_RESULT_COMPARISON.png

Use permitted PNG filenames for diagrams only if exporting approved PNGs. Record any optional X-series evidence under its separate identifier and keep Q01–Q08 ordered. Native sources, review notes, execution logs and metadata stay outside the submitted folder unless faculty requests them.

## D2 physical schema acceptance

- [x] Authenticate both schema-scoped identities, verify strict UTC sessions and observe cross-schema denials in both directions.
- [x] Execute the initial migration in isolated test, verify metadata and pass all 58 cases. Confirm test fixtures rolled back.
- [x] Apply the same migration to the confirmed empty development target. Match all 13 tables, 88 columns, 21 FK paths, keys and CHECKs to the tested metadata and confirm zero development rows.
- [x] Reconcile the dictionary and native diagram, re-export the three-page relational PDF and inspect each page. Record guarded rules for later milestones. [D2 evidence and acceptance](../database/PHYSICAL_SCHEMA_VERIFICATION.md)

## Mandatory release checks

- [x] **02 after D2** Reconcile the staged relational diagram with tested and executed MySQL metadata. The updated three-page PDF is staged and verified.
- [x] **03** Staged the 29-page normalization and table descriptions PDF. Verified the full worked UNF-to-3NF example, all 13 proofs and dictionary tables, 88 columns and the implemented constraints. [D8 verification and page crosswalk](../evidence/database/D8_DOCUMENT_VERIFICATION.md)
- [x] **04 assembly** Staged the eight-section SQL from the approved migration, fixture and eight assessed queries. Verified the empty-schema contract, protected-target rejection and O01 cleanup statement. [D9 SQL audit](../evidence/database/D9_FINAL_SUBMISSION_AUDIT.md)
- [x] **04 clean run** Ran the exact file as the non-root replay account in an empty target with stop-on-error. Exit 0, empty stderr and final PASS. Verified D2 schema, all D4 fingerprints, financial totals, Q01–Q08 and O01 plans and cleanup. [Replay output](../evidence/database/D9_REPLAY_EXECUTION.tsv)
- [x] **05** Verified eight assessed query images and four O01 Workbench images against the SQL and capture manifest. Checked filenames, dates, filters, mutation results, legible grids and the selected key. [Screenshot inventory](../evidence/database/D7_SCREENSHOT_INVENTORY.tsv)
- [ ] **Handoff:** Confirm faculty's exact cutoff/timezone, real team number, official Drive folder and access. Validate the local package filenames and open all files. Only upload with authorization and retain the actual receipt or Drive verification if uploaded.

## D4 sample data acceptance

- [x] Load the exact portable SQL first in isolated test, verify rollback and confirm the repeat-load guard. Load the same SQL in the empty development target.
- [x] Verify 532 rows and matching fingerprints across all 13 relations. Record zero integrity violations and independently reconcile all 36 bills and 118 line items.
- [x] Verify sample-data minimums in the main relations and record the reason for the smaller tariff configuration tables.
- [x] Record Q01–Q08 fixture coverage and reserve the absent `CV-D5-CRUD` reference. [D4 verification evidence](../evidence/database/D4_SEED_VERIFICATION.md)

## D5 assessed query acceptance

- [x] Implement eight canonical SQL modules and one verified portable bundle.
- [x] Execute two runs per schema, verify one affected row per mutation and reconcile Q04–Q08 independently.
- [x] Check the ledger controls, 532 original rows, all 13 fingerprints and the absent disposable reference after each rollback. Record the legitimate counter advancement.
- [x] Record real CLI outputs, viva explanations and all eight D7 screenshot names. [D5 evidence](../evidence/database/D5_QUERY_EXECUTION_RESULTS.md) · [D7 manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md)

## D6 index comparison acceptance

- [x] Capture actual baseline and indexed plans on identical data, query text and UTC bounds. Verify natural `range` selection and equal financial results.
- [x] Record estimated and actual iterator rows, nine-run medians and timing limits. Preserve all three EXPLAIN formats.
- [x] Remove the test-only index. Confirm both schemas match the D2 constraints and D4 fixture and reserve four O01 captures. [D6 execution evidence](../evidence/database/D6_OPTIMIZATION_RESULTS.md)

## D7 Workbench screenshot acceptance

- [x] Run the eight canonical query blocks and capture native Workbench output with a non-root connection to `voltledger_test`. Verify the CRUD rollback and zero demo rows.
- [x] Stage the four O01 images with matching date bounds, selected-key proof, estimated rows of 32 and 2, and two payments totaling INR 931.04 in each phase.
- [x] Inspect all 12 staged PNGs and match filenames and SHA-256 values. Verify both live schemas against D2 and D4 after cleanup and recheck the faculty reference fingerprints. [D7 verification results](../evidence/database/D7_SCREENSHOT_CAPTURE_RESULTS.md)

## D8 academic document acceptance

- [x] Export the faculty PDF and retain the editable DOCX in academic documentation. Inspect every page and verify text extraction, contents and embedded fonts.
- [x] Reconcile entity relationships, keys, 3NF proofs and the complete dictionary to D2. Map A1–A8 to actual pages across the three staged PDFs.
- [x] Verify the original faculty references, both diagrams, 12 staged screenshot hashes and live D2 and D4 evidence. [D8 verification](../evidence/database/D8_DOCUMENT_VERIFICATION.md)

## D9 release acceptance

- [x] Verify the exact package layout, 16 artifact checksums, three approved PDF page counts and all 12 D7 PNG dimensions. [Final artifact inventory](../evidence/database/D9_FINAL_ARTIFACT_INVENTORY.tsv)
- [x] Verify original faculty references and the live read-only D2 and D4 baselines in both original databases.
- [x] Executed the exact staged file as the non-root replay identity. D2 metadata, 13 D4 fingerprints, 759 integrity assertions, eight D5 grids, O01 actual plans and cleanup all passed. [Replay integrity evidence](../evidence/database/D9_REPLAY_FIXTURE.tsv)
- [x] Record the A1–A8 and B1–B9 requirements, actual replay outputs and administrative handoff. [D9 audit](../evidence/database/D9_FINAL_SUBMISSION_AUDIT.md)

## Optional material

- [ ] If time allows, independently run and review the progressive slab procedure, immutable-payment trigger and controlled COMMIT/ROLLBACK examples. Stage actual X-series evidence only for completed work.
- [ ] If optional work is deferred, record the omission while preserving the mandatory package and clean-run proof.
