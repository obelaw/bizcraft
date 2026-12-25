# Inventory & Warehouse Specification Gate (`SPEC.md`)

Before building any inventory valuation model, replenishment/EOQ study, warehouse policy, cycle-count audit, or WMS/ERP inventory module, write a concise **`SPEC.md`** locking every assumption into an explicit policy or number.

---

## Mandatory `SPEC.md` Template

```markdown
# Inventory Spec: <Title>

## 1. Operational & Accounting Policy
- Inventory System: <Perpetual (default) | Periodic>
- Valuation Method (IAS 2 / ASC 330): <FIFO | Weighted-Average | Specific Identification>
  *(Note: LIFO is prohibited under IFRS)*
- Currency & Landed Cost Rule: <ISO Currency; Purchase Price + Freight-In + Customs + Non-Recoverable Tax - Trade Discounts>
- Cutoff / As-Of Date: <YYYY-MM-DD>

## 2. Warehouse, Lot & Replenishment Controls
- Location Granularity: <Single Warehouse | Multi-Warehouse | Warehouse + Zone + Bin>
- Tracking Mode: <Standard SKU | Lot/Batch + Expiry (FEFO) | Serial Number>
- Service Level & Replenishment: <Lead Time (days), Safety Stock formula, Reorder Point (ROP), EOQ>
- Dead/Slow-Moving Threshold: <e.g., 90 days slow-moving, 180 days dead/obsolete>

## 3. Banned Defaults (Never Guess)
- Do NOT allow negative `on_hand` or `available` balances.
- Do NOT include recoverable Input VAT in inventory unit cost.
- Do NOT carry inventory above Net Realizable Value (`NRV`).
- Do NOT post physical count adjustments without `variance_reason` and manager `approved_by`.
- Do NOT hardcode totals in `.xlsx` stock or valuation sheets.
```
