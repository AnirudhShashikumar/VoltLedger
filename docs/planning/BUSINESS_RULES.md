# Business rules

This M1 baseline records operational invariants. The [billing specification](../database/BILLING_SPECIFICATION.md) governs calculation and issuance, the [data lifecycle policy](../database/DATA_LIFECYCLE_POLICY.md) governs reading identity, lifecycle and retention, and the [permission matrix](ROLE_PERMISSION_MATRIX.md) governs access. Acceptance IDs and conditions are defined in the [case catalog](../testing/REQUIREMENTS_ACCEPTANCE_CASES.md).

## Rule register

Each row supplies a stable ID and title, applicability, rationale, failure and measurable exit condition. Milestones identify planned implementation or enforcement. CO references use the faculty [assessment strategy](ASSESSMENT_STRATEGY.md).

| ID and title | Priority, actor and precondition | Expected rule and rationale | Failure | Acceptance and cases | CO and milestone |
| --- | --- | --- | --- | --- | --- |
| BR-CALENDAR-01 Local calendar | Must Have. Server, with a dated event or requested month. | Apply Asia/Kolkata calendar dates and UTC event instants consistently so period boundaries and due dates agree. | Future/invalid date or issuance before month close. | One month selected at local midnight, with expected capture slots and due date. RAC-06, RAC-18, RAC-22. | CO1, CO3. M5. |
| BR-BILL-01 Input eligibility and uniqueness | Must Have. Admin, authenticated, requested closed month. | Use exact adjacent endpoints for one meter and one unique bill per month so no period repeats or spans an unexplained gap. | Missing input, invalid interval, no tariff, duplicate. | One committed bill with exact endpoints; retries never create another. RAC-05, RAC-11, RAC-12, RAC-17. | CO1, CO3, CO4. M5. |
| BR-BILL-02 Exact charge and due date | Must Have. Server on valid issuance. | Apply progressive slab and fixed charges and compute due date under the calendar contract for an explainable total. | Negative consumption, invalid scale/range or arithmetic/invariant failure. | Displayed lines reconcile to the exact total on all reference cases. RAC-13, RAC-14, RAC-18. | CO1, CO3, CO5. M5, M10. |
| BR-BILL-03 Issued facts | Must Have. Admin/server, when issuing or reading a bill. | Preserve issue details, endpoints, tariff and posted lines atomically so historical amounts are reproducible. | Referenced-value edit or incomplete issuance. | An issued bill stays equal after permissible new entries; forced failure leaves no partial bill. RAC-09, RAC-16, RAC-29. | CO1, CO3, CO4. M5. |
| BR-METER-01 Meter ownership and activation | Must Have. Admin with valid active consumer and draft or new globally unique serial. | Allow multiple distinct meters per consumer, one owner per meter, and activation with a month-start baseline. This preserves input identity. | Serial conflict, missing/bad baseline, inactive consumer or reassignment of a used meter. | Successful activation creates one baseline; multiple meters bill independently. RAC-05, RAC-28. | CO1, CO2, CO4. M4–M5, M9. |
| BR-METER-02 Boundary replacement and retirement | Must Have. Admin, active meter and valid final closing. | Retire at boundary and commission replacement with fresh baseline together, preserving old bills, payments and the meter link. | Mid-month action, missing final closing, invalid new baseline or cross-meter input. | Each meter owns only its correct periods and past obligations remain usable. RAC-10, RAC-26, RAC-28. | CO1, CO2, CO4. M5, M9. |
| BR-READING-01 Closing and late entry | Must Have. Admin, eligible meter/month and actual capture. | Keep one closing per month and enforce non-negative, non-decreasing values against both chronological neighbours so late entry preserves sequence. | Invalid slot, future date, duplicate, excess scale or broken order. | Valid late reading lands in original slot. Invalid write leaves data unchanged. RAC-06–RAC-08. | CO1, CO3, CO4. M5, M9. |
| BR-READING-02 Scoped correction | Must Have. Admin, existing reading and reason. | Correct only an unpinned value and validate neighbours. Preserve who changed what and why. | Bill uses reading in either role, missing reason, invalid value or attempted slot change. | Accepted edit has before/after evidence. Pinned attempt leaves data untouched. RAC-09, RAC-35. | CO1, CO3, CO4. M5, M9. |
| BR-TARIFF-01 Valid schedule | Must Have. Admin, draft with complete candidate charge schedule. | Publish a single continuous non-overlapping month-boundary schedule with valid contiguous slabs, ensuring unique rate selection. | Gap, overlap, bad bound, rate/scale error or invalid date. | Invalid candidate stays draft; valid version is uniquely selected for its effective month. RAC-15, RAC-16. | CO1, CO3, CO4. M5, M9. |
| BR-TARIFF-02 Immutable publication | Must Have. Admin, selected or scheduled published schedule. | Freeze published contents and derive active/superseded states from schedule and date. Protect already issued amounts. | Backdating a successor, changing a published charge or removing its history. | Old bill and earlier period still select old version after a new month's activation. RAC-16, RAC-25. | CO1, CO3, CO4. M5, M9. |
| BR-PAYMENT-01 Posting and balance | Must Have. Admin or authorized bill owner, issued bill and positive paise amount. | Post a simulated payment, unique reference and receipt atomically. Derive balance and payment status from successful facts. | Zero, negative, excess precision or amount over the balance. | Partial/full sequences and same-bill contention conserve issued amount. RAC-19, RAC-21, RAC-22, RAC-29. | CO1, CO3, CO4. M5, M9–M10. |
| BR-PAYMENT-02 Retry identity | Must Have. Authorized payer, valid request token and payload. | Reuse the original committed result for an equivalent retry and reject token reuse with different content. This prevents duplicate debits. | Missing token, conflicting content or no authorization. | Concurrent identical retry yields one posting, reference and receipt. RAC-20, RAC-21. | CO1, CO3, CO4, CO5. M5, M9–M10. |
| BR-COMPLAINT-01 Complaint ownership | Must Have. Admin or active enrolled consumer, valid consumer and complaint data. | Record one complaint with zero or one owned bill or meter, exposing only its consumer-visible information to its owner. | Wrong owner, two links, missing content or inactive consumer for a new complaint. | One OPEN complaint and initial event for correct input; forbidden association leaves no record. RAC-23, RAC-35. | CO1, CO2, CO5. M5, M9–M10. |
| BR-COMPLAINT-02 Status and history | Must Have. Admin or eligible owner reopening, current complaint known. | Allow exactly the documented transitions with required notes and append history atomically. | Invalid state edge, unauthorized actor, missing required note or stale state. | Exactly one event per valid move and none for rejected moves. RAC-24, RAC-29. | CO1, CO3, CO5. M5, M9–M10. |
| BR-AUTH-01 Access and activation | Must Have. Admin, invited consumer or signed-in user according to action. | Link a consumer account only through verified single-use enrollment; authorize by role and owner per operation. | Invalid invitation, expired or revoked session, role or ownership mismatch. | Reuse fails, disabled sessions cease working and foreign objects stay inaccessible. RAC-01–RAC-03, RAC-30. | CO1, CO5. M7, M9–M10. |
| BR-RETENTION-01 Eligibility and audit | Must Have. Admin, requested deletion or deactivation. | Enforce the lifecycle matrix and audit sensitive transitions. Retain issued facts and demonstrate real eligible CRUD. | Live dependency, protected fact, unresolved deactivation or no confirmation/reason where required. | Unused record can be deleted, protected facts remain and actions can be traced. RAC-04, RAC-25, RAC-26, RAC-35. | CO1, CO4, CO5. M4–M5, M9. |
| BR-REPORT-01 Reconciled aggregation | Must Have. Admin or consumer within scope, valid filters. | Use per-metric date/row grain and a consistent source snapshot for one result to prevent double counting. | Invalid filters or unauthorized scope. No matches are valid. | Totals reconcile to posted facts and no-match results have zeroed summaries and an empty list. RAC-27, RAC-28. | CO1, CO3, CO5. M11–M12. |

