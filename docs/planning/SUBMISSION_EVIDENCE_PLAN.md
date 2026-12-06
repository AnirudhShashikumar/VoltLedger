# Intermediate submission evidence plan

The original environment image documents a prior connection. D7 added 12 verified Workbench captures, with an internal provenance record and screenshot inventory. Store untouched raw captures separately from exported copies when cropping or redaction is required. [Environment verification](../evidence/environment/mysql-workbench-verification.png) · [D7 capture results](../evidence/database/D7_SCREENSHOT_CAPTURE_RESULTS.md)

## Evidence inventory

| Stage | Required proof and capture method | Planned location and acceptance |
| --- | --- | --- |
| D1 | Native draw.io opening/editability and complete export. Capture the editor page inventory and sample selected editable node, attribute/connector and column-level arrow. | Retain native source, raw snapshots and export hashes internally. Review each page of the two faculty exports with complete approved counts. |
| D2 | Server/schema target, table definitions, database engine, null/default and FK metadata, functional indexes and checks; isolated failed and successful probes. | docs/evidence/sql/deadline/. Keep no passwords, tokens, private account data or unrelated schemas. Compare to 13 tables, 88 planned columns and 21 FK paths, updating approved deviations explicitly. |
| D3 | If included, actual billing-procedure result, trigger rejection, committed row and rolled-back state with a fresh read. | X01–X04 separately numbered. Expected failures run in an isolated pass. |
| D4 | Real row counts, seed revision, approved tariff/month spans, independent arithmetic reconciliation, and checks for duplicate readings, bills, tokens, invalid links and unjustified orphan rows. | Save counts and observed fixture checks internally. Show sample history, zero/fractional consumption, due-date distinctions and different complaint states. |
| D5/D7 | Canonical Q01–Q08 statements and eight genuine Workbench outputs with query ID and readable grid headers. For Q01–Q03 show Action Output and verification SELECT where possible, including absence count for DELETE. | Follow the [D7 capture manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md) for exact filenames and expected results. Match the target and query text to the verified evidence. |
| D6 | O01 before and after plans, executed index DDL, selected-key evidence and comparable results. | Preserve all three EXPLAIN formats, actual iterator rows and timing limits. [D6 evidence](../evidence/database/D6_OPTIMIZATION_RESULTS.md) |
| D8/D9 | Rendered PDF page checks, exact SQL hash, stopped-on-error replay log, row and arithmetic reconciliation and staged file inventory. | Keep local review evidence separately from the upload folder. Any changed assessed statement or fixture invalidates its old screenshot until replayed and recaptured. |

## D6 meaningful index experiment

1. Run the fixed O01 collections report for 20 November Asia/Kolkata using the original 32 payments in `voltledger_test`. Verify the D4 fingerprint and absent candidate index before repeating the experiment. [Canonical O01](../../database/optimization/O01_payment_date_range.sql)
2. Capture the baseline with `ALL`, then add only `ix_payments_posted_at (posted_at)`. Refresh statistics in both phases and run the identical query and bounds. Confirm actual selection with `key` and `range`. Record the rows and loops from EXPLAIN ANALYZE separately from estimates. [Observed before and after](../evidence/database/D6_OPTIMIZATION_RESULTS.md)
3. Preserve both equal result grids, place the four O01 screenshots after Q08 and clean up the test index. The original fixture demonstrated natural range access. A scale-up fixture is unnecessary for this evidence. [D7 exact filenames](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md#o01-supplementary-captures)

## D7 Workbench capture protocol

Use the already verified local Workbench version when available. Verify schema, selected numbered statement, result grid, and Action Output or row count at each capture. Execute only the desired block from the approved D5 source. Capture Q01–Q03 in order from the pristine capture fixture. If recapturing mutations, use a fresh isolated copy or rerun the authorized clean sequence. For Q04–Q08 align filter values and business-date cutoff with D5. Review scaling and text to avoid ellipsis or cropped output. Crop unrelated UI only. Avoid accounts, secrets, sensitive paths, and identifiers not suitable for submission. Do not replace or edit results. [Workbench SQL editor](https://dev.mysql.com/doc/workbench/en/wb-sql-editor-query-panel.html), [Workbench result grid](https://dev.mysql.com/doc/workbench/en/wb-develop-sql-editor-results.html).

Label the complete package by one canonical final SQL checksum after D9. Compare D5/D7 section hashes against the final file and capture again when statements or data differ. See the [release checklist](SUBMISSION_CHECKLIST.md).
