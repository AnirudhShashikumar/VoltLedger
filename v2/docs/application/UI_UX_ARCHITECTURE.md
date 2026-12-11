# Proposed UI and UX architecture

**VoltLedger V2** uses the official academic title **Electricity Bill Management System** in assignment-facing contexts and the product name in navigation. The product tagline is “Accurate billing. Transparent consumption. Reliable records.” Design the application for quick operational work and clear bills. Use short task labels, visible units, exact numbers, a plain explanation of academic tariff rates and clear provenance for statement dates.

## Application shells

| Portal | Navigation and layout |
| --- | --- |
| Admin | Sidebar in Desktop, drawer on narrow screens. Groups are Overview; Customers (Consumers, Meters, Readings); Billing (Tariffs, Bills, Payments); Service (Complaints); Reports. Top bar shows role, business date and sign out. Subpages use breadcrumbs and one primary action. |
| Consumer | Compact top navigation on desktop and a labelled menu on mobile. Home, Profile & meters, Usage, Bills, Payments, Complaints. No admin links or ID-entry workflow. Start on actionable balance, recent bill and complaint summary. |
| Shared | Branded sign-in, access-denied state, loading and page error boundaries, skip link, visible page title/role heading, predictable back links. Portal home redirects follow verified role. Route gating is supplied by server policy. |

## Page inventory

**29 page routes**: three shared, 15 admin and 11 consumer. The shared root is a routing-only entry. Drawers and form states reuse the nearest page. PDF and CSV endpoints are counted in the API, outside this page count.

| ID | Web route | Page responsibility and relevant API |
| --- | --- | --- |
| P01 | `/` | Resolve session and choose portal or sign-in (ID03). |
| P02 | `/login` | Sign-in explanation and provider entry (ID01). Callback handled by ID02. |
| P03 | `/forbidden` | Explain access safely and give return/sign-out controls (ID03, ID04). |
| P04 | `/admin` | Metrics, recent work and next actions (AD01). |
| P05 | `/admin/consumers` | Search, filters and paginated records (AD02). |
| P06 | `/admin/consumers/new` | Create form with duplicate-reference feedback (AD03). |
| P07 | `/admin/consumers/[consumerId]` | Profile, contact edit, state transition and safe/protected deletion (AD04–AD07). |
| P08 | `/admin/meters` | Eligible-owner registration and list (AD08, AD09). |
| P09 | `/admin/meters/[meterId]` | Details, retirement, links to readings/bills (AD10–AD12, AD18). |
| P10 | `/admin/readings` | Monthly list, entry and permitted correction (AD12–AD14). |
| P11 | `/admin/tariffs` | Schedule list and complete-schedule publication form (AD15, AD17). |
| P12 | `/admin/tariffs/[effectiveMonth]` | Immutable schedule and bands (AD16). |
| P13 | `/admin/bills` | Bill issuance, outstanding/overdue filtering (AD18, AD20). |
| P14 | `/admin/bills/[billId]` | Readings, slab detail, balance, PDF and record payment (AD19, AD21, AD23). |
| P15 | `/admin/payments` | Receipt ledger, filters and downloads (AD22, AD24). |
| P16 | `/admin/complaints` | Search, status/context queue (AD25). |
| P17 | `/admin/complaints/[complaintId]` | Case details and expected-state resolution form (AD26, AD27). |
| P18 | `/admin/reports` | Metric and period controls, data table, charts and CSV (AD28, AD29). |
| P19 | `/portal` | Own balance, latest bill, receipt feed and case summary (CU01). |
| P20 | `/portal/profile` | Read own profile and link to meters (CU02). |
| P21 | `/portal/meters` | Owned meter cards/table (CU03). |
| P22 | `/portal/meters/[meterId]` | Meter profile and link to filtered usage/bills (CU04–CU06). |
| P23 | `/portal/consumption` | Billed usage series and source records, optionally by meter (CU05). |
| P24 | `/portal/bills` | Current and historical bills, overdue and status filters (CU06). |
| P25 | `/portal/bills/[billId]` | Progressive breakdown, balance, PDF, receipt links and start bill case (CU07–CU09, CU12). |
| P26 | `/portal/payments` | Own payment history and receipt download (CU09, CU10). |
| P27 | `/portal/complaints` | Own cases and status list (CU11). |
| P28 | `/portal/complaints/new` | General or owned bill case form (CU06, CU12). |
| P29 | `/portal/complaints/[complaintId]` | Own case status, available dates and resolution (CU13). |

## Visual system and patterns

| Pattern | Proposed design and behavior |
| --- | --- |
| Typography and color | Geist for application text and use tabular numerals, with system sans fallback and local font assets. Proposed ink `#13233A`, navy `#101B30`, white/pale surfaces and `#1D4ED8` for primary actions. Reserve status colors for severity and pair each with text or icon meaning. Verify contrast for normal text, controls, selection and focus. |
| Responsive structure | One column by default, grid summaries and side-by-side related facts when space permits. Preserve reading and keyboard order. At narrow widths allow labelled table scroll or bounded detail presentation, retaining each value and action. Test 320 px, phone/tablet, desktop and 200% zoom. |
| Dashboard | Leading metrics show current burden and scope, followed by one or two relevant trends, action queue and recent records. Show period, cutoff, currency and units. Admin separates billed amounts from collected receipts; consumer distinguishes due from overdue. |
| Charts and data tables | Recharts usage bar or line series and collections/issuance comparison. Use direct labels, patterns or text and a table showing exact values. Keep axes and zero/missing distinctions visible. Tables have captions, labelled headers, inline sort state, stable pagination and right-aligned amounts with units. Use locale `en-IN` for presentation, exact decimal strings as data. |
| Forms and dialogs | Use shadcn/ui components with persistent labels, validation summary and field-level errors, related grouped fields and clear examples. Draft tariff rows stay client-local until publication. Confirm destructive deletion, retirement and tariff publishing with a summary of effects. Lock submit single-flight and return focus to the triggering control on close. |
| Loading and empty | Use stable-height skeletons, aria-busy where appropriate and bounded loading signals. Distinguish an empty dataset from a filtered empty result, a zero bill and a period with no bill. Offer only relevant actions such as clear filters. |
| Errors and success | Use inline status and accessible live announcements, with safe actionable wording and support correlation IDs where relevant. Keep entered form values after validation or transient errors. Explicitly re-read after stale/uncertain writes. Confirmation includes the resulting bill, receipt or case reference where useful. |
| Accessibility | Target WCAG 2.2 AA. Verify focus order and visibility, keyboard + screen-reader access, contrast, name/role/value, labelled validation and status, reduced motion, target size and keyboard dialogs. Capture automated findings and manual checks. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) |

Report PDFs are downloadable utility documents, distinct from the faculty report template. Use accessible document structure and readable text as feasible for the chosen renderer. Include the local period/cutoff, tariff basis and exact figures. Use native controls where sufficient and add client scripting only for interactive behavior. [API inventory](API_CONTRACTS.md) · [Tests and evidence](APPLICATION_TEST_STRATEGY.md)
