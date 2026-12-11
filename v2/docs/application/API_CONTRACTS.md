# Proposed HTTP API contracts

**Inventory: 47 method-route pairs** across five identity operations, 29 admin operations and 13 consumer operations. All paths below are relative to `/api/v1`. Page composition, exports and browser requests pass through the same policy and service code. [Architecture](APPLICATION_ARCHITECTURE.md) · [DB operation map](DATABASE_INTEGRATION_PLAN.md)

## Shared shapes and validation

- JSON success uses `{data: T, meta?: PageMeta}`. Paginated data is `T[]` with `{page, pageSize, hasMore}`. Status 204 has an empty body. Creates with a detail resource may include `Location`. Errors use `{error:{code,message,fields?,requestId}}`, with stable codes, safe field errors and a correlation ID. Authorization, rate limit and concurrency details stay out of raw SQL and stack traces. Auth redirects and files have their separate contracts below.
- IDs and bounded counts are JSON integers. Path IDs accept canonical positive base-10 text and map to INT UNSIGNED range, 1 through 4,294,967,295. Use exact decimal strings for money (2 places), kWh (3), rates (4) and displayed percentages (4). Inputs may use fewer places and are normalized after validation. Business dates are valid ISO dates, months first-day ISO dates, and UTC timestamp strings include an offset on input and serialize with `Z` and up to six fractional digits. Validate bounds and real calendar dates before querying.
- Apply strict allowlists to every object, query and sort. Types below are required unless marked `?` or explicitly nullable. Reject unknown fields, invalid UTF-8 content and invalid enumerations. Mutation JSON has a proposed 32 KiB body limit and tariff payloads have 2–32 bands. For lists `page=1`, `pageSize=25` by default, `pageSize≤100`, offset ≤10,000. Allowlisted sorting always appends PK or the full composite key. Pagination applies to stable ordering over the current data, and clients reset page on filters/sort. Empty lists return 200. Numeric report range cap is 24 calendar months or 366 local days, depending on kind.
- Authenticated calls use opaque cookies. For ordinary browser mutations, enforce same-origin JSON, a trusted Origin and `X-CSRF-Token` from the session endpoint. Common failures include 400 bad syntax, 401 absent/invalid session, 403 wrong role or failed CSRF, 404 unknown/scoped object, 409 business or stale-state conflict, 412 failed entity tag, 415 unsupported content type, 422 field validation, 428 missing required condition, 429 rate limit and 503 unavailable dependency or uncertain outcome. Expected statuses beyond routine 401/403/429/503 are shown per family below. For unexpected failures use safe 500 and set no stack trace in the response. Mark authenticated JSON and attachments private/no-store.
- In these tables **A** means active admin, **C** means active mapped consumer, **S** means a valid active session, and **P** means a verified provider message. No consumer endpoint accepts `consumerId` or `consumerRef` as an ownership selector. Admin customer identifiers are inputs only to admin routes.

