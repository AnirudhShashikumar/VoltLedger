# CHAPTER 1 INTRODUCTION

## 1.1 Overview

A relational database management system stores related facts in structured relations and provides mechanisms to query them and enforce consistency when they change. Keys and constraints make it possible to identify the source of a record and protect dependent facts. Transactions allow related changes to become visible together, and normalization reduces the risk of inconsistent copies of data.

Electricity billing depends on cumulative readings taken at defined points in time. The difference between valid readings determines consumption for a billing period. A progressive tariff assigns portions of that consumption to successive slabs. A billing record should therefore retain enough information to explain the measured consumption, rates applied, fixed charge and amount due.

The proposed Electricity Bill Management System, VoltLedger, applies these principles to a local academic demonstration. An administrator will manage consumers, meters, readings and tariffs and initiate bill generation. A consumer will be able to view itemized bills, record simulated payments against eligible bills and track complaints. The application will maintain payment and complaint histories so that an issued charge, a change in outstanding balance and the latest complaint decision are each traceable.

## 1.2 Motivation

- Reduce reading and billing errors by validating calendar periods, meter identities and cumulative reading values before issuing a bill.
- Explain the amount due to the consumer through a visible slab breakdown and preserved tariff information.
- Protect bill and payment histories from duplicate issuance, overpayment and removal of referenced facts.
- Make complaint progress traceable from initial submission through resolution and closure.
- Support administrative oversight through reconciled summaries of consumption, billed charges, payments and outstanding amounts.

## 1.3 Problem Statement

The assigned problem identifies incorrect meter readings and bill calculations, together with inadequate tracking of consumer complaints. When meter identifiers, reading dates, tariff information and settlement records are handled separately, reconstructing the basis for an individual charge or determining the latest status of a complaint becomes difficult.

The project will design a relational electricity billing system that calculates progressive charges from validated readings, tracks payments and preserves complaint history. The proposed solution will enforce association and authorization rules so that each bill is attributable to the appropriate consumer and meter and each consumer can access only their own records.

## 1.4 Objectives

1. Design an Entity Relationship model and map it to a relational schema normalized through Third Normal Form.
2. Implement the relational model in MySQL with key, domain, uniqueness and referential constraints that support the billing workflow.
3. Calculate progressive monthly charges from validated meter readings, preserve applied tariffs and account for successful simulated payments using exact amounts.
4. Develop meaningful SQL retrieval and reporting queries using joins, subqueries and aggregate functions and verify their behavior on representative edge cases.
5. Integrate a secure and usable front end with working Create, Read, Update and Delete operations where eligible, clear errors, owner-scoped consumer records and a traceable complaint lifecycle.

## 1.5 Scope and Limitations

The project covers administrator and consumer roles, invited consumer enrollment, multiple meters per consumer, month-boundary meter events, versioned slab tariffs, monthly billing, full and partial simulated payments, and complaint tracking. Administrative reports will summarize measured consumption, issued charges, payments, outstanding amounts and complaints. The application will retain issued records while permitting deletion of eligible unused or unbilled data.

The project is a local academic demonstration with synthetic records and illustrative tariffs. Its first release excludes real payment processing, refunds, reversals, estimated readings, mid-month proration, rollover, subsidies, taxes and late penalties. Missing measured endpoints prevent issuance. Corrections after a reading has been used in an issued bill require a procedure outside the first release.

## 1.6 Relevance to Sustainable Development Goal (SDG 9)

VoltLedger supports the project-level aims of SDG 9, Industry, Innovation and Infrastructure, by proposing a reliable digital record of readings, bills, payments and service issues. Traceable calculation and role-based access show how structured information infrastructure can make routine billing records easier to verify and maintain.
