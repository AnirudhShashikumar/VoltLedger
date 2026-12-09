# CCA assessment strategy

For the seven-entity revision, use the [V2 course and intermediate assessment crosswalk](../../v2/docs/REQUIREMENTS_TRACEABILITY.md#course-requirements-and-assessment). The original demonstrations below describe the V1 planning baseline.

The [faculty assessment image](../references/assessment-rubric.png) defines five CO components of 2 marks each, 10 total. The [report template](../references/dbms-report-format.pdf), physical pp. 4–5, supplies the faculty-use evaluation and allotment pages and the performance descriptors. Ratings are Excellent (2), Good (1.5) and Average (1). All ratings remain for faculty evaluation.

## Exact criteria from the assessment image

| CO | Component | What will be assessed | Maximum |
| --- | --- | --- | --- |
| CO1 | Requirement Analysis & Documentation | Problem statement clarity; functional and non-functional requirements; report quality and format | 2 |
| CO2 | ER Diagram & Conceptual Design | Entities and attributes; relationships and cardinality; completeness; notation correctness | 2 |
| CO3 | SQL Query Development | Query correctness; use of joins and subqueries; query optimisation; handling edge cases | 2 |
| CO4 | Normalization & Schema Design | 1NF / 2NF / 3NF applied; elimination of redundancy; key constraints (PK/FK); schema documentation | 2 |
| CO5 | Application Integration (Front-end) | DB–UI connectivity; CRUD operations; user interface design; error handling | 2 |

## How the template describes performance

Paraphrased from physical PDF p. 4. Use the Excellent column as a review target and capture evidence before making a claim.

| CO | Excellent (2) | Good (1.5) | Average (1) |
| --- | --- | --- | --- |
| CO1 | Clearly stated problem, all functional and non-functional requirements, well structured report. | Sound problem, most requirements and organized report with minor gaps. | Vague problem, incomplete requirements and weak structure or detail. |
| CO2 | Accurately identified entities, attributes and relationships, proper cardinality and notation, complete diagram. | Most entities and relationships correct, with minor notation or completeness issues. | Missing entities, incorrect cardinalities and several omissions. |
| CO3 | Syntactically correct SQL, efficient joins/subqueries/aggregates and handled edge cases. | Mostly correct SQL and appropriate joins, with minor inefficiencies or missing edge cases. | Incorrect queries, limited joins and several syntax or logic errors. |
| CO4 | Fully 3NF, redundancy removed, PK/FK clearly defined and documented. | Mostly 2NF/3NF, largely correct keys and minor residual redundancy. | Partially normalized with remaining redundancy and incompletely specified keys. |
| CO5 | Full database integration, all CRUD operations work, clean interface and robust errors. | Database connected and most CRUD works, with basic interface and limited error handling. | Partial integration, failing operations, minimal interface and poor error handling. |

## Demonstration and evidence sequence

| ID | Demonstration step | What to point to |
| --- | --- | --- |
| D01 | State topic 21, list measurable requirements and show the report structure. | Requirements, business rules, SDG 9 explanation and report review. CO1. |
| D02 | Walk through a consumer with meters, consecutive readings to bill, tariff version and slabs, payments, complaint and its history in Chen notation. | Entities, keys, relationships, cardinalities, participation, approved exceptions. CO2. |
| D03 | Map the same workflow into the schema. Walk through a repeating billing record and its 1NF–3NF decomposition. Show a real FK rejection. | Candidate keys and FDs, FK→PK diagram, table dictionary and constraints output. CO4. |
| D04 | Run a prepared selection of joins, scalar/correlated subqueries and reports. Compare plans and show selected empty/duplicate/invalid outcomes. | Q05–Q06, Q09, Q11–Q12 and Q15; query outputs and tests. CO3. |
| D05 | Sign in as administrator. Create, retrieve, edit and actually delete a disposable record. Attempt a dependency-protected deletion or duplicate entry. | Four distinct screenshots, clear errors, persistence and FK verification. CO5. |
| D06 | Generate the illustrative ₹1,825 bill from readings 1250 and 1600. Show the consumer’s bill lines, record a partial payment and complete a complaint transition. | Reading and tariff lineage, accurate balance, receipt, history, role-separated screens and underlying SQL. CO3/CO5. |
| D07 | Verify an ownership rejection, a failure rollback and concurrent payment protection. Show an admin report and the case log. | Authorization, atomicity, report reconciliation and actual case results. CO3/CO4/CO5. |

## Evidence rules for scoring review

Use the [requirements matrix](REQUIREMENTS_TRACEABILITY.md) to review each subcriterion against implementation, database concepts, case IDs, demo steps, artifacts and report sections. Rehearse D01–D07 with the reviewed fixture. Keep one clear output per cited SQL query, one real screen capture per CRUD operation and one clear error capture. Document why any query plan changed or stayed the same. Preserve faculty-only fields for the actual assessment.

For viva, be ready to derive the 350 kWh slab bill, explain why 3NF reduces update anomalies, show the difference between two payments and two billed items in a report join, explain a serialized payment and rollback, distinguish Chen from a schema diagram, and show where the server checks object ownership. M0 provides the evidence plan. Faculty scoring and implementation results remain pending.
