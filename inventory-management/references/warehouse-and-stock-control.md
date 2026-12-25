# Warehouse Operations, Costing & Physical Count Control

Operational rules for receiving, issuing, costing (IAS 2 / ASC 330), lot/expiry management, and cycle counting.

---

## 1. Landed Cost & Valuation Rules (IAS 2)

### What Enters Inventory Cost
$$\text{Landed Cost} = \text{Purchase Price} + \text{Import Duties} + \text{Freight-In / Insurance} + \text{Non-Recoverable Taxes} - \text{Trade Discounts \& Rebates}$$

**Excluded from Inventory Cost (Expensed Immediately)**:
- Recoverable Input VAT (`1320 Input VAT Receivable`).
- Abnormal waste/spoilage, storage costs (unless required for production aging), selling expenses, and administrative overhead.
- Foreign exchange differences arising on settlement of foreign-currency payables (`IAS 21`).

### Cost Flow Methods vs. Physical Flow
- **Accounting Cost Flow**: `FIFO` (earliest cost to COGS, ending stock reflects recent prices), `Weighted-Average` (recalculated on every `GRN` in perpetual systems), or `Specific Identification` (serialized high-value items). *`LIFO` is prohibited under IFRS.*
- **Physical Picking Flow**:
  - **FEFO (First-Expired, First-Out)**: Mandatory for food, pharma, cosmetics, and chemicals regardless of whether accounting uses FIFO or Weighted-Average.
  - **FIFO Physical**: Standard for general merchandise and electronics to prevent shelf aging.

---

## 2. Stock States & Warehouse Movements

Never collapse all units into a single number. Distinguish:
- **`On-Hand`**: Physical units inside the warehouse (`Opening + Receipts - Issues ± Approved Adjustments`).
- **`Reserved / Allocated`**: Units locked against confirmed `SalesOrders` or `WorkOrders`.
- **`Available to Promise (ATP)`**: $\text{On-Hand} - \text{Reserved} - \text{Quarantined/Expired}$ (plus confirmed incoming `PO`s when computing time-phased ATP).
- **`Quarantined / Blocked`**: Damaged, pending QC inspection, customer returns awaiting inspection, or expired lots—excluded from `Available`.
- **`In-Transit`**: Stock transferred between warehouses (`DR Inventory In-Transit / CR Source Warehouse` on dispatch; cleared on destination receipt).

---

## 3. Cycle Counting & Shrinkage Governance

Replace disruptive once-a-year shutdowns with continuous **ABC Cycle Counting**:
- **Blind Counts**: Issue count sheets **without** showing `system_qty` to the counter so counters actually count rather than copy numbers.
- **Cutoff Freeze**: Freeze bin movements (or record cutoff document numbers of last `GRN` and `Delivery Note`) during the count window.
- **Segregation of Duties**: Warehouse custodians **cannot** approve their own stock adjustments. Variances require root-cause classification (`Damaged`, `Expired`, `UOM Error`, `Unbooked GRN`, `Shrinkage/Theft`) and Finance/Ops sign-off (`approved_by`).
