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

The two D1 PDFs are staged under `TXX`. Apply the confirmed team number at handoff. The directory layout for the full packet is shown below.

    submission-staging/
      TXX_Electricity Bill Management System/
        01_ER_Diagram.pdf
        02_Relational_Schema_Diagram.pdf
        03_Normalisation_and_Table_Descriptions.pdf
        04_VoltLedger_Complete_SQL.sql
        05_Query_Output_Screenshots/
          Q01_Insert_Consumer.png
          Q02_Update_Consumer.png
          Q03_Delete_Unused_Consumer.png
          Q04_Consumer_Bills_Meter_Tariff.png
          Q05_Outstanding_Bills.png
          Q06_Above_Average_Consumption.png
          Q07_Unresolved_Complaints.png
          Q08_High_Consumption_Report.png
          O01a_EXPLAIN_Before.png
          O01b_EXPLAIN_After.png

Use permitted PNG filenames for diagrams only if exporting approved PNGs. Record any optional O01c or X-series evidence under its separate identifier and keep Q01–Q08 ordered. Native sources, review notes, execution logs and metadata stay outside the submitted folder unless faculty requests them.

## D2 physical schema acceptance

- [x] Authenticate both schema-scoped identities, verify strict UTC sessions and observe cross-schema denials in both directions.
- [x] Execute the initial migration in isolated test, verify metadata and pass all 58 cases. Confirm test fixtures rolled back.
- [x] Apply the same migration to the confirmed empty development target. Match all 13 tables, 88 columns, 21 FK paths, keys and CHECKs to the tested metadata and confirm zero development rows.
- [x] Reconcile the dictionary and native diagram, re-export the three-page relational PDF and inspect each page. Record guarded rules for later milestones. [D2 evidence and acceptance](../database/PHYSICAL_SCHEMA_VERIFICATION.md)

## Mandatory release checks

- [x] **02 after D2** Reconcile the staged relational diagram with tested and executed MySQL metadata. The updated three-page PDF is staged and verified.
- [ ] **03:** Include the approved entity/relationship mapping, all 13 normalization assessments, candidate keys and dependencies, full worked UNF-to-3NF example, final decomposition, and one column/type/constraint/description table per relation. Include PK, FK and effective ON DELETE rules, NOT NULL, unique/conditional keys, CHECK and applicable defaults. Follow the [report blueprint](../academic/REPORT_BLUEPRINT.md) for relevant typography, captions, margins and evidence distinction. Render and inspect every page.
- [ ] **04:** Consolidate from modular source. Include authorized isolated database creation/selection, table definitions, constraints, index definitions, synthetic inserts, Q01–Q08 with verification SELECTs, and supplementary EXPLAIN. Include optional routines, triggers and COMMIT/ROLLBACK demonstrations only if verified. Mark any larger optimizer fixture experiment as opt-in for the isolated proof environment.
- [ ] **04 clean run:** Verify an empty approved target before running. Use a schema-scoped authorized account and a client configured to stop on errors. Capture actual results of the exact final script hash. Confirm the chosen target, table count, main-table seed counts, reconciled bills and payments, Q01–Q08, and expected selected-index evidence. Intentional error probes execute in a separate controlled pass. Exclude credentials, machine-specific paths, unrelated destructive commands and unsafe defaults.
- [ ] **05:** Verify all eight genuine Workbench images against the final SQL and capture manifest. Check numbered filenames, dates, filters, no stale screenshots, real DML verification, legible grids, and O01a–O01b selected-index proof.
- [ ] **Handoff:** Confirm faculty's exact cutoff/timezone, real team number, official Drive folder and access. Validate the local package filenames and open all files. Only upload with authorization and retain the actual receipt or Drive verification if uploaded.

## Optional material

- [ ] If time allows, independently run and review the progressive slab procedure, immutable-payment trigger and controlled COMMIT/ROLLBACK examples. Stage actual X-series evidence only for completed work.
- [ ] If useful, retain O01c EXPLAIN ANALYZE with observed rows and timing for the read-only test.
- [ ] If optional work is deferred, record the omission while preserving the mandatory package and clean-run proof.
