# Decision log

M0 baseline recorded 6 December 2026. “Baseline” means established by faculty sources or the user brief. “Proposed” means a working option subject to the listed review. Update entries with approval date, decision maker, alternatives, evidence and linked requirement IDs when resolved.

## Baseline and proposed decisions

| ID | Status and gate | Decision and rationale |
| --- | --- | --- |
| DL-01 | Baseline, M0 | Use the faculty topic title and project requirements, CCA rubric and format as academic authorities. Preserve the supplied reference files. Use VoltLedger for product identity. |
| DL-02 | Baseline, M0 | Run one explicitly authorized milestone at a time. Record verification before moving on. Git changes require separate authorization to commit or push. |
| DL-03 | Proposed, M7/M8 | Combine presentation and application tiers in one Next.js codebase while keeping runtime boundaries distinct. Use local MySQL/InnoDB with explicit SQL and `mysql2`, which keeps academic SQL inspectable. Verify and pin framework, connector and UI dependency versions at implementation. |
| DL-04 | Baseline, M1–M5 | Use illustrative progressive rates, exact decimal calculation and transactional billing and payments. Faculty lists advanced SQL capabilities as optional. The brief requires transactional correctness for this project and proposes procedures and targeted triggers to demonstrate it. |
| DL-05 | Proposed, M1/M3 | Demonstrate real DELETE on an eligible unreferenced consumer or meter and retain referenced records. Confirm the entity and deletion policy when the demo data lifecycle is known. |
| DL-06 | Proposed, M3/M5 | Keep historical bill inputs and tariff versions attributable and immutable once used. Derive current balance from posted facts. Define which bill artifacts are historical facts and explain any controlled redundancy in the normalization review. |
| DL-07 | Baseline, M2/M3 | Provide conceptual Chen and separate physical relational diagrams. At least six related relations and normalization through 3NF are required. The twelve-table list in the brief is a starting point. |
| DL-08 | Proposed, M4/M7 | Separate non-root migration, application and test identities and enforce server-side role and ownership checks. Decide the session storage and grants after requirements and deployment model are reviewed. |
| DL-09 | Proposed, M12/M14 | Use eight independently selected queries in the report plus the optimizer demonstration, and keep a planned 18-example project portfolio. This meets the report mix within the brief’s broader 15–20 target. Demonstrate measured plans rather than promising timing improvements. |
| DL-10 | Proposed, M6 | Seed 60 complete meter histories across approximately 50 consumers using a deterministic date range and seed. Use a separate small edge-case fixture for replacements, corrections and incomplete cycles so target counts remain meaningful. |
| DL-11 | Proposed, M14 | Apply Roman front-matter pagination from the written template rule. Confirm with faculty the sample footer discrepancy, page-limit treatment of end matter, and appendix placement. |

## Confirmation queue

The following M0 questions are historical. The next two sections record the applied M1 decisions and the items still open.

| ID | Gate | Question and working option |
| --- | --- | --- |
| A-01 | M1 | Confirm canonical monthly periods, reading-slot uniqueness, local business timezone and closing date. Candidate uses scheduled endpoints and requires both readings. Decide how late, missing or irregular readings affect eligibility. |
| A-02 | M1 | Confirm allowed unit scale, rate scale, money scale and rounding. Candidate accepts three kWh decimal places and rounds positive line charges to two money decimals before summing. Confirm calculations near slab edges, fixed charge for zero use and which amounts are excluded, such as tax or penalties. |
| A-03 | M1 | Decide tariff category, effective date anchor, change within a billing period, and prevention of overlap or gaps. Simplest option uses one approved version per bill and a fixed boundary rule. |
| A-04 | M1 | Decide meter assignment history, meter replacement, rollover, historical inserts and corrections before and after billing. Candidate preserves posted records, rejects cross-meter deltas and requires a fresh baseline for replacements. Decide if any reversal or rebill path fits the mini project or should be documented as a limitation. |
| A-05 | M1 | Confirm account provisioning, self-registration requirement if any, editable fields, delete eligibility and complaint state transitions including reopen or close. Candidate uses administrator provisioning and Submitted → In Progress → Resolved, with additional transitions reviewed explicitly. |
| A-06 | M1/M5 | Approve simulated payment methods, receipt ID rules, positive amount bounds, duplicate requests, refund or reversal policy and payment dates used in revenue. Candidate records immutable positive payments and binds an idempotency key to one bill and payload for safe retries. |
| A-07 | M1/M14 | Confirm roster size, names, USNs, batch, guide, coordinator, division head, any submission requirements and faculty approval/signature process. Confirm Roman pagination discrepancy and which end-matter pages count. Obtain personal details through the approved submission process. |
| A-08 | M3/M7 | Choose session storage, expiry and cleanup, deployment assumptions for HTTPS and cookie settings, and the role/consumer ownership mapping. Candidate uses opaque, expiring, server-side sessions that can be revoked. |
| A-09 | M5 | Approve transaction ownership, isolation, stable lock order and routine or trigger responsibility. Exercise interleavings before approving the design. |
| A-10 | M1/M12 | Confirm measurable report definitions, including calendar boundaries, eligible bills, treatment of pending payments and performance target. The template’s 2–3 second example is a starting point for a local, fixture-specific target. |

