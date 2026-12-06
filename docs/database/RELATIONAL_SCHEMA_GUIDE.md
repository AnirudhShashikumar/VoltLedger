# Relational schema diagrams and viva

The [complete logical SVG](diagrams/voltledger-relational-complete.svg) and [high-resolution PNG](diagrams/voltledger-relational-complete.png) contain relation cards and a linked FK directory with all 21 child-to-parent arrows. The directory splits paths into labelled endpoint pairs so parallel and recursive relationships cannot be confused. FK IDs correspond to the [referential actions register](REFERENTIAL_ACTIONS.md). The cards distinguish PK, numbered alternate-key groups, FK, scoped uniqueness and nullable fields. ID is BIGINT UNSIGNED and B denotes binary collation. Matching AK numbers on rows in the same card form one composite key. The table directory and FK arrows refer to the same relations. All FKs point to simple parent PKs. The candidate composite FKs and reasons are in [mapping](RELATIONAL_MAPPING.md).

Use the [report overview SVG](diagrams/voltledger-relational-overview.svg) or [overview PNG](diagrams/voltledger-relational-overview.png) for the core Fig. 4.2 paths. The [identity and metering](diagrams/voltledger-relational-identity-and-metering.svg), [billing and tariffs](diagrams/voltledger-relational-billing-and-tariffs.svg), and [payments, complaints and audit](diagrams/voltledger-relational-payments-complaints-audit.svg) panels expose subsystem detail. They repeat target names consistently. Diagrams show the structural FK bounds and indicate additional minimum-child rules such as issued bill lines. The separately reviewed [Chen diagram](diagrams/voltledger-chen-complete.svg) remains Fig. 4.1's conceptual authority.

## Faculty diagram verified in D2

The [editable draw.io source](diagrams/drawio/VoltLedger_Relational_Schema.drawio) and [02 relational schema PDF](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf) have three pages covering identity and metering, billing and tariffs, and payments, complaints and audit. They contain all 13 relations and 88 columns, including the composite primary keys on `bill_items` and `complaint_events`. Each of the 21 arrows starts at its referencing table row and ends at a labeled referenced primary-key row. Nullable paths are dashed. Repeated target rows keep the endpoints legible.

Run `python3 docs/database/diagrams/drawio/render_drawio.py --check` from the repository root to validate both native sources. The revised diagram matches the test and development MySQL 8.4.13 metadata. Draw.io Desktop 32.8.0 exported all three pages. Visual review checked column rows, key flags, type labels, optional paths and arrow endpoints. All native text labels were present in the PDF. [D2 physical verification](PHYSICAL_SCHEMA_VERIFICATION.md)

## Rendering and verification of the M3 reference figures

The editable source is [render_relational.py](diagrams/render_relational.py) plus [data dictionary](DATA_DICTIONARY.md), [schema key groups](RELATIONAL_SCHEMA.md), and [FK register](REFERENTIAL_ACTIONS.md). Run from the repository root.

    python3 docs/database/diagrams/render_relational.py

It uses Python's standard library and regenerates five SVGs. The complete PNG (5616 × 8768) and overview PNG (3080 × 2816) were generated at input density 288 using the existing desktop Node runtime and sharp. To reproduce, set VOLTLEDGER_SHARP to the existing sharp module directory and run the equivalent of the following using that runtime.

    node - <<'JS'
    const sharp = require(process.env.VOLTLEDGER_SHARP);
    async function render() {
      for (const name of ['complete', 'overview']) {
        const stem = 'docs/database/diagrams/voltledger-relational-' + name;
        await sharp(stem + '.svg', {density:288})
          .flatten({background:'#fff'}).png().toFile(stem + '.png');
      }
    }
    render().catch(error => { console.error(error); process.exitCode = 1; });
    JS

Verify render labels, cardinalities, both input roles and three complaint paths against the named register before committing any later change. Review the report overview at the report's text width and open the large sheet by section. No DDL or SQL is emitted by the renderer.

## Viva questions and answers

| Question | VoltLedger answer |
| --- | --- |
| What is a relational schema? | A set of named relations with attribute domains, key and referential constraints. Bills and payments have distinct keys and relate through payments.bill_id. |
| Conceptual versus logical design? | Chen expresses the domain's roles and participation. The relational schema maps them to attributes and keys, such as separate opening and closing references in bills. |
| How do strong and weak types map? | Meter has an independent serial. A weak bill item keeps its owning bill and line number as a composite key. Slabs and readings keep contextual alternate keys with compact internal FK targets. |
| Natural versus surrogate key? | Serial is a business identifier; meter_id is a generated internal handle. Both need uniqueness, with serial retained as an alternate key. |
| Candidate, primary, alternate and foreign keys? | A candidate key identifies a row minimally. Select bill_id as PK; bill_ref is another candidate and thus AK. payments.bill_id is an FK that verifies the referenced bill exists. |
| What is a composite key? | Actor plus token identifies one payment retry. The same token can legally occur on two different authorized accounts. |
| What is an FD? | A determinant fixes the dependent attributes. Bill reference determines posted total and the exact opening reading. |
| Partial versus transitive dependency? | On a flattened bill-line key (bill,line), the billed meter depends on bill alone. Bill → meter → consumer identity → contact forms a transitive path when copied values are stored together. |
| What are 1NF, 2NF and 3NF? | 1NF separates repeating charge and payment groups into atomic rows. 2NF removes header values from composite line rows. In 3NF nontrivial FDs must have a superkey determinant or prime RHS. Remove non-key descriptor copies to their own relations. |
| What is BCNF? | Every nontrivial FD determinant must be a superkey. Under the documented stored-attribute basis each base relation meets this stronger rule; scope and cross-row constraints need separate checks. |
| Insertion, update and deletion anomalies? | Independent tariffs can exist without bills, one meter owns one profile without duplicated names, and an unused record cannot accidentally erase its historical reads or charges. |
| Lossless decomposition? | Project and rejoin on identifiers so the intended tuples return with no spurious values. Optional children require appropriate outer or separate retrieval. |
| Dependency preservation? | Keep source determinant facts enforceable through their relations or infer them through joins. Same-period and cross-version guards still need application transactions. |
| Entity, domain and referential integrity? | A bill must have a unique present key, an amount must be nonnegative at exact scale, and each payment must reference an existing bill. |
| Referential actions? | Default InnoDB NO ACTION is immediate restrictive behavior. It protects references. A separately guarded operation removes only an eligible draft or unused record. |
| Why retain financial records? | Inputs, tariff, charges and receipts explain the actual issued obligation even after a meter retires or a tariff changes. |
| Why DECIMAL for money? | Posted paise and exact tariff multiplication need determinism. Round each band line once half-up, then sum finalized lines. |
| Why derive payment status? | It follows from committed payments and the posted bill amount. An editable duplicate status can drift from balance; overdue also depends on current business date. |
| How will duplicates be prevented? | An all-NN reading slot key blocks repeated closings, with a separate scoped baseline guard. A bill meter/month AK and separate reading-role AKs block repeat issuance. |
