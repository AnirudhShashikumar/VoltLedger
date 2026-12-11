# V2 database integration plan

Use the certified seven tables and their actual columns. Preserve R3 constraint and transaction semantics. Each additional routine requires an application-only migration and separate approval. The certified migrations, seed, constraints, routines and submission stay frozen. [Data dictionary](../database/DATA_DICTIONARY.md) · [Guarded SQL](../../database/migrations/002_guarded_operations.sql) · [R3 grants and tests](../evidence/R3_IMPLEMENTATION_VERIFICATION.md)

## Privilege and transaction conventions

| Code | Proposed privilege and transaction |
| --- | --- |
| **R** | SELECT on required app tables. A prepared lookup is one autocommit statement. Dashboard, multi-query detail and export use one short UTC, read-only REPEATABLE READ snapshot, released before rendering an attachment. |
| **G** | EXECUTE on the named approved procedure plus scoped SELECT for legitimate reads. Call on a clean checked-out autocommit connection, with FK and unique checks enabled, UTC, strict mode and no caller transaction. The routine owns READ COMMITTED, locks and commit/rollback. |
| **N** | Proposed app-only definer routine. Runtime receives EXECUTE on the named routine. Its protected definer needs only the direct DML/reads and routine privileges required by its body. Validate installer and definer grants at provisioning. |
| **X** | Identity, session or registry operation with no MySQL writes; use R for consumer binding lookup. |

Propose separate server-side credentials per environment for consumer SELECT and complaint filing, and admin SELECT plus enumerated EXECUTE paths. Database identities establish service privileges. Per-consumer isolation still depends on server-supplied scope in SQL. Certified owner and runtime login paths stay outside the application. Installer and test credentials are separate. [Isolation plan](APPLICATION_TEST_STRATEGY.md)

## Feature-to-database map

The [API inventory](API_CONTRACTS.md) specifies each operation's path parameters, request and response shapes, filters and status codes. This map gives the SQL grain, authorization, validation, transaction owner and outcome. A and C mean authenticated admin and mapped consumer.

### Identity and reads

| Operations | Tables, query and inputs | Result, validation and errors | Policy / transaction / CO |
| --- | --- | --- | --- |
| ID01, ID04, ID05 | IdP/session/registry. Verify fixed return scope, active session or signed logout event. | Authorization redirect or revocation. Invalid or replayed identity input fails safely. | Public start, S or provider as specified, X, CO5 |
| ID02, ID03 | For a consumer binding, resolve an exact binary `consumer.consumer_ref` with registry-selected value. Administrator identity has no consumer ID. | Return minimal scoped session/principal. Invalid bindings fail closed. | Verified provider callback or S, X + R, CO5 |
| AD01, CU01 | Counts from consumer/meter, issued bills, payments aggregated by bill, receipts by posting date, complaints by context. Input month or server cutoff. For C restrict all branches by bound owner. | Summary and bounded recent rows and series in one snapshot. Avoid aggregate fan-out. | A or C, R snapshot, CO3/CO5 |
| AD02, AD04, CU02 | `consumer` by ID, status and literal prefix. For C use bound ID only. | Exact profile or list. Validate ranges and sort; neutral 404 for unavailable record. Admin editable projection carries ETag. | A or C, R, CO3/CO5 |
| AD08, AD10, CU03, CU04 | `meter` by PK or owner FK; number prefix, status and sort. For C predicate includes bound `consumer_id`. | Meter list or detail; missing/foreign object is neutral 404. | A or C, R, CO2/CO5 |
| AD12 | `meter_reading` uses meter ID and calendar range over composite key. | Exact readings and entry timestamps. Validate bounds; no interpolated readings. | A, R, CO3/CO5 |
| AD15, AD16 | Group `tariff` by effective month; order per-month rows with `LEAD(lower_kwh)`. | List or band bounds. Month key must be a first day, 404 if absent. | A, R, CO3/CO5 |
| AD18, CU06 | Join bill to meter and both composite reading roles. Preaggregate payment by `bill_id` before join. Filter months, due or payment state and validated meter/consumer scope. | One row per bill with exact usage and balance as of cutoff. Foreign C filter gives neutral 404. | A or C, R, CO3/CO5 |
| AD19, AD21, CU07, CU08 | Same bill joins plus the historical tariff and band reads, scoped by bill ID and C ownership before detail. | Bill breakdown or PDF. Missing/foreign 404. Block detail/export if the derived numbers fail reconciliation and issue a redacted alert. | A or C, R snapshot, CO3/CO4/CO5 |
| AD22, CU09 | `payment → bill → meter`, typed posting range and permitted bill, receipt or method filter. | Payment rows with exact amounts and UTC instants. Foreign C bill filter gives neutral 404. | A or C, R, CO3/CO5 |
| AD24, CU10 | Same payment ownership join by payment ID and fixed projection. | Receipt attachment with neutral missing/foreign 404. | A or C, R, CO5 |
| AD25, AD26, CU11, CU13 | General complaint by `general_consumer_id`; bill case joins bill and meter. Use two exclusive branches or a parenthesized scope predicate that includes both context guards. Filter allowed status, dates, case IDs. | Current state, opened date and terminal note. Neutral missing/foreign detail 404. | A or C, R, CO3/CO5 |
| CU05 | Owned bills with both exact readings, grouped by local opening month, optional scoped meter. | Monthly billed usage; show periods without bills separately from zero use. Invalid range or foreign meter fails. | C, R, CO3/CO5 |
| AD28, AD29 | Metric-specific SQL over bill, reading, meter or payment with allowlisted grain and bounded calendar range. | Exact consumption, issuance, receipts and point-in-time receivables, or bounded CSV. Invalid range/grain and limits rejected. | A, R snapshot, CO3/CO5 |

