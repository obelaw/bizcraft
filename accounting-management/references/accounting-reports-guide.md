# Comprehensive Guide to Accounting Reports (Preparation, Reading & Operation)

Complete reference for preparing, auditing/reading, and operating with all financial, sub-ledger, managerial, and executive accounting reports.

---

## 1. Core Financial Statements

### A. Trial Balance (Unadjusted, Adjusted, Post-Closing)
- **How to Prepare**: List every GL account with its ending `Debit` or `Credit` balance; verify $\sum \text{Debits} = \sum \text{Credits}$.
- **How to Read**: Confirms mathematical equality and reveals abnormal balances (e.g., a credit balance in Cash or debit in Revenue indicates a posting error).
- **How to Operate**: Use Unadjusted TB to spot missing accruals/deferrals; Adjusted TB to build financial statements; Post-Closing TB to verify all temporary accounts are zeroed before opening the new year.

### B. Income Statement (P&L — Multi-Step & Contribution Format)
- **How to Prepare**:
  - *External (Multi-Step)*: $\text{Net Sales} - \text{COGS} = \text{Gross Profit} - \text{OpEx (SG\&A, D\&A)} = \text{EBIT} \pm \text{Other/Interest/Tax} = \text{Net Income}$.
  - *Internal (Contribution)*: $\text{Sales} - \text{Variable Costs} = \text{Contribution Margin} - \text{Fixed Costs} = \text{NOI}$.
- **How to Read**: Watch **Gross Margin %** (pricing & production cost health), **Operating Margin (`EBIT %`)** (core operations), and **Net Margin %**. Check for COGS vs. OpEx reclassifications or one-off gains masking weak operations.
- **How to Operate**: Trigger cost-reduction, repricing, or product-mix shifts when Gross Margin or CM% erodes.

### C. Statement of Retained Earnings / Equity
- **How to Prepare**: $\text{Beginning RE} + \text{Net Income} - \text{Dividends} = \text{Ending RE}$ (plus Share Capital movements).
- **How to Read**: Shows how much profit was reinvested vs. distributed to owners.
- **How to Operate**: Guides dividend policy and capital retention decisions for growth or debt reduction.

### D. Balance Sheet (Statement of Financial Position)
- **How to Prepare**: Group **Assets** (Current vs. Non-Current), **Liabilities** (Current vs. Long-Term), and **Equity** (including Ending RE) as of a specific date; verify $\text{Assets} = \text{Liabilities} + \text{Equity}$.
- **How to Read**: Assess liquidity (Current Assets vs. Current Liabilities), leverage (Debt vs. Equity), and asset quality (bloated AR/Inventory or high Goodwill).
- **How to Operate**: Balance short-term obligations against liquid assets; avoid funding long-term CapEx with short-term payables.

### E. Statement of Cash Flows
- **How to Prepare**: Reconcile $\Delta \text{Cash}$ across **Operating** (Indirect: $\text{Net Income} + \text{Non-Cash D\&A} \pm \Delta \text{Working Capital}$), **Investing** (CapEx, asset sales), and **Financing** (loans, equity, dividends).
- **How to Read**: Compare **Operating Cash Flow (`OCF`)** to **Net Income**. Persistent positive Net Income with negative `OCF` signals collection or inventory trouble.
- **How to Operate**: Use `OCF` as the true reality check before approving bonuses, dividends, or expansion.

---

## 2. Operational & Sub-Ledger Control Reports

| Report | How to Prepare | How to Read (Red Flags) | How to Operate |
| :--- | :--- | :--- | :--- |
| **General & Account Ledger** | Chronological list of all posted lines per account with running balance. | Unusual manual entries, round-number adjustments, or postings to wrong periods. | Audit trail for tracing any financial statement number back to its source voucher. |
| **AR Aging Report** | Group open customer invoices by overdue buckets (`Current`, `1–30`, `31–60`, `61–90`, `90+` days); tie total to GL `AR`. | Rising `60+` and `90+` buckets; concentration in 1–2 customers. | Prioritize collections, tighten credit limits, and calculate Bad Debt Allowance. |
| **AP Aging Report** | Group unpaid vendor bills by due-date buckets; tie total to GL `AP`. | Overdue critical suppliers; missed early-payment discounts. | Schedule weekly payment runs to optimize `DPO` without risking supply disruption. |
| **Bank Reconciliation** | Reconcile Bank Statement (`+ Deposits in Transit`, `- Outstanding Checks`) to GL Cash (`+ Collections/Interest`, `- NSF`, `- Fees`). | Unreconciled differences, stale outstanding checks (>90 days), or unbooked NSF checks. | Book all GL adjustments immediately; investigate stale checks and bank errors. |
| **Inventory Valuation & Movement** | Track Opening + Purchases - COGS = Ending Qty & Cost (FIFO/Weighted Avg) + NRV check. | Slow-moving/obsolete SKUs, negative stock quantities, or cost > NRV. | Liquidate dead stock, adjust reorder points, and book NRV write-downs. |
| **Fixed Assets & Depreciation Schedule** | List Asset Cost, Acquisition Date, Method, Useful Life, Salvage Value, Period Depr., Accum. Depr., and Net Book Value. | Fully depreciated assets still in use, or missing disposals. | Automate monthly depreciation entries and plan asset replacement CapEx. |
| **VAT / Tax Return Summary** | Summarize Taxable Sales (`Output VAT`), Recoverable Purchases (`Input VAT`), Exempt/Zero-rated, and `WHT` balances. | Unmatched tax invoices, non-recoverable VAT expensed/capitalized wrongly. | Reconcile to GL tax accounts before filing and paying statutory returns. |

---

## 3. Managerial & Cost Control Reports

- **Schedule of COGM & COGS**: Tracks $\text{DM} + \text{DL} + \text{Applied MOH} + \Delta \text{WIP} \to \text{COGM} \to \text{COGS}$. Read unit cost trends; act on under/overapplied overhead and material waste.
- **Segment / Cost Center P&L**: Separates **Traceable Fixed Costs** from **Common Fixed Costs** to show each segment's **Segment Margin**. Never allocate arbitrary common overhead when deciding whether to drop a segment.
- **Budget vs. Actual (Flexible Budget Variance)**: Splits total variance into **Activity Variance** (volume) and **Spending/Efficiency Variance** (price & usage). Investigate significant unfavorable variances (`Management by Exception`).
- **CVP & Break-Even Report**: Shows Contribution Margin, Break-Even point, Margin of Safety, and Operating Leverage. Use before launching price discounts or fixed-cost expansions.

---

## 4. Executive Cash & Performance Reports

- **Cash Conversion Cycle (`CCC`) Report**: Tracks `DII`, `DSO`, `DPO`, and `CCC = DII + DSO - DPO` monthly to free trapped operating cash.
- **Weekly Cash Position & 13-Week Cash Forecast**: Opening Cash + Expected Collections - Committed Outflows (Payroll, Vendors, Rent, Taxes) = Projected Ending Cash. Prevents surprise liquidity crunches.
- **Financial Ratio Scorecard**: Tracks Liquidity (`Current`, `Quick`), Efficiency (`AR/Inventory Turnover`), Profitability (`Gross/EBIT/Net Margin`, `ROA`, `ROE`), and Solvency (`Debt/Assets`, `Times Interest Earned`) against targets and prior periods.