## M1 decisions and M0 assumption dispositions

The user approved M0 and authorized M1 with its proposed operating baseline. The refinements below apply to design work from M2 forward. They state project rules for the academic demonstration. The earlier candidates above remain as decision history.

| ID | Supersedes or resolves | M1 decision, alternative considered and reason |
| --- | --- | --- |
| DL-12 | A-01 | Asia/Kolkata calendar and UTC audit times. Start-of-service baseline or previous exact close and last-day measured closing. Issue from next local month with due date +15 local calendar days. Borrowing older readings would combine periods and distort slab charges. BR-CALENDAR-01, BR-BILL-01. |
| DL-13 | A-02 | Three kWh decimals, up to four rate decimals, exact products, half-up per energy line and exact paise totals. Rounding once on the aggregate would produce totals that can disagree with displayed lines. Preserve the fixed charge on zero use. BR-BILL-02. |
| DL-14 | A-03 | One academic tariff schedule, immutable once published, with monthly forward-only succession and a bootstrap exception for the earliest supported month. A successor ends the preceding version. This preserves history, removes gaps after bootstrap and keeps selection unique. BR-TARIFF-01, BR-TARIFF-02. |
| DL-15 | A-04 | One lifetime owner per used meter. First billable activation, replacement and retirement occur at month boundaries. Allow actual late entry and unpinned value correction with audit; keep both input roles of an issued bill immutable. Proration, transfer and rebill add historical complexity and are out of scope. BR-METER-01, BR-METER-02, BR-READING-01, BR-READING-02. |
| DL-16 | A-05, DL-05 | Use administrator-issued invitations instead of public enrollment. For demonstrated CRUD, delete an unused consumer profile with no operational dependencies. Preserve audit even if the target was eligible for deletion. Separate login disablement from operational deactivation. BR-AUTH-01, BR-RETENTION-01. |
| DL-17 | A-05 | Adopt OPEN → IN_PROGRESS → RESOLVED → CLOSED and allow an admin or the owner to reopen RESOLVED with a reason. Admin owns progress, resolution and closure. Store one optional owned bill or meter association and avoid encoding the same link twice. BR-COMPLAINT-01, BR-COMPLAINT-02. |
| DL-18 | A-06, DL-06 | Successful simulated payments are immutable. Use unique references and receipts, derive balance/status, keep overdue independent, serialize payment authority and bind retry identity to account plus token and canonical input. An editable status would duplicate the payment facts. BR-PAYMENT-01, BR-PAYMENT-02. |
| DL-19 | A-08 partially | Establish enrollment expiry of 24 hours, session inactivity timeout of 30 minutes, absolute timeout of 8 hours, explicit revocation and a secure deployment posture. Session storage and implementation details remain for M3/M7. FR-AUTH-01, FR-AUTH-02, NFR-SEC-01. |
| DL-20 | A-10 | Use billed month for consumption and issued amounts, posted date for revenue, local as-of date for outstanding/overdue and creation date when filtering complaint status. Measure p95 read interactions against a 3 s local target under the SRS conditions. BR-REPORT-01, NFR-PERF-01. |
| DL-21 | A-09 partially | Define atomic action boundaries, fresh authorized reads for money writes and repeat-safe outcomes at M1. Let M5 choose actual lock order and isolation so it can prove behavior against the selected schema. NFR-REL-01. |

## Open decisions at M1 close

