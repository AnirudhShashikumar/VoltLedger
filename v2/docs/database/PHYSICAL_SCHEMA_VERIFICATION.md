# V2 physical schema verification

On 9 December 2026 the R3 runner verified the full persistent MySQL 8.4.13 Homebrew schemas `voltledger_v2_test` and `voltledger_v2`. It applied the schema and operation migrations in test first, ran the positive, negative and concurrency suite, removed temporary records, then applied the same files in development. Actual metadata and SHOW CREATE TABLE matched across the two catalogs. The R3 inventory contains seven base tables, seven procedures, zero views and zero triggers. [Execution report](../evidence/R3_IMPLEMENTATION_VERIFICATION.md)

| Table | Columns | PK | AKs | FKs | CHECKs | R3 verified purpose |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| consumer | 7 | 1 | 1 | 0 | 6 | Contact defaults, unique reference and valid status |
| meter | 5 | 1 | 1 | 1 | 2 | Required owner, unique number and protected parent deletion |
| meter_reading | 4 | 1 | 0 | 1 | 2 | Composite weak key, boundary month and monotonic guarded edits |
| tariff | 4 | 1 | 1 | 0 | 3 | Progressive breakpoints, exact rates and append-only publication |
| bill | 7 | 1 | 2 | 3 | 2 | Generated close date, both same-meter role references and posted charge |
| payment | 6 | 1 | 1 | 1 | 3 | Positive settlement against a bill, unique receipt and guarded balance |
| complaint | 9 | 1 | 0 | 2 | 5 | Context XOR, owner resolution and consistent complaint status |
| **Total** | **42** | **7** | **6** | **8** | **23** | **13 unconditional candidate keys** |

Every table uses InnoDB and the approved utf8mb4 default collation. The executed dictionary covers all 42 columns, including 5 nullable columns, explicit defaults and case-sensitive code collations. There are 13 unique indexes and 4 nonunique FK-support indexes. Seven stored procedures run the guarded paths, including one shared read-only tariff helper.

The generated column was reported as type DATE, nullable NO, extra STORED GENERATED, and expression `(opening_month + interval 1 month)` in MySQL canonical metadata. Both composite reading FKs use complete candidate keys and share the same meter ID. The test verified NO ACTION, automatic generation across year and leap-month boundaries, denial of generated-column overrides, and rejection of missing or other-meter observations.

[Dictionary](DATA_DICTIONARY.md) · [Keys and FKs](KEYS_AND_CONSTRAINTS.md) · [Enforcement categories](CONSTRAINT_ENFORCEMENT_MATRIX.md) · [Billing contracts](BILLING_OPERATION_SPECIFICATION.md) · [Test DDL](../evidence/R3_SHOW_CREATE_TEST.tsv) · [Development DDL](../evidence/R3_SHOW_CREATE_DEV.tsv)
