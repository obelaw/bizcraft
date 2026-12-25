# Comprehensive Guide to Procurement Reports & KPIs

How to prepare, read (spot red flags), and operate with every purchasing, vendor, and P2P control report.

---

## 1. Core Procurement & P2P Control Reports

| Report | How to Prepare | How to Read (Red Flags) | How to Operate |
| :--- | :--- | :--- | :--- |
| **3-Way Match Exception Report** | List all blocked vendor bills with qty/price mismatch vs. `PO` and `GRN`. | Aging blocked bills (>15 days); repeat price overcharges from one vendor. | Issue vendor debit/credit requests weekly; fix root-cause PO pricing errors. |
| **Open PO & GRN/IR Clearing Report** | List open POs (`Ordered - Received`) and `GRN` receipts awaiting vendor bills. | Stale open POs (>90 days); old unbilled `GRN`s or debit balances in `GRN/IR`. | Close dead POs; accrue unbilled `GRN`s at month-end; chase missing bills. |
| **Purchase Price Variance (`PPV`)** | $\text{PPV} = (\text{Actual Unit Cost} - \text{Standard/Budget Cost}) \times \text{Qty Purchased}$. | Persistent unfavorable (`+`) PPV on `A-class` raw materials/SKUs. | Renegotiate volume contracts, qualify backup suppliers, or update Sales price floors. |
| **Vendor Scorecard (`OTIF` & Quality)** | Track `On-Time In-Full %`, defect/rejection rate %, price competitiveness, and lead-time drift. | Strategic single-source vendor dropping below `85%` OTIF or rising QC rejects. | Trigger Corrective Action Plan (`CAPA`), adjust Safety Stock, or dual-source. |
| **Spend Analysis & Maverick Spend** | Slice total spend by Category, Vendor, `% Under PO`, and Top-Vendor concentration. | High non-PO spend (`>10%`); tail-spend fragmentation (50 vendors for 1 commodity). | Consolidate tail vendors for volume rebates; enforce `No-PO-No-Pay`. |

---

## 2. Core Procurement KPIs

- **Supplier OTIF %**: $\frac{\text{Orders Delivered On-Time \& In-Full Passes QC}}{\text{Total Orders}}$ *(target $\ge 95\%$ for Tier-A suppliers)*.
- **PO Compliance (Spend Under Management %)**: $\frac{\text{PO-Backed Approved Spend}}{\text{Total Addressable Spend}}$.
- **Cost Avoidance vs. Hard Cost Savings**:
  - *Hard Savings*: Year-over-year price reduction vs. historical baseline (directly boosts P&L Gross Margin).
  - *Cost Avoidance*: Negotiating below initial vendor quote or inflation index (valuable, but report separately from P&L hard savings).
- **Days Payable Outstanding (`DPO`)**: $\frac{\text{Ending (or Avg) AP}}{\text{Annual COGS (or Purchases)} / 365}$ *(feeds Accounting's $\text{CCC} = \text{DII} + \text{DSO} - \text{DPO}$)*.
