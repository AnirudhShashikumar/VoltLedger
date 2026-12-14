# APEX feature and operation matrix

| Priority | Delivered scope | Verification |
| --- | --- | --- |
| P0 | Premium public landing, live product preview, identity and invitation forms, shared workspace shell, responsive layout and persistent light/dark/system theme | Production smoke, two role journeys, viewport and keyboard checks, launcher health |
| P0 | Role dashboards and redesigned consumers, meters, readings, tariffs, bills, payments, complaints, profiles and invitations | Original ten database-backed journeys, independent SQL persistence |
| P1 | Global authorized search and command palette, attention, desktop collapse, mobile menu and density preferences | Keyboard and ownership tests, live attention figures, sampled axe audit |
| P1 | Records filters, sorting, pagination, seven administrator exports, meter history, complaint context and settlement context | SQL filter parity, CSV checks, cross-role denials and visible reading timeline |
| P1 | Historical tariff simulation, bill eligibility, exact slab bars, payment and complaint workflows | ₹426.83 independent example, duplicate and missing-boundary guards |
| P1 | Dashboard date control, monthly billing/collection/usage analytics, CSV reports and branded authorized billing documents | Selected-period SQL parity, protected downloads, native PDF review |
| Deferred | Safe batch issuance, side-by-side comparable report windows, aggregate report PDFs, complaint board and persistent notification history | Not part of this demonstration release |

## Final route and operation inventory

- Public pages `/`, `/login`, `/activate`.
- Protected dashboard `/workspace`, with separate administrator and consumer presentation.
- Record pages `/workspace/{consumers,meters,readings,tariffs,bills,payments,complaints,profile}`, plus invitation and report pages.
- APEX workspaces `/workspace/attention`, `/workspace/bills/eligibility`, and `/workspace/tariffs/simulate`.
- Existing HTTP interfaces cover health, eight area reads, eleven guarded commands, monthly CSV, and the two PDF downloads. APEX adds one bounded authorized search and seven administrator CSV variants. Browser authentication and data mutations retain the scoped server actions.

[Prior operation inventory](../ACCELERATED_INVENTORY.md) · [Browser tests](../evidence/apex/browser-results.json)