| Gate | Open item |
| --- | --- |
| M2/M3 | Decide how the conceptual model represents opening and closing input roles, invitation and account participation, payment/receipt semantics, complaint's alternative association and audit linkage to deletable records. No physical schema approved yet. |
| M5 | A-09 technical remainder. Choose exact transaction ownership, lock order, isolation/read strategy, triggering mechanism if any, and bounded retries. Validate reading edits versus issuance/deletion, and concurrent payment/token writes and tariff publication. |
| M7 | A-08 technical remainder. Select session storage, credential hash implementation, authentication rate-limit policy, deployment cookie configuration and mechanisms for authorized local account recovery. |
| M11–M13 | Choose final downloadable formats, verify local hardware planning allowances and report targets, and validate backup and restore targets. Any academic performance claim requires measured evidence. |
| M14 | A-07 and DL-11. Confirm roster, batch, guide and faculty approvals, use of Roman front pagination and treatment of references and appendices in page count. |
| End of assessment | Confirm project data and backup disposal with the project owner. Preserve financial/audit history and synthetic evidence until the applicable review period is complete. |

No M1 business rule conflicts with a mandatory faculty requirement. The faculty's example registration wording allows adaptation, and the invite-only flow provides registration without public self-enrollment. The constraints on historical deletion preserve the mandatory CRUD demonstration through an eligible unused profile.

## M2 conceptual decisions

M0 and M1 approval authorized M2. The M1 business baseline remains in effect. These decisions make identity and data semantics explicit and leave physical enforcement for later milestones.

| ID | Decision | Rationale and later review |
| --- | --- | --- |
| DL-22 | Include 11 core types and 2 supporting security types. Model METER_READING, TARIFF_SLAB, BILL_ITEM and COMPLAINT_EVENT as weak using owner plus discriminator. | Each dependent identifier needs its owner. M3 must preserve the contextual keys even if it chooses technical identifiers. |
| DL-23 | Persist ENROLLMENT_INVITATION with subject, issuer and optional redeemed account. Keep account access separate from consumer operational state. Defer session storage. | A profile can predate enrollment and retain business history after account disablement. M7 will choose secure token/session mechanisms. No behavior change to invited enrollment. |
| DL-24 | Draft meters require their one owner. Keep a discriminator for baseline/closing and a recursive optional predecessor/successor link. | M1 already assigned one lifetime owner and required boundary replacements. Both readings have the same capture semantics. M3 reviews keys and M5 confirms pinning, chronological checks and boundary operations. |
| DL-25 | Use separate mandatory opening and closing relationships per issued bill with at most one bill per reading in each role. | The same closing can perform both distinct roles in adjacent bills. Same-meter and applicable-month guards remain nonlocal. |
| DL-26 | Retain immutable bill total, posted quantities and line amounts. Derive applicable energy rate from the referenced immutable slab; fixed line has no slab. Derive tariff end from next publication. | This supplies the M1 display and reconciliation without cloning immutable slab rates per line or editing past boundaries. M3 must document historical facts and dependencies. |
| DL-27 | Receipt reference and actor/token are alternate PAYMENT identities. Complaint events preserve ordered transitions. Audit event uses safe historical target descriptor and enduring actor. | Successful retry needs one original payment/receipt; workflow history and target deletion remain explainable without polymorphic target linkage. M5 will choose serialized posting and event enforcement. |
| DL-28 | Render the complete Chen model as coordinated relationship panels and an attribute atlas with repeated entity labels. Use a simplified report overview. | Keeps each role inspectable at useful scale without combining conceptual and relational views. Full SVG is the authority for diagram review. |

Open design work remains M3 relation mapping and FD analysis, M5 transactional guards and M7 authentication storage. The report-format questions from M1 remain for M14. There were no approved M1 business-rule changes in M2.

## M3 relational decisions

