# Inventory Self-Audit & Delivery Gate (`REVIEW.md`)

Never deliver an inventory report, valuation schedule, replenishment study, or stock workbook before running `inventory-cli.py check --json` and verifying cross-department tie-outs. End multi-table reports, studies, and audits with a **`REVIEW.md`** audit block.

---

## 1. Automated Contract Check
1. Run `python <SKILL_DIR>/scripts/inventory-cli.py check <file> --as-of <YYYY-MM-DD> --json`.
2. Fix **every** `error` (`IC-01`..`IC-08`): negative stock, rollforward mismatches (`Opening + In - Out != On_Hand`), unit-cost/valuation mismatches, unbooked `NRV < Cost` write-downs, duplicate `(SKU, Warehouse, Lot)` rows, unapproved count variances, expired active stock, and hardcoded `.xlsx` totals.
3. Review **every** `warning` (`IC-06` SKUs below Reorder Point or idle `>= 90` days).

---

## 2. Cross-Department Tie-Out Audit (Sales ↔ Inventory ↔ Accounting)
- **Sub-Ledger to GL Tie-Out**: Total Extended Inventory Value (`sum(On_Hand * Unit_Cost) - NRV Allowance`) must equal the **General Ledger `Inventory` Control Account** (`1210`) down to `0.00`.
- **COGS & Cutoff Parity**: Goods shipped before period cutoff (`GRN` / `Delivery Note`) must be relieved from Inventory and recognized in `COGS` in the exact same period as the `Sales` revenue (`Matching Principle`).
- **Goods-in-Transit Ownership (`Incoterms`)**:
  - *FOB Shipping Point / EXW*: Include in buyer's inventory upon carrier pickup.
  - *FOB Destination / DDP*: Exclude from buyer's inventory until delivered and received.

---

## `REVIEW.md` Output Summary Format

```markdown
# Inventory Review Summary
- Automated CLI Check: PASS (`0` errors, `<N>` warnings reviewed)
- Total Units / Total Valuation: `<Units>` units | `<Amount>` (Tied to GL Control Account)
- IAS 2 / NRV & Expiry Check: Verified (`<0 or booked write-down>`)
- Operational Alerts: `<N>` SKUs below ROP, `<M>` slow/dead-stock SKUs
```
