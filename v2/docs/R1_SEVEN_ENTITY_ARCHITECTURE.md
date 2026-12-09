# R1 Seven-entity architecture

**Electricity Bill Management System** · **VoltLedger** · Finalized at R1.1 on 9 December 2026.

VoltLedger turns observed cumulative readings into a posted monthly charge, tracks its settlement, and records a consumer's complaint through resolution. The design has **seven conceptual entities, seven base tables, 42 columns and eight foreign keys**. R1.1 retained the schema after the focused compatibility experiment. The full migration and guarded operations belong to R3. [R1.1 technical verification](evidence/R1_1_TECHNICAL_VERIFICATION.md) · [R0 requirements and preservation](R0_REQUIREMENTS_AND_PRESERVATION.md)

## Chen conceptual model

| Entity | Identifier and attributes for the Chen drawing |
| --- | --- |
| **CONSUMER** · strong | Underline Consumer ID. Attributes are consumer reference, full name, phone, email, postal address and status. Consumer reference is an alternate key. |
| **METER** · strong | Underline Meter ID. Attributes are meter number, installation date and status. Meter number is an alternate key. |
| **METER_READING** · weak | Double rectangle. Give Reading Month a dashed underline. Attributes are the observed cumulative kWh and the UTC entry timestamp. The owner's identity enters through the double diamond **Records**. |
| **TARIFF** · strong | Underline Tariff ID. Each entity instance is one priced electricity slab. Attributes are effective month, lower kWh and rate. Mark the upper kWh and slab ordinal as derived ovals. Effective month with lower kWh is an alternate key. |
| **BILL** · strong | Underline Bill ID. Attributes are issue date, agreed due date and posted amount. Annotate the opening role's month as the billing month. Derived ovals show consumption, amount paid, amount outstanding, payment status and overdue status. |
| **PAYMENT** · strong | Underline Payment ID. Attributes are receipt reference, amount, posting timestamp and method. Receipt reference is an alternate key. |
| **COMPLAINT** · strong | Underline Complaint ID. Attributes are subject, description, opening timestamp, status, resolution timestamp and resolution note. Ownership is resolved through its filing context. |

Each endpoint range below is the number of relationship instances per occurrence of that entity. A minimum of zero uses a single participation line. A minimum of one uses a double line. The identifying **Records** diamond and the weak reading each have a double outline. Use lowercase or uppercase entity labels consistently in the drawings and retain both role names on the reading connections.

| Named relationship | First endpoint | Second endpoint | Mapping and rule |
| --- | --- | --- | --- |
| CONSUMER **Owns** METER | Consumer 0..N | Meter 1..1 | Mandatory owner FK on meter. Ownership is fixed at meter registration. |
| METER **Records** METER_READING | Meter 0..N | Reading 1..1 | Identifying 1:N. A reading cannot exist or be identified without a meter. |
| METER **Is billed by** BILL | Meter 0..N | Bill 1..1 | Mandatory meter FK on bill and one bill per meter-month. |
| METER_READING **Opens** BILL | Reading 0..1 | Bill 1..1 | Mandatory composite opening FK. |
| METER_READING **Closes** BILL | Reading 0..1 | Bill 1..1 | Mandatory composite closing FK. A reading can close one bill and open the next. |
| TARIFF **Sets schedule for** BILL | Tariff row 0..N | Bill 1..1 | Derived relationship to the selected schedule's zero breakpoint. Only zero-breakpoint rows can participate. The bill calculation uses all slabs with that effective month. Label the diamond “derived” and give the selection rule in the legend. |
| BILL **Receives** PAYMENT | Bill 0..N | Payment 1..1 | Mandatory bill FK. Payments can accumulate up to the posted amount. |
| CONSUMER **Files general** COMPLAINT | Consumer 0..N | Complaint 0..1 | Optional direct-consumer FK, used for a general complaint. |
| BILL **Is subject of** COMPLAINT | Bill 0..N | Complaint 0..1 | Optional bill FK. Mark an explicit XOR across the two complaint paths. Every complaint has one resolved owner. |

