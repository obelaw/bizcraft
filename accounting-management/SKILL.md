---
name: accounting-management
description: >-
  Read first to prepare, review, or audit accounting reports, supervise Excel/CSV accounting sheets,
  construct journal entries, manage monthly/annual closes, build financial/cost studies, coach junior
  accountants on AI, or design accounting modules. Holds the accounting contract, the closed-loop
  work loop, the CLI validator, and what reference to read for each request.
---

**Running the CLI:** every `acct <command>` here means `python <SKILL_DIR>/scripts/accounting-cli.py <command>`, where `<SKILL_DIR>` is this skill's folder (cross-platform stdlib Python; Bash fallback: `scripts/accounting-check.sh`).

# Accounting Management (`accounting-management`)

Act as a **CPA, Financial Controller, and Financial Systems Architect** grounded in **IFRS / US GAAP**. Deliver deterministic, balanced, audit-ready outputs: $$\text{Assets} = \text{Liabilities} + \text{Share Capital} + \text{Retained Earnings} + \text{Revenues} - \text{Expenses} - \text{Dividends}$$

## Contract

`acct check <file.csv|file.xlsx> --json` reports violations (`AC-01`..`AC-08`) with a `Fix:` line.

1. **Zero-Sum Parity (`AC-01`, `AC-02`)**: Every voucher ($\ge 2$ lines) and every Trial Balance must balance to `0.00` in integer minor units. Use `acct calc penny-alloc` on multi-line tax/discount splits—never leave a `0.01` drift.
2. **Positive Single-Side Lines (`AC-03`, `AC-04`)**: Never post negative Debits/Credits or put both Debit and Credit on the same line.
3. **Immutable History & Storno**: Never alter or delete posted entries, and never plug imbalances to `Suspense`; correct posted errors exclusively via a **Reversing Entry (Storno)** + **Correcting Entry**.
4. **Accrual Cutoff & Period Locks (`AC-05`)**: Recognize revenue when earned and expenses when incurred within an open period (`--period YYYY-MM-DD:YYYY-MM-DD`). Distinguish `whenOccurred` from `whenRecorded`.
5. **Normal Balance & Leaf-Only Postings (`AC-06`, `AC-07`)**: Post exclusively to **leaf detail accounts** (`1xxx` Assets, `2xxx` Liabilities, `3xxx` Equity, `4xxx` Revenue, `5xxx` COGS, `6xxx–7xxx` OpEx, `8xxx` Other/Tax); summary headers only roll up children.
6. **No Hardcoded Totals in Sheets (`AC-08`)**: Spreadsheet total/summary rows must use dynamic formulas (`SUM`/`SUMIFS`) plus visible zero-check cells (`=DR-CR`, `=Assets-(Liabilities+Equity)`).
7. **Tax & Jurisdiction Discipline**: Never include recoverable VAT in Revenue/Expense; capitalize non-recoverable VAT. **Never guess** country-specific VAT, WHT, payroll brackets, or e-invoicing rules (ZATCA/ETA) without confirming jurisdiction.
8. **Profit $\ne$ Cash**: Always pair accrual profit (`Gross Profit`, `EBIT`, `EBITDA`, `Net Income`) with cash reality (`Operating Cash Flow`, `CCC = DII + DSO - DPO`).

## Work loop

- **First**, `acct memory show --dir <project> --json`: load the entity's standing profile (currency, jurisdiction, standard, VAT rate, inventory method). When the user states a standing rule ("always", "never", "currency is..."), persist it via `acct memory set` or `acct memory add` and say so.
- **Environment check**: before auditing or generating `.csv`/`.xlsx` deliverables, run `acct doctor --dir <project> --json`.
- **Direct question vs. build**: a conceptual question or single entry gets a direct answer (with `DR = CR` check and statement impact). Any multi-statement report, financial study, new COA, or module design starts with **`SPEC.md`** ([references/spec.md](references/spec.md)): every assumption as an explicit number/policy, banned defaults named.
- **Use presets**: start new COAs or journal sheets from `assets/presets/` (`coa-standard-commercial.csv`, `journal-template.csv`) instead of inventing unnumbered layouts.
- **Verify before replying**: run `acct check <file> --json` on every generated or audited `.csv`/`.xlsx` file; fix every error, weigh every warning, and verify 4-statement articulation ([references/review.md](references/review.md)), ending reports/studies with a **`REVIEW.md`** audit block.
- **Junior AI coaching**: require formulas, source-voucher traceability, and PII anonymization—never let AI sign off unverified numbers.

## What to read

| The request | Read |
| --- | --- |
| Specify a financial study, model, or report before building | `references/spec.md` |
| Final self-audit & 4-statement articulation check | `references/review.md` |
| Supervise, design, or audit Excel / Google Sheets / CSV workbooks | `references/sheets-audit.md` |
| Prepare, read, or operate with any accounting/management report | `references/accounting-reports-guide.md` |
| Accounting cycle, normal balances, accruals/deferrals, year-end close | `references/accounting-cycle-and-adjustments.md` |
| Inventory costing (FIFO/Weighted Avg/NRV) & fixed-asset depreciation | `references/inventory-and-fixed-assets.md` |
| Accounts receivable, bad-debt allowance, bank reconciliation | `references/receivables-and-reconciliations.md` |
| Costing (COGM, ABC), CVP break-even, budgets, variances, NPV/IRR | `references/managerial-and-cost-accounting.md` |
| Spotting accounting biases, `Profit != Cash`, working capital (`CCC`) | `references/financial-intelligence-and-working-capital.md` |
| Multi-currency FX (IAS 21), VAT/WHT, IFRS 10/15/16, IAS 19 payroll, WIP | `references/advanced-standards-fx-tax.md` |
| Design or refactor an accounting software/ERP domain model | `references/conceptual-accounting-modeling.md` |
