# R2 diagram verification

**9 December 2026.** Exported the two finalized native drawings with draw.io Desktop 32.8.0, using its PDF export for all pages in light mode. Each export is one landscape A3 page at **1191.12 × 841.92 pt** (approximately **420 × 297 mm**). Both pages have searchable text and vector artwork with zero embedded raster images. A separate uncompressed XML round-trip retained each native cell ID, label, parent and connector terminal. Poppler rendered both actual release pages for visual review at 1900 pixels across.

## Chen ER diagram

- Confirmed seven entity rectangles, six solid identifying underlines, the weak METER_READING double rectangle and dashed Reading Month partial-key underline, nine relationship diamonds, and the double Records diamond. The 41 attribute ovals include seven dashed derived attributes.
- Checked each of the 18 endpoint cardinalities against the finalized relationship catalog and verified the corresponding single or double participation line. The two reading roles are visibly distinct. The complaint paths carry an XOR annotation. The tariff link explicitly says derived and the legend explains the billing-month selection rule.
- Inspected the release page for text clipping, shape overlaps, ambiguous line paths and print legibility. The first export exposed crowded labels and an obscured partial-key underline. The release page fixes these and uses the A3 page size.

[Staged Chen PDF](../../submission-staging/T05_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) · [Editable Chen source](../diagrams/VoltLedger_V2_Chen_ER.drawio)

## Relational schema diagram

- Matched every displayed name and type to the finalized dictionary: seven tables and 42 columns. Checked all eight arrows, primary and alternate key groups, and the generated close-month marker. The opening and closing bill arrows terminate at the bracket for the full reading PK. The schema shows the tariff selection rule in a note.
- Inspected the release page for clean row alignment, readable type and key flags, clear arrowheads, intact borders, and the absence of clipped text, overlapping shapes and obsolete V1 entities.

[Staged schema PDF](../../submission-staging/T05_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf) · [Editable relational source](../diagrams/VoltLedger_V2_Relational_Schema.drawio)

## Release inventory and preservation

| Artifact | SHA-256 | Native cells after round-trip |
| --- | --- | ---: |
| `01_ER_Diagram.pdf` | `90aea5646edd951aa5e5943c638af7e781e53c418fc8c83288e802ddd2b8fa37` | 154 in corresponding source |
| `VoltLedger_V2_Chen_ER.drawio` | `30b506ce66b53209d00fc338823bafc3efb1c04466dc410347637de4974c08df` | 154 |
| `02_Relational_Schema_Diagram.pdf` | `c0bb3824c04569fc9f66af0f88620eefc9a889443d54341b041e6576245699a7` | 218 in corresponding source |
| `VoltLedger_V2_Relational_Schema.drawio` | `f1749e15de130f583d9f4e3d2d3311e98a80a94f6ed807fa9cb5532558c274b9` | 218 |

The V2 T05 stage currently contains exactly these two PDFs. The native sources and verification evidence remain outside the submission directory. Recompared all 16 V1 deliverables with the committed Git objects, existing T05 folder and ZIP, and D9 checksums. All matched, the ZIP CRC passed, and the original database scripts, academic sources, references and evidence files have no Git diff. The only MySQL instance used in R1.1 was the disposable V2 probe.

R2 provides the faculty's entity, relationship, tool and schema-diagram evidence (FD-A01–A04, FD-A06, FD-U01–U02). The R1 dependency review informs FD-A05. Physical constraint, fixture, query and replay evidence stays pending at the later gates. [Faculty crosswalk](../REQUIREMENTS_TRACEABILITY.md) · [R1.1 probe results](R1_1_TECHNICAL_VERIFICATION.md) · [V1 inventory](../../../docs/evidence/database/D9_FINAL_ARTIFACT_INVENTORY.tsv)
