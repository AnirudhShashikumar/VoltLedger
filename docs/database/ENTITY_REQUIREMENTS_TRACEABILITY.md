# Entity and requirements traceability

The [M1 SRS](../planning/SOFTWARE_REQUIREMENTS_SPECIFICATION.md), [business rules](../planning/BUSINESS_RULES.md), [use cases](../planning/USE_CASE_SPECIFICATION.md) and [acceptance cases](../testing/REQUIREMENTS_ACCEPTANCE_CASES.md) define the source IDs. Each row lists the conceptual representation and the checks that exercise it. Qualities that do not introduce business state have named implementation or verification gates.

## Functional and business mapping

| Source requirements | Types and relationships | Rules, workflow and acceptance |
| --- | --- | --- |
| FR-AUTH-01, FR-AUTH-02, BR-AUTH-01 | USER_ACCOUNT, ENROLLMENT_INVITATION, CONSUMER, AUDIT_EVENT; R01–R04, R22 | CC-01–CC-03, CC-18, CC-22. UC-01. RAC-01–RAC-03, RAC-30. M7 implements credentials, sessions, revocation and request-level checks. |
| FR-CONSUMER-01, FR-CONSUMER-02, BR-RETENTION-01 | CONSUMER, USER_ACCOUNT, METER, BILL, PAYMENT, COMPLAINT, AUDIT_EVENT; R01–R02, R05, R08, R15, R17, R22 | CC-03–CC-04, CC-18, CC-21–CC-22. UC-02, UC-15. RAC-03–RAC-04, RAC-25–RAC-26, RAC-35. |
| FR-METER-01, BR-METER-01, BR-METER-02 | METER, CONSUMER, METER_READING; R05–R07 | CC-04–CC-07. UC-03, UC-05. RAC-05–RAC-06, RAC-10, RAC-26, RAC-28. |
| FR-READING-01, FR-READING-02, BR-READING-01, BR-READING-02, BR-CALENDAR-01 | METER_READING, METER, BILL, AUDIT_EVENT; R07–R10, R22 | CC-05–CC-10. UC-03–UC-05. RAC-05–RAC-12, RAC-18, RAC-35. Preserve chronology and last-day measured slots. |
| FR-TARIFF-01, BR-TARIFF-01, BR-TARIFF-02 | TARIFF_VERSION, TARIFF_SLAB, BILL, AUDIT_EVENT; R11–R14, R22 | CC-11–CC-14, CC-21–CC-22. UC-06. RAC-15–RAC-16, RAC-25, RAC-35. |
| FR-BILL-01, FR-BILL-02, BR-BILL-01, BR-BILL-02, BR-BILL-03 | BILL, BILL_ITEM, METER, METER_READING, TARIFF_VERSION, TARIFF_SLAB, PAYMENT, AUDIT_EVENT; R05, R07–R15, R22 | CC-08–CC-15, CC-18. UC-07–UC-08. RAC-03, RAC-09, RAC-11–RAC-19, RAC-22, RAC-29. |
| FR-PAYMENT-01, BR-PAYMENT-01, BR-PAYMENT-02 | PAYMENT, BILL, USER_ACCOUNT; R01, R05, R08, R15–R16 | CC-16–CC-18. UC-09–UC-11. RAC-03, RAC-19–RAC-22, RAC-29. M5 chooses posting serialization and token claims. |
| FR-COMPLAINT-01, FR-COMPLAINT-02, BR-COMPLAINT-01, BR-COMPLAINT-02 | COMPLAINT, COMPLAINT_EVENT, CONSUMER, USER_ACCOUNT, METER, BILL; R01, R05, R08, R17–R21 | CC-18–CC-20. UC-12–UC-14. RAC-03, RAC-23–RAC-24, RAC-29, RAC-35. |
| FR-REPORT-01, FR-REPORT-02, BR-REPORT-01 | BILL, BILL_ITEM, PAYMENT, METER, METER_READING, COMPLAINT, COMPLAINT_EVENT and owner scope. R05, R08–R10, R13, R15, R17, R20 | CC-15, CC-18, CC-20. UC-08, UC-16. RAC-03, RAC-22, RAC-27–RAC-28, RAC-31–RAC-32. Reports and exports are projections assembled in M11, without a new persistent entity. |
| FR-AUDIT-01 | AUDIT_EVENT, USER_ACCOUNT, PAYMENT, COMPLAINT_EVENT; R16, R21–R22 | CC-10, CC-21–CC-22. UC-02–UC-07, UC-12–UC-15. RAC-09, RAC-25, RAC-29–RAC-30, RAC-35. |
| FR-RECORD-01 | CONSUMER, METER, METER_READING, TARIFF_VERSION, TARIFF_SLAB, AUDIT_EVENT and dependants; R01–R02, R05–R20, R22 | CC-03, CC-10, CC-13, CC-21–CC-22. UC-15. RAC-04, RAC-25–RAC-26, RAC-35. |