## Tariff lifecycle

1. Admin may create and edit a draft name, effective month, fixed charge, ordered slabs and rates. Slabs must start at zero, have positive finite widths, join exactly at boundaries, and end with exactly one open-ended final slab. Rate and fixed charge may be zero and must meet the billing specification's decimal limits.
2. Publication validates and serializes any change to the entire schedule. The project has one tariff schedule for all meters. Bootstrap may cover the earliest supported historical month when no version or issued bill exists. A successor must start on a strictly later, future calendar month's first date and after any scheduled version. Reject publication with an existing start, active overlap or any explicit invalid range.
3. A published version is **scheduled** until its effective date, **active** from that date until the next published effective boundary, and **superseded** after that boundary. The successor defines the prior exclusive end logically. Publishing earlier than an already scheduled start, stopping a live schedule without a successor, and editing or canceling a published version are outside the initial scope. Future drafts can revise proposals until publication. This avoids uncovered months after bootstrap.
4. Billing selects by billed month start, including historical months. Publication or later activation never changes an already-issued bill.

## Payment lifecycle

The only posted payment state is successful. Validation errors and failed writes leave no successful payment or receipt. For an issued bill, let T be its posted total and P the sum of successful payments (zero when there are none). Outstanding = T − P. Reject any attempt that would make P exceed T.

