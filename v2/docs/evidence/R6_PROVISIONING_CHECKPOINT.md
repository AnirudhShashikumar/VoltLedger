# R6 index privilege checkpoint

This entry records the state before provisioning. The project owner subsequently confirmed the grant and the experiment completed. [Final R6 results](R6_OPTIMIZATION_RESULTS.md)

**10 December 2026, Asia/Kolkata.** R6 is authorized and awaits the test owner’s `INDEX` grant. The existing `voltledger-v2-test` login authenticated as `voltledger_v2_test@localhost` on MySQL 8.4.13 with no active role. `SHOW GRANTS` showed the original schema privileges and routine-specific grants. It reported neither `INDEX` nor table `ALTER`. `@@GLOBAL.partial_revokes` was `0`. No DDL was attempted.

Run this statement in an already authenticated local MySQL administrator session. `INDEX` permits the planned `CREATE INDEX` and `DROP INDEX` on the isolated test schema. The schema-level grant uses escaped underscores on this server. [MySQL INDEX privilege](https://dev.mysql.com/doc/refman/8.4/en/privileges-provided.html) · [MySQL GRANT syntax](https://dev.mysql.com/doc/refman/8.4/en/grant.html)

```sql
GRANT INDEX ON `voltledger\_v2\_test`.* TO 'voltledger_v2_test'@'localhost';
```

## Read-only findings

| Check | Actual observation |
| --- | --- |
| Physical metadata | Both V2 schemas matched the R3 metadata checksum `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22`, including seven InnoDB tables, 42 columns, eight FKs, 23 CHECKs and 17 indexes, 13 unique. |
| Existing payment indexes | `SHOW INDEX FROM payment` reported `PRIMARY` on `payment_id`, `ak_payment_receipt` on `receipt_ref` and `ix_payment_bill` on `bill_id`. |
| Canonical records | Both schemas matched all seven R4 table fingerprints and all 126 checks per snapshot. Each retained 300 rows, including 54 payments. The reserved R5 consumer was absent. |
| Financial baseline | INR 71,812.43 billed, INR 44,104.63 paid and INR 27,707.80 outstanding. |
| Selective range | The UTC half-open interval `[2026-11-18 18:30:00, 2026-11-19 18:30:00)` matched `VL-R4-R021` at 06:43 UTC on 19 November. The exact sum, INR 3,024.83, matched the unique receipt lookup and the canonical fixture. |
| R5 SQL portfolio | Bundle SHA-256 matched the verified R5 checksum `089603e218e3440cf2e75f9ce9a8a7f76734d2d0e438b1df5b970145e1daaf68`. |
| V1 preservation | All three schemas retained their D2 metadata and D9 fingerprints. The 16 original submission files and original ZIP passed the established preservation check. |

The R6 test-only experiment follows provisioning. The baseline and indexed `EXPLAIN` plans, timings, parity and experimental index cleanup remain pending. The R7 Workbench screenshots stay at their separate gate. [R4 baseline](R4_SEED_VERIFICATION.md) · [R5 execution and preservation](R5_QUERY_EXECUTION_RESULTS.md)
