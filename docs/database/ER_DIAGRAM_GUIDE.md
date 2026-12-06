# Chen ER diagram and viva guide

The [entity catalogue](ENTITY_CATALOGUE.md), [relationship catalogue](RELATIONSHIP_CATALOGUE.md) and [constraints](CONCEPTUAL_CONSTRAINTS.md) define the approved model. Both the D1 diagram and the M2 reference figures use panels to give reading roles and attribute labels room. Repeated names denote the same entity type.

## D1 faculty diagram

The [editable draw.io source](diagrams/drawio/VoltLedger_Chen_ER.drawio) and [01 ER diagram PDF](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) have four pages. Page 1 shows all 13 entity types, 22 relationships and 44 endpoint bounds. Pages 2–4 show the 78 conceptual attributes across identity and metering, tariffs and billing, and payments, complaints and audit. Every attribute card states the corresponding logical primary key separately from the conceptual identifier. The four weak types use a dashed partial-key underline and an identifying owner relationship.

Run `python3 docs/database/diagrams/drawio/render_drawio.py --check` from the repository root to validate the native sources against the approved catalogues. Omit `--check` to regenerate both sources. draw.io Desktop 32.8.0 opened, exported and re-serialized all four pages with the objects and connectors intact. Visual review checked relationship roles, labels, double shapes and lines, key underlines, and page boundaries. All native text labels were present in the PDF.

## Exports and report use

| File | Use |
| --- | --- |
| [Complete Chen SVG](diagrams/voltledger-chen-complete.svg), [complete PNG](diagrams/voltledger-chen-complete.png) | Full detail and zoomable review. Use the vector at full size or open as its own attachment. |
| [Report overview SVG](diagrams/voltledger-chen-report-overview.svg), [overview PNG](diagrams/voltledger-chen-report-overview.png) | Simplified Fig. 4.1 at report text width. It shows core workflow relationships. Use the complete sheet and Table 4.1 when reviewing attributes and join paths. |
| [Identity and metering](diagrams/voltledger-chen-identity-and-metering.svg) | Accounts, enrollment, ownership, meter replacement and identifying reading slots. |
| [Billing and tariffs](diagrams/voltledger-chen-billing-and-tariffs.svg) | Distinct reading roles, tariff versions, bill lineage and item ownership. |
| [Payments and audit](diagrams/voltledger-chen-payments-and-audit.svg) | Posting, actor and historical audit provenance. |
| [Complaints and history](diagrams/voltledger-chen-complaints-and-history.svg) | Complaint subject, optional exclusive context and event history. |

The report uses Fig. 4.1 for the overview. The complete diagram or the four panels can be included as supplementary figures when space and faculty guidance permit. Keep captions below figures and use the [report blueprint](../academic/REPORT_BLUEPRINT.md). The later Fig. 4.2 will show relational schema mapping.

## Reading the notation

| Shape or line | VoltLedger meaning |
| --- | --- |
| Rectangle, double rectangle | Strong type with independent identifier, or weak type identified through an owner and partial key. |
| Ellipse, dashed ellipse | Attribute, or derived attribute such as Outstanding INR. |
| Underline, dashed underline | Chosen conceptual key or weak partial key. Alternate identifiers are listed in the catalogue. |
| Branching ellipses | Composite attributes, such as the reading slot with kind and month. The model has no genuine multivalued attributes, so no double ellipse is used. |
| Diamond, double diamond | Ordinary binary relationship or identifying relationship. |
| Single line, double line | Partial or total participation at the corresponding entity end. |
| (min,max), 1:1 and 1:N | Counts for one entity at the named end. The relationship label summarizes maximums. R06 names the predecessor and successor roles. R09 names the opening role and R10 the closing role. |
| CC-19 note | R18 and R19 are optional and mutually exclusive; context ownership must equal the complaint subject. |

## Regenerating the M2 reference figures

The editable source is [render_chen.py](diagrams/render_chen.py) plus the entity and relationship catalogues it reads. Edit the catalogues for names, endpoints, cardinalities and attributes. Edit the panel placement in the renderer for legibility. Run from the repository root.

```sh
python3 docs/database/diagrams/render_chen.py
```

Python's standard library produces all six SVGs. The PNG exports were rendered at 288 dpi input density with the existing desktop runtime's Node and sharp module. To reproduce, set `VOLTLEDGER_SHARP` to the absolute sharp module directory provided by the workspace runtime and use that runtime's Node if needed.

```sh
node - <<'JS'
const path = require('node:path');
const sharp = require(process.env.VOLTLEDGER_SHARP);
const directory = 'docs/database/diagrams';
async function render() {
  for (const name of ['complete', 'report-overview']) {
    const stem = path.join(directory, 'voltledger-chen-' + name);
    await sharp(stem + '.svg', { density: 288 })
      .flatten({ background: '#fff' }).png().toFile(stem + '.png');
  }
}
render().catch(error => { console.error(error); process.exitCode = 1; });
JS
```

The complete SVG uses a 2000 × 2974 viewBox and exports at 8000 × 11896 pixels. The report overview uses 810 × 525 and exports at 3240 × 2100. The subsystem SVGs use 960 × 505 each. Review the complete sheet by panel and zoom into attributes. Validate every label, shape, both endpoint bounds per relationship and the placement of notes before exporting. A Markdown diff review supplements SVG and rendered visual checks.

## Viva questions and answers

| Question | VoltLedger answer |
| --- | --- |
| What is an entity? | A class of distinguishable business objects. METER is an entity because each identified physical meter has its own ownership and reading history. |
| What is an attribute? | A fact describing an entity. Serial number identifies a meter, while commissioned date describes its service. |
| How do strong and weak entities differ? | BILL has an independent issued reference. BILL_ITEM's local line number needs a bill reference, so its identity depends on BILL through an identifying relationship. |
| What is a conceptual identifier? | The business fact or tuple that distinguishes occurrences. A closing reading is identified by meter serial and its reading kind/month slot. M3 may use another physical key while retaining that uniqueness. |
| What does cardinality express? | How many occurrences can participate. One bill can have multiple payments, and each payment settles exactly one bill. |
| What is total versus partial participation? | Every successful payment belongs to a bill (total). A newly issued bill can have no payments (partial on that end). |
| What is derived? | Outstanding is the issued total less successful payments, recomputed from current committed facts. The posted total is kept as an immutable issued amount. |
| Why use Chen here? | Chen makes identities, attributes, named relationships and participation visible and matches the faculty template for conceptual design. |
| How does M2 differ from the relational model? | M2 names facts and their meaning. M3 maps them to relations and keys, tests dependencies and documents normalization. |
| Why keep these entities? | METER_READING preserves observed input; TARIFF_VERSION and BILL_ITEM explain the applied charge; PAYMENT and COMPLAINT_EVENT capture histories with their own event identity. |
| Why preserve historical bills? | An issued obligation must still reconcile after future tariffs, replacement, payments or access changes. It keeps exact input provenance and amounts. |
| Why are the two reading links separate? | Opening and closing have different eligibility. January's closing may be used once to close January and once to open February without duplicating the observation. |
| Why is billing to payment one-to-many? | A bill may be unpaid or settled in installments. Each successful payment contributes to one bill. |
| Which rules cannot cardinalities show? | The opening and closing observations must both belong to the billed meter. A complaint's optional context is either an owned bill or an owned meter. Payment sums and chronology also need their own rules. |
