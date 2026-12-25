# The Accounting Cycle, Adjusting & Closing Entries

Standard GAAP/IFRS rules extracted from *Accounting Principles (10th ed.)* (Chapters 1–4) for modeling the General Ledger and Fiscal Period lifecycles.

---

## 1. Normal Balances & Debit/Credit Rules

| Account Category | Statement | Normal Balance | Increase | Decrease |
| :--- | :--- | :--- | :--- | :--- |
| **Assets** | Balance Sheet | Debit | Debit | Credit |
| **Liabilities** | Balance Sheet | Credit | Credit | Debit |
| **Equity / Share Capital** | Balance Sheet | Credit | Credit | Debit |
| **Retained Earnings** | Balance Sheet | Credit | Credit | Debit |
| **Dividends / Drawings** | Equity (Contra) | Debit | Debit | Credit |
| **Revenues** | Income Statement | Credit | Credit | Debit |
| **Expenses** | Income Statement | Debit | Debit | Credit |

---

## 2. The 9-Step Accounting Cycle

1. **Analyze** business transactions from source documents.
2. **Journalize** transactions chronologically in the Journal.
3. **Post** journal lines to the General Ledger accounts.
4. **Prepare Unadjusted Trial Balance** ($\sum \text{Debits} = \sum \text{Credits}$).
5. **Journalize & Post Adjusting Entries** at period end (deferrals and accruals).
6. **Prepare Adjusted Trial Balance**.
7. **Prepare Financial Statements** in order:
   1. Income Statement (Net Income / Loss)
   2. Retained Earnings / Owner's Equity Statement
   3. Balance Sheet
   4. Statement of Cash Flows
8. **Journalize & Post Closing Entries** (zero out temporary accounts).
9. **Prepare Post-Closing Trial Balance** (contains **only** permanent Balance Sheet accounts).

---

## 3. Adjusting Entries (Accrual Basis)

Adjusting entries ensure **Revenue Recognition** and **Expense Recognition (Matching)** principles are satisfied at period end.

**Core Rule**: Every adjusting entry affects **one Income Statement account** (Revenue or Expense) and **one Balance Sheet account** (Asset or Liability). Adjusting entries **never** involve Cash.

| Category | Type | Situation | Adjusting Entry |
| :--- | :--- | :--- | :--- |
| **Deferral** | Prepaid Expense | Cash paid before expense is incurred (e.g., prepaid insurance, supplies, depreciation) | `DR Expense` / `CR Asset` (or `Contra-Asset` like `Accumulated Depreciation`) |
| **Deferral** | Unearned Revenue | Cash received before service/goods are delivered | `DR Unearned Revenue (Liability)` / `CR Revenue` |
| **Accrual** | Accrued Revenue | Revenue earned, but not yet billed or collected | `DR Receivable (Asset)` / `CR Revenue` |
| **Accrual** | Accrued Expense | Expense incurred, but not yet paid or recorded (e.g., salaries, interest, utilities) | `DR Expense` / `CR Payable (Liability)` |

---

## 4. Closing Entries (Year-End / Period-End Rollover)

Accounts are classified into:
- **Temporary (Nominal) Accounts**: Revenues, Expenses, Dividends/Drawings — closed to zero at the end of the accounting year.
- **Permanent (Real) Accounts**: Assets, Liabilities, Equity — balances carry forward across periods.

### Standard 4-Step Closing Sequence
1. **Close Revenues** to `Income Summary`:
   - `DR Each Revenue Account` / `CR Income Summary`
2. **Close Expenses** to `Income Summary`:
   - `DR Income Summary` / `CR Each Expense Account`
3. **Close `Income Summary`** to `Retained Earnings` (or `Owner's Capital`):
   - If Net Income (credit balance): `DR Income Summary` / `CR Retained Earnings`
   - If Net Loss (debit balance): `DR Retained Earnings` / `CR Income Summary`
4. **Close `Dividends` / `Drawings`** directly to `Retained Earnings` (never through `Income Summary`):
   - `DR Retained Earnings` / `CR Dividends`
