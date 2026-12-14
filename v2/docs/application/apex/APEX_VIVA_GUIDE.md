# APEX viva guide

| Question | Answer |
| --- | --- |
| What changed in the database? | The certified seven tables and 42 columns were preserved. The interface, prepared SELECTs and read-only projections expose more of the same physical model. |
| How is tariff simulation different from issuance? | The simulator chooses the most recent tariff on or before the billing month and allocates consumption in MySQL DECIMAL. The issue procedure locks and validates the actual meter and observation records before posting a bill. |
| Why is an availability preview separate from a write? | The preview describes the data at the time of reading. The certified stored procedure rechecks eligibility under concurrency. |
| How are balances calculated? | Stored bill totals minus the sum of ledger receipts through the reporting cutoff. The payment procedure locks the bill, enforces receipt idempotency, and rejects overpayment. |
| What is the owner boundary? | The scoped session provides the consumer ID. The server applies that ID in each query before returning records, search results or PDFs. |
| Can a complaint have both contexts? | The certified check allows a general consumer reference or a bill reference. Role checks and guarded transitions control the workflow. |
| What triggers an attention item? | The app derives an item from overdue balances, complaint status, missing monthly boundaries, unbilled periods or future tariffs. It adds no event history. |
| How do the exports stay safe? | The data follows the accepted filters and admin authorization. Values with spreadsheet formula prefixes are escaped and the result limit is explicit. |
| Where is the certified evidence? | R2 contains the approved conceptual and physical diagrams, R5–R7 contain SQL and Workbench output, and R8–R9 contain normalization and verification. |
