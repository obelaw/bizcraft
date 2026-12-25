# Conceptual Sales & Revenue Modeling Patterns

Domain-modeling blueprint for building or auditing CRM, quoting, order management, and sales-to-accounting integrations.

---

## 1. Core Commercial Entities & Lifecycle

```text
[Party / Customer] 1 ── * [Opportunity] 1 ── * [Quote] ──► [SalesOrder] ──► [Accounting ACL]
                                                  │              │
                                                  ▼              ▼
                                            [PriceList]    [Fulfillment / Invoice]
```

- **`Party / Customer`**: Built on the `Party` pattern (`Person` or `Organization`) with credit limits, payment terms, tax IDs (`IdentificationScheme`), and account ownership (`Accountability`).
- **`Opportunity`**: Tracks pipeline stage, `EstimatedValue` (`Money` in minor units), `ExpectedCloseDate`, and `Win/LossReason`.
- **`Quote`**: Versioned commercial offer (`Draft → Sent → Accepted → Expired/Rejected`) capturing frozen unit prices, discounts, and tax lines at quote time.
- **`SalesOrder`**: Immutable commercial commitment once confirmed (`Confirmed → Fulfilled → Invoiced → Cancelled`). Never mutate confirmed order lines; issue **Order Amendments** or **Credit Notes / Returns**.

---

## 2. Knowledge Level vs. Operational Level

- **Knowledge Level (Configuration)**: `PriceList`, `DiscountRule`, `TaxRule`, `CommissionPlan`, `PipelineStageDefinition` (with effective dates).
- **Operational Level (Transactions)**: `Opportunity`, `Quote`, `SalesOrder`, `CommissionAccrual`.
- **Dual Time Record**: Always separate `orderedAt` / `effectiveDate` (commercial date) from `recordedAt` (system timestamp).

---

## 3. Clean Integration with Accounting (ACL)

- Sales modules **never** write directly to General Ledger tables.
- Emit idempotent domain events (`SalesOrderConfirmed`, `SalesOrderInvoiced`, `SalesReturnIssued`) with integer minor-unit `Money` amounts, tax breakdown, and document reference so the Accounting ACL generates balanced journal entries.