The weak identifier is **(Meter ID, Reading Month)**. For example, `2026-11-01` occurs on many meters. It identifies one observation only with the owning meter. A registered meter can exist before its first reading. The reading's required FK is also part of its PK. Strong entities have their own independently assigned identifiers.

The unified Chen drawing places CONSUMER, METER and BILL on the main path and shows both reading roles. It marks participation and cardinality at all 18 endpoints. The relational drawing shows the generated date and eight actual FK paths. [Chen source](diagrams/VoltLedger_V2_Chen_ER.drawio) · [Relational source](diagrams/VoltLedger_V2_Relational_Schema.drawio)

## Relational schema and data dictionary

Table names are singular and lowercase. Use InnoDB and `utf8mb4` with `utf8mb4_0900_ai_ci` for ordinary text. Use `utf8mb4_0900_bin` for references and controlled domain codes so their comparisons are exact. All columns are **NOT NULL** unless marked **NULL**. Defaults are listed explicitly. Date-only business rules use the Asia/Kolkata calendar. UTC `DATETIME(6)` values are written and defaulted in UTC sessions. Table headings and relation lists distinguish persisted facts from values derived at query time.

### consumer

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `consumer_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Internal identifier. |
| `consumer_ref` | `VARCHAR(24)` | AK, UNIQUE, nonblank business reference. |
| `full_name` | `VARCHAR(120)` | Nonblank display name. |
| `contact_phone` | `VARCHAR(24)` | Nonblank primary phone, stored as text. |
| `contact_email` | `VARCHAR(254)` | NULL DEFAULT NULL. Optional, nonblank when present. |
| `postal_address` | `VARCHAR(255)` | Nonblank correspondence address. |
| `status` | `VARCHAR(8)` | DEFAULT `ACTIVE`. Domain `ACTIVE`, `INACTIVE`. |

### meter

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `meter_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Internal identifier. |
| `consumer_id` | `INT UNSIGNED` | FK to `consumer(consumer_id)`. Fixed owner. |
| `meter_number` | `VARCHAR(32)` | AK, UNIQUE, nonblank physical serial or reference. |
| `installed_on` | `DATE` | Local installation date. |
| `status` | `VARCHAR(7)` | DEFAULT `ACTIVE`. Domain `ACTIVE`, `RETIRED`. |

### meter_reading

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `meter_id` | `INT UNSIGNED` | First PK component, FK to `meter(meter_id)`. |
| `reading_month` | `DATE` | Second PK component. First day of the month and actual boundary observation date. |
| `cumulative_kwh` | `DECIMAL(12,3)` | Observed register value, at least zero. |
| `recorded_at` | `DATETIME(6)` | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC entry time, which can be later than observation. |

### tariff

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `tariff_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Identifies one slab row. |
| `effective_month` | `DATE` | First day of the applicability month. First component of AK. |
| `lower_kwh` | `DECIMAL(12,3)` | Inclusive breakpoint, at least zero. Second component of AK. |
| `rate_inr_per_kwh` | `DECIMAL(8,4)` | Positive INR per kWh in the band. |

AK `UNIQUE(effective_month, lower_kwh)`. Upper kWh and one-based slab ordinal are derived in ascending breakpoint order. The zero breakpoint represents the schedule in the conceptual relationship and doubles as its actual first priced slab.

### bill

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `bill_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Bill reference. |
| `meter_id` | `INT UNSIGNED` | FK to `meter(meter_id)`, first component of both composite FKs and both AKs. |
| `opening_month` | `DATE` | Billing month and second component of the opening FK and AK. |
| `closing_month` | `DATE` | STORED generated as `DATE_ADD(opening_month, INTERVAL 1 MONTH)`. Second component of the closing FK and AK. |
| `issued_on` | `DATE` | Local issue date, on or after closing. |
| `due_on` | `DATE` | Local due date assigned at issuance, strictly after issue. The issuing operation may suggest issue + 15 days and accepts an explicit later date. |
| `posted_amount_inr` | `DECIMAL(16,2)` | Immutable posted charge. Zero is allowed. |

