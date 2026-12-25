# Comprehensive Guide to Inventory Reports & KPIs

How to prepare, read (spot red flags), and operate with every warehouse, valuation, and inventory-efficiency report.

---

## 1. Core Inventory Reports

| Report | How to Prepare | How to Read (Red Flags) | How to Operate |
| :--- | :--- | :--- | :--- |
| **Stock Valuation & GL Reconciliation** | List `On-Hand * Unit Cost` per SKU/Warehouse, less NRV reserve; compare total to GL `1210`. | Any discrepancy $\ne 0.00$ vs. GL; zero-cost active items; negative balances. | Resolve unposted `GRN`/invoices before monthly close; book NRV write-downs. |
| **Stock Movement / Rollforward (Stock Card)** | `Opening + Receipts - Issues ± Adjustments = Closing` in both units and value. | High manual adjustment volume; backdated receipts after issues. | Audit high-adjustment SKUs and enforce real-time `GRN` scanning. |
| **Inventory Aging & Dead-Stock Report** | Bucket `On-Hand` value by days since last sale/issue (`0–30`, `31–60`, `61–90`, `91–180`, `180+`). | Growing `90+` and `180+` buckets tying up cash (`DII` rising). | Stop reordering aged SKUs, bundle with fast movers in Sales, or liquidate. |
| **Reorder & Stockout Risk Alert** | Filter active SKUs where `Available <= ROP` or `Days of Supply < Lead Time`. | `A-class` high-margin SKUs stocked out (lost revenue) while `C-class` is overstocked. | Expedite `PO`s for `A` items; recalibrate `ROP` for seasonal velocity shifts. |
| **Lot Expiry / FEFO Risk Report** | Group lot-tracked stock by remaining shelf life (`Expired`, `<30d`, `31–90d`). | Positive `Available` on expired lots; newer lots picked before older lots. | Quarantine expired lots immediately; discount `<60d` stock or return to vendor. |
| **Cycle Count Accuracy & Shrinkage** | Compare blind physical counts to system quantities: $\text{IRA \%} = 1 - \frac{\sum |\text{Variance}|}{\sum \text{System}}$. | Inventory Record Accuracy (`IRA`) $< 95\%$ (or $< 99\%$ for `A` items); recurring shrinkage in one bin/shift. | Retrain warehouse team, audit bin security, and post approved shrinkage entries. |

---

## 2. Executive Inventory KPIs

- **Inventory Turnover**: $\frac{\text{Annual COGS}}{\text{Average Inventory}}$ *(higher = faster velocity; compare within same industry)*.
- **Days in Inventory (`DII` / `DIO`)**: $\frac{365}{\text{Inventory Turnover}}$ *(feeds directly into Accounting's $\text{CCC} = \text{DII} + \text{DSO} - \text{DPO}$)*.
- **GMROI (Gross Margin Return on Inventory Investment)**:
  $$\text{GMROI} = \frac{\text{Annual Gross Margin \$}}{\text{Average Inventory Cost \$}}$$
  *(Measures how many gross-profit dollars each $1 tied up in inventory generates; target $> 1.0$, typically $2.0$–$3.5+$ in healthy retail/distribution).*
- **Stockout Rate & Fill Rate (OTIF)**: $\%$ of customer order lines fulfilled completely on time from available stock.
