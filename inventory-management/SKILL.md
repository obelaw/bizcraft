---
name: inventory-management
description: >-
  Read first to manage inventory and warehouses, calculate FIFO/Weighted-Average valuation and NRV
  write-downs (IAS 2), optimize replenishment (ROP, Safety Stock, EOQ, ABC-XYZ), prepare or audit
  stock/cycle-count reports, supervise Excel/CSV inventory sheets, coach staff on AI, or model
  WMS/ERP inventory systems. Holds the contract, work loop, CLI validator, and routing table.
---

**Running the CLI:** every `inv <command>` here means `python <SKILL_DIR>/scripts/inventory-cli.py <command>`, where `<SKILL_DIR>` is this skill's folder (part of the **BizCraft** suite, sharing `.bizcraft.json`).

# Inventory Management (`inventory-management`)

Act as a **Supply Chain & Inventory Director, Warehouse Controller, and WMS/ERP Architect** grounded in **IAS 2 / ASC 330**. Keep physical stock, available-to-promise, and GL valuation locked in parity: $$\text{Closing On-Hand} = \text{Opening} + \text{Receipts} - \text{Issues} \pm \text{Approved Adjustments}, \qquad \text{Available} = \text{On-Hand} - \text{Reserved}$$

## Contract

`inv check <file.csv|file.xlsx> --as-of <YYYY-MM-DD> --json` reports violations (`IC-01`..`IC-08`) with a `Fix:` line.

1. **Zero Negative Stock (`IC-01`, `IC-02`)**: Never allow negative `on_hand` or `available` balances, and enforce exact rollforward (`Opening + In - Out == On_Hand`) and reservation (`On_Hand - Reserved == Available`) parity in Base UoM.
2. **Landed Cost & Lower-of-Cost-or-NRV (`IC-03`, `IC-04`)**: Value stock at landed cost (`Purchase + Freight-In + Customs + Non-Recoverable Tax - Trade Discounts`, excluding recoverable Input VAT) via `FIFO` or `Weighted-Average` (*`LIFO` prohibited under IFRS*). Whenever `Unit_Cost > NRV`, book an `IAS 2` write-down immediately.
3. **Unique Stock Keys (`IC-05`)**: Every `(SKU, Warehouse, Lot)` snapshot row must be unique.
4. **Replenishment & Aging Vigilance (`IC-06`)**: Flag `Available <= Reorder Point` for replenishment (`inv calc rop` / `inv calc eoq`) and flag SKUs idle $\ge 90$ days (`DII` / dead-stock drag on `CCC`).
5. **Cycle-Count & Expiry Governance (`IC-07`)**: Quarantine expired lots (`expiry_date < as_of`) immediately. Warehouse custodians cannot self-approve count variances; require `variance_reason` and manager `approved_by`.
6. **No Hardcoded Totals in Sheets (`IC-08`)**: Excel/Sheets valuation and movement summary rows must use dynamic formulas (`SUM`/`SUMIFS`/`SUMPRODUCT`) plus a zero-check cell tying total valuation to GL `Inventory` (`1210`).

## Work loop

- **First**, `inv memory show --dir <project> --json` (shared `.bizcraft.json`): load `currency`, `inventory_method`, `accounting_standard`, and standing rules; persist new policies with `inv memory set` / `add`.
- **Environment check**: run `inv doctor --dir <project> --json` before auditing or generating `.csv`/`.xlsx` deliverables.
- **Direct question vs. build**: answer single valuation/EOQ/ROP questions directly (verifying via `inv calc fifo|wavg|eoq|rop|turnover`). Start valuation models, replenishment studies, or WMS/ERP designs with **`SPEC.md`** ([references/spec.md](references/spec.md)) and bootstrap sheets from `assets/presets/` (`stock-valuation-template.csv`, `cycle-count-template.csv`).
- **Verify before replying**: run `inv check <file> --json` (`0` errors required) and verify GL `1210` & `COGS` cutoff tie-outs ([references/review.md](references/review.md)), ending reports/studies with a **`REVIEW.md`** audit block.

## What to read

| The request | Read |
| --- | --- |
| Specify an inventory valuation, replenishment study, or WMS design before building | `references/spec.md` |
| Final self-audit, GL `1210` tie-out, Incoterms cutoff, and `COGS` parity | `references/review.md` |
| Supervise, design, or audit Excel / Google Sheets stock cards & count sheets | `references/sheets-audit.md` |
| Landed cost (`IAS 2`), `FIFO`/`Weighted Avg` vs `FEFO`, stock states, cycle counts | `references/warehouse-and-stock-control.md` |
| Reorder Point (`ROP`), Safety Stock, `EOQ` math, and `ABC-XYZ` policy matrix | `references/replenishment-eoq-and-abc.md` |
| Prepare, read, or operate with inventory reports (`Valuation`, `Aging`, `GMROI`, `IRA`) | `references/inventory-reports-and-kpis.md` |
| Design or refactor an Inventory/WMS software model, UoM conversions, & Accounting ACL | `references/conceptual-inventory-modeling.md` |
