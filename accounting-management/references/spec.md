# Accounting Specification Gate (`SPEC.md`)

Before building any accounting study, financial model, multi-statement report, or ERP module design, write a concise **`SPEC.md`** locking every assumption into an explicit value. **Every vague adjective must become a number or named policy.**

---

## Mandatory `SPEC.md` Template

```markdown
# Accounting Spec: <Title>

## 1. Entity & Jurisdiction Profile
- Functional Currency & Minor Unit: <e.g., EGP (100 piastres) / SAR (100 halalas) / USD (100 cents)>
- Accounting Standard: <IFRS | US GAAP>
- Tax Jurisdiction & Rates: <Confirmed country + VAT % + WHT %, or "Tax-Exempt / Excluded by user">
- Fiscal Period / Cutoff Window: <YYYY-MM-DD to YYYY-MM-DD>

## 2. Accounting Policies
- Accounting Basis: Accrual (cutoff strictly enforced)
- Inventory Valuation: <Perpetual FIFO | Perpetual Weighted-Average | N/A>
- Depreciation Policy: <Straight-Line | Double-Declining | Units-of-Activity, with Salvage Value rule>
- Rounding & Allocation Rule: Minor-unit integer arithmetic; Penny Allocation on multi-line splits

## 3. Banned Defaults (Never Guess)
- Do NOT invent local VAT/WHT/payroll tax rates if jurisdiction is unconfirmed.
- Do NOT hardcode totals in spreadsheets where formulas belong.
- Do NOT mix pass-through VAT into Revenue or Expense lines.
- Do NOT equate Net Income with Cash Flow (`Profit != Cash`).

## 4. Deliverables & Verification Targets
- Target Artifacts: <e.g., COA CSV, Journal CSV, 3-Statement XLSX, Feasibility Report>
- Required Checks: `accounting-cli.py check <artifact> --json` must exit 0 (`error_count == 0`).
```

---

## When to Stop & Ask vs. Proceed
- If **currency** or **tax jurisdiction** affects the numbers and is missing from `.accounting-memory.json` and the prompt, **ask first** (or state explicit zero-tax base assumptions before computing).
- For a quick conceptual question or single standard journal entry, answer directly without generating `SPEC.md`.
