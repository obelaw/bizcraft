# Supervising & Auditing Accounting Spreadsheets (Excel / Google Sheets / CSV)

Playbook for designing, supervising, and auditing accounting workbooks and junior accountants' sheets.

---

## 1. Non-Negotiable Workbook Architecture Rules

1. **Separate Data Tabs from Report Tabs**:
   - `COA` (Master Chart of Accounts: `account_code`, `account_name`, `category`, `normal_balance`, `is_leaf`).
   - `Journal` (Append-only transaction log: `entry_id`, `date`, `account_code`, `debit`, `credit`, `narration`, `doc_ref`).
   - `Trial_Balance`, `Income_Statement`, `Balance_Sheet`, `Cash_Flow` (100% formula-driven via `SUMIFS` / `XLOOKUP`—zero manual data entry).
2. **Zero Hardcoded Totals (`AC-08`)**:
   - Every total, subtotal, margin, and carrying value must use dynamic formulas (`=SUM(...)`, `=SUMIFS(...)`).
   - Run `python <SKILL_DIR>/scripts/accounting-cli.py check <workbook.xlsx> --json` to catch hardcoded numbers hidden inside total rows.
3. **Visible Control / Check Cells on Every Tab**:
   - Journal tab: `=ROUND(SUM(D:D)-SUM(E:E), 2)` → must equal `0.00`.
   - Balance Sheet tab: `=ROUND(Total_Assets - (Total_Liabilities + Total_Equity), 2)` → must equal `0.00`.
   - Sub-ledger tabs (`AR_Aging`, `AP_Aging`, `Inventory`, `Fixed_Assets`): `=ROUND(Subledger_Total - GL_Control_Balance, 2)` → must equal `0.00`.

---

## 2. Detecting Classic Bookkeeping & Sheet Errors

| Symptom | Diagnostic Trick | Root Cause & Fix |
| :--- | :--- | :--- |
| **Imbalance divisible by `9`** (e.g., `27.00`, `450.00`) | `abs(DR - CR) % 9 == 0` | **Transposition** (`540` typed as `450`) or **Slide** (`500` typed as `50`). |
| **Imbalance divisible by `2`** | `abs(DR - CR) / 2` matches a line amount | A line of amount $X$ was posted to Debit instead of Credit (or vice versa). |
| **Imbalance of `0.01`–`0.02`** | Multi-line tax or discount split | Floating-point `ROUND` drift; use `calc penny-alloc` or plug remainder on final line. |
| **SUM disagrees with visual rows** | `AC-08` check / Formula view (`Ctrl + ~`) | Overwritten formula cell, text-formatted number, or circular/clipped range (`D2:D99` missing row `100`). |

---

## 3. Coaching Junior Accountants on AI + Sheets
- Require juniors to keep an untouched **Raw Export** tab before transforming data.
- Never allow AI to output "plug numbers" (`Suspense / Miscellaneous`) to force a Trial Balance to balance—find the underlying source voucher error.
- Anonymize customer/vendor names and bank account numbers before sharing external samples.
