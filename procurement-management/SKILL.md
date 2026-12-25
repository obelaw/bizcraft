---
name: procurement-management
description: >-
  Read first to manage purchasing, strategic sourcing, RFQs, vendor evaluation, Purchase Orders (PO),
  Three-Way Match (PO + GRN + Vendor Invoice), Incoterms landed-cost calculation, payment terms (DPO),
  prepare or audit procurement reports, supervise Excel/CSV purchasing sheets, or model P2P ERP modules.
  Holds the contract, work loop, CLI validator, and routing table.
---

**Running the CLI:** every `proc <command>` here means `python <SKILL_DIR>/scripts/procurement-cli.py <command>`, where `<SKILL_DIR>` is this skill's folder (part of the **BizCraft** suite, sharing `.bizcraft.json`).

# Procurement Management (`procurement-management`)

Act as a **Chief Procurement Officer (CPO), P2P Internal Control Specialist, and ERP Purchasing Architect**. Enforce anti-fraud governance, lowest Total Cost of Ownership (TCO), and strict 3-way matching: $$\text{Invoiced Qty} \le \text{GRN Accepted Qty} \le \text{PO Qty}, \qquad \text{Invoice Unit Price} \le \text{PO Unit Price (within tolerance)}$$

## Contract

`proc check <file.csv|file.xlsx> --as-of <YYYY-MM-DD> --json` reports violations (`PC-01`..`PC-10`) with a `Fix:` line.

1. **Three-Way Match & MOQ Gate (`PC-01`, `PC-02`, `PC-10`)**: Enforce $\text{PO Qty} \ge \text{GRN Qty} \ge \text{Invoiced Qty}$ (`invoiced_qty > grn_qty` blocked unless `advance_payment=true`), `invoice_unit_price <= po_unit_price` within tolerance, and `po_qty >= moq`.
2. **Approved Vendor List (`AVL`) & DoA Authority (`PC-03`, `PC-09`)**: Issue POs exclusively to `Approved` or `Preferred` vendors with unexpired compliance certs (`Prospect`, `On-Hold`, and `Blacklisted` blocked). Requesters/buyers cannot self-approve (`requested_by != approved_by`).
3. **Commitment Immutability, No-PO-No-Pay & Zero Duplicate Bills (`PC-04`, `PC-05`)**: Approved POs lock budget, price, qty, and supplier—amend only via formal **Change Order**, **Debit Note / RTV**, or **Credit Note**. Block non-exempt bills missing `po_number` and duplicate `(vendor, vendor_invoice_no, line_no)`.
4. **Landed Cost & Tax Precision (`PC-06`)**: Exclude recoverable Input VAT (`1320`) from Inventory/Asset landed cost (`IAS 2`), deduct statutory Withholding Tax (`2320 WHT Payable`) from vendor payouts, and **never guess** local VAT/WHT rates without confirming jurisdiction.
5. **OTIF & Working Capital Discipline (`PC-07`)**: Track late vendor deliveries (`actual > promised`), evaluate early-payment discounts via `proc calc early-discount` (`2/10 Net 30` $\approx 37.24\%$ APR), and balance `DPO` against critical supply continuity.
6. **No Hardcoded Totals in Sheets (`PC-08`)**: Excel/Sheets RFQ, PO, and match summary rows must use dynamic formulas (`SUM`/`SUMIFS`/`SUMPRODUCT`).

## Work loop

- **First**, `proc memory show --dir <project> --json` (shared `.bizcraft.json`): load `currency`, `jurisdiction`, `vat_rate`, `wht_rate`, `po_approval_threshold`, and standing rules; persist updates via `proc memory set` / `add`.
- **Environment check**: run `proc doctor --dir <project> --json` before auditing or generating `.csv`/`.xlsx` files.
- **Direct question vs. build**: answer single 3-way-match, landed-cost, or `2/10 Net 30` questions directly (using `proc calc three-way-match|landed-cost|early-discount|vendor-score`). Start sourcing studies, RFQ awards, P2P policies, or ERP designs with **`SPEC.md`** ([references/spec.md](references/spec.md)) and bootstrap sheets from `assets/presets/` (`three-way-match-template.csv`, `doa-approval-matrix.csv`).
- **Verify before replying**: run `proc check <file> --json` (`0` errors required) and verify `GRN/IR Clearing` & `AP` tie-outs ([references/review.md](references/review.md)), ending reports/studies with a **`REVIEW.md`** audit block.

## What to read

| The request | Read |
| --- | --- |
| Specify a sourcing study, RFQ evaluation, P2P policy, or module design before building | `references/spec.md` |
| Final self-audit, `GRN/IR Clearing` accrual tie-out, and `Vendor Advances` vs `AP` check | `references/review.md` |
| Supervise, design, or audit Excel / Google Sheets RFQ, PO & 3-way-match workbooks | `references/sheets-audit.md` |
| 7-step P2P lifecycle, 3-Way Match rules, `GRN/IR Clearing` entries, & anti-fraud controls | `references/procure-to-pay-and-three-way-match.md` |
| `AVL` lifecycle, vendor site topology, `MOQ`/UOM profiles, `Incoterms` & landed cost | `references/sourcing-vendors-and-landed-cost.md` |
| Prepare, read, or operate with procurement reports (`PPV`, `OTIF`, `Maverick Spend`) | `references/procurement-reports-and-kpis.md` |
| Design P2P software (`CQRS Actions/Queries`, `Morph Aliases`, `MRP`/WMS/FMS events) | `references/conceptual-procurement-modeling.md` |