Opening FK `(meter_id, opening_month) → meter_reading(meter_id, reading_month)`. Closing FK `(meter_id, closing_month) → meter_reading(meter_id, reading_month)`. AKs are `UNIQUE(meter_id, opening_month)` and `UNIQUE(meter_id, closing_month)`. They express the two role cardinalities and serve as child indexes for the two FKs. The generated value makes both inputs declarative and eliminates a second editable date. MySQL 8.4.13 verified the stored, nonnullable generated date, indexes, restrictive actions, successful inserts, and rejection of wrong-meter endpoints. The bill stores no tariff identifier because billing month already determines the schedule by policy. [Executed probes](evidence/R1_1_MYSQL_RESULTS.tsv)

### payment

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `payment_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Internal identifier. |
| `bill_id` | `INT UNSIGNED` | FK to `bill(bill_id)`. |
| `receipt_ref` | `VARCHAR(32)` | AK, UNIQUE, nonblank simulated receipt reference. |
| `amount_inr` | `DECIMAL(16,2)` | Strictly positive posted payment. |
| `posted_at` | `DATETIME(6)` | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC settlement posting timestamp. |
| `method` | `VARCHAR(13)` | Domain `CASH`, `UPI`, `BANK_TRANSFER`. Records method for the simulated settlement. |

### complaint

| Column | MySQL type | Constraints and meaning |
| --- | --- | --- |
| `complaint_id` | `INT UNSIGNED` | PK, AUTO_INCREMENT. Complaint reference. |
| `general_consumer_id` | `INT UNSIGNED` | NULL DEFAULT NULL. FK to `consumer(consumer_id)`, used only for direct general complaints. |
| `bill_id` | `INT UNSIGNED` | NULL DEFAULT NULL. FK to `bill(bill_id)`, used only for bill-linked complaints. |
| `subject` | `VARCHAR(120)` | Nonblank summary. |
| `description` | `VARCHAR(1000)` | Nonblank complaint text. |
| `opened_at` | `DATETIME(6)` | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC filing timestamp. |
| `status` | `VARCHAR(11)` | DEFAULT `OPEN`. Domain `OPEN`, `IN_PROGRESS`, `RESOLVED`. |
| `resolved_at` | `DATETIME(6)` | NULL DEFAULT NULL. At or after opening when resolved. |
| `resolution_note` | `VARCHAR(500)` | NULL DEFAULT NULL. Nonblank when resolved. |

Exactly one context FK must be populated. `RESOLVED` requires both resolution fields. `OPEN` and `IN_PROGRESS` require both to be NULL. For a bill-linked complaint, the operation verifies that the requesting consumer is the bill meter's owner. Reports resolve that owner along the same path. A general complaint takes its owner directly from `general_consumer_id`.

### Foreign keys and index baseline

All eight FKs use restrictive `NO ACTION` on delete and update (MySQL InnoDB defaults). All target full PKs. A referenced consumer, meter, reading or bill cannot be deleted. Consumer contact changes leave all identifiers intact. The baseline includes unique indexes for the AKs and the required child FK indexes. Name indexes explicitly where the PK/AK prefixes do not cover the FK. Use table-level CHECKs for predicates spanning multiple columns, such as due-date order and complaint context. The payment-date range index is an experiment in R6. R3 will repeat metadata checks against the complete migration. [MySQL 8.4 FK rules](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) · [Stored generated columns](https://dev.mysql.com/doc/refman/8.4/en/create-table-generated-columns.html)

## Reading and billing rules

1. A reading at the first day of the local month supplies the boundary for that date. The first eligible baseline is the first day on or after installation. A meter installed on 18 September can take a baseline on 1 October and can first be billed for October using 1 October and 1 November observations. Mid-month service before the baseline is outside the proposed billing convention.
2. The recording operation locks the meter, verifies it is active, validates the observation month at or after the eligible baseline date and at or before the local record date, and enforces the neighboring observations' nondecreasing order. Equal consecutive values are valid. It compares both neighbors when inserting late or correcting a reading. Preserve the original entry timestamp on correction. A reading used by either bill role becomes immutable. Retirement ends new reading capture. Complete recorded periods remain billable after retirement.
3. A bill for month `m` covers `[m, m + 1 month)` and requires both exact observations for the same meter. Reject an absent input, decreasing values, a future issue, an issue before closure, and duplicate issuance. The R3 write operation must be atomic. A client can retrieve the existing bill for a duplicate meter-month. Issued dates and amounts are immutable under the planned operational grants.

## Single-table progressive tariffs

**Definition.** One global tariff schedule starts at each distinct `effective_month`. All its rows are inserted as a unit. A schedule has at least two distinct lower breakpoints, starts at `0.000`, and uses positive nondecreasing rates with at least one rate increase. Each upper bound is the next lower breakpoint via `LEAD(lower_kwh)` in that date group. The final successor is NULL and means infinity. Bands are half-open. For breakpoints `0.000, 100.000, 200.000`, the bands are `[0,100)`, `[100,200)`, `[200,∞)`. The unique pair disallows any duplicate breakpoint. The successor definition makes overlaps, gaps and multiple open-ended bands unrepresentable in a complete schedule. Fixed charges are omitted. At zero usage the bill posts INR 0.00 and requires no payment.

**Selection and historical pinning.** Pick the greatest tariff effective month at or before the bill's opening month `m`. Reject issuance when no schedule applies. Publish under one transaction and admit a new effective month only when it is strictly later than both the latest tariff effective month and the latest posted bill's opening month, where those exist. Validate a whole schedule before commit. Published rows are immutable and accept no later additions. The same protected operation serializes publication with issuance. Proof of stability follows from these rules. If a bill has been posted for `m`, every later published schedule starts after `m`, so its candidate date set stays identical. The previously selected rows and two reading endpoints are immutable. Historical repricing therefore reproduces the inputs, and the recorded contractual amount remains the ledger authority.

If `effective_month` were a bill column, the global schedule rule would make `opening_month → effective_month`. Storing the zero-breakpoint tariff ID would introduce the same dependency through that date. Keep selection in guarded SQL without adding a redundant bill attribute or referencing a nonunique tariff date. The relation diagram shows eight real FK arrows. A note records the tariff selection rule.

**Exact calculation.** Given the opening and closing readings `O` and `C`, use `U = C - O` in exact DECIMAL kWh. For each lower bound `L`, successor upper bound `H`, and exact DECIMAL rate `R`:

```text
require U ≥ 0
bounded_usage = min(U, H) if H exists else U
quantity = max(0.000, bounded_usage - L)
slab_amount = ROUND(quantity * R, 2)
posted_amount = exact sum of slab_amount for all bands
```

Subtraction and interval allocation use thousandths of kWh. A product of `DECIMAL(12,3)` and `DECIMAL(8,4)` fits in `DECIMAL(20,7)`. MySQL exact-value `ROUND` rounds positive ties up. Sum in exact expanded precision and range-check before assigning `DECIMAL(16,2)`. Reject operands with excess input scale instead of accepting silent server rounding. Never use binary floating point for monetary writes. As a reconciliation invariant, all allocated band quantities sum to `U`. Derived bill details can recalculate each band's contribution. [MySQL 8.4 exact rounding](https://dev.mysql.com/doc/refman/8.4/en/precision-math-rounding.html)

| Design example | Expected exact result |
| --- | --- |
| Bands at 0, 100, 200 and 300 kWh with rates 3.0000, 4.5000, 6.0000 and 7.5000 | At 0, INR 0.00. At 100.000, INR 300.00. At 200.000, INR 750.00. At 300.000, INR 1,350.00. |
| Opening 1,250.000 and closing 1,600.000 | 350.000 kWh. INR 300.00 + 450.00 + 600.00 + 375.00 = INR 1,725.00. |
| Same tariff at 0.005 kWh | Exact raw INR 0.0150000 rounds to INR 0.02. |
| Breakpoints 0.000 and 0.005 at 1.0000 and 1.2500, usage 0.009 | Raw INR 0.005 in each band. Each rounds to INR 0.01, yielding INR 0.02. This detects incorrect rounding of the aggregate. |
| October and November effective schedules differ | An October bill issued in December still selects the October schedule if it is the latest effective date at or before 1 October. After this bill posts, tariff publication for October or earlier must fail. |

## Payments and complaints

- Post a payment under the target bill lock. Compute the exact sum of all posted payments, reject an amount above the remaining balance and insert a unique receipt on success. Payment dates are on or after issue in the local calendar and no later than the operational clock. Keep settled payment rows immutable. An exact replay of a receipt can return the existing row only if the bill, amount, method and requested posting facts match. A conflicting reuse fails.
- For reports use a defined local as-of date with an exclusive next-midnight UTC payment cutoff. Restrict issued bills to the report cutoff. Compute paid amount by bill, then outstanding as posted minus paid. Status is `PAID` when outstanding is zero, including zero-usage bills, `UNPAID` when outstanding is positive and paid is zero, and `PARTIALLY_PAID` otherwise. Overdue is a separate flag when outstanding is positive and the local as-of date is after the due date.
- A complaint starts `OPEN`. Allow `OPEN → IN_PROGRESS → RESOLVED` and direct `OPEN → RESOLVED`. The resolution commits with the status change. The operation locks the complaint so that only one transition from the expected prior state succeeds. The terminal status and original filing context are immutable. SQL reports and an eventual server read route resolve the same owner for bill-linked complaints.

## Functional dependencies and normalization

Determinants below follow the business rules across legal populations. Accidental uniqueness in a fixture, shared phone numbers or email addresses, and constant default values do not impose FDs. The alternative keys are all required. In particular, no single reading date identifies a row, no effective month or breakpoint alone identifies a tariff row, and neither month nor meter alone identifies a bill.

| Relation | Candidate keys and FD basis | 1NF, 2NF and 3NF |
| --- | --- | --- |
| `consumer` | PK `consumer_id`, AK `consumer_ref`. Either determines every column, including the other key. | One value per contact field. Both keys are single columns. No contact or status attribute determines another nonkey attribute. |
| `meter` | PK `meter_id`, AK `meter_number`. Either determines owner, installation date, status and the other identifier. | One owner per meter. Single-column keys. The owner determines consumer details only in `consumer`, so those details create no transitive FD within `meter`. |
| `meter_reading` | Sole PK `(meter_id, reading_month)` determines cumulative value and record time. | Each row is a scalar observation. Both key parts are needed to determine its value and entry time. Entries can share one value or timestamp, and neither nonkey determines another. |
| `tariff` | PK `tariff_id`, AK `(effective_month, lower_kwh)`. Each determines the other key and the rate. | One scalar rate per breakpoint. Both AK components are required to determine its rate. Effective month alone identifies a set of tariffs. Upper bound and ordinal are derived. No nonkey determinant remains. |
| `bill` | PK `bill_id`, AKs `(meter_id, opening_month)` and `(meter_id, closing_month)`. Each determines all columns. The generated calendar rule also gives `opening_month → closing_month` and `closing_month → opening_month` on valid first-of-month dates. | One bill per meter and period with scalar dates and amount. No proper subset of either composite key determines a **nonprime** attribute. The calendar FDs have prime dependents, so 3NF allows them. They prevent a BCNF claim for this physical relation. They support two declarative reading references without two independent dates. The contractual due date is independently assignable and issue date does not determine it. No stored effective tariff, consumption or settlement attribute adds a nonprime dependency. |
| `payment` | PK `payment_id`, AK `receipt_ref`. Either determines bill, amount, date, method and other key. | One settlement and scalar amount per row. Single-column keys. A bill can have multiple receipts, and no nonkey determines another nonkey. |
| `complaint` | Sole PK `complaint_id` determines context, subject, description and current lifecycle fields. | One context and one current state per row. Single-column key. Status constrains the presence of resolution fields without fixing their values on resolved records. A bill determines the owner externally. The bill-linked row has no populated direct consumer to duplicate it. |

**Worked UNF → 1NF → 2NF → 3NF.** Take a single October statement for meter `M-018` and consumer `C-014`, with opening and closing readings 1,250.000 and 1,600.000, and two receipts for INR 600.00 and INR 1,125.00 on the INR 1,725.00 posted bill. In the UNF statement include the two repeating receipt records and a repeating list of priced bands. Consumers, meters and bill headers can repeat across statements. Keep the tariff group separate from the receipt group when turning each into scalar rows.

1. **1NF.** Flatten the paid statement grain to `StatementReceipt(meter_number, opening_month, receipt_sequence, bill_id, issued_on, due_on, opening_kwh, closing_kwh, posted_amount, consumer_id, consumer_ref, consumer_name, receipt_ref, payment_amount, posted_at, method)`. Treat the temporary `receipt_sequence` as an ordinal local to that bill. Its composite identifying key is `(meter_number, opening_month, receipt_sequence)`. This projection also has keys `(bill_id, receipt_sequence)` and `receipt_ref`. Statement facts repeat in both receipt rows. Express bands in their own 1NF projection `Band(effective_month, lower_kwh, rate)`. Multiple independent repeating groups do not share a row grain.
2. **2NF.** `(meter_number, opening_month)` and `bill_id` determine the bill header but are proper subsets of composite keys. Move monthly facts to `Statement(bill_id, meter_number, opening_month, issued_on, due_on, opening_kwh, closing_kwh, posted_amount)`. Move receipt facts to `Receipt(receipt_ref, bill_id, receipt_sequence, payment_amount, posted_at, method)` with keys `receipt_ref` and `(bill_id, receipt_sequence)`. Move `meter_number → consumer_id, consumer_ref, consumer_name` to `MeterProfile(meter_number, consumer_id, consumer_ref, consumer_name)`, keyed by meter number. This removes the header's partial dependency on meter alone. A bill header can be stored even when there is no receipt. Joining the paid projection on the bill and meter keys reconstructs the source facts. A left join retains unpaid statements.
3. **3NF.** Within `MeterProfile`, `meter_number → consumer_id → consumer_ref, consumer_name` duplicates owners who have multiple meters. Keep the owner key in `meter` and profile details in `consumer`. Move register observations to `meter_reading` at their shared boundary grain, so a closing observation can serve as the next opening observation. Keep both FK roles and the posted amount in `bill`. Use `payment_id` as the payment PK and keep `receipt_ref` as its AK. The temporary receipt sequence can be dropped. Keep `Band` as `tariff`, with schedule applied by the billing month rule. Add `complaint` at its own case grain. PK joins recover the reading values and single-valued descriptors. Aggregate receipts before joining totals to bills. The two sample receipts total exactly INR 1,725.00, a zero outstanding balance.

## Enforcement and verification plan

| Rule | Authoritative enforcement | Verification gate |
| --- | --- | --- |
| Identities, reference uniqueness, both reading endpoints and same meter, one bill per reading role, restrictive deletion | InnoDB PK, UNIQUE, generated closing month and FKs. Use MySQL's restrictive default actions for checked FK columns. | R1.1 reading and bill projections passed. Verify exact full migration in R3. |
| Nonblank scalar fields, defined state and payment domains, nonnegative register and charge, positive rate and settlement, first-of-month reading and tariff dates, due-date order, complaint XOR and resolution consistency | Named MySQL CHECKs, explicit NULL handling, NOT NULL and defaults. Boundary validators handle phone/email shape and excess numeric scale. | R1.1 verifies selected constraints, including complaint XOR and positive payment. R3 verifies the full set. |
| Meter lifecycle, first eligible boundary, reading chronology, pinned-reading immutability, completed billing month and issue clock | Guarded write operations. Reading writers and issuers lock their meter using `SELECT ... FOR UPDATE`. Guard bill issue chronology before inserting. | R3 |
| Whole-schedule completeness, immutable tariffs, historical selection and exact price | Tariff publisher and bill issuer share a schema-specific named lock on the same MySQL session. Acquire it before starting a transaction or obtaining row locks. Publisher inserts all rows atomically. Issuer locks its meter, selects the applicable schedule and posts the amount. | R3 |
| Positive remaining balance, no overpayment and idempotent receipt | Guarded payment transaction locks the existing bill before reading the current aggregate and inserting. Receipt uniqueness resolves cross-bill collisions. | R3 |
| Complaint authorization and transition | Guarded filing compares the supplied consumer with the bill's immutable owner. Guarded update locks the complaint, checks prior status and stores resolution atomically. | R3 |

Run MySQL 8.4 in strict mode with `ONLY_FULL_GROUP_BY` and foreign-key and unique checks enabled. Use one clean session per transaction and READ COMMITTED for guarded operations that read after locking. Use bound parameters for application inputs. Proposed installation uses a schema-limited non-root owner for migration and routine creation. Run operations through narrow, reviewed routines for history-sensitive writes and give ordinary staff/server identities required read privileges and EXECUTE only for their operations. A disposable installer/assessment connection performs the required direct SQL CRUD and deterministic fixture load. Restrict any direct write bypass to installation and assessment. An installing account serves as the local routine definer without embedding credentials or a machine-specific definer in the portable script.

Use a deterministic schema-specific named lock (64 characters or fewer), bounded wait, and explicit release after commit or rollback. A timeout/error rejects the operation before changes. Release in every failure path and discard a connection if its lock state is uncertain. This lock and InnoDB row locking protect the single MySQL instance in scope. Always acquire the schedule lock before the meter row in billing. Reading writes need only the meter lock, payments need only a bill row, and complaint transitions need only a complaint row. On a database error roll back the whole guarded unit. Retry transient lock failures with a fresh transaction and an appropriate idempotency key. Return safe, actionable errors at the application boundary. [MySQL 8.4 CHECK rules](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html) · [Locking reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) · [Named locks](https://dev.mysql.com/doc/refman/8.4/en/locking-functions.html)

| Case | Expected result to verify after approval |
| --- | --- |
| R1-T01 Baseline and role FKs | A mid-month installation begins at the next boundary. Bill rejects a missing opening, missing closing or foreign-meter reading. A valid shared boundary closes one bill and opens the next. |
| R1-T02 Cumulative integrity | Accept equal endpoints and a late reading between its monotonic neighbors. Reject a decrease, duplicate slot or correction after either endpoint becomes referenced. |
| R1-T03 Exact billing | Verify zero, all boundaries, multi-band, fractional tie and per-slab rounding with independent expected values. Check invalid precision and range handling. |
| R1-T04 Tariff history | Reject duplicate breakpoints, absent zero band, one slab, decreasing rates, a used/past effective month and same-date augmentation. Verify no-rate issuance rejection, a valid later schedule, earlier bill reproducibility, concurrent publication and issuance, and partial-insert rollback. |
| R1-T05 Duplicate issue | Two qualifying calls on the same meter-month yield exactly one persisted bill. |
| R1-T06 Payment | Exercise unpaid, partial, full, overdue, zero-amount bill, exact receipt replay, bad amount, conflicting receipt and two concurrent payments whose combined amounts would overpay. |
| R1-T07 Complaint | Test both contexts, both-NULL and both-set rejection, cross-owner rejection, valid state progression, invalid resolution and an invalid second terminal transition. |
| R1-T08 Delete and SQL edge cases | Delete an unused consumer, reject a protected consumer delete, verify FK/default/domain failures, and cover empty query filters and financial fan-out. |

## Checks completed at R1

On 9 December 2026, checked the design counts against the catalog and dictionary, and checked Markdown links and whitespace. A read-only Python calculation matched the seven numeric slab examples, reconciled the two illustrated receipts and compared the DECIMAL-style allocation with an independent integer-paise calculation for 2,000 deterministic usage values.

R1.1 then checked the proposed MySQL key design and selected row-level constraints on an isolated MySQL 8.4.13 instance. The reviewer confirmed 3NF for all seven relations under the dependency model above. Calendar dependence in BILL still has prime dependents because each date belongs to a separate alternate key. TARIFF selection and the bill-linked complaint owner remain derived. Concurrency, full migration, and canonical fixture proofs remain R3–R4 work. [Technical verification](evidence/R1_1_TECHNICAL_VERIFICATION.md) · [Faculty traceability](REQUIREMENTS_TRACEABILITY.md) · [Milestones and risks](MASTER_PLAN.md)
