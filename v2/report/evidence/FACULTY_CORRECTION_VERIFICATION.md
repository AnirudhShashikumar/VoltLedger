# VoltLedger faculty correction audit

14 December 2026 · All three corrections passed

The source was the manually edited [report](</Users/anirudhshashikumar/Documents/Anirudh/DBMS/DBMS CCA/VoltLedger_Final_DBMS_Mini_Project_Report.docx>). The [timestamped backup](../build/faculty-20261214-225021/VoltLedger_20261214-225021.docx) and source had the same SHA-256 before editing and after delivery.

## Pagination

Microsoft Word for Mac showed 57 pages in the source and 47 in the corrected copy. The original page breakdown comes from a separate LibreOffice render of the source copy. The final counts and destinations come from the local Microsoft Word print-quality export.

| Component | Original pages | Corrected pages | Final physical pages |
|---|---:|---:|---|
| Contents | 4 | 2 | 8–9 |
| Figures list | 4 | 2 | 10–11 |
| Tables list | 1 | 1 | 12 |
| All front matter including cover and lists | 16 | 12 | 1–12 |
| Chapters 1–8 | 37 | 31 | 13–43 |
| References and departmental appendix | 4 | 4 | 44–47 |
| **Whole document** | **57** | **47** | **1–47** |

- **A · PASS.** Reduced cell padding and row heights retained all 56 contents entries, 40 figure entries and 14 table entries. The two figure pages hold 18 and 22 entries. Checked all 110 destinations against the rendered pages. Updated 89 displayed results and retained all 102 live PAGEREF fields. Roman i–xi follows the cover. Arabic 1–35 starts at Chapter 1.
- **B · PASS.** Table 6.2 went from 11 source rows to 15 cases with 15 unique IDs (IT01 to IT15). Table 6.3 went from 20 rows to 22 cases with 22 unique IDs (EC01 to EC22). No blank, duplicate or grouped IDs. Each table fits on one page, with repeating headers enabled and row splitting disabled.
- **C · PASS.** Printed chapter starts changed from 1, 3, 6, 8, 17, 26, 30, 37 to 1, 3, 5, 7, 13, 22, 24, 31. The software requirements table fits on page 4. The schema shares page 8 with the entity table. The tariff and complaint tables finish on pages 11 and 12 without isolated rows. References begin on page 32 and the appendix on 33.

## Test IDs and evidence

The source mixed journey, SQL, export and database identifiers. Sequential category IDs distinguish individual checks. Bold text identifies the specific action or condition in rows sharing the original wording. No new executions or statistics were added. Table 6.1 retained its original IDs.

| Original group | Separate cases in reading order |
|---|---|
| J02 | IT03 create, IT04 find, IT05 edit, IT06 delete |
| J10 | IT13 bill, IT14 receipt |
| CP-03/04 | EC12 both contexts, EC13 neither context |
| J08 | EC20 data, EC21 document |

## Preservation and print review

- Compared the source and final DOCX packages. Only the main document XML changed. All 12 sections, styles, headers, footers, paper dimensions, margins, drawing sizes, 48 image placements and 42 embedded media hashes match. All content before the contents list is unchanged.
- Compared paragraphs in order and table cells against their original rows. Two empty formatting paragraphs were removed. All 8 chapters, 40 figures and 14 numbered tables remain. There were zero unexpected changes to wording, SQL, technical values, test outcomes, personal details, references or appendix content.
- Inspected each of the 47 PDF pages. No accidental blanks, clipped elements, overlapping objects, separated captions, isolated headings, missing evidence or incorrect list references were found. Signature and photograph spaces remain available. Review was on screen. No physical proof was printed.
- No application, database, source report, earlier draft or prior evidence was modified.

## File integrity

| File | SHA-256 |
|---|---|
| Source and backup | `9852e4ad5bef0bda6402944b437f714165dabc43ef9766e3df39873185b6f7c2` |
| [Corrected DOCX](../output/VoltLedger_Final_DBMS_Mini_Project_Report_Faculty_Corrected.docx) | `10d89c98179b36c295ff613bece5f26ab34b790a7e20c9000380669919d186f6` |
| [Word PDF](../output/VoltLedger_Final_DBMS_Mini_Project_Report_Faculty_Corrected.pdf) | `3991bd26511afc5602abb91d5aef1d044ac1027954d41c9c25308b87635561c1` |