### Reuse of certified guarded writes

| Operations | Bind and call | Expected outcome and errors | Policy / privilege / CO |
| --- | --- | --- | --- |
| AD13, AD14 | `record_reading(meter_id, reading_month, cumulative_kwh_text, correct)`. Validate first day, up to nine integral and three fractional digits, and fix mode per route. | Inserts or corrects one boundary. No business result grid; correction preserves original entry time. Reject inactive meter, duplicate/missing slot, pinned row, decrease and invalid date. | A, G, CO3/CO5 |
| AD17 | `publish_tariff(effective_month, breakpoints_json)`. Map exact strings to `lower_kwh` and `rate_inr_per_kwh`. Validate month, band count and precision; MySQL verifies the complete schedule. | All bands commit or roll back. No business result grid. Reject cutoff, invalid schedule, duplicate bounds or busy advisory lock. | A, G, CO3/CO5 |
| AD20 | `issue_bill(meter_id, opening_month, issued_on, due_on)` with NULL to suggest issue + 15 days. | ID, effective tariff month, exact usage and posted charge. Reject missing or inconsistent endpoints, bad calendar dates and duplicate issue. Complete captured periods stay billable after retirement. | A, G, CO3/CO4/CO5 |
| AD23 | `post_payment(bill_id, receipt_ref, amount_text, method, posted_at)`. Exact amount >0 with two places max, method enum, optional validated UTC posting instant. Preserve null-versus-explicit timestamp on retry. | Locks bill and returns payment ID, replay flag, exact paid/balance/status. Reject conflicting receipt, invalid posting date or overpayment. Exact retry requires original receipt reference and equivalent inputs. | A, G, CO3/CO5 |
| CU12 | `file_complaint(consumer_id, bill_id, subject, description)` with bound consumer and NULL or owned bill per case type. | Returns complaint ID. Query scope and routine both check ownership; XOR and FKs defend persistence. Refresh cases on unknown response before resubmission. | C, G, CO3/CO5 |
| AD27 | `transition_complaint(complaint_id, expected_status, new_status, resolution_note)` with NULL note for IN_PROGRESS and nonblank note for RESOLVED. | Locks the complaint, checks expected state and sets terminal time/note atomically. No business result grid. Missing or stale case and invalid edge fail safely. | A, G, CO3/CO5 |

Tariff publication and issue take the same schema-specific advisory lock before the transaction. Issue then locks its meter. Reading locks meter, payment locks bill and transition locks complaint. `assert_tariff_schedule` is a read-only invoker helper for the routine path without a public API. Allowlist known routine failures by operation and carry safe domain codes. SQLSTATE 45000 alone is too broad. Map duplicate/FK/check violations to safe conflicts or validation errors, lock pressure to 503, and unknown failures to generic 500. Retry deadlocks only with a proven rollback and bounded idempotent intent. An uncertain payment can be retried with the exact receipt and inputs. Other uncertain writes require reconciliation before another submission. [R3 operation contracts](../database/BILLING_OPERATION_SPECIFICATION.md)

