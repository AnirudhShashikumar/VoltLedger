# R0 Requirements reconciliation and V1 preservation

**9 December 2026.** The project owner authorized R0 and R1 and relayed the faculty's maximum of seven entities. The original notice specifies a minimum of six entities and six mapped relations. V2's exact seven meets both bounds. The official title remains **Electricity Bill Management System** and VoltLedger is the product name. Design details are proposed at [R1](R1_SEVEN_ENTITY_ARCHITECTURE.md).

## Faculty sources and submission scope

- The topic 21 row identifies inaccurate readings and calculations and untracked complaints. It requires slab billing from readings and tracking payments and complaints. The seven proposed entities cover those facts. [Topic statement](../../docs/references/problem-statement.png)
- The project requirements and rubric include working front-end CRUD and error handling in CO5 and a separate prescribed full report. The intermediate notice calls for database design, MySQL, SQL and output screenshots. R0–R9 cover the intermediate packet. Working DB-backed UI with safe errors and the complete course report remain mandatory academic work after R9 under separate authorization. [Project requirements](../../docs/references/project-requirements.png) · [Rubric](../../docs/references/assessment-rubric.png) · [Intermediate notice](../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md)
- Template physical p. 1 specifies A4, Times New Roman, 1.25-inch left and 1-inch other margins, 1.5 line spacing, Roman front matter and Arabic body pagination. Page 4 describes all five COs. Pages 18–20 and 22–26 describe the database, SQL, testing and application evidence. The 25–35 body-page rule is for the full report. V2's standalone intermediate artifact targets approximately 15–22 pages under the revised brief. The template's displayed front-matter footer numbering differs from its written instructions. Follow the written rule for R8 and retain the issue for final report confirmation. [Faculty report template](../../docs/references/dbms-report-format.pdf) · [Report blueprint](../../docs/academic/REPORT_BLUEPRINT.md)
- The 7 December 2026 deadline belongs to the prior submission. R0 used TXX as a placeholder. The R1.1/R2 brief confirmed T05, now used in the separate V2 stage. The revised cutoff and destination remain administrative inputs before any separately authorized handoff. [Intermediate notice](../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [R2 verification](evidence/R2_DIAGRAM_VERIFICATION.md)

## Preservation strategy and checks performed

Keep V1 tracked history and working files at their existing paths. Start V2 in the new top-level `v2/` namespace on the current workspace. This avoids touching the existing submission rename or requiring a branch, commit, worktree, or restore. Preserve source code, native diagrams, the DOCX, verified outputs, and the database evidence at their original locations. Only add V2 pointers and the faculty decision to shared planning Markdown. Future V2 artifacts, editable sources and evidence will use their own paths under `v2/`.

| Check on 9 December 2026 | Observed result |
| --- | --- |
| Git checkpoint | `main` and local `origin/main` both at `3afe11de0b53de1abe4868a1be81f7a677cf0346`. The index was clean at entry. `git status --porcelain=v2` showed 16 unstaged removals at the V1 TXX path and an untracked T05 folder and ZIP. |
| V1 handoff contents | A read-only comparison enumerated package paths with `git ls-tree -rz --name-only HEAD`, read their objects with `git show HEAD:<path>`, and compared SHA-256 and bytes with the corresponding folder and ZIP members via Python `zipfile`. All 16 deliverables matched across the three copies and against the recorded D9 size and SHA-256, and the ZIP CRC check passed. The T05 folder has a local `.DS_Store`. The ZIP includes that and macOS metadata outside the package tree. These files were already present and remain preserved. |
| V1 archive fingerprint | `submission-staging/T05_Electricity Bill Management System.zip` SHA-256 `267aa4763f8937bda5c520d4dc93fdbf9af63c8d1b814e1ca6b10d91f7b94bc0`. The original inventory remains the reference for the 16 deliverables. |
| Reference and construction history | Visually reviewed the three faculty PNGs and relevant report template pages, compared all four SHA-256 values with the prior status, and inspected a rendered V1 normalization PDF page as a format reference. Reviewed the D0 matrix, V1 diagram and schema records, eight query modules, and D2/D4–D9 evidence. D3 optional enhancements were deferred in the V1 intermediate package. |
| Database preservation | V1 schema, migration, fixture, SQL and D0–D9 evidence files stayed in place. R0/R1 used file reads and design checks only. The D2/D4/D9 results establish prior database state. R3 and R9 will need separate least-privilege read-only comparisons to attest to current live V1 state. |

[V1 package directory](../../submission-staging/T05_Electricity%20Bill%20Management%20System/) · [D9 inventory](../../docs/evidence/database/D9_FINAL_ARTIFACT_INVENTORY.tsv) · [D9 audit](../../docs/evidence/database/D9_FINAL_SUBMISSION_AUDIT.md) · [V1 status](../../docs/planning/PROJECT_STATUS.md)

Reserve `voltledger_v2`, `voltledger_v2_test` and `voltledger_v2_replay` with schema-scoped, localhost, non-root accounts and separate login paths. Treat `voltledger`, `voltledger_test` and `voltledger_replay` as protected. Before R3 execution, verify exact schema names and privilege scopes, fail closed on an unexpected target, and verify that V2 identities have no V1 access. Qualify or validate every migration, fixture, experiment and replay target. Collect V1 fingerprints independently with an authorized read-only connection. R3 will provide the local provisioning steps and check the effective scope of wildcard-sensitive database grants. [V1 replay setup and grant caveat](../../docs/evidence/database/D9_REPLAY_SETUP.md)

## Feature and business-rule impact

| Treatment | V2 behavior and consequence |
| --- | --- |
| Retain consumer and meter management | Register and edit contact details, register a meter and retire it. One enduring owner per meter keeps historical bills and linked complaints associated with the same consumer. DELETE remains available for a disposable, unreferenced consumer. |
| Retain monthly readings | Use one first-of-month boundary observation keyed by meter and date. The first eligible boundary is the opening baseline. Require both adjacent boundaries and protect used readings from edits or deletes. Estimation, partial-month billing and in-place meter transfers are deferred. |
| Consolidate tariff versions and slabs | Store one row per slab breakpoint in `tariff`. Group by effective month and derive upper boundaries. Apply one immutable schedule per billing month. Preserve historical applicability through guarded append-only publication. |
| Retain bills and payment ledger | Store the posted amount, dates and both reading roles. Derive consumption, slab breakdown, balance, paid status and overdue status. Accept partial or full settlement and block overpayment. Defer fixed charges and stored bill items. |
| Retain complaint lifecycle | Store the current state and terminal resolution. Use either a direct consumer or one owned bill context. Derive the consumer for bill-linked cases. Defer separate meter-only context, event history and reopen workflows. |
| Remove account and event entities | V2 omits `USER_ACCOUNT`, `ENROLLMENT_INVITATION`, `BILL_ITEM`, `COMPLAINT_EVENT` and `AUDIT_EVENT`. `TARIFF_VERSION` and `TARIFF_SLAB` give way to `TARIFF`. The intermediate submission has no authentication or account workflow. Future assessed CRUD needs only a simple protected deployment, with safe server-side operations and no additional product tables. |

## Query and artifact impact

| V1 module | Required V2 change |
| --- | --- |
| Q01 INSERT and Q02 UPDATE | Adopt the V2 required contact and address fields, default status, code and selector. Verify the inserted and updated rows in the same assessment transaction. |
| Q03 DELETE | Check meters and directly filed complaints. A linked complaint protects its consumer through the bill and meter chain. Exercise a disposable row and separately demonstrate an FK-protected delete in integrity tests. End Q01–Q03 with rollback. |
| Q04 INNER JOIN | Join the meter and consumer and both composite reading roles. Derive kWh. If displaying the effective tariff month, select one schedule date per bill before any per-slab breakdown. |
| Q05 LEFT JOIN | Aggregate payments by bill before joining. Use a fixed as-of date and derive paid amount, outstanding and overdue classification. |
| Q06 subquery | Derive consumption once per bill with the composite reading keys. Compare a selected month's rows to its scalar mean. Include an empty-month test. |
| Q07 correlated EXISTS | Filter current `OPEN` or `IN_PROGRESS` complaints. Resolve direct ownership or follow the bill-to-meter owner chain. Each qualifying consumer appears once. |
| Q08 GROUP BY and HAVING | Sum one consumption value per bill by consumer for the selected period. Include a qualifying two-meter household. |
| O01 index experiment | Compare identical payment-date aggregates and real access rows in V2. Capture actual chosen plans and remove the trial index. Use a separate reproducible measurement population if the normal fixture cannot show natural selection. |

Regenerate the unified native draw.io Chen and schema drawings, two vector PDFs, migration and guarded operations, seed and independent verifiers, eight SQL modules, optimization transcripts, 12 Workbench screenshots and checksum inventory, normalization DOCX/PDF and exact replay bundle. Replace the old data dictionary, worked normalization, output totals and report cross-references in the V2 materials. Track the revised risks and ownership in the [master plan](MASTER_PLAN.md#risks-and-decisions-to-close). [V1 query modules](../../database/queries/) · [V1 optimization](../../database/optimization/) · [V2 faculty coverage](REQUIREMENTS_TRACEABILITY.md)
