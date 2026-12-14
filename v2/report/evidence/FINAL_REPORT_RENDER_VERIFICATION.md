# DOCX and PDF review

14 December 2026 · T05 · final review copy

**Result.** Both files open successfully. The export has 47 portrait A4 pages. Physical page 1 has no printed number, pages 2–12 show i–xi and pages 13–47 show 1–35. The 12 Word sections retain 1.25-inch left and 1-inch top, bottom and right margins. Chapter headers carry the project title. All footer numbers are continuous within each sequence.

The base DOCX opens as an editable package and round-trips in memory. Original institution images match the template, both CCA tables match by text, and the 27 departmental appendix elements match in order. Blank lines and roster tables are editable. No form is signed. The 48 chapter, section and end-matter entries, 40 figure captions and 14 table captions use 102 bookmarked PAGEREF fields. The eight preliminary rows have fixed Roman labels. All headings, page numbers, list values, chapter-based sequences and first-citation order were compared after rendering. Table headers repeat and generated rows disallow splitting.

LibreOffice Writer exported losslessly with image reduction disabled. PDFium rendered every page at one pixel per point. Each page was inspected individually. The page hashes in [the review record](../scripts/final/reviewed-pages.sha256) identify those images. Earlier layout passes exposed detached diagrams, result panels and payment lines. SQL wrapping and page allocation were corrected. The last replacement of the Workbench figure changed only physical pages 11 and 42. Both were inspected again and all 45 other rendered image hashes agreed.

PDF text is selectable on each page. The extracted typeset text uses Times New Roman. Section and chapter sizes were checked against Word XML. Captions, compact grids and 10 pt technical listings use tighter spacing than the 12 pt, 1.5-spaced prose. Source artwork retains its own typography. The eight bibliography hyperlinks resolve to the intended URL strings. Brackets occur in citations, online references and the TypeScript example only. No highlighted template guidance, broken glyph in extracted text, outdated implementation status or visible secret was found. The exporter reported embedded colour-profile warnings on legacy PNGs. Page inspection found no missing or corrupted illustrations.

Every report screenshot uses a full-width native Word view of the relevant panel. This focuses on the evidence within tall browser captures and large Workbench windows. Complete original images are embedded, with unaltered source bytes checked against their hashes. A [standalone figure viewer](FINAL_REPORT_FULL_FIGURES.html) provides native-size access to the entire images, including the design drawings. The smallest diagram labels and Workbench headers warrant zoom or a full-size proof. The original appendix ends with two outcomes and intentional white space. No extra page was added.

## Page inspection log

| Physical page | Printed label | Inspection focus | Result |
| --- | --- | --- | --- |
| 1 | Cover | Cover title, logos, T05 and Batch 2, year and blank roster | Reviewed |
| 2 | i | Certificate, unsigned notice and both signature spaces | Reviewed |
| 3 | ii | CCA rubric and five assessment components | Reviewed |
| 4 | iii | Marks table, remarks and coordinator line | Reviewed |
| 5 | iv | Declaration, editable date, photographs and signatures | Reviewed |
| 6 | v | Acknowledgement, guide fields and student lines | Reviewed |
| 7 | vi | Three abstract paragraphs and separate keywords | Reviewed |
| 8 | vii | Contents through Chapter 4 | Reviewed |
| 9 | viii | Remaining contents including end matter | Reviewed |
| 10 | ix | Design, schema and SQL figures | Reviewed |
| 11 | x | Twenty-two results figures including the new catalogue | Reviewed |
| 12 | xi | Fourteen numbered tables | Reviewed |
| 13 | 1 | Chapter 1 overview and six motives | Reviewed |
| 14 | 2 | Problem, six objectives, scope and SDG 9 | Reviewed |
| 15 | 3 | Chapter 2 functional requirements F01–F13 | Reviewed |
| 16 | 4 | Quality requirements, hardware and software | Reviewed |
| 17 | 5 | Chapter 3 identity separation and three tiers | Reviewed |
| 18 | 6 | Role modules and Level-0 arrows | Reviewed |
| 19 | 7 | Chapter 4 certified Chen drawing and weak entity | Reviewed |
| 20 | 8 | Entity inventory and certified FK schema | Reviewed |
| 21 | 9 | Worked normalisation and paid projection | Reviewed |
| 22 | 10 | Seven 3NF arguments and constraints | Reviewed |
| 23 | 11 | Four dictionary tables and September calculation | Reviewed |
| 24 | 12 | Three dictionary tables and complaint exclusivity | Reviewed |
| 25 | 13 | Chapter 5 bound execution and two DDL statements | Reviewed |
| 26 | 14 | Three DDL statements and exact allocation excerpt | Reviewed |
| 27 | 15 | Two DDL statements and payment procedure excerpt | Reviewed |
| 28 | 16 | Q01 and Q02 grids, Q03 dependency query | Reviewed |
| 29 | 17 | Q03 deletion, rollback and Q04 paired result | Reviewed |
| 30 | 18 | Q05 and Q06 paired result columns | Reviewed |
| 31 | 19 | Q07 and Q08 output, grouping and filter | Reviewed |
| 32 | 20 | Four O01 panels, comparison and index cleanup | Reviewed |
| 33 | 21 | CRUD table, procedures and locked read | Reviewed |
| 34 | 22 | Chapter 6 unit and integration cases | Reviewed |
| 35 | 23 | Edge cases, local measurements and sampling scope | Reviewed |
| 36 | 24 | Chapter 7 home, login and activation forms | Reviewed |
| 37 | 25 | Role dashboards and separate canonical reconciliation | Reviewed |
| 38 | 26 | Four CRUD results for profile 49 | Reviewed |
| 39 | 27 | Validation, search, protected deletion and registration | Reviewed |
| 40 | 28 | Reading, October rates and exact estimate | Reviewed |
| 41 | 29 | Issue confirmation, allocations and first payment | Reviewed |
| 42 | 30 | Case resolution, October reporting and seven catalogue rows | Reviewed |
| 43 | 31 | Chapter 8 conclusion and future work | Reviewed |
| 44 | 32 | Eight references and live link targets | Reviewed |
| 45 | 33 | Vision, Mission, educational and specific outcomes | Reviewed |
| 46 | 34 | Programme outcomes 1 through 9 | Reviewed |
| 47 | 35 | Programme outcomes 10 and 11, original final spacing | Reviewed |

## Export identity

| File | Bytes | SHA-256 |
|---|---:|---|
| [DOCX](../output/VoltLedger_Final_DBMS_Mini_Project_Report.docx) | 14,722,367 | `4a933d6d994aad24a92317c65e24c19e220f91ee9c141a70c4723259254f90df` |
| [PDF](../output/VoltLedger_Final_DBMS_Mini_Project_Report.pdf) | 14,680,490 | `a87c2b7143c3f42e3b78f63fb84c81fa398dffa8d6a3e7ee6427559560881c5e` |

Desktop Microsoft Word and a physical printer were not run. The reviewed PDF fixes the inspected appearance. New personal entries or a different layout engine can change wrapping. Review the filled version before printing.
