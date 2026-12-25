# Conceptual Procurement & P2P Modeling Patterns

Domain-modeling blueprint for building or refactoring Purchasing, RFQ, Purchase Orders, 3-Way Match, and Inventory/Accounting ACL handoffs.

---

## 1. Core Domain Aggregates & Lifecycle

```text
[PurchaseRequisition] ──► [RFQ / VendorQuote] ──► [PurchaseOrder] (DoA Approved, Immutable)
                                                        │
                     ┌──────────────────────────────────┴───────────────────────────────┐
                     ▼                                                                  ▼
       [Inventory: GoodsReceipt (GRN)]                                      [VendorBill / MatchEngine]
                     └──────────────────────► [ThreeWayMatch] ◄─────────────────────────┘
                                                     │
                                                     ▼
                                       [Accounting ACL: AP / Tax / PPV]
```

- **`Vendor` (`Party` Specialization)**: Shares canonical `Party` identity with tax registration (`IdentificationScheme`), WHT profile, approved payment terms, and verified payout bank details.
- **`PurchaseOrder` (Aggregate Root)**: State machine `Draft → PendingApproval → Approved → PartiallyReceived → Received → Closed / Cancelled`. Enforces `requesterId !== approverId` (`DoA` Knowledge-Level rules). Once `Approved`, price/qty revisions create versioned **PO Amendments**.
- **`ThreeWayMatch` (Domain Service / Aggregate)**: Evaluates cumulative `GRN` accepted quantities (`Base UoM`) and `PO` unit prices against incoming `VendorBill` lines within configured Knowledge-Level tolerances (`TolerancePolicy`).

---

## 2. Obelaw Tactical Architecture (`CQRS`, `DTOs` & `Morph Aliases`)

When implementing inside Obelaw / DDD ERP architectures:
- **CQRS Segregation**: Execute all state mutations (`ApprovePO`, `MatchVendorBill`, `IssueDebitNote`) via **Single-Purpose Actions** accepting **Immutable DTOs**; execute all reads/dashboards via side-effect-free **Fluent Queries**.
- **Zero Foreign-Key Coupling (`Polymorphic Morph Aliases`)**: Never link Procurement tables directly via foreign keys to `Inventory`, `Accounting`, or `Sales` tables. Reference external documents via `Owner Type` + `Owner Alias` (e.g., linking a `PurchaseOrder`, `SalesOrderDropShipment`, or `ReturnToVendor`).

---

## 3. Clean Cross-Domain Event Choreography & ACL

- **Inbound Signals Consumed (via ACL)**:
  - `StockReplenishmentSignal` (from Inventory/Planning when `Available <= ROP`) $\to$ drafts `PurchaseRequisition`.
  - `ProductionMaterialDemand` / `MaterialShortageDetected` (from **Manufacturing / MRP**) $\to$ drafts component `PurchaseRequisition`.
  - `GoodsReceivedNoteConfirmed` (from Inventory/WMS) $\to$ updates PO fulfillment & unlocks `ThreeWayMatch`.
  - `QualityRejectionRecorded` (from Inventory/WMS) $\to$ triggers **`DebitNote`** + **`ReturnToVendor (RTV)`** workflow.
- **Outbound Events Emitted**:
  - `PurchaseOrderApproved` $\to$ stages ASN / inbound dock expectation & QC queue in WMS.
  - `VendorBillMatched` / `LandedCostAllocated` $\to$ Accounting ACL posts `AP`, `Input VAT`, `WHT`, `PPV`, and `Inventory` capitalization; Treasury schedules payout.
  - `VendorBillRejected` / `PurchaseOrderClosed` / `SupplierPerformanceRecorded` $\to$ updates Supplier Scorecards, Budgeting, and Supplier Portal.
