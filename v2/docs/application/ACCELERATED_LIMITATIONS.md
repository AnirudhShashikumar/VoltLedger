# VoltLedger local release limitations

- The release is a loopback classroom system. The operator chooses a local app administrator and activates synthetic consumers with invitations. Sessions use a single process and are cleared by restart. The private registry has operator-led recovery and no MFA or external identity service.
- Payments are academic ledger entries. Complaints expose their current status and terminal note. Meter ownership and installation dates are stable, with retirement as the lifecycle operation.
- Reports use local dates and documented grains. Dashboard collected totals are allocated to bills' opening months. Monthly cash collections are grouped by receipt posting month in Asia/Kolkata. A fixed cutoff is available for reproducing the canonical totals.
- PDF output uses the standard embedded Helvetica font, tests canonical synthetic Latin-script names and substitutes unsupported characters. The development runtime is verified on macOS ARM64 with the pinned toolchain.
- The synthetic test schema retains added rows and advances auto-increment counters across runs. Test references are unique. The canonical 300-record cohort and the original catalogs are independently verified after testing. Resetting an application target requires separate operator authorization.
- The app does not ship real payments, external deployment, multi-instance session storage, email invitations or audit-history tables. These are outside the faculty demo scope.

[Release verification](VOLTLEDGER_FINAL_RELEASE_REPORT.md) · [Security review](ACCELERATED_SECURITY.md)
