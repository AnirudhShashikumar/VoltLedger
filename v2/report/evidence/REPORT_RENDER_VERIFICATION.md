# Render and verification record

13 December 2026 • T05 • correction review • 46 physical pages

## Method and result

The supplied four-page checklist and 33-page layout PDF were extracted and rendered. The matching DOCX was inspected in document order, including its tables, 13 original sections, headers and footers. Original copies compared equal to the three files in Downloads. The generated file retains 12 sections after removal of the instructions.

The local renderer was bundled LibreOfficeDev 26.8.0.0.alpha0, with a report-local profile, Times New Roman from macOS and lossless PDF export. Microsoft Word is installed. The document was opened through LibreOffice and reopened and serialised in memory through python-docx. No desktop Word session or physical print test was performed. The PDF fixes the layout for this copy. Local Word or printer changes can repaginate it.

Run `sh scripts/render.sh` from v2/report to build and audit the original correction draft. It overwrites the two named exports. For a verification-only pass on this pair run `"$PYTHON" scripts/check.py` followed by `"$PYTHON" scripts/verify.py` using the interpreter specified in the completion report. The successfully tested script writes page PNGs, text and maps to the ignored build directory.

| Check | Observed outcome |
|---|---|
| Editable structure | DOCX ZIP CRC passed. Native text, original logos, headings, 23 Word tables including forms and navigation. No original package part lost. Faculty rubric grid and marks grid text matched the original. All 27 appendix body elements matched in order by text. |
| Page system | All sections 11906 × 16838 twips. Left 1800, right/top/bottom 1440. All 46 PDF pages A4. Cover unnumbered, i–x, then 1–35. Header title and footer number checked on every numbered body page. |
| Font and spacing | PDF text uses embedded Times New Roman regular, italic and bold faces. Main prose is 12 pt, justified, 1.5 lines. Chapters 16 bold centred, sections 14 bold, subsections 12 bold. Compact secondary SQL listings use 10.5 pt, data grids 10.5–11 pt and navigation 11–12 pt. Listing and grid line spacing follows the compact exhibit convention of the template. Original faculty forms retain their own smaller sizes. Graphics keep original lettering. |
| Index and navigation | All 48 chapter, section and end-matter entries, eight front entries, 19 figure entries and 14 table entries compared with the export. The page lists are editable generated tables. PAGE fields supply running numbers. |
| Text | All pages have selectable text. The abstract has 271 whitespace-delimited words excluding heading and keywords, in exactly three paragraphs. Eight numeric references first appear in order. All eight external links are in the DOCX. IEEE citation numbers and Online labels are the only square-bracket content. |
| Safety and cleanup | No template guidance, example database, obsolete personnel names, yellow highlights, local home paths or login credentials observed in the export. Workbench screenshots show synthetic data. The R7 originals use a local test schema label. No credentials appear. |
| Geometry | PDF character bounds checked for side margins, body area and number of pages. Page images checked for clipping, blank pages, page transitions, headings and captions. Compact diagrams should be enlarged for fine print. A3 originals are in assets. |
| SQL and data | All seven table statements and eight assessed SQL files found in both staged SQL and rendered text after ignoring comments on query headers, case and whitespace. All seven dictionary tables match the 42 replay names and types. Three metadata catalogues match. Recomputed 72 bills from 288 allocations using Decimal half-up rounding and summed 54 seed payments at the cutoff. All five reported metrics agreed with replay. |
| Evidence integrity | All 16 release files passed the R9 hash manifest, including all 12 original Workbench PNGs. Their original bytes and the M7.1 PNG are present inside the DOCX. R3 has 138 passing rows and R9 has 126 passing assertions with zero violations. Counts represent different suites. |
| Renderer diagnostics | Initial substitution of Liberation Serif was corrected with a local fontconfig file. Final export emitted non-fatal libpng iCCP profile warnings for the source PNGs. The screenshots decoded, rendered and passed visual inspection. No original image was changed to suppress the warnings. |

## Visual page log

Each rendered page was inspected at page resolution, with changed pages rechecked after corrections. Page numbers in the first column are PDF positions. The last page has the short continuation of the original programme outcomes.

| Physical pages | Printed pages | Review |
|---|---|---|
| 1 | Cover | Both supplied logos, official title and course, four editable lines, guide and year in place. |
| 2–4 | i–iii | Unsigned notice separate from certificate wording, blank signatories and original five-component assessment grids. |
| 5–7 | iv–vi | Declaration, four photo/signature rows, acknowledgement blanks and three-paragraph abstract. Split placeholder in acknowledgement corrected. |
| 8–11 | vii–x | Both contents pages and separate figure and table lists fit. Corrected a last-row spill. |
| 12–15 | 1–4 | Objectives and motivation lists, scope, requirements and two environment tables. |
| 16–17 | 5–6 | Three tiers and separate identity boundary, two modules, one context process. DFD and caption now fit together. |
| 18–20 | 7–9 | Both certified figures retain legends and outer arrows. Primary keys bold in the entity table. |
| 21–25 | 10–14 | Decomposition, prime attributes, key definitions, all dictionary rows and worked bill. |
| 26–29 | 15–18 | Selectable SQL, readable line wraps and no cut statements at page breaks. |
| 30–32 | 19–21 | Insert, update and delete results and paired billing detail panels with matching rows. |
| 33–36 | 22–25 | Outstanding, cohort, complaint, grouped and plan evidence. Both halves of wide grids aligned by row sequence. |
| 37–38 | 26–27 | CRUD status table, server handling and code excerpts remain inside the margins. |
| 39–40 | 28–29 | Both first tables fit p. 28 and the complete edge-case grid fits p. 29. |
| 41–43 | 30–32 | Authentic smoke screen, explicit capture gaps, conclusion and eight source entries. |
| 44–46 | 33–35 | Vision, mission, PEOs, PSOs and PO1–PO11 retained in supplied order. |

## Limits

The checklist specifies 1.5 spacing generally. The official template uses compact grids, code panels, captions and form elements. This copy follows the prose rule and the template’s compact secondary formats. Confirm any stricter faculty interpretation before binding. The approved A3 diagrams and wide EXPLAIN grids have small labels at A4 size. Use PDF zoom or the supplied full-resolution files during review. Changes to the roster or additional images require a fresh pagination check.