| ID | Decision and rationale | Verification or later gate |
| --- | --- | --- |
| DL-29 | Close the conditional M2 review. Visual and structural checks confirmed all 13 entity types, 22 links and both bill reading roles. The simplified overview remains explicitly labelled. No Chen edits were necessary. | RV-02 reinspection recorded in the relational mapping. |
| DL-30 | Use 13 relations with 21 simple FKs. Preserve business references and contextual reading/slab alternate keys around numeric internal IDs. Keep composite PKs for bill items and complaint events. | M4 declarative metadata and negative slot tests. |
| DL-31 | Enforce scoped uniqueness for baseline, fixed line, published effective month and redeemed invitation with functional indexes. Keep all reading slot parts required. Use separate mandatory unique reading references per bill role. | M4 verify conditional NULL behavior and combined CHECK/FK metadata. |
| DL-32 | Use 3 alternative complaint subject anchors and derive the owning profile from contextual records. Derive invitation redemption result from its subject and the unique enrolled account. Role derives from presence of that immutable account link. | M5/M7 atomically validate owner and actor against input; no user-visible policy change. |
| DL-33 | Preserve assigned due date and derive issue date using the fixed 15-day rule. Validate actual capture date then derive it from the exact accepted slot. Derive immutable previous complaint state from contiguous events, line kind from slab presence, expiry from issued_at, and fixed method/currency from the release contract. | These are storage refinements to M1/M2, not new behavior. A future due-date policy requires preserving prior issue dates explicitly. |
| DL-34 | Keep immutable posted bill total and each posted line amount. Reconstruct allocated units from immutable observations and slab bounds, avoiding slab/units → posted amount on energy lines. Use wide exact decimal arithmetic. Avoid copied meter/tariff/owner fields for composite-FK enforcement; guard same-meter/same-tariff and period checks in transactions. | M5 test invalid references, overpayment, aggregate reconciliation and rollback. |
| DL-35 | Use immediate restrictive FK defaults and explicit eligible deletions. Keep actor links, not live audit-target links. M4 verifies FK/CHECK coexistence and accounts/grants. | M4/M5/M7. No credentials, databases or migrations introduced in M3. |

M4 must verify proposed syntax and catalogue metadata on the recorded server. M5 owns transactional correctness and lock/isolation choices. M7 owns credential and session configuration. M12 owns measured physical index decisions.

## Faculty intermediate submission decisions

| ID | Decision and rationale | Gate |
| --- | --- | --- |
| DL-36 | Preserve the faculty's 7 December notice verbatim. Run a temporary database-only D0–D9 track while retaining all M0–M15 acceptance gates and approved M1–M3 semantics. | D0 planning verified. Exact cutoff and timezone, real team number, official Drive link pending. |
| DL-37 | Preserve the programmatic design and use native editable draw.io versions for both complete diagrams, opened and exported in the editor. The complete Chen view satisfies tool and model scope and precedes table creation. | D1 requires explicit authorization and actual editor/export evidence. |
| DL-38 | Keep exactly eight primary deadline demonstrations and corresponding Workbench captures. Record optimizer and optional SQL evidence under separate IDs. The full project retains its original query numbering. | D5–D7, D9 execution. |
| DL-39 | Prioritize mandatory correctness and evidence. If time tightens, defer the optional routine, immutable-payment trigger and separate COMMIT/ROLLBACK demonstrations. Keep verified numeric seed facts and use isolated targets. | D2–D9, no change to approved schema or eventual operational transaction standards. |
| DL-40 | Treat the final packet as a separately staged artifact set with verified execution and no real data or secrets. Use TXX as a local placeholder and require the official folder and approval for upload. | D9, after administrative details are confirmed. |
| DL-41 | Keep the verified payment-date index as an isolated O01 experiment. The academic fixture showed natural range access. Reserve any permanent index migration for application workload and write-cost evidence. | D6 measured the plans, and D7 reproduced them in Workbench and verified index cleanup. [Observed results](../evidence/database/D6_OPTIMIZATION_RESULTS.md) · [D7 capture outcome](../evidence/database/D7_SCREENSHOT_CAPTURE_RESULTS.md) |

## Seven-entity faculty revision

