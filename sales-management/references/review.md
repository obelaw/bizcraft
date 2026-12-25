# Sales Self-Audit & Delivery Gate (`REVIEW.md`)

Never deliver a sales report, forecast, pricing study, or pipeline spreadsheet before running `sales-cli.py check --json` and verifying these cross-checks. End multi-table reports, GTM studies, and sheet audits with a **`REVIEW.md`** audit block.

---

## 1. Automated Contract Check
1. Run `python <SKILL_DIR>/scripts/sales-cli.py check <file> --as-of <YYYY-MM-DD> --json`.
2. Fix **every** `error` (`SC-01`..`SC-08`): zero/negative deals, early-stage `Commit` deals, past-due open `close_date`, duplicate opportunities, unapproved discounts/margin breaches, tax-inclusive amounts, and hardcoded `.xlsx` summary rows.
3. Review **every** `warning` (`SC-03` missing `next_step`, `SC-07` stalled deals `>45d`).

---

## 2. Commercial & Finance Tie-Out Audit
- **Bookings vs. Billings vs. Revenue**: Confirm signed multi-period contracts (`Bookings`) are not misrepresented as immediate recognized `Revenue` (`IFRS 15`).
- **Coverage Realism**: Check `sales-cli.py calc coverage <open_pipeline> <remaining_quota> <win_rate_pct>` — flag if coverage is below $\frac{1}{\text{Win Rate}}$.
- **Discount-to-Volume Math**: Whenever proposing a price discount, run `sales-cli.py calc discount-impact` and state the exact extra volume required to preserve gross profit.
- **Closed-Won Tie-Out**: Confirm `Closed Won` totals reconcile cleanly to ERP `Sales Orders` net of cancellations/returns.

---

## `REVIEW.md` Output Summary Format

```markdown
# Sales Review Summary
- Automated CLI Check: PASS (`0` errors, `<N>` warnings reviewed)
- Open Pipeline / Weighted / Closed Won: `<Open>` / `<Weighted>` / `<Won>` (Net of VAT)
- Margin & Discount Compliance: Verified against `<min_margin>%` floor and `<max_discount>%` rep cap
- Key Commercial Risks Noted: <stalled deals, coverage gap, concentration, or "None">
```
