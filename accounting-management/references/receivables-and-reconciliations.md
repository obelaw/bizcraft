# Receivables, Bad Debts & Bank Reconciliations

Standard GAAP/IFRS rules extracted from *Accounting Principles (10th ed.)* (Chapters 8 and 9).

---

## 1. Accounts Receivable & Uncollectible Accounts

### Allowance Method (Required for Material Receivables)
Matches estimated bad debt expense in the same period as the related credit sales using a contra-asset account (`Allowance for Doubtful Accounts`).

1. **Period-End Estimate (Adjusting Entry)**:
   - `DR Bad Debts Expense` / `CR Allowance for Doubtful Accounts`
   - **Estimation Bases**:
     - *Percentage of Sales* (Income Statement focus): applies % to credit sales, ignoring existing allowance balance.
     - *Percentage of Receivables / Aging Schedule* (Balance Sheet focus): computes **target ending Allowance** by aging buckets (e.g., `0-30`, `31-60`, `61-90`, `90+` days); adjusting entry equals `Target Allowance - Current Allowance Balance`.

2. **Write-Off of Specific Uncollectible Account**:
   - `DR Allowance for Doubtful Accounts` / `CR Accounts Receivable (Customer)`
   - **Invariant**: Write-off does **not** touch `Bad Debts Expense` and does **not** change Net Realizable Value ($\text{AR} - \text{Allowance}$).

3. **Recovery of Previously Written-Off Account**:
   - Step 1 (Reinstate): `DR Accounts Receivable (Customer)` / `CR Allowance for Doubtful Accounts`
   - Step 2 (Collect): `DR Cash` / `CR Accounts Receivable (Customer)`

---

## 2. Cash & Bank Reconciliation

A bank reconciliation explains differences between the **Bank Statement Balance** and the **General Ledger Cash (Book) Balance** due to timing differences and errors.

### Reconciliation Structure (Adjusted Balance Method)

| Bank Side | Book (Ledger) Side |
| :--- | :--- |
| **Bank Statement Ending Balance** | **Book (GL) Cash Ending Balance** |
| `+` Deposits in Transit (recorded on books, not yet by bank) | `+` Bank Collections / Notes Collected / Interest Earned |
| `-` Outstanding Checks (issued on books, not yet cleared bank) | `-` NSF (Bounced) Checks |
| `±` Bank Errors | `-` Bank Service Charges / Fees |
| | `±` Book Errors |
| **= Adjusted Bank Balance** | **= Adjusted Book Balance** |

**Invariant**: $\text{Adjusted Bank Balance} \equiv \text{Adjusted Book Balance}$.

### Posting Rule
- **Bank-side items** (Deposits in Transit, Outstanding Checks) do **not** generate journal entries on the company's books (they will clear naturally on the bank side).
- **Every Book-side item** (Interest, Collections, NSF Checks, Service Charges, Book Errors) **must** be recorded via an adjusting journal entry in the General Ledger so the GL Cash balance equals the Adjusted Cash Balance.