| ID | Decision and rationale | Status and gate |
| --- | --- | --- |
| DL-42 | On 9 December 2026 the project owner relayed the faculty's maximum of seven entities and directed exactly seven conceptual entities and base tables. This caps the original intermediate notice's minimum of six. The approved redesign scope is CONSUMER, METER, METER_READING, TARIFF, BILL, PAYMENT and COMPLAINT. Other original faculty obligations stand. | Scope authorized for R0/R1. Retain V1 evidence as historical. [Faculty notice](../references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [V2 crosswalk](../../v2/docs/REQUIREMENTS_TRACEABILITY.md) |
| DL-43 | Use the dedicated `v2/` namespace in the current worktree. Preserve Git's V1 checkpoint, the existing T05 folder and ZIP, and all V1 SQL, sources and D0–D9 evidence. Reserve isolated V2 schemas and non-root identities for later build and verification. | V1 file preservation checked in R0. Dedicated V2 setup and live V1 comparisons belong to R3/R9. [R0 records](../../v2/docs/R0_REQUIREMENTS_AND_PRESERVATION.md) |
| DL-44 | Adopt the first eligible local month boundary and the weak reading key. Keep both composite role FKs and the stored generated closing month. The date dependencies have prime dependents through the bill alternate keys. Use table-level CHECK syntax for multi-column predicates. | R1.1 passed on disposable MySQL 8.4.13. R3 verifies the complete schema. [Executed probes](../../v2/docs/evidence/R1_1_MYSQL_RESULTS.tsv) |
| DL-45 | Store tariff breakpoints in one relation. Derive upper bounds and select the immutable schedule by billing month under serialized publication. Defer fixed charges. Draw the tariff link in Chen as derived. | Approved. R1.1 confirmed pricing, cutoff and schedule selection. R3/R4 verify the runtime guards and concurrency. |
| DL-46 | Use exactly one of direct consumer or bill context for complaint ownership. Resolve a bill-linked owner through its meter. Keep current state and terminal resolution. Simple DB-backed application CRUD and the full faculty report remain separate academic requirements. | R1.1 confirmed context XOR and both ownership paths. R3 verifies the complaint guard. [V2 architecture](../../v2/docs/R1_SEVEN_ENTITY_ARCHITECTURE.md) |
| DL-47 | Stage V2 under confirmed team T05. Export each drawing on one A3 landscape page, with native editable sources outside staging. Focus remaining work on the intermediate database packet. | R2 complete. Revised R3–R9 effort is 10–15 hours. [Diagram verification](../../v2/docs/evidence/R2_DIAGRAM_VERIFICATION.md) · [V2 plan](../../v2/docs/MASTER_PLAN.md) |
| DL-48 | Retain the R2 model physically. V2 schema owners install and assess their own schemas. Runtime identities have exact-schema SELECT and EXECUTE. Use guarded writes for observations, tariff publication, bill issuance, payment and complaint state. | R3 complete. Test preceded development, all 138 checks passed, and V1 fingerprints were unchanged. [Implementation report](../../v2/docs/evidence/R3_IMPLEMENTATION_VERIFICATION.md) |
| DL-49 | Use the 300-row canonical fixture in both V2 schemas, with September–November 2026 billing and a fixed 9 December end-of-day Asia/Kolkata reference. Use explicit historical fixture facts in one owner transaction with R3 tariff validation and a later-schedule preservation comparison. | R4 verified all 72 bills, 126 assertions per snapshot, seven-table fingerprint parity and refusal of repeat loads. [Fixture evidence](../../v2/docs/evidence/R4_SEED_VERIFICATION.md) |
| DL-50 | Run direct assessed CRUD in one owner rollback transaction per run and reports in a runtime read-only snapshot. Capture each mutation's affected count immediately and track engine sequence advancement separately from the fixture. | R5 verified all 32 executions, full-grid comparison, canonical data and metadata preservation. [Execution report](../../v2/docs/evidence/R5_QUERY_EXECUTION_RESULTS.md) |
| DL-51 | Use only the V2 test owner for the R6 trial index. The local administrator added only schema-scoped `INDEX`. Keep the date index temporary and use the canonical fixture for R7 reproduction. | R6 completed with natural range access, exact result parity and verified cleanup. R7 reproduced the experiment. [Provisioning checkpoint](../../v2/docs/evidence/R6_PROVISIONING_CHECKPOINT.md) · [Final evidence](../../v2/docs/evidence/R6_OPTIMIZATION_RESULTS.md) |
| DL-52 | Use the actual V2 test-owner Workbench session for all 12 screenshots. Verify complete analytical grids independently, restore the test schema and stage the inspected images with the two approved R2 PDFs. | R7 complete and approved. Keep the exact test-owner `INDEX` grant. The post-capture Workbench catalog and CLI runtime data matched R3/R4. [R7 verification](../../v2/docs/evidence/R7_SCREENSHOT_VERIFICATION.md) |
| DL-53 | Use the verified T05 identity on the academic cover and keep both approved A3 diagrams as full-resolution companions. Stage the single R8 PDF and retain the editable DOCX internally. | R8 complete. The 24 pages passed individual visual review and the document matched the executed model. Student roster, USNs and guide identity still require verification for later use. R9 awaits approval. [R8 verification](../../v2/docs/evidence/R8_DOCUMENT_VERIFICATION.md) |
| DL-54 | Replay the exact staged SQL under the dedicated replay identity, keep the canonical replay available and release a separate V2 ZIP after independent extraction. | R9 complete. Clean replay, occupied-schema refusal, artifact parity and V1/V2 preservation passed. The official delivery destination and revised cutoff remain handoff items. [Final certification](../../v2/docs/evidence/V2_FINAL_SUBMISSION_REPORT.md) |
