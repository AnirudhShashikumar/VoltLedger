# VoltLedger V2 correction draft

**13 December 2026 • Team T05 • Batch 2 • Electricity Bill Management System**

The editable report and its PDF are ready for faculty corrections. The database chapters use the certified seven-table implementation. The report distinguishes the verified M7.1 scaffold from subsequent application source and unverified portal behaviour. Personal fields, approval, the final application demonstration and the remaining screenshots are outstanding. The files have not been submitted or distributed.

## Outputs

| File in v2/report/output | Bytes | SHA-256 |
|---|---:|---|
| [DOCX](../output/VoltLedger_DBMS_Mini_Project_Report_Correction_Draft.docx) | 11,461,713 | `dc8087c1c210fd1f6be21c6ace61c2b5be24ffa2d549ce95e06aac0fb0180b5e` |
| [PDF](../output/VoltLedger_DBMS_Mini_Project_Report_Correction_Draft.pdf) | 11,055,035 | `44c10295405aa9ef249e165f2495d1bcb6526d08f50d4b84afa0ff9793de5669` |

There are 11 front pages including the cover, 31 chapter pages, one reference page and three departmental pages. The PDF has **46 pages**, of which **35** count when all end matter is included. The abstract has 271 words in three paragraphs, excluding keywords. The report lists 19 figures, 14 body tables and eight IEEE references.

| Chapter | Printed pages | Principal material |
|---|---|---|
| 1 Introduction | 1–2 | Topic 21, motivation, objectives, scope and SDG 9 |
| 2 Requirement Specification | 3–4 | Functional and quality requirements, host and pinned software |
| 3 System Analysis and Design | 5–6 | Architecture, administrator and consumer modules, Level 0 DFD |
| 4 Database Design | 7–14 | R2 diagrams, 3NF, 42-column dictionary and worked September charge |
| 5 Implementation | 15–27 | Seven CREATE TABLE statements, Q01–Q08, O01, portal mapping and routines |
| 6 Testing | 28–29 | Three tables with database cases, build, unit and browser results |
| 7 Results and Snapshots | 30 | Synthetic reconciliation, genuine scaffold and reserved capture groups |
| 8 Conclusion and Future Enhancements | 31 | Demonstrated results, remaining requirements and future work |

The assessed set covers Q01 INSERT, Q02 UPDATE, Q03 guarded DELETE and rollback, Q04 inner joins, Q05 preaggregated left join, Q06 scalar AVG, Q07 correlated EXISTS and Q08 GROUP BY with HAVING. O01 separately changed access from 54 rows to one with INR 3,024.83 unchanged. The full fixture at the close of 9 December 2026 in Asia/Kolkata totals 14,990.128 kWh, INR 71,812.43 billed, INR 44,104.63 paid and INR 27,707.80 outstanding, with 61.4164% collected. These are synthetic data.

The six diagrams comprise four new vector designs and two approved R2 drawings. The 13 screenshots comprise twelve R7 Workbench results and the M7.1 Playwright capture. [Source manifest and per-figure inventory](REPORT_SOURCE_MANIFEST.md) · [Full-size Chen](../assets/01_ER_Diagram.pdf) · [Full-size schema](../assets/02_Relational_Schema_Diagram.pdf)

## Review and open items

The [departmental matrix](REPORT_CHECKLIST_AUDIT.md) expands the checklist into 61 traceable checks. There are 46 complete, six pending manual details, six pending application implementation, two pending faculty correction and one optional trigger item that does not apply. The two correction entries concern registration equivalence and the missing stored-table view. The count is a documentation audit, not a mark.

- **CO1, 2 marks available.** Problem and requirements documented. Confirm the roster and faculty details.
- **CO2, 2 marks available.** Certified Chen notation and key map included. Use the full-size exports in the viva.
- **CO3, 2 marks available.** SQL, authenticated historical results, optimisation, repeat safety and boundary checks included.
- **CO4, 2 marks available.** Worked decomposition, 3NF reasoning and all schema definitions included.
- **CO5, 2 marks available.** The last completed application evidence is M7.1. Later source includes invitation activation, sign-in, role dashboards, connection pools and consumer forms. The 40 unit passes and three Playwright passes predate this work. Live database-backed CRUD, role and ownership tests, error feedback and final captures remain open.

