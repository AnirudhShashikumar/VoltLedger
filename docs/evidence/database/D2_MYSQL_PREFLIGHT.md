# D2 MySQL authentication checkpoint

Initial observation on 6 December 2026, Asia/Kolkata. The Homebrew MySQL client reported 8.4.13 on Darwin ARM64, and MySQL Workbench was installed. `lsof` showed `mysqld` listening on `127.0.0.1:3306`. An initial sandboxed client connection could not access `/tmp/mysql.sock`. A read-only retry outside the execution sandbox reached MySQL. The configured client and explicit local `root` and `anirudh` logins returned error `1045 (28000)` with `using password: NO`.

The user subsequently supplied working, schema-scoped non-root login paths. The checkpoint closed after both identities authenticated and both cross-schema attempts were rejected. [Authenticated evidence](D2_AUTHENTICATED_PREFLIGHT.txt) · [Completed physical verification](../../database/PHYSICAL_SCHEMA_VERIFICATION.md)

## Logical baseline

The approved M3 dictionary and FK register contain 13 relations, 88 columns, 30 unconditional candidate keys and 21 FK paths. Both native draw.io sources passed structural validation, and all three pages of the D1 relational PDF were inspected. The original faculty and environment evidence fingerprints matched.

| Relation | Physical status at checkpoint |
| --- | --- |
| `consumers` | Unverified |
| `user_accounts` | Unverified |
| `enrollment_invitations` | Unverified |
| `meters` | Unverified |
| `meter_readings` | Unverified |
| `tariff_versions` | Unverified |
| `tariff_slabs` | Unverified |
| `bills` | Unverified |
| `bill_items` | Unverified |
| `payments` | Unverified |
| `complaints` | Unverified |
| `complaint_events` | Unverified |
| `audit_events` | Unverified |

