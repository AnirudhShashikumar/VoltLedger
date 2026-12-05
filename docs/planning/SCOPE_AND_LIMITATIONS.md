# Scope and limitations

VoltLedger is a local academic system for Electricity Bill Management System, topic 21. Use synthetic data and values approved for demonstration. The [software requirements](SOFTWARE_REQUIREMENTS_SPECIFICATION.md) assign priorities, and [business rules](BUSINESS_RULES.md) and [permissions](ROLE_PERMISSION_MATRIX.md) govern allowed actions.

| Priority | Release boundary |
| --- | --- |
| Must Have | Invite-based enrollment, secure roles and ownership, admin consumer and meter operations, baseline and closing readings, versioned progressive tariff, transactional issuance with itemized bills, simulated partial and full payments and receipts, complaint workflow/history, safe real CRUD, search, database reports, integrity and audit. Also required are Chen ER, six or more related 3NF tables, meaningful executed SQL, and a faculty-format report with test and application evidence. |
| Should Have | Downloadable bill/receipt representations and accessible visual analytics after correct core records and reports. Local timing and backup/restore exercises follow the measurable targets in the SRS. |
| Could Have | Optional additional presentation polish on existing report screens after required evidence is ready. For example, a compact administrative trend view over the same authorized data. |
| Won’t Have | Real payments, gateways, refunds/reversals, estimated readings, subsidies, taxes, late penalties, meter rollover, ownership transfer of used meters, mid-month commission or replacement billing, prorating, correction/rebill of issued bills, self-service public registration/recovery, automated tariff data feeds and public deployment. |

## Operating limitations

- One shared tariff schedule and one consumption unit, kWh. Rates are illustrative. Bills apply per meter and billing month even when a consumer has multiple meters. Meter commissioning, replacement and retirement for billed service align with boundaries. Missing measured endpoints block affected bills.
- Administrative provisioning is local, with one enrolled consumer account per consumer profile and separate administrator identities. A system retirement or account disablement preserves history. Runtime database identities are separate from application roles.
- A simple responsive browser UI and local MySQL demonstration are in scope. Use the verified local environment, explicit SQL and deterministic fixtures. Delivery and performance claims apply to that documented fixture and measured environment once verified.
- A data lifecycle exception requiring refunds, reversals, metering corrections after issuance or a tariff schedule gap requires a new approved requirement. Explain those limits in the report and viva. Keep implementation size achievable by finishing connected core flows and assessment evidence before optional polish.
