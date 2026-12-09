# V2 physical data dictionary

Column names, order, types, nullability, defaults and collations below are reconciled with MySQL 8.4.13 INFORMATION_SCHEMA output. All seven tables use InnoDB with a table default of utf8mb4_0900_ai_ci. A dash means that the column has no applicable collation or explicit default. Direct administrative inserts that rely on timestamp defaults should set the session time zone to UTC. [Metadata snapshot](../evidence/R3_METADATA_TEST.tsv) · [Keys and constraints](KEYS_AND_CONSTRAINTS.md)

## consumer

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `consumer_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Internal identifier. |
| `consumer_ref` | `VARCHAR(24)` | No | — | `utf8mb4_0900_bin` | AK, UNIQUE, nonblank business reference. |
| `full_name` | `VARCHAR(120)` | No | — | `utf8mb4_0900_ai_ci` | Nonblank display name. |
| `contact_phone` | `VARCHAR(24)` | No | — | `utf8mb4_0900_ai_ci` | Nonblank primary phone, stored as text. |
| `contact_email` | `VARCHAR(254)` | Yes | `NULL` | `utf8mb4_0900_ai_ci` | NULL DEFAULT NULL. Optional, nonblank when present. |
| `postal_address` | `VARCHAR(255)` | No | — | `utf8mb4_0900_ai_ci` | Nonblank correspondence address. |
| `status` | `VARCHAR(8)` | No | `ACTIVE` | `utf8mb4_0900_bin` | DEFAULT `ACTIVE`. Domain `ACTIVE`, `INACTIVE`. |

## meter

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `meter_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Internal identifier. |
| `consumer_id` | `INT UNSIGNED` | No | — | — | FK to `consumer(consumer_id)`. Fixed owner. |
| `meter_number` | `VARCHAR(32)` | No | — | `utf8mb4_0900_bin` | AK, UNIQUE, nonblank physical serial or reference. |
| `installed_on` | `DATE` | No | — | — | Local installation date. |
| `status` | `VARCHAR(7)` | No | `ACTIVE` | `utf8mb4_0900_bin` | DEFAULT `ACTIVE`. Domain `ACTIVE`, `RETIRED`. |

## meter_reading

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `meter_id` | `INT UNSIGNED` | No | — | — | First PK component, FK to `meter(meter_id)`. |
| `reading_month` | `DATE` | No | — | — | Second PK component. First day of the month and actual boundary observation date. |
| `cumulative_kwh` | `DECIMAL(12,3)` | No | — | — | Observed register value, at least zero. |
| `recorded_at` | `DATETIME(6)` | No | `CURRENT_TIMESTAMP(6)` | — | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC entry time, which can be later than observation. |

## tariff

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `tariff_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Identifies one slab row. |
| `effective_month` | `DATE` | No | — | — | First day of the applicability month. First component of AK. |
| `lower_kwh` | `DECIMAL(12,3)` | No | — | — | Inclusive breakpoint, at least zero. Second component of AK. |
| `rate_inr_per_kwh` | `DECIMAL(8,4)` | No | — | — | Positive INR per kWh in the band. |

## bill

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `bill_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Bill reference. |
| `meter_id` | `INT UNSIGNED` | No | — | — | FK to `meter(meter_id)`, first component of both composite FKs and both AKs. |
| `opening_month` | `DATE` | No | — | — | Billing month and second component of the opening FK and AK. |
| `closing_month` | `DATE` | No | — | — | STORED generated as `DATE_ADD(opening_month, INTERVAL 1 MONTH)`. Second component of the closing FK and AK. |
| `issued_on` | `DATE` | No | — | — | Local issue date, on or after closing. |
| `due_on` | `DATE` | No | — | — | Local due date assigned at issuance, strictly after issue. The issuing operation may suggest issue + 15 days and accepts an explicit later date. |
| `posted_amount_inr` | `DECIMAL(16,2)` | No | — | — | Immutable posted charge. Zero is allowed. |

## payment

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `payment_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Internal identifier. |
| `bill_id` | `INT UNSIGNED` | No | — | — | FK to `bill(bill_id)`. |
| `receipt_ref` | `VARCHAR(32)` | No | — | `utf8mb4_0900_bin` | AK, UNIQUE, nonblank simulated receipt reference. |
| `amount_inr` | `DECIMAL(16,2)` | No | — | — | Strictly positive posted payment. |
| `posted_at` | `DATETIME(6)` | No | `CURRENT_TIMESTAMP(6)` | — | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC settlement posting timestamp. |
| `method` | `VARCHAR(13)` | No | — | `utf8mb4_0900_bin` | Domain `CASH`, `UPI`, `BANK_TRANSFER`. Records method for the simulated settlement. |

## complaint

| Column | Type | Nullable | Default | Collation | Meaning and constraints |
| --- | --- | --- | --- | --- | --- |
| `complaint_id` | `INT UNSIGNED` | No | — | — | PK, AUTO_INCREMENT. Complaint reference. |
| `general_consumer_id` | `INT UNSIGNED` | Yes | `NULL` | — | NULL DEFAULT NULL. FK to `consumer(consumer_id)`, used only for direct general complaints. |
| `bill_id` | `INT UNSIGNED` | Yes | `NULL` | — | NULL DEFAULT NULL. FK to `bill(bill_id)`, used only for bill-linked complaints. |
| `subject` | `VARCHAR(120)` | No | — | `utf8mb4_0900_ai_ci` | Nonblank summary. |
| `description` | `VARCHAR(1000)` | No | — | `utf8mb4_0900_ai_ci` | Nonblank complaint text. |
| `opened_at` | `DATETIME(6)` | No | `CURRENT_TIMESTAMP(6)` | — | DEFAULT `CURRENT_TIMESTAMP(6)`. UTC filing timestamp. |
| `status` | `VARCHAR(11)` | No | `OPEN` | `utf8mb4_0900_bin` | DEFAULT `OPEN`. Domain `OPEN`, `IN_PROGRESS`, `RESOLVED`. |
| `resolved_at` | `DATETIME(6)` | Yes | `NULL` | — | NULL DEFAULT NULL. At or after opening when resolved. |
| `resolution_note` | `VARCHAR(500)` | Yes | `NULL` | `utf8mb4_0900_ai_ci` | NULL DEFAULT NULL. Nonblank when resolved. |
