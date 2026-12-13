# Application evidence and capture plan

13 December 2026 • Chapter 7, printed p. 30 • CO5

The verified M7.1 capture is Fig. 7.1. The role-specific code observed later is under development. These filenames identify future captures only. They are not evidence or reserved figure numbers. Use synthetic identities and isolated, authorised application data. Record build revision, capture date, viewport, role, fixture fingerprint, time cutoff, input, expected result, observed database effect and test ID for each. Exclude account secrets, cookies, invitation strings, personal details, server paths, sensitive connection labels and developer overlays. Keep full-resolution originals and make page-width views using Word cropping. Do not simulate screenshots.

| Future file in assets/application/ | Required observation and corroboration |
|---|---|
| 01-home.png | Final home page with navigation. Replace the historical scaffold for final submission. |
| 02-activation.png | Confirm with faculty whether invitation-based activation satisfies registration. Show the blank activation form and a successful sign-in redirect with no code visible. Capture public registration only if actually implemented. |
| 03-login.png | Empty sign-in form and successful redirect. Test invalid credentials, expiry, revocation and logout separately. |
| 04-admin.png | Authenticated Operations overview with counts and cutoff. Reconcile amounts independently at the displayed date. |
| 05-consumer.png | My electricity overview for one synthetic owner. Repeat with a second owner and verify isolation. |
| 06-create.png | Administrator saves an unused, unbound consumer. Show success and confirm exactly one new ID. |
| 07-read.png | Fetch the same reference and verify saved profile values after refresh. |
| 08-update.png | Change a contact field and reload. Confirm one change. Test a stale edit separately. |
| 09-delete.png | Confirm deletion of that disposable profile. Show success and a subsequent empty lookup. |
| 10-protected.png | Attempt removal of a different profile with a meter. Show readable refusal and prove the parent and child remain. |
| 11-validation.png | Duplicate reference or invalid reading. Show the recoverable message and unchanged data. |
| 12-search.png | Search by a known prefix, show matching rows and filters. Retain an empty search case. |
| 13-report.png | Show report period, grouping, currency, totals and export if available. Cross-check the displayed results. |
| 14-tables.png | Workbench view of the seven actual base tables in an approved environment, with readable schema tree and row counts. The R7 query panels do not supply this view. |
| 15-bill.png | Administrator issues a bill using a real eligible reading pair. Verify derived slab quantities, dates and amount. |
| 16-receipt.png | Record a simulated partial payment and show the new balance. Verify identical retry and overpayment refusal. |
| 17-case.png | Consumer opens an owned dispute. Administrator resolves it. Show the resulting consumer view and reject a second terminal change. |
| 18-scope.png | Demonstrate refusal of another consumer’s bill, receipt or complaint. Preserve separate tests for downloads, session checks and request origin. |

For each verified view add a short reference and explanation, then a numbered caption below. Reconcile §2.1, Figs. 3.1–3.4, §§5.2 and 5.5, Table 5.1, Tables 6.1–6.3, Chapter 7, conclusion and abstract with actual outcomes. Rebuild both navigation lists. At the current 35-page limit, first reclaim space by combining short SQL results with related explanations and replacing obsolete readiness evidence. If the full required set still exceeds 35, ask faculty to allow a separately numbered evidence supplement or approve an expanded limit. Keep the original margins and body size.
