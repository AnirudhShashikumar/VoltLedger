# CHAPTER 2 REQUIREMENT SPECIFICATION

This specification describes the functions required for VoltLedger, the quality criteria for accepting those functions, and the environment envisaged for development and demonstration. Detailed acceptance scenarios and operational rules are maintained in the project requirements documents.

## 2.1 Functional Requirements

- **Registration and authentication.** The system shall allow an invited consumer to enroll in an administrator-provisioned account. Administrators and consumers shall sign in with valid credentials and receive only the access permitted by their role and record scope.
- **Consumer management.** An administrator shall be able to create, view, update and, where eligible, delete consumer profiles. A consumer shall be able to view their own profile and edit permitted contact fields.
- **Meter and reading management.** An administrator shall register a uniquely identified meter, record a baseline, enter eligible monthly closing readings and correct unbilled values subject to checks and audit. Replacement and retirement shall preserve historical meter and billing information.
- **Tariff and bill management.** The system shall allow administrators to configure and publish versioned progressive tariffs with continuous slabs. It shall issue an exact monthly bill containing the applicable tariff, measured consumption and itemized charges, and prevent issuance when the required readings are missing or an identical meter and period has already been billed.
- **Payments and receipts.** An administrator or the associated consumer shall be able to record authorized simulated partial or full payments and view their receipts. The system shall preserve successful postings, prevent duplicate or excessive payments and derive outstanding balances from the issued amount and successful payments.
- **Complaint tracking.** Consumers shall submit and view their own complaints, and administrators shall manage complaint status. The system shall preserve each authorized transition and required resolution notes.
- **Search and reporting.** The system shall provide search and date or status filters appropriate to each role. Administrative reports shall reconcile consumption, billed charges, received payments, outstanding balances and complaints.
- **Audited operations and safe deletion.** The system shall retain attributable records of sensitive changes. An administrator shall be able to delete eligible records and receive a clear error when dependencies or historical protection prevent deletion.

## 2.2 Non-Functional Requirements

- **Security.** Authorization shall be enforced on the server for all protected operations. Passwords shall be hashed, sessions shall expire and be revocable, and database access shall use separate non-root credentials and parameterized statements.
- **Integrity and reliability.** Keys, validation and transaction boundaries shall preserve referential and monetary integrity. A failed operation shall leave no partial bill, payment or complaint transition.
- **Performance.** On the documented single-user local fixture, the future acceptance target for selected read interactions shall be a 95th-percentile elapsed time of at most three seconds. The results shall be reported only after execution under documented conditions.
- **Usability, accessibility and responsiveness.** The interface shall present labelled controls, keyboard focus, clear errors and non-color cues for status. Core workflows shall be usable at 360-pixel and 1280-pixel viewport widths.
- **Maintainability and auditability.** Database changes, requirements and checks shall be versioned. Transaction rules shall have a documented implementation location and sensitive events shall retain actor, time and action.
- **Reproducibility and recovery.** Test data shall be synthetic and repeatable. The planned local backup and isolated restoration rehearsal will reconcile record counts and sampled financial and complaint history.

## 2.3 Hardware and Software Requirements

Table 2.1 records the hardware configuration targeted for the local demonstration. Memory and storage figures are planning estimates for the combined development environment and test artifacts.

**Table 2.1 Hardware Requirements**

| Component | Demonstration requirement |
| --- | --- |
| Processor | ARM64 macOS development host, matching the verified baseline |
| RAM | 8 GB total as a planning allowance for the browser, application server and local MySQL |
| Storage | 10 GB free as a planning allowance for the repository, tool artifacts and synthetic database copies |
| Input and output | Display, keyboard and pointing device for the browser and Workbench demonstration |

Table 2.2 distinguishes the verified development tools from the proposed frontend and server components.

**Table 2.2 Software Requirements**

| Component | Specification |
| --- | --- |
| Operating system | macOS on Apple Silicon, verified development baseline |
| Front end | Proposed Next.js App Router, React, TypeScript, Tailwind CSS and shadcn/ui |
| Back end and connectivity | Node.js v24.14.1 and npm 11.11.0 in the verified environment; proposed Next.js server services and mysql2 |
| DBMS | Local MySQL Community Server 8.4.13 with InnoDB, as recorded in existing environment evidence |
| Database and version tools | MySQL Workbench 26.10.0 and Git 2.54.0 in the verified environment |
| Web browser | Standards-based desktop browser and responsive emulation for the planned demonstration; exact test versions will be recorded during QA |

The [software requirements specification](../planning/SOFTWARE_REQUIREMENTS_SPECIFICATION.md) provides the requirement IDs, priorities, acceptance cases and milestone owners.
