# R4 expected R5 results and R6 date-range candidate

These expectations come from independently calculated R4 fixture snapshots. Use the canonical fixture with the **9 December 2026 end-of-day Asia/Kolkata** reference. The assessed R5 SQL remains a separate milestone. [Machine-readable expectations](R4_EXPECTED_QUERY_COUNTS.json)

| Query | Fixture scenario | Expected result |
| --- | --- | --- |
| Q01–Q03 | `VL-R5-CRUD-001` is reserved for one disposable fixture consumer. | Zero matches initially and after cleanup. One intended exemplar for INSERT, UPDATE and DELETE. |
| Q04 | Inner billing join across consumers, meters, two reading roles and bills for all three selected months. | 72 bill detail rows. Each month has 24. |
| Q05 | Preaggregate receipts per bill and filter positive outstanding as of the cutoff. | 39 bills, including 18 unpaid positive-value and 21 partially paid. |
| Q06 | Compare November bill usage strictly above the average of 24 bill consumptions. Include zero-use bills in the average. | 11 bills. Total 5,358.010 kWh and average approximately 223.250417 kWh. Bill IDs are 49, 51, 52, 56, 57, 61, 62, 65, 66, 68 and 72. |
| Q07 | Resolve OPEN and IN_PROGRESS complaints through either ownership path and return each consumer once. | 9 consumers. The direct path has 6 distinct consumers and the bill path has 6. Three appear in both. |
| Q08 | Aggregate November usage per consumer across meters and apply a strict 500 kWh threshold. | 4 consumers. C001 uses 535.375 kWh, C004 uses 554.500, C009 uses 756.735 and C013 uses 645.125. References use the prefix `VL-R4-`. |

For Q08, C001 combines **275.250 + 260.125 = 535.375 kWh** and C004 combines **228.375 + 326.125 = 554.500 kWh**. In both cases only the combined usage exceeds 500 kWh. For Q07, the overlap comprises consumer IDs 1, 7 and 9.

## R6 candidate

Use local **19 November 2026**, expressed as the half-open predicate range **[2026-11-18 18:30:00, 2026-11-19 18:30:00)** on UTC `payment.posted_at`. The expected match is **one of 54 receipts**, `VL-R4-R021`. The range is a selective fixture input. R6 will measure the actual optimizer plan on the approved data. [Fixture verification](R4_SEED_VERIFICATION.md)
