# Faculty intermediate database submission plan

**Due Monday, 7 December 2026.** The exact time, team number and official Google Drive link remain unknown. Use Asia/Kolkata for internal scheduling pending the faculty cutoff. D9 is complete and the staged intermediate database package is technically ready. [Verbatim notice](../references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [Current project status](PROJECT_STATUS.md)

The intermediate submission covers database design and SQL, particularly CO2, CO3 and CO4. It reuses the approved M1–M3 decisions. The full-stack project and complete report continue on the [M0–M15 roadmap](PROJECT_MASTER_PLAN.md). Deadline work advances only the mapped subset. Backend, frontend, authentication/session implementation and full application QA are deferred until this database package is ready and their milestones are authorized.

## Baseline and gaps

- **Reusable conceptual design.** Thirteen entities, four weak types, 22 relationships, 22 constraints, 23 walkthroughs, complete diagram exports and rendering sources. [Conceptual model](../database/CONCEPTUAL_DATA_MODEL.md), [entity keys](../database/ENTITY_CATALOGUE.md), [relationship catalogue](../database/RELATIONSHIP_CATALOGUE.md).
- **Reusable logical design.** Thirteen relations, 88 proposed columns, 30 unconditional candidate keys, 21 proposed FKs, separate relational diagrams, an FD and 3NF assessment, 32 logical cases and draft Chapter 4. [Schema](../database/RELATIONAL_SCHEMA.md), [normalization](../database/NORMALIZATION_ANALYSIS.md), [dictionary](../database/DATA_DICTIONARY.md), [Chapter 4](../academic/CHAPTER_04_DATABASE_DESIGN.md).
- **Outstanding submission work.** Confirm the team number, exact cutoff and timezone, and official Drive folder and access. Apply the confirmed team number for the handoff. [D9 audit](../evidence/database/D9_FINAL_SUBMISSION_AUDIT.md)

## Ordered stages and approval gates

| Stage | Maps to roadmap | Expected deliverable and evidence gate | Hands-on estimate |
| --- | --- | --- | --- |
| D0 Faculty reconciliation | M0/M1/M14 planning | Notice, compliance matrix, stage/evidence plans and checklist verified. **Complete.** | Completed planning |
| D1 Faculty-compliant diagrams | M2/M3/M14 | Open both native draw.io sources, review scope and export readable diagrams. Complete full ER review before table creation. | 2.5–4 h |
| D2 Physical MySQL implementation | M4 and database-side M13 | Apply the approved 13-table schema on an isolated MySQL 8.4 target and verify constraints and privileges. Freeze the physical dictionary. | 2–3 h |
| D3 Advanced SQL | M5 subset | Optional assessed billing procedure, immutable-payment trigger and transaction examples. Prove them in isolated trials. | 2–3.5 h additional |
| D4 Meaningful sample data | M6 and database-side M13 | Deterministic fixture with minimum counts, exact totals and history/ownership reconciliation. | 1.5–2.5 h |
| D5 Eight assessed queries | M12 subset | Execute exactly Q01–Q08 in order with the designated fixture and verify their results. | 0.75–1.25 h |
| D6 Index optimization | M12 and database-side M13 | Matched EXPLAIN evidence showing an actual selected index and unchanged results. | 0.75–1.5 h |
| D7 Workbench screenshots | M12/M13/M14 subsets | **Complete.** Eight assessed outputs and four O01 screenshots staged and visually verified. [Capture results](../evidence/database/D7_SCREENSHOT_CAPTURE_RESULTS.md) | 0.5–1 h |
| D8 Tables and normalization PDF | M3/M14 | **Complete.** Final 29-page PDF, editable DOCX and A1–A8 page crosswalk verified against D2. [Document verification](../evidence/database/D8_DOCUMENT_VERIFICATION.md) | 1–1.5 h |
| D9 Consolidated script and release audit | M4/M6/M12/M13/M14/M15 subsets | **Complete.** The exact staged SQL passed isolated replay, data and query comparisons, cleanup and the final package audit. [D9 audit](../evidence/database/D9_FINAL_SUBMISSION_AUDIT.md) | 0.75–1.5 h |

Advance within explicit authorization. Record partial milestone coverage and omitted optional work in [project status](PROJECT_STATUS.md).

## Critical path and fallback

The mandatory dependency chain is D1 → D2 → D4 → D5 → D6 → D7 → D9, with D8 complete before D9. Estimate **9 h 45 min–16 h 15 min with one person sequentially**, or **8 h 45 min–14 h 45 min** with a separate team member handling D8 after D2. These are planning estimates and exclude approval waits, credential/access issues and a suggested 1–2 h submission buffer. Serial D3 adds 2–3.5 h. Compare remaining time with the earliest confirmed cutoff.

Prioritize the complete diagrams, 13-table executable schema, 15+ rows per applicable main table, eight executed results, selected-index EXPLAIN, normalization/dictionary PDF and a clean-script run. If time tightens, defer optional teaching examples. Prepare exact-decimal financial seed facts independently and reconcile them before guarded insertion. Use one proved index experiment and reuse reviewed Chapter 4 text. Use an allowed high-resolution PNG if PDF export is unavailable. Preserve complete diagrams, actual execution and genuine screenshots.

With team capacity, nominate diagram/catalogue, SQL/evidence and document/package reviewers. Each member should be able to explain the 350 kWh bill, weak-key mapping, normalization example and observed index choice.

## D1 native diagrams

1. Construct native editable draw.io shapes, connectors and labels from the full catalogues and existing vectors. Keep the original files and plan separate native draw.io sources. Open both in draw.io and verify native object editability. A flattened SVG in a draw.io container does not satisfy the handoff. [draw.io native formats](https://www.drawio.com/docs/manual/editor/save-file-formats/).
2. Reconcile all 13 Chen types and 22 relationships, identifying diamonds, weak double rectangles, attributes, key marks and total/partial participation. Show both reading roles, CC-19's exclusive optional complaint association, and an owner-plus-partial-key to logical-PK crosswalk. Assess the complete model. Use labelled native pages with consistent roles and a legend if needed for legibility.
3. Include all 13 relations, all PK/FK fields and 21 FK-to-PK arrows in the relational drawing. Verify actual referenced columns and optionality after D2. Re-export after any approved physical change.
4. Export complete vector PDFs from the editor, then inspect every page. Use draw.io print-to-PDF or the notice's high-resolution PNG alternative if export is unavailable. Keep native sources, editor evidence and export hashes internally. [draw.io export formats](https://www.drawio.com/docs/manual/export/export-diagram/).

## D2 schema freeze and D3 optional work

Use the [M4 implementation plan](../database/SCHEMA_IMPLEMENTATION_PLAN.md), MySQL 8.4.13 baseline, InnoDB, explicit SQL and isolated least-privilege dev/test/capture targets. Freeze the approved 13 relations after a metadata and execution review of bill issue-date reconstruction, conditional keys, invitation redemption, historical charge reconstruction, financial precision, complaint subject and ownership, and restrictive FK actions. Verify cross-record rules in the approved write/seed path. A physical blocker or semantic revision must be documented and approved.

D3 plans a progressive bill procedure that follows the approved slots, tariff and half-up paise rules, a narrowly scoped trigger protecting immutable successful payments, a successful committed mutation, and a non-error controlled rollback. Use a fresh read to verify outcomes. Keep an expected trigger rejection outside the success-only script unless it is safely handled. A missing optional demo does not waive bill accuracy or required integrity.

## D4 deterministic sample targets

Use October–November 2026 billed months and an explicit Asia/Kolkata reporting as-of date of **6 December 2026**. These are target counts. D4 will record actual counts and verify the closed-month calendar.

| Relations | Proposed data and variation |
| --- | --- |
| Consumers and meters | 18 synthetic profiles and 18 unique serials, with multiple meters at some profiles. Keep inactive or unmetered profiles where useful. Q01 adds a separate disposable unused row that Q03 removes. |
| Meter readings | 54 readings for two complete billed cycles on 18 meters, one baseline each. Include equal and fractional cumulative observations and exact measured month-end slots. |
| Tariff versions and slabs | Two published versions effective in October and November, with four contiguous slabs each. Use the approved illustrative rates for the first version. Eight slab rows and two versions are natural low-count reference tables. |
| Bills and bill items | 36 issued bills, one fixed charge per bill, energy rows for positive allocations. Include the illustrative 350 kWh October bill at ₹1,825, zero use, exact boundaries, fractions and historical original rates. |
| Payments | At least 24 successful postings with unique references and tokens. Include unpaid, partial, fully paid and multiple-installment cases. Include unpaid bills both before and after their due date as of 6 December. |
| Complaints and events | At least 15 complaints and 24 events with general, owned-bill and owned-meter context. Include OPEN, IN_PROGRESS, RESOLVED, CLOSED and reopened histories. |
| Accounts, invitations and audit | Target 17 accounts including two admins, 15+ historical grants and 15+ attributable audit events. Use explicitly synthetic addresses in the reserved .invalid namespace and non-usable verifier fixtures. |

Use fictional identities and Bengaluru locality names such as Jayanagar, JP Nagar and Yelahanka in fixture descriptions or complaint text. The approved schema has no locality field. Preserve recorded ownership and note visibility. Generate financial fixtures through the approved procedure when practical. Otherwise calculate them deterministically and independently reconcile kWh, rounded line amounts, totals, paid amount and balance before insertion and after loading. For prior-month tariff publication and overdue examples, assign a coherent historical event timeline in the isolated seed. Where real-time routines cannot recreate old issue or publication instants, insert independently reconciled historical sample facts through the approved seed path. Keep production time guards intact. Record counts before Q01 and after Q03. Use no real personal data or credentials.

Use the [compliance matrix](DEADLINE_REQUIREMENTS_TRACEABILITY.md), [query plan](SQL_ASSESSMENT_QUERY_PLAN.md), [evidence plan](SUBMISSION_EVIDENCE_PLAN.md) and [checklist](SUBMISSION_CHECKLIST.md) for handoff.
