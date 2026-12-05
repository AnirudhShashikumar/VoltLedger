# Logical index and query access strategy

No query plan or benchmark has been executed. Adopt necessary integrity and FK indexes in M4; prioritize covering representative query paths in M12 only after measured EXPLAIN. Leading prefixes matter. Compare the index inventory because InnoDB may create a required FK support index automatically. Use actual candidate-key indexes as access paths. [MySQL 8.4 index definitions](https://dev.mysql.com/doc/refman/8.4/en/create-index.html), [FK support indexes](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html).

| Relation | Index or key columns (in order) | Unique | Query and order rationale | Overlap or expected benefit |
| --- | --- | --- | --- | --- |
| consumers | (consumer_ref) | Yes | Exact customer reference lookup | AK already provides it. |
| user_accounts | (login_email), (consumer_id), (account_ref) | Yes for each | Canonical lookup, enrolled account traversal, stable actor search | Preserve keys; consumer UQ covers F01. |
| enrollment_invitations | (consumer_id, issued_at), (issuer_account_id) | No | Filter subject and scan by issuance; find attributable grants | First covers F02, second covers F03; verifier/ref/scoped keys separate. |
| meters | (serial_number), (predecessor_meter_id) | Yes for each | Serial equality and optional successor lookup | Existing AK/scoped UQ; predecessor UQ covers F05. |
| meters | (consumer_id, meter_id) | No | Scope all assets, then stable paging | Covers F04. A secondary on consumer_id already includes PK in InnoDB; prefer just the owner prefix if equivalent. |
| meter_readings | (meter_id, slot_month, reading_kind) | Yes | Exact known slot, bounded historical scan, same-month distinguish roles | AK covers F06 and chronological scan; compare explicit date ordering for tie. Baseline functional UQ separate. |
| tariff_versions | (effective_month, published_at) | No | Candidate latest month at/before bill month while filtering published rows | Functional published key enforces uniqueness; verify whether a matching expression query is more selective before keeping separate query index. |
| tariff_slabs | (tariff_version_id, slab_no) | Yes | Ordered band walk | AK covers F07. Avoid redundant version-only index. |
| bills | (meter_id, billing_month) | Yes | Exact period, consumer-owned meter's bill history by month | AK covers F08. Distinct unique reading keys cover F09/F10. |
| bills | (tariff_version_id), candidate (billing_month, bill_id) | No | Parent protection/version review; cross-meter monthly book or reconciliation | Tariff column backs F11. Global month index is optional M12; owner-period UQ starts with meter. |
| bill_items | (bill_id, line_no) and (bill_id, slab_id) | Yes | Ordered statement and duplicate-energy protection | PK covers F12; separate (slab_id) needed for F13. |
| payments | (initiator_account_id, request_token) | Yes | Retry equality regardless of bill | AK covers F15; retain independent reference/receipt AKs. |
| payments | (bill_id, posted_at), candidate (posted_at, bill_id) | No | History and balance by bill; UTC date range for monthly revenue | First covers F14. Global date-leading candidate serves different workload; size/order in M12. |
| complaints | (general_consumer_id), (context_bill_id), (context_meter_id) | No | Separate owner branches use equality on respective anchors | F16–F18 coverage. Use UNION ALL over mutually exclusive branches; stable sort by PK/event dates. |
| complaint_events | (complaint_id, event_seq), (actor_account_id) | PK yes, actor no | History/current event by complaint, actor provenance | PK covers F19; actor index needed for F20. Optional creation-range index (event_seq, event_at) if measured. |
| audit_events | (actor_account_id, occurred_at), candidate (target_kind, target_ref, occurred_at) | No | Actor history and date order; optional descriptor lookup | Actor prefix covers F21. Target lookup optional, audit fields are historical text. |

For outstanding reports, begin with relevant bills and join one payment aggregate per bill. Use the bill/month and payment/bill indexes. An overdue filter uses the stored due_date plus computed balance. Test a due-date-leading index only if the observed workload narrows early on dates, and never create a mutable indexed status just for convenience. For revenue, translate the requested local calendar range to a half-open UTC range before comparing posted_at and group separately from bill issuance. Compare selected key, estimated/actual row counts and read-path cost in M12 with a documented workload; fixture row count is not a performance guarantee.
