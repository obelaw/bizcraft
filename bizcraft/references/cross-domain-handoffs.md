# BizCraft Cross-Domain Handoff Contracts

In real businesses, departments form one continuous value chain. Every BizCraft skill must respect these exact handoff boundaries so reports, spreadsheets, studies, and ERP modules never contradict each other.

---

## 1. End-to-End Value Chain

```text
[CRM] ──(Qualified Account & Opportunity)──► [Sales] ──(Confirmed SalesOrder)──► [Inventory / Ops]
  ▲                                             │                                       │
  │ (Retention, Tickets, NRR, AR Status)        │ (Booking vs Billing, Commissions)     │ (Fulfillment / COGS)
  └───────────────────────────────────────── [Accounting] ◄─────────────────────────────┘
                                                ▲
                      [Procurement] ────────────┴──────────── [HR & Payroll]
                (3-Way Match: PO+GRN+Bill)              (Gross Pay, Taxes, EOSB)
```

---

## 2. Mandatory Department Handoff Rules

### A. CRM → Sales
- **CRM owns**: Lead capture, ICP scoring, Account/Contact (`Party`) master profile, customer health, support tickets, and retention/churn tracking.
- **Handoff Trigger**: Lead meets qualification criteria (`SQL`) → opens a tracked `Opportunity` in **Sales** linked to the canonical `Party` ID (never duplicate customer records).

### B. Sales → Inventory & Accounting
- **Sales owns**: Opportunity pipeline, `PriceList` & discount approval, `Quote`, and confirmed `SalesOrder` (`Bookings`).
- **Handoff Rules**:
  1. **Bookings $\ne$ Billings $\ne$ Revenue**: A signed order (`SalesOrder`) is a commercial commitment; Accounting recognizes **Revenue** only as performance obligations are satisfied (`IFRS 15`), and separates **VAT / Sales Tax** from net revenue.
  2. **Credit Check Gate**: Orders on credit terms (`Net 30/60`) must pass Accounting's customer credit limit + overdue `AR Aging` check before fulfillment.
  3. **Returns & Rebates**: Sales credit notes/returns must reverse proportional output VAT and trigger commission clawbacks where applicable.

### C. Inventory / Operations → Accounting
- **Inventory owns**: Physical stock quantities, warehouse locations, reorder points, lot/serial tracking, and `GRN` / delivery notes.
- **Handoff Rules**:
  - Shipment/delivery triggers perpetual `DR COGS / CR Inventory` in Accounting using the entity's configured costing policy (`FIFO` or `Weighted-Average` in `.bizcraft.json`).
  - Physical count variances and `NRV < Cost` obsolescence trigger Accounting adjustment entries.

### D. Procurement → Inventory & Accounting
- **Three-Way Match Invariant**: Never approve vendor payment without matching **Purchase Order (`PO`) + Goods Receipt Note (`GRN`) + Vendor Invoice** within tolerance.

### E. HR / Payroll → Accounting
- Payroll runs hand off summarized, balanced accrual entries (`Gross Salaries`, `Employer Social Insurance`, `Net Payable`, `Income Tax / Insurance Withheld`, and `EOSB Provision` per `IAS 19`) without exposing individual employee PII in general ledger narrations.
