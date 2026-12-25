# Self-Audit & Delivery Gate (`REVIEW.md`)

Never deliver a financial report, study, journal batch, or spreadsheet before running `accounting-cli.py check --json` and verifying this audit checklist. For multi-statement reports, studies, or workbook audits, produce **`REVIEW.md`** (or an inline Audit Block).

---

## 1. Automated Contract Check
1. Run `python <SKILL_DIR>/scripts/accounting-cli.py check <file> --json`.
2. Fix **every** `error` (`AC-01`..`AC-08`).
3. Inspect **every** `warning` (`AC-05`, `AC-06`) and either fix or document why it is valid (e.g., authorized bank overdraft).

---

## 2. Four-Statement Articulation Audit
When delivering financial statements or 3-statement models, verify all four links hold simultaneously:
1. **Trial Balance Parity**: $\sum \text{Debits} - \sum \text{Credits} = 0.00$.
2. **Income → Equity Link**: `Net Income` on the Income Statement matches the addition to `Retained Earnings`.
3. **Equity → Balance Sheet Link**: `Ending Retained Earnings` matches the Balance Sheet Equity line, and $\text{Assets} - (\text{Liabilities} + \text{Equity}) = 0.00$.
4. **Cash Flow → Balance Sheet Link**: `Beginning Cash + Net Change in Cash` on the Statement of Cash Flows equals `Ending Cash` on the Balance Sheet.

---

## 3. Substance & Financial Intelligence Audit
- **Cutoff & Accruals**: Are all 4 adjustment types checked (Prepaids, Unearned Revenue, Accrued Expenses, Accrued Revenues)? None of them may touch `Cash`.
- **Margin Integrity**: Is `VAT` excluded from Revenue/Expenses? Are `COGS` and `OpEx` consistently classified?
- **Cash Reality Check**: If `Net Income > 0` while `Operating Cash Flow < 0`, explicitly highlight the driver (`DSO` spike, `DII` inventory buildup, or `DPO` squeeze).

---

## `REVIEW.md` Output Summary Format

```markdown
# Accounting Review Summary
- Automated CLI Check: PASS (`0` errors, `<N>` reviewed warnings)
- Zero-Sum Parity: Total DR `<X>` == Total CR `<X>` (`Imbalance: 0.00`)
- Statement Articulation: Verified (P&L -> RE -> BS -> Cash Flow)
- Key Risks / Red Flags Noted: <concise bullet list or "None">
```