### Proposed app-only gaps

| Operations | Proposed change and protection | Result and approval |
| --- | --- | --- |
| AD03 | Add guarded consumer creation using consumer ref and contact fields, with lengths, unique ref and ACTIVE default. | Return new ID/ref. Proposed N, A, CO5. |
| AD05, AD07 | Separate contact update and status guards. Verify the strong If-Match ETag, then pass the matching previous values to the routine. Lock by PK and compare the expected values under lock using NULL-safe, byte-exact comparisons. Only allow listed fields. | 204, 412 stale or safe missing error. Consumer ref and login identity stay fixed. Proposed N, A, CO5. |
| AD06 | Add guarded unused-consumer deletion. Require ETag and confirmation. Prohibit delete of mapped profiles. Provisioning/rebinding and customer deletion use the same approved single-operator serialization control. Lock the row and let restrictive FKs arbitrate races with dependent inserts. Retain references reserved by a binding. | 204 eligible demo record, 409 mapped/dependent, 412 stale. Proposed N, A, CO5. |
| AD09 | Add meter registration using owner ID, unique meter number and installed date. Lock the consumer, require ACTIVE for new service and enforce local date bounds. | New ID/number or safe conflict. Proposed N, A, CO5. |
| AD11 | Add retire guard using PK and expected ACTIVE, locking the same meter row as the reading guard. Preserve owner, identity and history. | 204 or missing/stale error. Proposed N, A, CO5. |

These six proposed routines use existing columns and constraints. They require a new app-only migration and narrow installer/definer grants, with no new table or broad runtime DML. Until approved, leave these commands pending. Receipt edits, bill rewrites, tariff deletion and complaint event history have no approved mutation contract. The application has no authorization to alter the R9 artifacts or databases.

## Exact finance and calendar

- Bind DECIMAL as strings, leave `decimalNumbers=false`, and validate exact string values and scales on read. Use SQL DECIMAL for authoritative data, and integer paise/milli-kWh or a Decimal type for validation and secondary calculations. Normalize money to two places, usage to three and rates/percentage to four. Chart coordinates can be approximate; labels and tables use exact strings. Keep mysql2 DATE and DATETIME as strings using `dateStrings` plus explicit UTC session settings. [mysql2 exact values](https://sidorares.github.io/node-mysql2/docs/api-and-configurations)
- Join both `(meter_id, opening_month)` and `(meter_id, closing_month)` to the full reading key. Select the maximum effective month at or before the opening month; upper bound comes from LEAD, with NULL in the final band. For usage `u` allocate `GREATEST(0, LEAST(u, COALESCE(upper,u)) - lower)`; round quantity times rate per slab to two INR places in exact SQL, then sum. The app explains the persisted `posted_amount_inr` and checks exact reconciliation. It never writes a recalculated charge, creates bill-line storage or adds fixed charges. [R3 billing specification](../database/BILLING_OPERATION_SPECIFICATION.md)
- Zero use produces a zero bill and zero balance. PAID includes zero-value bills; PARTIALLY_PAID requires a receipt sum above zero and a positive balance; UNPAID applies to positive uncollected bills. Overdue requires a positive balance and a local date strictly after `due_on`. Sum eligible receipts separately before joining. A negative balance triggers an integrity error. Collection efficiency is null for zero billed total.
- A DATE remains a local calendar string. UTC DATETIME(6) fields preserve fractional seconds; convert only for display. Use half-open UTC timestamp ranges mapped from Asia/Kolkata midnight boundaries. Receipts group by posting date, issuance by actual issue date and billed use by `opening_month`. The normal as-of cutoff comes from one captured server instant per snapshot. The proposed school screenshot profile has a server-startup-only **9 December 2026 end-of-day** clock for read reports, exclusive UTC **2026-12-09 18:30:00**. Label that mode, prohibit request-driven overrides and keep guarded routines on their real operational clock. Record the actual cutoff for demonstrations whose writes occur outside that fixed report window. [R5 as-of query](../database/ASSESSED_SQL_QUERIES.md) · [Canonical reconciliation](../evidence/R4_SEED_VERIFICATION.md)
