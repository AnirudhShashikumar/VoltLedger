# APEX security review

The application keeps the certified database boundaries and existing runtime accounts. It uses server-only mysql2 connections, exact environment and UUID checks, per-operation server sessions, and signed-in role checks. Consumer ownership comes from the authenticated registry binding.

| Surface | Control and verification |
| --- | --- |
| Identity and sessions | Local scrypt hashes, timed one-use invitations, role-bound sessions, generic credential errors and exact mutation origin checks. Existing tests exercise two real consumer identities, logout and unauthorized mutations. |
| Command search | Server applies role and owner restrictions before pagination and serialization. Query input is bound and limited to 64 characters. Each record kind examines at most 500 recent candidates within the authorized scope and returns at most four. |
| Finance | Estimates query published slabs without persisting records. Issuance, payments and complaint transitions still call certified routines. Authoritative balances and amounts are MySQL DECIMAL strings. |
| CSV and downloads | Export requires administrator authorization, uses the same accepted filters as the list, bounds results to 500 and escapes spreadsheet formula prefixes in text. Bill and receipt routes authorize the record before rendering. |
| Browser preferences | Theme and table density are local, non-sensitive values. Session secrets remain in protected cookies and server-side state. |
| Isolated data | Existing profiles supply scoped local connections. The protected schema names and repository artifacts are verified independently of the application. |

The local classroom deployment still binds to loopback and uses single-process sessions. HTTPS, rotation automation, MFA and distributed session infrastructure remain outside local readiness. The security review does not constitute external accreditation.