| DTO | Wire fields |
| --- | --- |
| Consumer, Contact | Consumer = `consumerId,consumerRef,fullName,contactPhone,contactEmail:null|string,postalAddress,status`. Contact = `fullName,contactPhone,contactEmail:null|string,postalAddress`. Creation can omit email and store NULL. The contact replacement requires explicit null to clear email. Apply length limits 120, 24, 254 and 255, and trim and reject blank required fields. Email validation is separate from identity. |
| Meter, Reading | Meter = `meterId,consumerId,meterNumber,installedOn,status`. Consumer projection may omit redundant owner ID. Reading = `meterId,readingMonth,cumulativeKwh,recordedAt`. For list filters, use month start-inclusive/end-exclusive. |
| Tariff, Band | Tariff = `effectiveMonth,bands:Band[]`. Band = `lowerKwh,upperKwh:null|decimal,rateInrPerKwh`. Input bands supply only lower and rate. |
| Bill, BillDetail | Bill = `billId,meterId,openingMonth,closingMonth,issuedOn,dueOn,postedAmountInr,consumptionKwh,paidInr,outstandingInr,paymentStatus,overdue,asOfDate`. BillDetail adds `meterNumber,openingKwh,closingKwh,tariffEffectiveMonth,bands:[Band+{allocatedKwh,chargeInr}]`. Admin detail may include consumer reference/name, never credentials. |
| Payment, PaymentResult | Payment = `paymentId,billId,receiptRef,amountInr,method,postedAt`. PaymentResult = `paymentId,replayed,paidInr,outstandingInr,paymentStatus`; read the receipt separately from its scoped endpoint. Methods CASH, UPI or BANK_TRANSFER; statuses PAID, PARTIALLY_PAID or UNPAID. |
| Complaint | `complaintId,context:GENERAL|BILL,billId:null|id,subject,description,status,openedAt,resolvedAt:null|timestamp,resolutionNote:null|string`. Admin list/detail adds `ownerConsumerRef`; consumer responses use own data only. Allowed states OPEN, IN_PROGRESS, RESOLVED. |
| Dashboard, Series | Admin Dashboard = `asOfDate,period,consumerCounts,meterCounts,billedInr,collectedInr,outstandingInr,overdueCount,recentBills,recentComplaints,monthlySeries`. Consumer Dashboard = `asOfDate,profileRef,meterCount,outstandingInr,overdueCount,recentBills,recentPayments,openComplaintCount,monthlySeries`. Series items are `periodStart,value,unit` with money/kWh strings or integer counts, independent metric IDs and context metadata. Recent lists max ten items and monthly series max 12 items. |

## Identity and session

| ID | Method and path | Auth and request | Response and failures | Integration and replay |
| --- | --- | --- | --- | --- |
| ID01 | GET `/auth/login` | Public. Optional relative `returnTo` from the allowlisted portal path set. | 302 to configured provider with state; 400/429/503. | OIDC initiation, short-lived single-use server state. |
| ID02 | GET `/auth/callback` | Public callback. Valid provider `code,state`, or provider error with valid state. | 303 to role-appropriate path, establishes session; safe 400/401/403/503. | Verify token and binding; lookup consumer ref for a consumer subject. State and code are single use. |
| ID03 | GET `/auth/session` | S. No query. | 200 `{role,displayName,csrfToken,expiresAt}`; 401. | Resolve active session and binding, including current consumer ID for C. |
| ID04 | POST `/auth/logout` | S and CSRF. Empty JSON or no body. | 204 and clear cookie. Session is revoked locally even if the provider is unavailable. | Revoke server-held provider tokens where supported. Require fresh provider authentication at the next login. Repeating after cookie removal returns 401 with no further effect. |
| ID05 | POST `/auth/backchannel-logout` | P. Form-encoded signed `logout_token`; no browser session. | 200 empty; 400/401 for invalid event. | Verify provider event and revoke matching sessions. Valid duplicate delivery is harmless. |

## Admin API

The operations below all require **A**. For list sort, use the default ID descending unless otherwise specified. Common filters only accept the typed values named in the row. Success resource tags for consumer changes apply to a strong, scoped representation of the editable profile and state.

