# Worked normalization analysis

Take January bill B-501 for CV-101 and meter MTR-A1. Its baseline is 1250.000 kWh and close 1600.000 kWh. Under TV-001 the energy lines are ₹300, ₹450, ₹600 and ₹375 for 100, 100, 100 and 50 kWh, plus ₹100 fixed. The ₹1,825 bill was issued 2 February 2026 and is due 17 February. Payments PAY-601 and PAY-602 contribute ₹500 and ₹1,325. Lines and successful payments are independent groups. A zero-consumption bill has one fixed line; payment history may be empty.

## UNF — billing register record

    BILLING_RECORD(
      BillRef, BillingMonth, IssueDate, DueDate, PostedTotal,
      MeterSerial, CommissionedFrom, ConsumerRef, DisplayName, Phone,
      OpeningReadingRef, OpeningSlot, OpeningKWh,
      ClosingReadingRef, ClosingSlot, ClosingKWh,
      TariffVersionRef, EffectiveMonth, VersionName, ConfiguredFixed,
      { LineNo, SlabNo, SlabLower, SlabUpper, SlabRate, Units, LineINR },
      { PaymentRef, ReceiptRef, InitiatorAccountRef, RequestToken, Amount, PostedAt }
    )

Flattening five charges and two payments using an inner product gives ten rows. Naive sums produce ₹3,650 in charges and ₹9,125 in payments, and bills with no payment disappear. Insertion of a new unbilled tariff may be impossible in a bill-centric register. Copying contact/rate tuples creates conflicting updates. Deleting the last record can erase the only observed input or tariff description.

## 1NF — atomic streams

Use one header per B, one charge tuple per (B,L), and one payment tuple per P. B is bill reference, L line number, P payment reference. Empty child groups remain empty without losing the parent. The following deliberately retains header or descriptor copies to expose real remaining dependencies. It does not treat duplicated rows in an accidental Cartesian product as new charges or payments.

| Atomic stage | Representative tuple | Remaining dependencies |
| --- | --- | --- |
| Header1 | (B-501, MTR-A1, January, CV-101, Riya Rao, 301, 1250.000, 302, 1600.000, TV-001, 2026-02-17, 1825.00) | B → header; MeterSerial → consumer and meter descriptors; ConsumerRef → name/contact; ReadingRef → meter/slot/value; TariffVersionRef → version fields. |
| Charge1 | (B-501, 1, MTR-A1, January, TV-001, 1, 0.000, 100.000, 3.0000, 100.000, 300.00) | (B,L) → line tuple. B → BilledMeter,BillingMonth,AppliedVersion is partial. (AppliedVersion,SlabNo) → bounds/rate on energy rows. |
| Payment1 | (PAY-601, B-501, RCPT-601, AC-010, token A, 500.00, timestamp, 1825.00) | P → tuple. ReceiptRef and (Actor,Token) also identify posting. B → copied total, transitive through the payment's bill. |

## 2NF — remove partial dependencies

Keep meter, month and applied version once in the header. Charge2 retains B, L, SlabIdentity, Units, LineINR, with band descriptors carried only until the 3NF split. Resolve SlabIdentity as version plus slab number while the original header link is available. No proper subset of (B,L) determines line quantity/amount across the relation. Payments already had a complete key dependency, but remove the copied total into the common header to eliminate their transitive dependency.

For the Charge1 projection Q(B,L,M,Month,V,S,Units,LineINR), split into H(B,M,Month,V) and Q2(B,L,S,Units,LineINR), with stable slab identifier S. Their intersection B determines H, making this split lossless under the header FD. The payment copy of (B,Total) can be split by the same reasoning. Keep the header as its own independent stream for bills without payments.

## 3NF — remove transitive descriptors

Split B → Meter → Consumer → Name/Phone into bills, meters and consumers. Use each ReadingRef → observation attributes to form meter_readings, and keep its two named references on bills. Use VersionRef → metadata for tariff_versions and (VersionRef,SlabNo) → band bounds/rate for tariff_slabs. Use the slab's stable key on energy items. Drop copied tariff version/rates on bill lines and use a fixed line with no slab. Keeping allocated units alongside posted amount and slab would retain the determinant (SlabIdentity,Units) → PostedLineINR in the energy branch. Derive units from the pinned readings and slab bounds; retain the posted amount as the line fact. Use the immutable due date to reconstruct issue date under the fixed M1 15-day rule. The posted total is one historical bill assertion, verified against posted line sums.

| Actual normalized billing projection | Representative synthetic values |
| --- | --- |
| consumers and meters | (101, CV-101, Riya Rao, contact, ACTIVE); (201, MTR-A1, 101, predecessor NULL, 2026-01-01, retirement NULL) |
| meter_readings | (301,201,January,BASELINE,1250.000,UTC entry); (302,201,January,CLOSING,1600.000,UTC entry) |
| tariff_versions and tariff_slabs | (401,TV-001,Academic V1,January,100.00,published instant); slab IDs 410–413 with the same version and distinct ordinals |
| bills | (501,B-501,201,January,301,302,401,2026-02-17,1825.00) |
| bill_items | (501,1,410,300.00); (501,2,411,450.00); (501,3,412,600.00); (501,4,413,375.00); (501,5,NULL,100.00). Units reconstruct as 100, 100, 100 and 50 on energy lines. |
| user_accounts and payments | Administrator account 10; (601,PAY-601,RCPT-601,501,10,token A,500.00,UTC instant); (602,PAY-602,RCPT-602,501,10,token B,1325.00,UTC instant) |

### Losslessness and dependency preservation

For a nonoptional descriptor split, the intersection is its identifier and determines the descriptor projection. Thus a billed meter joins exactly one meter, which joins exactly one consumer; a bill joins one exact observation per reading role and one tariff version. For slab descriptors the binary argument applies to the ENERGY subset. Reconstruct FIXED via branch or left lookup so it survives without a slab. Restore original nested semantics by fetching parent and each child collection independently. A flat join still materializes a product; normalization does not make that the right aggregate query.

The determinant FDs of the projected relations are preserved by local keys, with inferred source FDs through identified joins (B → Meter, Meter → Consumer imply B → Consumer). The listed descriptor dependencies hold in their respective projections. Balance arithmetic, chronology, tariff selection, same-meter/same-version equality, and exact line summation need cross-relation enforcement. Losslessness does not prove them.

See the [per-relation proof](FUNCTIONAL_DEPENDENCIES.md) for the full 13-relation assessment.
