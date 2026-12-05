# Billing specification

M1 requirements baseline for one academic tariff schedule and INR bills. See [business rules](../planning/BUSINESS_RULES.md) for acceptance mappings, [data lifecycle](DATA_LIFECYCLE_POLICY.md) for reading identity and retention, and [acceptance cases](../testing/REQUIREMENTS_ACCEPTANCE_CASES.md) for future implementation tests. The rates on this page are illustrative academic rates.

## Billing calendar and input selection

- Business dates use Asia/Kolkata. A billing month is the half-open calendar interval from its first local date inclusive to the next month's first local date exclusive. The **opening input** is the baseline measured on the first date of that meter's first active month, or the previous month's closing reading for later months. The **closing input** is the actual closing reading measured on the last local date of the billed month. The scheduled dates define the bill's inputs without time-of-day proration. No older reading may substitute for the previous close.
- An administrator can issue one bill per meter and billing month from the first local date of the next month onward. A meter must have been active for that entire billing month. Missing or invalid endpoints, an unavailable tariff or an ineligible meter prevent issuance. A retired meter can still be billed for eligible historical months. A late recording does not change its capture date or billing month.
- Select the published tariff effective at the first date of the billing month. End dates are exclusive. The schedule, recording timestamp and actual issue date are independent. Bill issue date is the authoritative server local date at issuance. The due date is 15 calendar days later and payment remains on time through that date. Persist the assigned due date and historical bill facts.
- A repeat for the same meter and month returns a conflict and the existing bill reference to the authorized administrator. The original bill, lines and inputs remain unchanged. A consumer with multiple meters has independent bills, each with its own fixed charge.

## Exact arithmetic

The following are required accepted ranges and scales. The suggested DECIMAL precisions describe the arithmetic contract and sufficient capacity, with column design deferred to M3/M4.

| Value | Exact representation | Range and handling |
| --- | --- | --- |
| Cumulative readings, consumption and finite slab boundaries | DECIMAL(12,3), kWh | 0 to 999,999,999.999 inclusive. Same-meter subtraction is exact. Reject input with more than three fractional digits. |
| Slab unit rate | DECIMAL(8,4), INR/kWh | 0 to 9,999.9999 inclusive. Reject excess precision. |
| Raw slab amount | DECIMAL(20,7), INR | Exact product of allocated kWh and rate; carry seven fractional digits. Multiplication and summation use an exact type with sufficient capacity. |
| Fixed charge | DECIMAL(12,2), INR | 0 to 9,999,999,999.99. The configured amount is already in paise. |
| Posted line, energy and bill totals, payment and balance | DECIMAL(16,2), INR | Monetary results and payments carry two fractional digits; reject over-precision at input rather than rounding payment values. Validate capacity before commit. |

For consumption C = closing cumulative value − opening cumulative value, each band i has lower bound Lᵢ and exclusive upper bound Uᵢ. One final Uᵢ is infinity. The bands are contiguous intervals [Lᵢ, Uᵢ); a boundary has no billable width.

- Finite-band allocation is **qᵢ = max(0, min(C, Uᵢ) − Lᵢ)**. For the last band use **qᵢ = max(0, C − Lᵢ)**. The sum of all qᵢ must equal C.
- Raw charge is **aᵢ = qᵢ × rateᵢ**. Post a line for each positive allocation, including a line at a zero rate when its allocation is positive. The posted amount is **pᵢ = floor(100 × aᵢ + 0.5) / 100** using exact decimal arithmetic. For non-negative amounts this rounds to the nearest paise, with an exact half rounded up.
- Energy charge is **E = sum(pᵢ)**. Total is **T = E + fixed charge**. Include one fixed-charge line even if configured at zero. Never round the aggregate raw slab amounts again. At zero consumption there are no energy lines and the total is exactly the configured fixed charge. Negative consumption is rejected.

### Pseudocode

```text
Require authorized administrator and an eligible closed meter-month.
In an atomic issuance operation:
    Establish exclusive issuance authority for this meter-month.
    Check that no bill already exists for the meter-month.
    Resolve and validate opening, closing and the unique applicable published tariff.
    Subtract opening from closing in exact decimal kWh; reject a negative result.
    For each slab in increasing order of lower bound:
        Allocate the width of the intersection of the slab and [0, consumption).
        If its width is positive, record units, the applied rate and the half-up paise charge.
    Add the fixed-charge line and sum posted lines in exact paise.
    Verify that posted lines account for all units and the total is representable.
    Record the bill, issuance date, due date, input lineage, lines and audit event together.
On failure abandon all tentative changes. Return the existing reference on duplicate issuance.
```

The bill detail shows month, issue and due dates, meter and opening/closing values, consumption, tariff version, per-band quantity and rate, posted line amounts, fixed charge, energy charge and total. Payment totals and overdue classification are separate derived values. The same committed inputs and version must reproduce an issued bill after future tariff or record changes.

## Independently verified examples

Illustrative bands are [0, 100) at ₹3.00/kWh, [100, 200) at ₹4.50, [200, 300) at ₹6.00, and [300, ∞) at ₹7.50, with a fixed charge of ₹100.00. An independent calculation applies an explicit piecewise expression by band and compares it with all supplied totals. Future implementation assertions are in RAC-13 and RAC-14.

| Consumption (kWh) | Energy (₹) | Bill total (₹) |
| ---: | ---: | ---: |
| 0 | 0.00 | 100.00 |
| 1 | 3.00 | 103.00 |
| 99 | 297.00 | 397.00 |
| 100 | 300.00 | 400.00 |
| 101 | 304.50 | 404.50 |
| 150 | 525.00 | 625.00 |
| 200 | 750.00 | 850.00 |
| 201 | 756.00 | 856.00 |
| 250 | 1,050.00 | 1,150.00 |
| 300 | 1,350.00 | 1,450.00 |
| 301 | 1,357.50 | 1,457.50 |
| 350 | 1,725.00 | 1,825.00 |
| 500 | 2,850.00 | 2,950.00 |
| 1000 | 6,600.00 | 6,700.00 |

| Consumption (kWh) | Key raw slab charge (₹) | Bill total (₹) |
| ---: | ---: | ---: |
| 0.001 | 0.0030 | 100.00 |
| 0.005 | 0.0150 | 100.02 |
| 99.999 | 299.9970 | 400.00 |
| 100.001 | 0.0045 in slab 2 | 400.00 |
| 100.010 | 0.0450 in slab 2 | 400.05 |
| 199.999 | 449.9955 in slab 2 | 850.00 |
| 200.001 | 0.0060 in slab 3 | 850.01 |
| 300.002 | 0.0150 in slab 4 | 1,450.02 |

Two separate raw ₹0.005 lines under a configurable zero-fixed-charge tariff post ₹0.01 each, so the bill is ₹0.02. A single rounding of their raw total would give ₹0.01. This fixture detects aggregate rounding that disagrees with the posted lines.
