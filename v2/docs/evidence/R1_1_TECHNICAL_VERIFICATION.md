# R1.1 technical verification

**9 December 2026.** R0 was approved and the seven-entity R1 design was accepted subject to this focused check. The result retains seven relations, 42 finalized columns and eight design FKs. The experiment used reduced table projections for the specific constraints. The full V2 migration and operational routines remain R3 work.

## Execution and isolation

Ran the retained probe runner with the Homebrew MySQL 8.4 binaries. The runner initialized a new temporary data directory, disabled networking and X Protocol, connected over an explicit private Unix socket as the schema-scoped non-root account, and closed the server and removed its data directory. The server reported MySQL 8.4.13, InnoDB, strict mode, `ONLY_FULL_GROUP_BY`, FK checks and unique checks. V1's existing socket, credentials and schemas were outside the test. The sandboxed MySQL bootstrap crashed during startup, so the same isolated runner was executed with approved elevation. A column-level CHECK that referred to two date columns was corrected to a table-level CHECK. That correction changes no fields, keys, dependencies, or business rules.

```sh
python3 v2/docs/evidence/run_r1_1_checks.py /opt/homebrew/opt/mysql@8.4
```

[Probe runner](run_r1_1_checks.py) · [Executed result log](R1_1_MYSQL_RESULTS.tsv) · [MySQL generated columns](https://dev.mysql.com/doc/refman/8.4/en/create-table-generated-columns.html)

## Results

| Check | Observed result and boundary |
| --- | --- |
| Weak entity and initial baseline | The first eligible boundary was 1 October for both an 18 September installation and a 1 October installation. The first-of-month CHECK rejected 2 October and the composite PK rejected a duplicate meter/date. Three test bills demonstrated adjacent periods, a shared close/open boundary, zero use and December-to-January rollover. |
| Generated closing FK and indexes | The column was `DATE`, NOT NULL, and `STORED GENERATED`. The child AKs covered both composite FKs and the meter FK prefix. The parent PK was `(meter_id, reading_month)`. The three bill FKs reported `NO ACTION` on update and delete. A supplied generated-date override was rejected. |
| Validity and restrictive actions | Three valid bill inserts resolved both readings to their billed meter. Missing opening and closing readings each failed with MySQL 1452 even when another meter had the required date. Duplicate meter-month failed with 1062. Referenced opening and closing deletions and a referenced closing-key update failed with 1451. |
| Tariff bands and pricing | Duplicate month/breakpoint and a negative bound failed. The October schedule started at zero and its distinct breakpoints sorted strictly from 0 to 300. `LEAD` returned upper bounds 100, 200, 300 and NULL for the final open end. MySQL DECIMAL pricing returned INR 1,725.00 for 350 kWh, and the zero, boundary and half-paise cases matched. The per-band rounding case produced INR 0.02 compared with INR 0.01 from rounding the raw total once. |
| Historical tariff applicability | The bill used the greatest tariff effective month at or before its opening month. The cutoff predicate rejected an existing effective month and the latest billed month. Appending a complete eligible later schedule left both prior selections unchanged. The conceptual link is derived and has no relational FK. Publication immutability and serialization require the R3 guarded operation and privilege verification. |
| Complaint ownership | The XOR CHECK accepted one direct-consumer case and one bill-linked case. It rejected both contexts, neither context and a nonexistent bill. The linked owner resolved through BILL → METER → CONSUMER. The simple probe used the stored context, so submission by a mismatched consumer and concurrent status transitions still require R3 guarded tests. |
| Payment and balance | A positive INR 600.00 payment left INR 1,125.00 outstanding and derived `PARTIALLY_PAID`. The probe rejected zero payment and a duplicate receipt. Overpayment prevention and concurrent posting are R3 tests. |
| Normalization | Rechecked all seven sets of FDs and candidate keys. The weak reading requires both PK attributes. BILL's two role months determine each other, and each is prime through a distinct alternate key. BILL satisfies 3NF under the documented model. Tariff applicability and complaint ownership add no stored nonprime determinant dependencies. |

The generated-date approach passed the compatibility checks and remains in both the finalized dictionary and the relational diagram. Check the complete R3 schema, guarded write paths, account grants, transaction failure recovery and two-session concurrency before representing them as operational. [Finalized architecture](../R1_SEVEN_ENTITY_ARCHITECTURE.md)
