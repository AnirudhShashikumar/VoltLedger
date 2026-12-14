# Technical accuracy review

14 December 2026 · Source inspection and independent arithmetic on preserved evidence. No new database replay, mutation, authentication or browser test was performed.

## Seven-relation catalogue

The two R3 metadata exports and the R9 catalogue are equal. The physical model has six strong entities and the one weak reading. The R2 sources account for all nine conceptual relationships, including the derived tariff and two distinct observation roles. The original and staged diagrams agree. The report maps 42 names and types in declaration order. Each DDL statement matches the migration and consolidated script under whitespace normalisation. Exact CHECK and key definitions are in the listings and [replay metadata](../../docs/evidence/R9_REPLAY_METADATA.tsv).

| Table | Columns | PK | Alternate keys | Other indexes | Enforced checks |
| --- | --- | --- | --- | --- | --- |
| bill | 7 | (bill_id) | (meter_id, closing_month), (meter_id, opening_month) | — | ck_bill_amount, ck_bill_due |
| complaint | 9 | (complaint_id) | — | (bill_id), (general_consumer_id) | ck_complaint_context, ck_complaint_description, ck_complaint_resolution, ck_complaint_status, ck_complaint_subject |
| consumer | 7 | (consumer_id) | (consumer_ref) | — | ck_consumer_address, ck_consumer_email, ck_consumer_name, ck_consumer_phone, ck_consumer_ref, ck_consumer_status |
| meter | 5 | (meter_id) | (meter_number) | (consumer_id) | ck_meter_number, ck_meter_status |
| meter_reading | 4 | (meter_id, reading_month) | — | — | ck_reading_kwh, ck_reading_month |
| payment | 6 | (payment_id) | (receipt_ref) | (bill_id) | ck_payment_amount, ck_payment_method, ck_payment_receipt |
| tariff | 4 | (tariff_id) | (effective_month, lower_kwh) | — | ck_tariff_lower, ck_tariff_month, ck_tariff_rate |

Seven primary plus six alternate keys give 13 unconditional candidate keys. Four additional indexes bring the count to 17. All 23 checks are enforced. Eight foreign keys use NO ACTION on update and delete. The two composite boundary constraints each have two metadata rows. Each references meter_reading(meter_id, reading_month). The other paths are meter to consumer, reading and bill to meter, payment to bill and complaint to either consumer or bill. A CHECK enforces the exclusive complaint context. A procedural check verifies the actual complainant.

The paid statement decomposition removes the repeating tariff and receipt groups separately. The explanatory ordinal is absent from the physical table. The 2NF split removes partial dependencies on bill and meter keys. Separating the consumer removes the transitive profile dependency. Reading and tariff facts need their whole composite candidate keys. Bill dates determine each other on valid monthly boundaries and are prime through the two alternate keys. Therefore this dependency satisfies 3NF without establishing BCNF. The lossless argument applies to the worked projection. An unpaid bill requires an outer join to survive a receipt report.

The seven routine names match the consolidation and the displayed extracts agree with migration 002. Reading corrections, tariff selection and publication, period conflicts, receipt retries, settlement under a bill lock and case transitions are procedural rules. Five application-only routines cover three consumer writes and register/retire meter. No trigger or eighth academic entity is asserted.

## Independent calculations

