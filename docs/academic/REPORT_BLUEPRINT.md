# Academic report blueprint

Use **Electricity Bill Management System** as the academic title and **VoltLedger** as the product name within the report. This blueprint follows the [faculty DBMS report template](../references/dbms-report-format.pdf), inspected across all 34 physical PDF pages. The page references below are physical PDF page numbers. Page 32 is a blank appendix continuation with a running header and footer.

## Formatting and submission checks

| Item | Template instruction and VoltLedger action |
| --- | --- |
| Paper and margins, p. 1 | A4. Left 1.25 inches for binding. Top, right and bottom 1 inch each. |
| Typography, p. 1 | Times New Roman throughout. Body 12 pt. Chapter titles centred, bold, 16 pt. Section headings bold, 14 pt. Subsection headings bold, 12 pt. |
| Paragraphs, p. 1 | 1.5 line spacing, justified text and no large blank gaps. Compose original project-specific prose. |
| Labels and captions, p. 1 | Sections use chapter numbering such as 1.1 and 1.2. Figure captions sit below figures and use “Fig. 3.1” style. Table captions sit above tables and use “Table 2.1” style. Refer to every figure and table in the text. |
| Pagination and navigation, pp. 1, 2–11 | Use automatic lower-case Roman front-matter numbers and Arabic numbering from Chapter 1 starting at 1. Follow the TOC example with the cover unnumbered and certificate as i. The exported template displays Arabic numbers in parentheses in front-page footers, although its written instruction and TOC examples specify Roman. Apply the written rule and confirm before final submission. Refresh the TOC and lists after pagination. |
| Running title, pp. 1, 12–34 | Replace the chapter header placeholder with the academic title. Preserve chapter labels and department/year footer pattern. Keep title, year, department and guide consistent across the packet. |
| Length, p. 1 | 25–35 pages excluding front matter. Confirm whether references and the institutional appendix count toward the limit. Aim for 26–28 pages across Chapters 1–8 so the body and end matter can fit either interpretation. |
| Template cleanup, pp. 1–11 | Replace square-bracketed placeholders, remove yellow highlights and guidance boxes, and delete the instruction page before printing. Adjust the fourth student slot throughout for a team of three. Confirm the team roster and faculty fields prior to export. |
| Visuals, pp. 1, 16–20, 27–28 | Use legible diagrams and clear, full-width screenshots. The template suggests draw.io, Lucidchart or Workbench for diagrams. Use a Chen editor or drawing tool for the conceptual model and a schema tool or drawing tool for FK-to-PK arrows. Inspect every page of the final export at readable size. |
| Citations, p. 30 | IEEE numeric citations in first-citation order. Cite DBMS textbooks, papers when relevant and official documentation for the versions actually used. Use verified sources for any statistics. |

## Front matter

| Order | PDF pages | Required content |
| --- | --- | --- |
| Cover | 2 | VTU and institution identity and supplied logos, uppercase academic title, DBMS (1BCS303), Third Semester BE CSE, student names and USNs, guide and designation, 2026–2027. |
| Certificate | 3 | Institutional text and logo, title, student names and USNs, guide and division-head signature blocks. Use faculty-supplied names and approval only. |
| CCA evaluation rubric | 4 | Faculty-use rubric, title and batch fields. Preserve all five COs and three rating levels. |
| CCA marks allotment | 5 | Faculty-use student/USN and CO1–CO5 columns, total, remarks, course coordinator signature and date. Leave assessment entries for faculty. |
| Declaration | 6 | Original-work declaration, location and date, roster with USN, photographs and signatures. Keep private copies of signed personal records through the faculty-approved submission channel. |
| Acknowledgement | 7 | Actual contributors and confirmed designations. Check the principal, HoD, division head, guide/coordinator and student placeholders. |
| Abstract and keywords | 8 | 250–300 words in three short paragraphs covering the problem, system/users/modules/stack, and database design, tested results and outcome. Follow with keywords. Keep citations, figures, tables and bullets out of the abstract. |
| TOC, List of Figures, List of Tables | 9–11 | Include all actual chapter and section headings, front matter entries, references and appendix. List figures and tables with final page numbers and add one row per screenshot used. |

## Chapter and end-matter plan

M1 produced report-ready text with the prescribed headings in [Chapter 1 Introduction](CHAPTER_01_INTRODUCTION.md) and [Chapter 2 Requirement Specification](CHAPTER_02_REQUIREMENT_SPECIFICATION.md). Integrate the drafts into the formatted report at M14 and update with verified outcomes only when available.

