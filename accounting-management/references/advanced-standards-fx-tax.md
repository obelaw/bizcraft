# Advanced Standards: Multi-Currency (FX), VAT/WHT, IFRS 15/16 & Rounding

Practical rules for the five most common real-world failure points in corporate accounting and ERP systems.

---

## 1. Multi-Currency & Foreign Exchange (IAS 21 / ASC 830)

1. **Initial Recognition**: Translate foreign-currency transactions into the **functional currency** at the **spot exchange rate** on the transaction date.
2. **Settlement (Realized FX Gain/Loss)**: When a foreign-currency receivable or payable is settled at a different exchange rate:
   - Clear the original AR/AP at its **historical booked functional amount**.
   - Record Cash at the **settlement spot rate**.
   - Book the difference to `Realized FX Gain` (`CR`) or `Realized FX Loss` (`DR`).
3. **Period-End Revaluation (Unrealized FX Gain/Loss)**:
   - **Monetary items** (Cash, AR, AP, foreign loans) are retranslated at the **closing rate** at period end; differences hit `Unrealized FX Gain/Loss` on the Income Statement.
   - **Non-monetary items** carried at historical cost (Inventory, PPE, Prepaid Expenses) are **not** retranslated.

---

## 2. VAT, Sales Tax & Withholding Tax (WHT)

### Recoverable vs. Non-Recoverable VAT
- **Output VAT (on Sales)**: Liability (`VAT Payable`)—never Revenue.
- **Input VAT (on Purchases)**:
  - *Recoverable*: Asset (`VAT Receivable` / `Input VAT`), netted against `Output VAT` at period end.
  - *Non-Recoverable* (e.g., exempt businesses or disallowed expenses): **Must be capitalized** into the cost of the Inventory/Fixed Asset or included in the underlying Expense.

### Withholding Tax (WHT)
- **On Vendor Payments** (buyer withholds tax on behalf of tax authority):
  - `DR Accounts Payable (Gross)` / `CR Cash (Net)` + `CR WHT Payable (Liability)`.
- **On Customer Collections** (customer withholds tax from your invoice):
  - `DR Cash (Net)` + `DR WHT Receivable / Prepaid Tax (Asset)` / `CR Accounts Receivable (Gross)`.

---

## 3. Key IFRS vs. US GAAP Divergences

| Topic | IFRS | US GAAP |
| :--- | :--- | :--- |
| **Inventory Costing** | **LIFO Prohibited** | LIFO Permitted |
| **Inventory / Asset Impairment Reversal** | **Permitted** (up to original carrying amount, except Goodwill) | **Prohibited** once written down |
| **Leases (Lessee)** | Single model: recognize **Right-of-Use (ROU) Asset** + **Lease Liability** (finance-style amortization) | Dual model (Finance vs. Operating—both on Balance Sheet, different expense pattern) |
| **Revenue Recognition (IFRS 15 / ASC 606)** | Converged **5-Step Model**: (1) Identify contract → (2) Identify performance obligations → (3) Determine price → (4) Allocate price → (5) Recognize as/when obligations are satisfied | Same 5-Step Model |

---

## 4. Long-Term Debt & Effective Interest Method

For bonds, notes, or lease liabilities issued at a **discount** or **premium**:
1. **Interest Expense** = $\text{Carrying Value}_{\text{start}} \times \text{Market (Effective) Interest Rate}$
2. **Cash Interest Paid** = $\text{Face Value} \times \text{Stated (Coupon) Rate}$
3. **Amortization of Discount/Premium** = $|\text{Interest Expense} - \text{Cash Interest Paid}|$
4. **Ending Carrying Value** converges smoothly toward **Face Value** at maturity.

*(Never use straight-line amortization for material discounts/premiums when effective interest is required.)*

---

## 5. Rounding & Penny Allocation Invariant

When splitting a total (e.g., invoice tax, multi-line discounts, cost allocations) across $N$ lines:
- Round each line to the currency's minor-unit precision (e.g., 2 decimals / integer cents).
- Compute $\Delta = \text{Exact Total} - \sum \text{Rounded Lines}$.
- **Allocate the remainder $\Delta$** (one minor unit at a time to the largest remainders or to the final line) so $\sum \text{Lines} \equiv \text{Exact Total}$ and the journal entry **always** balances to `0` imbalance.

---

## 6. Consolidation & Intercompany Eliminations (IFRS 10)

When consolidating a Parent and its Subsidiaries into a single economic entity:
- **Eliminate Intercompany Balances**: Cancel `Due from Subsidiary` (`Asset`) against `Due to Parent` (`Liability`) so consolidated balances reflect only external parties.
- **Eliminate Intercompany Sales & COGS**: `DR Intercompany Sales` / `CR Intercompany COGS`.
- **Eliminate Unrealized Profit in Ending Inventory**: If goods sold intercompany remain unsold at period end, defer the intercompany markup (`DR Consolidated COGS` / `CR Inventory`) until sold externally.

---

## 7. Payroll & End-of-Service Benefits (IAS 19)

- **Payroll Accrual**:
  - `DR Salaries & Wages Expense (Gross)` + `DR Employer Social Insurance Expense`
  - `CR Salaries Payable (Net)` + `CR Employee Income Tax Payable` + `CR Social Insurance Payable (Employee + Employer)`
- **End-of-Service Benefits (EOSB / Gratuity)**:
  - Accrue monthly/annually as service is rendered: `DR End-of-Service Benefit Expense` / `CR End-of-Service Benefit Provision (Non-Current Liability)`.
  - On settlement/termination: `DR End-of-Service Benefit Provision` / `CR Cash`.

---

## 8. Manufacturing WIP & Standard Variance Disposal

1. **Raw Materials Issued**: `DR Work-in-Process (WIP)` (direct) + `DR Manufacturing Overhead (MOH)` (indirect) / `CR Raw Materials Inventory`.
2. **Labor & Applied MOH**: `DR WIP` / `CR Wages Payable` & `CR Applied MOH`.
3. **Completion**: `DR Finished Goods Inventory` / `CR WIP` (at COGM).
4. **Sale**: `DR COGS` / `CR Finished Goods Inventory`.
5. **Variance Disposal (Period End)**: Close immaterial standard cost variances (`DR/CR Variance Accounts`) directly to `COGS` (or prorate across `WIP`, `Finished Goods`, and `COGS` if material).

---

## 9. Credit Notes, Partial Settlements & Customer Advances

- **Customer Advance (Deposit)**: `DR Cash` / `CR Customer Advances (Liability)` (never Revenue until goods/services are delivered).
- **Applying Advance to Invoice(s)**: `DR Customer Advances` / `CR Accounts Receivable` (reduces open AR by the exact allocated amount per invoice).
- **Partial Credit Note / Refund**: Reverse proportional Revenue (`Sales Returns & Allowances`) and proportional `VAT Payable`, and credit `Accounts Receivable` (or `Cash` if refunded).