| ID | Method and path under `/admin` | Input or filters | Response and operation-specific errors | DB action and idempotency |
| --- | --- | --- | --- | --- |
| AD01 | GET `/dashboard` | `month?` | 200 Admin Dashboard, 422 | Multi-grain read snapshot. |
| AD02 | GET `/consumers` | `q?,status?,sort?,page,pageSize`; sort name/ref/id | 200 Consumer[], 422 | Filtered consumer read. Escape wildcard literals. |
| AD03 | POST `/consumers` | `consumerRef` (1–24), Contact, optional admin form omits status | 201 `{consumerId,consumerRef}`, 409 duplicate, 422 | Proposed guarded create, unique ref prevents duplicate. Check existing record on uncertain response. |
| AD04 | GET `/consumers/{consumerId}` | Path ID | 200 Consumer and `ETag`, 404 | PK projection. |
| AD05 | PATCH `/consumers/{consumerId}` | Contact replacement and `If-Match` | 204, 404/412/422/428 | Proposed guarded contact update. Exact stale-state precondition; scope excludes identifiers and status. |
| AD06 | DELETE `/consumers/{consumerId}` | `If-Match`, no body | 204, 404/409 dependent or mapped, 412/428 | Proposed guarded delete for an unbound unused record. Repeating successful deletion returns 404. |
| AD07 | PATCH `/consumers/{consumerId}/status` | `{status:ACTIVE|INACTIVE}`, `If-Match` | 204, 404/412/422/428 | Proposed guarded status change. No identity or ownership changes. |
| AD08 | GET `/meters` | `q?,consumerId?,status?,sort?,page,pageSize`; sort number/installDate/id | 200 Meter[], 422 | Meter search, optional existing consumer FK. |
| AD09 | POST `/meters` | `{consumerId,meterNumber,installedOn}`; meter number 1–32 | 201 `{meterId,meterNumber}`, 404/409/422 | Proposed registration, unique meter number. Reconcile an uncertain outcome by number. |
| AD10 | GET `/meters/{meterId}` | Path ID | 200 Meter, 404 | PK lookup. |
| AD11 | PATCH `/meters/{meterId}/status` | `{expectedStatus:ACTIVE,status:RETIRED}` | 204, 404/409/422 | Proposed locked retire transition. Reload after uncertain response. |
| AD12 | GET `/readings` | `meterId?,fromMonth?,toMonth?,page,pageSize`; newest boundary first | 200 Reading[], 422 | Composite-key scans. |
| AD13 | POST `/readings` | `{meterId,readingMonth,cumulativeKwh}` | 201 `{meterId,readingMonth}`, 404/409/422 | `record_reading` with correct=false. Composite key rejects duplicates. |
| AD14 | PATCH `/readings/{meterId}/{readingMonth}` | `{cumulativeKwh}` | 204, 404/409 pinned or lifecycle, 422 | `record_reading` with correct=true. For unbilled corrections SQL serializes and the last valid value wins. No automatic replay after unknown outcome. |
| AD15 | GET `/tariffs` | `fromMonth?,toMonth?,page,pageSize`; sort effective month descending | 200 `{effectiveMonth,bandCount}[]`, 422 | Group by effective month. |
| AD16 | GET `/tariffs/{effectiveMonth}` | Month key | 200 Tariff, 404/422 | Schedule rows and LEAD bounds. |
| AD17 | POST `/tariffs` | `{effectiveMonth,bands:[{lowerKwh,rateInrPerKwh}]}` | 201 `{effectiveMonth}`, 409 cutoff/already published, 422 | Map to routine JSON keys and call `publish_tariff`. A duplicate month rejects; inspect the published schedule before retry. |
| AD18 | GET `/bills` | `meterId?,consumerId?,fromMonth?,toMonth?,paymentStatus?,overdue?,sort?,page,pageSize`; sort month/due/amount/id | 200 Bill[], 422 | Bills with exact as-of receipt aggregate and overdue filter. |
| AD19 | GET `/bills/{billId}` | Path ID | 200 BillDetail, 404 or 500 failed reconciliation | Read-derived bands and balances, current posted bill authority. |
| AD20 | POST `/bills` | `{meterId,openingMonth,issuedOn,dueOn?:date|null}` | 201 `{billId,tariffEffectiveMonth,usageKwh,postedAmountInr}`, 404/409/422 | `issue_bill` with composite uniqueness. Reconcile by meter+month on uncertain response. |
| AD21 | GET `/bills/{billId}/pdf` | Path ID | 200 `application/pdf` attachment, 404/500 | Same verified bill projection, no mutation. |
| AD22 | GET `/payments` | `billId?,receiptRef?,fromDate?,toDate?,method?,page,pageSize`; posting time descending | 200 Payment[], 422 | Ledger pagination and exact UTC range. |
| AD23 | POST `/bills/{billId}/payments` | `{receiptRef,amountInr,method,postedAt?:timestamp|null}`; ref 1–32 | 201 PaymentResult for new, 200 for exact replay, 404/409/422 | `post_payment`; retain one receiptRef and payload through retries. |
| AD24 | GET `/payments/{paymentId}/receipt` | Path ID | 200 `application/pdf` attachment, 404 | Payment and bill receipt projection. |
| AD25 | GET `/complaints` | `consumerId?,status?,context?,fromDate?,toDate?,page,pageSize`; created time descending | 200 Complaint[], 422 | Complaint owner/context projection. |
| AD26 | GET `/complaints/{complaintId}` | Path ID | 200 Complaint, 404 | Case and relevant context. |
| AD27 | PATCH `/complaints/{complaintId}/status` | `{expectedStatus,newStatus,resolutionNote?:string|null}`. For IN_PROGRESS omit the note or send null. For RESOLVED send a nonblank note up to 500 characters. | 204, 404/409 stale or invalid edge, 422 | `transition_complaint` compares state under lock. Reload on uncertain outcome. |
| AD28 | GET `/reports/metrics` | `metric` in CONSUMPTION/ISSUANCE/RECEIPTS/OUTSTANDING, `from,to`, `grain:DAY|MONTH` as allowed by metric | 200 `{metric,asOfDate,series:Series[]}`, 422 | Bounded aggregate reads. OUTSTANDING uses one cutoff snapshot; daily grain for receipts only. |
| AD29 | GET `/reports/export.csv` | AD28 filters | 200 UTF-8 `text/csv` attachment, 422 range/limits | Reuse AD28 plan with export allowlist, size cap and safe CSV serialization. |