| Report section | PDF pages | VoltLedger content and inputs |
| --- | --- | --- |
| Ch. 1 Introduction | 12–13 | 1.1 Overview with 2–3 domain paragraphs after concise DBMS context. 1.2 Motivation in 4–6 bullets or a short paragraph about reading, billing and complaint errors. 1.3 Problem Statement in 1–2 paragraphs. 1.4 Objectives for ER, 3NF, MySQL, SQL reporting, CRUD and secure login. 1.5 Scope and Limitations including simulation and local deployment. 1.6 Relevance to SDG 9, Industry, Innovation and Infrastructure, in 2–3 sentences connecting traceable, dependable billing records to reliable digital infrastructure. Claims about real utility outcomes require evidence. |
| Ch. 2 Requirement Specification | 14–15 | 2.1 Functional Requirements, each with a bold label and 1–2 sentences. 2.2 Non-Functional Requirements for performance, reliability and consistency, security, usability, maintainability and scalability. M1 defines a future single-user p95 target of at most 3 seconds for selected read interactions on the documented local fixture. 2.3 Hardware and Software Requirements, Tables 2.1–2.2, distinguishing actual environment from any established minimum. Registration, Bootstrap, Flask and MySQL 8.0 are examples in the template. |
| Ch. 3 System Analysis and Design | 16–17 | 3.1 Existing System and Proposed System. 3.2 System Architecture with three-tier Fig. 3.1. 3.3 Module Description with short Admin (§3.3.1) and User (§3.3.2) descriptions and planned module diagrams Figs. 3.2 and 3.3. Cover payments and reports in the relevant modules. 3.4 Data Flow Diagram with Level-0 context Fig. 3.4 showing external actors, the system process and interacting data flows. |
| Ch. 4 Database Design | 18–20 | 4.1 Chen ER Fig. 4.1 with entity rectangles, attribute ellipses, underlined keys, relationship diamonds, weak-entity double rectangles where applicable, participation and ratios on every relationship. 4.2 Entities and Attributes in Table 4.1 with key marked and relationships listed. 4.3 Relational Schema with FK→PK Fig. 4.2 and ER-to-relation mapping. 4.4 Normalisation with a complete worked example from an unnormalised electricity-billing record, functional dependencies, candidate keys and decomposition through 1NF/2NF/3NF, plus checks across the full schema. 4.5 Constraints and per-major-table data dictionary (Table 4.2 onward) with column, type, constraints and description. Explain domain, key, referential and other constraints and justified delete policies. |
| Ch. 5 Implementation | 21–24 | 5.1 Database Tool (Back End), MySQL and actual client tools. 5.2 Front End and Connectivity, 1–2 short paragraphs per tool actually used and the server-only connection path. 5.3 Table Creation with actual DDL for major tables and optional SQL listing in an appendix. 5.4 SQL Queries and Query Optimisation detailed below. 5.5 Front-end Integration: CRUD and Error Handling with Table 5.1 mapping operation, screen/form, SQL and validation/error behavior. 5.6 Triggers, Stored Procedures and Transactions (Optional), with §5.6.1–3 used as applicable and supported by actual evidence. |
| Ch. 6 Testing | 25–26 | 6.1 Unit Testing, Table 6.1. 6.2 Integration and System Testing, Table 6.2. 6.3 Edge-Case Testing of Queries, Table 6.3. Use test ID, feature, input/condition, expected result and actual status. Keep measured results and evidence links. Include empty, duplicate, invalid, FK and NULL/missing cases. |
| Ch. 7 Results and Snapshots | 27–28 | Real implementation captures with a caption below and 1–2 sentences each. Begin with Home and Login if available, then include role dashboards and important bill, payment and complaint workflows. Show each CRUD action separately and at least one clear error. Include useful search and reports, stored tables and main query outputs in Workbench. Show invitation-based enrollment if captured from the delivered system. |
| Ch. 8 Conclusion and Future Enhancements | 29 | 8.1 Conclusion in 1–2 paragraphs relating verified results and DBMS concepts to §1.4. 8.2 Future Enhancements grounded in actual scope boundaries. |
| References | 30 | IEEE bibliography for actual sources. The sample textbooks, MySQL and Flask entries illustrate formatting. |
| Institutional appendix | 31–34 | Preserve the department-provided Vision, Mission M1–M3, PEO1–PEO3, PSO1–PSO2 and PO1–PO11 with their official wording. The template gives PO1 Engineering Knowledge, PO2 Problem Analysis, PO3 Design/Development of Solutions, PO4 Investigations, PO5 Tool Usage, PO6 Engineer and the World, PO7 Ethics, PO8 Team Work, PO9 Communication, PO10 Project Management and Finance and PO11 Life-Long Learning. Remove unintended blank pagination if faculty permits. Confirm placement of any optional full SQL appendix. |

## SQL and evidence plan

Section 5.4 asks for “at least 6–8 meaningful queries,” with one-line purpose and output screenshot per query. Use eight representative queries in the report to cover the specified mix independently. From the planned [SQL portfolio](../planning/PROJECT_MASTER_PLAN.md#sql-portfolio), select Q01, Q03 and Q04 for INSERT/UPDATE/DELETE, Q05 and Q06 for joins, Q09 and Q11 for nested queries and Q12 for aggregate/GROUP BY/HAVING. Include the optimization demonstration Q15 in §5.4.5 with its own plan capture. Retain the full project portfolio in the repository. Use §5.4.1 for DML, §5.4.2 for joins, §5.4.3 for subqueries, and §5.4.4 for aggregate and reporting queries.

For §5.4.5, show the executed `EXPLAIN` output before and after an index change in a test copy, record row estimates and selected access paths, and explain the observed result and fixture limits. Identify real query outputs and all figure and table references at editorial review. Template sample SQL and Pass entries serve as examples only.

The [traceability matrix](../planning/REQUIREMENTS_TRACEABILITY.md) identifies planned inputs by requirement and report section. Before release, reconcile report DDL with migrations, each screenshot with a proof run, each test status with an execution record, and all front matter with the faculty-approved team and signatures.
