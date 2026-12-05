# CHAPTER 4 DATABASE DESIGN

The conceptual design of the Electricity Bill Management System identifies the data necessary to associate electricity charges with measured consumption and to preserve the outcomes of billing, payment and complaint operations. It describes business entities and their relationships through a standard Chen entity relationship model.

## 4.1 Entity Relationship Diagram

Fig. 4.1 summarizes the principal workflow. A consumer can own multiple meters, with one owner per meter. Each commissioned meter has a baseline reading and can have multiple monthly closing readings. An issued bill corresponds to one meter and month, refers to its opening and closing observations, and uses one applicable published tariff version. A bill can have several successful payments or none. A complaint belongs to one consumer and begins with an OPEN history event.

![VoltLedger core Chen ER overview](../database/diagrams/voltledger-chen-report-overview.png)

**Fig. 4.1 Entity Relationship Diagram**

Rectangles represent independent entity types. Double rectangles and double diamonds show entity types whose identifiers include the identifier of an owning entity. The diagram uses minimum and maximum participation at each end and double lines for total participation. The [complete Chen ER diagram](../database/diagrams/voltledger-chen-complete.svg) supplies the detailed relationships and attribute ellipses for all 13 types, including both distinct reading roles, line-to-slab linkage, enrollment and complaint events. The independent opening and closing relationships allow one observation to close a particular month and open the immediately subsequent month.

A tariff change creates a new published version. The original version and posted charge lines remain attributable to each prior bill. Complaint context can refer to an owned bill, an owned meter, or neither. The exclusivity and ownership conditions are part of the [conceptual constraint catalogue](../database/CONCEPTUAL_CONSTRAINTS.md) because ordinary cardinalities alone cannot express that combination.

## 4.2 Entities and Attributes

Table 4.1 summarizes the chosen identifiers and the main relationships. Weak types use their owner's reference plus a discriminator local to that owner. The [entity catalogue](../database/ENTITY_CATALOGUE.md) supplies the complete attribute definitions and alternate identifiers.

**Table 4.1 Entities and Attributes**

| Entity | Conceptual identifier and selected attributes | Key relationships |
| --- | --- | --- |
| User account | **Account reference**; login email, role, access state | Enrolls consumer, issues invitation, attributes payment and history |
| Enrollment invitation | **Invitation reference**; intended login email, expiry and redemption dates | Issued by account for consumer; optional result account |
| Consumer | **Consumer reference**; name, contact phone, operational state | Optional account, meter ownership, complaint subject |
| Meter | **Serial number**; commissioned and retired dates | Owned by consumer, records readings, associated with bills and possible successor |
| Meter reading | **Meter serial + reading slot**; capture date, cumulative kWh | Identified by meter; opens or closes eligible bills |
| Tariff version | **Version reference**; effective month, fixed charge, publication | Defines slabs and applies to bills |
| Tariff slab | **Version reference + slab number**; bounds, unit rate | Identified by version; may price several energy lines |
| Bill | **Bill reference**; billing month, due date, posted total | Has meter, both readings and exact tariff; contains lines; receives payments |
| Bill item | **Bill reference + line number**; charge kind, units and posted amount | Identified by bill; energy line links to one slab |
| Payment | **Payment reference**; receipt reference, amount, posting instant | Settles one bill; attributed to initiating account |
| Complaint | **Complaint reference**; subject and description | Belongs to consumer; optional bill or meter context; has events |
| Complaint event | **Complaint reference + sequence**; status, time, note | Identified by complaint; one acting account |
| Audit event | **Audit reference**; action, time, historical target descriptor | Attributed to one account even after target deletion |

Sections 4.3–4.5 are reserved for the subsequent relational schema, normalization, constraints and data dictionary work. Chapter statements describe the completed conceptual design and the intended behavior of the future database.
