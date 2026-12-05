# Decision log

M0 baseline recorded 6 December 2026. “Baseline” means established by faculty sources or the user brief. “Proposed” means a working option subject to the listed review. Update entries with approval date, decision maker, alternatives, evidence and linked requirement IDs when resolved.

## Baseline and proposed decisions

| ID | Status and gate | Decision and rationale |
| --- | --- | --- |
| DL-01 | Baseline, M0 | Use the faculty topic title and project requirements, CCA rubric and format as academic authorities. Preserve the supplied reference files. Use VoltLedger for product identity. |
| DL-02 | Baseline, M0 | Run one explicitly authorized milestone at a time. Record verification before moving on. Git changes require separate authorization to commit or push. |
| DL-03 | Proposed, M7/M8 | Combine presentation and application tiers in one Next.js codebase while keeping runtime boundaries distinct. Use local MySQL/InnoDB with explicit SQL and `mysql2`, which keeps academic SQL inspectable. Verify and pin framework, connector and UI dependency versions at implementation. |
| DL-04 | Baseline, M1–M5 | Use illustrative progressive rates, exact decimal calculation and transactional billing and payments. Faculty lists advanced SQL capabilities as optional. The brief requires transactional correctness for this project and proposes procedures and targeted triggers to demonstrate it. |
| DL-05 | Proposed, M1/M3 | Demonstrate real DELETE on an eligible unreferenced consumer or meter and retain referenced records. Confirm the entity and deletion policy when the demo data lifecycle is known. |
| DL-06 | Proposed, M3/M5 | Keep historical bill inputs and tariff versions attributable and immutable once used. Derive current balance from posted facts. Define which bill artifacts are historical facts and explain any controlled redundancy in the normalization review. |
| DL-07 | Baseline, M2/M3 | Provide conceptual Chen and separate physical relational diagrams. At least six related relations and normalization through 3NF are required. The twelve-table list in the brief is a starting point. |
| DL-08 | Proposed, M4/M7 | Separate non-root migration, application and test identities and enforce server-side role and ownership checks. Decide the session storage and grants after requirements and deployment model are reviewed. |
| DL-09 | Proposed, M12/M14 | Use eight independently selected queries in the report plus the optimizer demonstration, and keep a planned 18-example project portfolio. This meets the report mix within the brief’s broader 15–20 target. Demonstrate measured plans rather than promising timing improvements. |
| DL-10 | Proposed, M6 | Seed 60 complete meter histories across approximately 50 consumers using a deterministic date range and seed. Use a separate small edge-case fixture for replacements, corrections and incomplete cycles so target counts remain meaningful. |
| DL-11 | Proposed, M14 | Apply Roman front-matter pagination from the written template rule. Confirm with faculty the sample footer discrepancy, page-limit treatment of end matter, and appendix placement. |

## Confirmation queue

| ID | Gate | Question and working option |
| --- | --- | --- |
| A-01 | M1 | Confirm canonical monthly periods, reading-slot uniqueness, local business timezone and closing date. Candidate uses scheduled endpoints and requires both readings. Decide how late, missing or irregular readings affect eligibility. |
| A-02 | M1 | Confirm allowed unit scale, rate scale, money scale and rounding. Candidate accepts three kWh decimal places and rounds positive line charges to two money decimals before summing. Confirm calculations near slab edges, fixed charge for zero use and which amounts are excluded, such as tax or penalties. |
| A-03 | M1 | Decide tariff category, effective date anchor, change within a billing period, and prevention of overlap or gaps. Simplest option uses one approved version per bill and a fixed boundary rule. |
| A-04 | M1 | Decide meter assignment history, meter replacement, rollover, historical inserts and corrections before and after billing. Candidate preserves posted records, rejects cross-meter deltas and requires a fresh baseline for replacements. Decide if any reversal or rebill path fits the mini project or should be documented as a limitation. |
| A-05 | M1 | Confirm account provisioning, self-registration requirement if any, editable fields, delete eligibility and complaint state transitions including reopen or close. Candidate uses administrator provisioning and Submitted → In Progress → Resolved, with additional transitions reviewed explicitly. |
| A-06 | M1/M5 | Approve simulated payment methods, receipt ID rules, positive amount bounds, duplicate requests, refund or reversal policy and payment dates used in revenue. Candidate records immutable positive payments and binds an idempotency key to one bill and payload for safe retries. |
| A-07 | M1/M14 | Confirm roster size, names, USNs, batch, guide, coordinator, division head, any submission requirements and faculty approval/signature process. Confirm Roman pagination discrepancy and which end-matter pages count. Obtain personal details through the approved submission process. |
| A-08 | M3/M7 | Choose session storage, expiry and cleanup, deployment assumptions for HTTPS and cookie settings, and the role/consumer ownership mapping. Candidate uses opaque, expiring, server-side sessions that can be revoked. |
| A-09 | M5 | Approve transaction ownership, isolation, stable lock order and routine or trigger responsibility. Exercise interleavings before approving the design. |
| A-10 | M1/M12 | Confirm measurable report definitions, including calendar boundaries, eligible bills, treatment of pending payments and performance target. The template’s 2–3 second example is a starting point for a local, fixture-specific target. |