| Condition | Payment status |
| --- | --- |
| Outstanding is zero | PAID, including a zero-value bill with zero payments |
| Outstanding is positive and P is zero | UNPAID |
| Outstanding is positive and P is positive | PARTIALLY_PAID |

Recommend deriving status from committed facts and using the same computation in detail, receipts context and reporting. No independently editable status. Overdue is a separate flag when the current server business date is strictly greater than due date and outstanding is positive. Partial payment after due date is permitted and the flag remains until settlement. Overdue adds no penalty.

A client supplies a unique token per intentional attempt. Its scope is authenticated initiating account. Canonical content includes immutable bill identity, exact normalized amount and the simulated method. Authorize the actor again before disclosing any result. Within the atomic operation, claim or check token, serialize on the bill and use a fresh authoritative balance before posting. An identical committed request returns the same reference, receipt and original paid amount even after later payments. Different content for a committed token returns a conflict. An unsuccessful rolled-back request does not reserve a successful payment, allowing an identical retry. Fresh intentional payments must use fresh tokens. The later transaction design must enforce token uniqueness across bills and ensure concurrent retries converge. Assign the payment's server posted instant at success and use its local date in revenue. A receipt identifies the payment reference, related bill, posted amount and time and is visible only within scope.

## Complaint lifecycle

No status can be submitted arbitrarily on creation. The initial OPEN event and complaint commit together. A complaint can have either one bill association, one meter association, or neither. Any linked item must belong to the subject consumer. An optional linked bill identifies its meter through the bill.

| From | To | Authorized actor | Required note |
| --- | --- | --- | --- |
| OPEN | IN_PROGRESS | Administrator | Optional |
| IN_PROGRESS | RESOLVED | Administrator | Consumer-visible resolution note |
| RESOLVED | CLOSED | Administrator | Optional |
| RESOLVED | IN_PROGRESS | Administrator or enrolled owner | Reopen reason |

CLOSED is terminal. Reopening before closure is allowed even if the consumer's operational profile has been deactivated, provided the owner account can still sign in. A new complaint requires an active operational profile. Each transition records previous and new status, actor, event time and allowed note visibility. Preserve transition order even if two event times are equal. Create one transition only when the current state still matches the actor's expected state. A second action cannot silently replace an intervening transition. Internal audit detail stays administrative.

## Report semantics

Consumption totals group issued meter-months by billed period. Billed amounts use the same period. Revenue is successful payments grouped by local posted date and is independent of bill month. Current outstanding and overdue use posted amounts and the current local business date, with optional filter by bill period. Complaint counts group by current status, optionally filtering by local creation date. Use half-open date filters, stable paging and authorized scopes. Display active filters and explanatory column labels. Compute payment aggregates independently of bill line joins. Consumer dashboard and history are owner-scoped. Administrative aggregates are not exposed to consumer accounts.

## Validation and safe failure contract

| Scenario | Category or planned HTTP status | Response and persistence |
| --- | --- | --- |
| Missing/unparseable fields, invalid date/scale/filter and missing required note | 400 validation | Show actionable field errors. Write nothing. |
| Unknown credentials or missing, inactive or expired session | 401 authentication | Generic sign-in failure or prompt. Show no records. |
| Signed-in role disallowed | 403 forbidden | Deny the action before accessing data beyond that role. |
| Missing object or an out-of-scope consumer request for an object | 404 scoped lookup | Same external result for foreign and missing resources. |
| Duplicate key, state change race, invalid transition, unmet operational dependencies, overpayment, mismatched idempotency replay | 409 domain conflict | Safe domain message and no partial state. An authorized duplicate bill request may get the existing bill reference. |
| Temporary store unavailable | 503 service unavailable | Roll back tentative writes, use a safe retry message, and log correlation without credentials. On an uncertain payment outcome, retry with the original token. |
| Valid search/report with no matching rows | 200 success | Explicit empty result, zero for eligible aggregates and no fabricated data. |

Validate shape and length before lookup, verify role and ownership, then enforce business constraints at the authoritative write boundary. Cap user text and pagination in the API contract. For first-release text fields use names up to 120 characters, phone up to 25, complaint subject up to 120, and complaint, resolution and transition text up to 1,000. Trim surrounding whitespace and reject empty required fields. Passwords follow the separate credential rule. Accept plain text and display it as text. Send only safe messages and a correlation identifier to clients.
