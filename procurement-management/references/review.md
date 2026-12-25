# Procurement Self-Audit & Delivery Gate (`REVIEW.md`)

Never deliver a procurement report, RFQ award study, landed-cost schedule, or 3-way-match workbook before running `procurement-cli.py check --json` and verifying Inventory + Accounting tie-outs. End multi-table reports, studies, and audits with a **`REVIEW.md`** audit block.

---

## 1. Automated Contract Check
1. Run `python <SKILL_DIR>/scripts/procurement-cli.py check <file> --json`.
2. Fix **every** `error` (`PC-01`..`PC-08`): billed qty > received `GRN` qty, unit price over PO tolerance, Maker-Checker self-approvals, unexempted invoices missing `po_number`, duplicate `(vendor, vendor_invoice_no)` bills, recoverable VAT inside landed cost / missing WHT, and hardcoded `.xlsx` totals.
3. Review **every** `warning` (`PC-07` late vendor deliveries).

---

## 2. Cross-Department Tie-Out Audit (Procurement ↔ Inventory ↔ Accounting)
- **GRN / IR Clearing Reconciliation**: Goods received (`GRN` posted in Inventory) without a vendor bill by period cutoff must be accrued in Accounting (`DR Inventory / CR GRN-IR Clearing Accrual`).
- **Advance Payments vs. Payables**: Deposits paid before receipt must sit in `Vendor Advances` (Asset), never expensed or netted blindly without allocation to the final matched invoice.
- **DPO vs. Supply Health**: Ensure stretching `DPO` does not forfeit high-APR early-payment discounts (`procurement-cli.py calc early-discount`) or starve critical `A-class` inventory suppliers.

---

## `REVIEW.md` Output Summary Format

```markdown
# Procurement Review Summary
- Automated CLI Check: PASS (`0` errors, `<N>` warnings reviewed)
- Total PO Spend / Matched Payable Net: `<PO_Spend>` / `<Matched_Net>` (Excl. Recoverable VAT)
- 3-Way Match & DoA Governance: Verified (`0` unapproved variances, `0` duplicate bills)
- Vendor & Cash Highlights: <OTIF misses, PPV alerts, early-discount opportunities, or "None">
```