| Check | Observed result |
|---|---|
| R4 and R9 canonical fingerprints | 18 consumers, 24 meters, 96 readings, 16 tariff bands, 72 bills, 54 payments, 20 complaints. All 300 match the replay and repeated fingerprints. |
| Repricing | Subtract each opening from closing. Cap each allocation by the next boundary, subtract the lower limit and floor at zero. Round each product to cents using decimal half-up. All 288 quantities and amounts and 72 charges agree. |
| Cutoff | End of 9 December 2026 Asia/Kolkata. Use UTC timestamps strictly before 18:30 that day. 14,990.128 kWh, INR 71,812.43 billed less INR 44,104.63 paid equals INR 27,707.80. 100 × receipts / charges gives 61.4164%. |
| September meter 4 | 1,550.004 − 1,400.004 gives 150.000 kWh, charged 300 + 225 = INR 525.00. Rates are 3.00, 4.50, 6.00, 7.50. |
| October browser bill 88 | Rates effective 1 October are 3.10, 4.65, 6.20, 7.75. 145.125 − 20.000 gives 125.125 kWh. 100 × 3.10 + round(25.125 × 4.65, 2) gives INR 426.83. The other bands are zero. |
| Receipt 85 and settlement | INR 100.00 leaves 326.83. The second payment leaves zero. J04 rejected an additional payment with HTTP 409. The downloadable receipt records 100.00 and shows zero at its later reporting cutoff, consistent with full settlement. |
| Two independent dashboard views | INR 78,214.88 − 50,507.08 = 27,707.80 and 10,912.67 − 8,973.08 = 1,939.59. The first balance coincides with the canonical balance. Gross activity differs. October reporting distinguishes receipts posted in the month from charges issued for that month. |

## SQL and application checks

Q01–Q03 each affected one disposable row in one rolled-back session. The assigned ID may differ across executions. Q03 spans two pages with the preliminary dependency query at the end of p. 16. Q04–Q08 returned 72, 39, 11, 9 and 4 rows. Recorded grids match R7 and R9 comparisons. O01 selected the same receipt VL-R4-R021 and INR 3,024.83 before and after the temporary index. ALL examined 54 rows and range examined one, a 98.15% reduction for this interval only. Cleanup restored the original 17. R3 records 138 passing cases and R9 records 126 passing assertions.

The [installed version comparison](../build/final/pins.json) covers all 27 direct pins from the manifest, lock and installed package metadata. APEX uses Next.js App Router and React with strict TypeScript, Tailwind and local shadcn/ui conventions. The pool binds values on the server. Identity storage remains separate and the session store is single-process. The APEX report records 54 unit tests, 3 smoke tests, 6 profile checks and a successful Webpack build, formatting, lint and types. The structured files give 14 successful Chromium journeys, 58 MySQL checks, 40 permission denials and 7 production recovery and authentication probes. The earlier six-probe count was superseded. Categories overlap.

| Saved browser journey | Outcome |
| --- | --- |
| J01 administrator authentication, dashboard and logout | passed |
| J02 frontend CRUD with independent MySQL persistence | passed |
| J05 reports invalid and dependency-protected operations | passed |
| J03 prepares readings, issues a bill and reconciles exact slabs | passed |
| J04 records partial and full payment and rejects overpayment | passed |
| J06 activates two genuine consumers and shows their own records | passed |
| J07 files a complaint, resolves it, and shows the consumer the outcome | passed |
| J08 keeps another consumer’s records, mutations and downloads private | passed |
| J09 renders and exports genuine monthly reports | passed |
| J10 downloads authorized MySQL-backed bills and receipts | passed |
| APEX01 keyboard search, role scope and filtered export | passed |
| APEX02 tariff simulation and issuance preview reconcile independently | passed |
| APEX03 themes, Chromium accessibility and responsive administrator navigation | passed |
| APEX04 mobile consumer contextual complaint and theme keyboard access | passed |

The two release preservation snapshots differ only in their timestamp. Both application catalogues match the release database checks. The local production heading-visible p95 values over 20 samples per route after warm-up are 837, 838 and 868 ms for search, bill detail and dashboard respectively. The dark mobile register at 360 CSS pixels had no reported axe issue. Neither result is a general guarantee.

**Limits.** APEX02 asserts an existing October bill and missing November boundary on the eligibility page. The screenshots cover the eligibility control and successful issuance, not a standalone response. No such separate capture was available or recreated. Batch billing, comparison across two independent ranges, aggregate PDF reports, saved report filters, a complaint board, shared sessions and real gateway processing remain deferred. The 29 browser hashes, 12 original Workbench hashes, new catalogue image, two financial PDFs and two associated previews were verified. The report and viewer contain only reviewed evidence.