[Personal details](REPORT_PERSONAL_DETAILS_CHECKLIST.md) lists every manual field and how to remove the fourth student consistently. Leave the two assessment pages to faculty. The certificate wording is prescribed. The separate unsigned notice remains until faculty confirms approval. [Capture manifest](REPORT_PENDING_APPLICATION_EVIDENCE.md) covers registration or activation, dashboards, CRUD, dependency refusal, errors, searches, reports and Workbench tables.

[Render verification](REPORT_RENDER_VERIFICATION.md) records the page inspections, checks and limits. Times New Roman is embedded, headings use 16/14/12 pt, prose uses justified 12 pt at 1.5 spacing and A4 binding margins are preserved. Tables and SQL use compact secondary formatting following the template. No current page-count overrun. Additional images may require reflow or an approved supplement. Word desktop pagination and a hard-copy proof remain unchecked. The R2 labels are small at A4 scale.

## Preservation

Work stayed in v2/report. The three supplied references matched their originals. The archived V2 folder passed all 16 R9 checksums. This task did not connect to MySQL, change privileges, alter a database, run the application, edit either submission, stage changes, commit, push or deploy. Git showed existing and concurrent application work outside the report at entry and during review. Those changes were left alone. These checks do not certify the concurrent session’s actions or a current live database fingerprint.

## Rebuild and corrections

1. Preserve a private copy of the reviewed pair before rebuilding. The scripts replace the two correction filenames. Keep a separate private copy for personal fields, signatures and photos. A rebuild does not import manual edits from Word.
2. Work from the repository root. Use the original Mac’s Times New Roman files and the bundled runtime. The tested versions are Python 3.12.14, python-docx 1.2.0, lxml 6.1.1, pdfplumber 0.11.9, pypdfium2 5.13.0, Pillow 13.0.0, ReportLab 4.4.9 and LibreOfficeDev 26.8.0.0.alpha0. No dependency installation or database access is required here.
3. Apply approved narrative corrections in [report.py](../scripts/report.py). For a design correction edit [art.py](../scripts/art.py). Preserve the separately copied A3 originals and certified evidence. For roster-only work use the private Word copy after regeneration.
4. For a later application release, read the new completion report, test results and actual code together. Replace speculative statements only after the workflow is observed. Put approved, unaltered new captures under assets/application. Follow the [capture plan](REPORT_PENDING_APPLICATION_EVIDENCE.md). In the Chapter 7 block add a textual reference, then use `figure('7.2','Sign-in page','application/03-login')` with the correct sequential number and filename stem. Use `page()` at each deliberate new page. Remove obsolete placeholder prose, update Table 5.1 and the test tables, and revise the abstract and conclusion. Retain the historical smoke PNG as evidence even if no longer published.
5. The builder uses explicit page groups, native PAGE fields and generated editable contents and exhibit lists. It stops on a page-map discrepancy in the verification step. Rebalance text and exhibits before changing the expected checks. For a revised edition update the front count, expected page ranges, reference order, dictionary offsets and reviewed image set in [verify.py](../scripts/verify.py) to match the actual approved layout. Keep 25–35 pages after the front matter unless faculty grants a change. Do not suppress a failing check.
6. Run the following from the repository root.

```sh
cd v2/report
runtime="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
export PYTHON="$runtime/python/bin/python3"
export PATH="$runtime/bin/override:$PATH"
sh scripts/render.sh
```

7. Inspect each generated build/pN.png, particularly the certificate, tables, code, dense diagrams and any new screenshots. The script also produces build/map.json, pages.txt, parts.json and hashes.txt. Check Roman and Arabic labels against the rendered document. Repeat the build after corrections. Do not rely on a previous render or page count.
8. Update the evidence hashes, test provenance, audit rows, render record and this document for the new edition. File metadata can change hashes on regeneration. For manual Word corrections use Save As, replace the rules, refresh page fields, edit the three navigation tables if the document reflows, export to a separate PDF and repeat the visual and page-number audit before printing. Keep the faculty approval and marks workflow separate.