The [scenario validation](CONCEPTUAL_MODEL_VALIDATION.md) exercises ownership, history and transaction boundaries that span these rows. Persistence mechanisms for credentials, sessions, reporting, backups and enforcement do not require extra core entities. M1 mapped all 12 mandatory academic obligations. This milestone provides the actual model against AC-03 and the business coverage needed for AC-02 and later schema gates AC-04/AC-05.

## Non-functional requirements

| Source | Model contribution or planned implementation |
| --- | --- |
| NFR-SEC-01 | Persist identities and scope via R01, R05, R08, R15–R22; CC-01–CC-03, CC-18, CC-22. M4/M7/M13 implement/review grants, credential hashing, sessions and server checks. RAC-30. |
| NFR-INTEGRITY-01 | Conceptual identifiers and CC-04–CC-22. M3–M6 map and test enforceable keys, operation guards and exact money. RAC-07, RAC-14–RAC-17, RAC-21, RAC-25. |
| NFR-REL-01 | Committed-only BILL, BILL_ITEM, PAYMENT and COMPLAINT_EVENT; CC-13–CC-17, CC-20, CC-22. M5/M13 verify atomicity/replay. RAC-17, RAC-20–RAC-21, RAC-29. |
| NFR-PERF-01 | Workload derives from bill, owner/period and report paths. M11–M13 test the target on seeded data. RAC-31. |
| NFR-USABILITY-01 | Role-appropriate workflow errors and empty states are M8–M13 interface checks. RAC-04, RAC-27, RAC-29, RAC-32. |
| NFR-ACCESS-01 | Accessible navigation, labels and report alternatives are M8–M13 interface checks. RAC-32. |
| NFR-RESP-01 | Viewport targets are M8–M13 interface checks. RAC-32. |
| NFR-MAINTAIN-01 | Catalogued identifiers, role semantics and nonlocal constraints support one authoritative implementation per fact. M4/M7/M13 prove reproducible setup and versioning. RAC-33. |
| NFR-AUDIT-01 | Actor and append-only event provenance through R16, R21–R22, CC-10, CC-22. RAC-09, RAC-25, RAC-35. |
| NFR-REPRO-01 | Conceptual fixture examples have stable business identities. M6/M12–M13 create deterministic data and execution evidence. RAC-33. |
| NFR-RECOVERY-01 | Retained facts and reconstructed projections guide restore reconciliation. M6/M13 implement the local drill and report actual retention/restore evidence. RAC-34. |

## Coverage disposition

All 17 functional requirements, 17 business rules, 11 quality requirements, 16 use cases and 35 acceptance scenario IDs are covered by the rows above. Every accepted type maps to at least one approved requirement in the [entity catalogue](ENTITY_CATALOGUE.md). Acceptance cases for HTML behavior, performance, privilege configuration and restoration remain future checks.