## Consumer API

All routes below require **C** and derive the consumer scope from the authenticated binding. Lists reuse the shared pagination. Every detail, dependent row and file is scope-filtered at its query.

| ID | Method and path under `/consumer` | Input or filters | Response and operation-specific errors | DB action and idempotency |
| --- | --- | --- | --- | --- |
| CU01 | GET `/dashboard` | No query | 200 Consumer Dashboard; invalid binding follows shared 401 policy | Owned read snapshot. |
| CU02 | GET `/profile` | No query | 200 own Consumer, 404 | Scoped profile select. |
| CU03 | GET `/meters` | `status?,page,pageSize` | 200 Meter[], 422 | Meters by bound owner. |
| CU04 | GET `/meters/{meterId}` | Path ID | 200 Meter, neutral 404 | Scoped meter lookup. |
| CU05 | GET `/consumption` | `meterId?,fromMonth?,toMonth?` max 24 months | 200 `{unit:kWh,series:Series[]}`, 404 foreign meter, 422 | Sum owned billed periods from the exact two readings per bill. Render missing periods distinctly. |
| CU06 | GET `/bills` | `meterId?,fromMonth?,toMonth?,paymentStatus?,overdue?,page,pageSize` | 200 Bill[], 404 foreign meter, 422 | Scope bills and receipt aggregation by owner. |
| CU07 | GET `/bills/{billId}` | Path ID | 200 BillDetail, neutral 404 or safe 500 reconciliation failure | Scope before reading tariff bands or receipts. |
| CU08 | GET `/bills/{billId}/pdf` | Path ID | 200 PDF attachment, neutral 404/500 | Same ownership as bill detail and templated safe output. |
| CU09 | GET `/payments` | `billId?,fromDate?,toDate?,page,pageSize` | 200 Payment[], 404 foreign bill, 422 | Scope through payment → bill → meter. |
| CU10 | GET `/payments/{paymentId}/receipt` | Path ID | 200 PDF attachment, neutral 404 | Scoped receipt projection. |
| CU11 | GET `/complaints` | `status?,context?,page,pageSize` | 200 Complaint[], 422 | Scoped general and bill paths. |
| CU12 | POST `/complaints` | Strict union `{context:GENERAL,subject,description}` or `{context:BILL,billId,subject,description}`. Subject ≤120 and description ≤1000, nonblank. | 201 `{complaintId}`, neutral 404 for foreign bill, 422 wrong context, 429 | `file_complaint` with server identity. No certified idempotency key. Keep submit single-flight and offer a list refresh on uncertain response. |
| CU13 | GET `/complaints/{complaintId}` | Path ID | 200 Complaint, neutral 404 | Two exclusive context paths scoped to the consumer. |

Downloads use safe generated filenames, fixed content types, no-store and no user-supplied file paths or external assets. CSV quotes values, neutralizes formula prefixes in text columns and restricts projected data. [Authorization decision](AUTHENTICATION_DECISION.md) · [Database mapping](DATABASE_INTEGRATION_PLAN.md)
