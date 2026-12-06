# D4 seed execution and verification

**Complete on 6 December 2026.** MySQL 8.4.13 ran the same portable fixture in `voltledger_test` as `voltledger_test@localhost` and then in `voltledger` as `anirudh@localhost`. Both targets matched the D2 schema and were empty before their first load. The loader used UTC sessions, strict mode and active FK checks. A test rehearsal verified all rows inside the transaction, rolled back and confirmed all 13 tables were empty. The committed load passed the same checks. A deliberate second load was refused before any write. [Isolated execution](D4_TEST_LOAD.tsv) · [Replay guard](D4_REPEAT_LOAD_GUARD.txt) · [Development execution and parity](D4_DEVELOPMENT_PARITY.tsv)

| Relation | Test rows | Development rows |
| --- | ---: | ---: |
| `consumers` | 18 | 18 |
| `user_accounts` | 17 | 17 |
| `enrollment_invitations` | 18 | 18 |
| `meters` | 18 | 18 |
| `meter_readings` | 54 | 54 |
| `tariff_versions` | 2 | 2 |
| `tariff_slabs` | 8 | 8 |
| `bills` | 36 | 36 |
| `bill_items` | 118 | 118 |
| `payments` | 32 | 32 |
| `complaints` | 18 | 18 |
| `complaint_events` | 49 | 49 |
| `audit_events` | 144 | 144 |
| **Total** | **532** | **532** |

Both committed schemas passed **759 assertions in 33 integrity groups with zero violations**. The FK check covered all 21 paths. Separate checks covered enrollment life cycles, cumulative readings, pinned opening and closing roles, exact tariff selection, contiguous slabs, paid amounts and actor ownership, complaint edges and notes, and retained audit provenance. Rows were compared at a consistent snapshot in primary-key order. MySQL hashed binary fixture fields before returning the snapshot. All 13 per-table fingerprints and the combined SHA-256 matched across the rehearsal and both committed schemas. The combined fingerprint is `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. [Record counts, fingerprints and checks](D4_DEVELOPMENT_PARITY.tsv)

## Exact financial verification

The seed generator uses Python `Decimal` and half-up rounding per line. A separate integer-paise verifier reconstructed 36 bills from their pinned observations and verified all 118 items, allocation widths, rounding and totals. A MySQL `DECIMAL` cross-check gave identical results in both targets. It found zero missing, wrong or unexpected items, allocation mismatches, total mismatches and negative balances. The six approved baseline examples matched on actual October bills. The 0.005 and 100.010 kWh half-up fixtures also matched. [MySQL checks](D4_TEST_DECIMAL_CHECKS.tsv) · [Reference tariff and calendar](../../database/SAMPLE_DATA_DESIGN.md)

| Ledger metric | Observed |
| --- | ---: |
| Billed (INR) | 43,319.96 |
| Paid (INR) | 21,387.54 |
| Outstanding (INR) | 21,932.42 |
| Successful postings | 32 |
| On-time / late postings | 26 / 6 |
| Bills with multiple payments | 4 |
| Paid / partially paid / unpaid bills | 16 / 12 / 8 |
| Overdue / still within term with a balance | 9 / 11 |

Consumption ranged from 0.000 to 1,138.745 kWh and included both exact boundaries and fractional usage. Complaints split evenly among the three ownership paths. Latest statuses were four OPEN, five IN_PROGRESS, five RESOLVED and four CLOSED. One authorized reopening was by an owner and one by an administrator. These are verified historical fixture facts. The cross-row business enforcement work remains recorded in the [enforcement matrix](../../database/CONSTRAINT_ENFORCEMENT_MATRIX.md).

The faculty minimum is met by each main relation. The tariff configuration contains only the two versions and eight bands needed for the scenario. Q01–Q08 have verified fixture coverage, with CRUD reference `CV-D5-CRUD` absent in both schemas. Original faculty reference fingerprints matched and `git diff --check` passed. [Scenario and query coverage](../../database/SAMPLE_DATA_DESIGN.md) · [Submission checklist](../../planning/SUBMISSION_CHECKLIST.md)
