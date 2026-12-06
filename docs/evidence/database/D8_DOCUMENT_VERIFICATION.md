# D8 document verification

**6 December 2026.** The 29-page A4 submission PDF and its editable DOCX cover the approved Chen design, complete relational mapping, worked normalisation, individual 3NF proofs, physical table descriptions and verified execution. The PDF contains an unnumbered cover, contents page i and body pages 1–27. [Staged PDF](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/03_Normalisation_and_Table_Descriptions.pdf) · [Editable DOCX](../../academic/03_Normalisation_and_Table_Descriptions.docx)

## Faculty requirements A1–A8

Document page numbers below are the printed numbers. For artifact 03, add two to find the physical PDF page. Page numbers for artifacts 01 and 02 are physical PDF pages.

| Faculty item | Final evidence | Verified coverage |
| --- | --- | --- |
| A1 Entities, attributes and identifiers | 03 §§2.1–2.2 pp. 2–3 and §3.4 p. 7. 01 pp. 2–4. | All 13 entities, conceptual attributes, nine strong identifiers, four weak identifiers and the implemented PK for each relation. |
| A2 Cardinality and participation | 03 §§2.3–2.4 pp. 4–5. 01 p. 1. | All 22 relationships and both endpoint bounds. Includes meter recursion, the distinct opening and closing roles, four identifying links and guarded parent minimums. |
| A3 Diagram authoring | 01 pp. 1–4 and its native draw.io source. 03 §2 p. 3 references the companion sheets. | D1 editor and export evidence confirms the native draw.io workflow. The four staged pages open and match the preserved export. |
| A4 ER-to-relational mapping | 03 §§3.1–3.4 pp. 6–7. 02 pp. 1–3. | Maps all 13 entities, optional paths, weak keys and recursive replacement. The schema notation gives all 88 stored attributes with PK and FK markings. |
| A5 Normalisation to 3NF | 03 §§4–6 pp. 8–14. | Candidate keys and FD basis, January B-501 through UNF, 1NF, 2NF and 3NF, and a 1NF–3NF justification for each relation. |
| A6 Final relational diagram | 02 pp. 1–3. 03 §3.4 p. 7 and §8.3 p. 24. | The D2 diagram locates all 21 child FK arrows and parent PKs. Table 8.3 resolves every endpoint and nullability. |
| A7 Constraints and referential actions | 03 §4 p. 8 and §§7–8 pp. 15–25. | All 13 PKs, 17 AKs, 21 FKs with both NO ACTION rules, 68 required columns, 20 nullable columns, 21 named CHECKs, eight scoped unique indexes and defaults. Guarded invariants are identified in §8.4. |
| A8 Table descriptions | 03 §7 pp. 15–22, Tables 7.1–7.13. | Each physical table has a description, sample count and key/check notes. All 88 rows give exact MySQL types and constraints. |

All eight academic items have evidence in the three staged design artifacts. [Chen PDF](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) · [Relational PDF](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf) · [Native Chen source](../../database/diagrams/drawio/VoltLedger_Chen_ER.drawio) · [Native relational source](../../database/diagrams/drawio/VoltLedger_Relational_Schema.drawio)

## Export and content checks

- Authored native Word headings, tables, captions, and page references, then exported with the bundled LibreOffice renderer. The export embeds the locally installed Times New Roman regular, bold and italic faces.
- Rendered and visually inspected all 29 pages, including the cover, contents, worked example, all 13 dictionary tables and the last page. Revised cramped columns and short continuations, then re-rendered and checked every changed page. Verified pagination, readable tables and full captions.
- Reopened the final PDF and extracted searchable text from each page. Checked contents links and page references, all 13 dictionary captions, all 88 names and physical types, 21 named CHECKs, 21 FK paths and eight scoped indexes. The editable dictionary matched the live D2 column order, nullability, defaults, key flags and collations. Reviewed the publication for credentials, personal placeholders and internal filesystem paths.
- The worked example separates five bill lines from two payment postings. A flat join gives ten rows and inflated totals of INR 3,650.00 and INR 9,125.00. The decomposition explains the partial and transitive dependencies independently of that fan-out and preserves reconstruction at the proper grain.
- Read-only verification in both schemas confirmed byte-identical D2 metadata, 532 original rows each and all 13 D4 relation fingerprints. The combined fixture hash is `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. Original faculty files, the two native diagrams and two staged diagram PDFs, and all 12 staged D7 image hashes matched. Git whitespace checks passed. [D2 metadata](D2_SCHEMA_METADATA.tsv) · [D4 fingerprints](D4_DEVELOPMENT_PARITY.tsv) · [D7 checksums](D7_SCREENSHOT_INVENTORY.tsv)

| Artifact | SHA-256 |
| --- | --- |
| Staged PDF | `2cd831a9a0c92d5c9d93f6a10e8ed02713ea075c82a4a2df803ba7f45392fc1e` |
| Editable DOCX | `2ce8d816d231eab508d5c1bacfefbbdb67842de94f856e1b68798fc953c936c2` |

The cover uses the verified programme, institution, course code and academic year. Team and personal fields were omitted. The staging folder retains `TXX` pending the confirmed team number. D9 remains the next approval gate for the consolidated SQL and package audit. The exact faculty cutoff, team number and official upload location remain handoff inputs.
