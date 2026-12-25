# Procurement & Sourcing Specification Gate (`SPEC.md`)

Before building any procurement policy, RFQ bid evaluation, landed-cost study, vendor scorecard, or P2P (Procure-to-Pay) ERP module, write a concise **`SPEC.md`** locking every assumption into an explicit rule or number.

---

## Mandatory `SPEC.md` Template

```markdown
# Procurement Spec: <Title>

## 1. Purchasing & Tax Context
- Functional Currency & Import FX Rule: <ISO Currency; spot rate on GRN/customs date>
- Tax Jurisdiction (Input VAT & WHT): <Confirmed country + Recoverable VAT % + Vendor WHT %, or "Unconfirmed — ask first">
- Incoterms & Title Transfer Point: <EXW | FOB | CIF | DDP>

## 2. Procure-to-Pay (P2P) Governance & Tolerances
- Delegation of Authority (DoA) Tiers: <e.g., <$1k Buyer, $1k–$10k Dept Head, >$10k CFO/CEO>
- No-PO-No-Pay Policy: <Enforced; list explicit exemptions e.g., utilities, statutory taxes, rent>
- 3-Way Match Tolerances: <Qty over-delivery tolerance % (default 0%), Unit price tolerance % (default 1%)>
- Payment Terms Target (`DPO`): <e.g., Net 30 / Net 45, early-discount hurdle APR %>

## 3. Banned Defaults (Never Guess)
- Do NOT approve vendor payment where `Invoiced_Qty > GRN_Received_Qty` (unless booked as `Vendor Advance`).
- Do NOT allow requester/buyer self-approval (`requested_by == approved_by`).
- Do NOT mix recoverable Input VAT into Inventory/Asset landed cost.
- Do NOT guess statutory Withholding Tax (`WHT`) rates without confirming jurisdiction.
- Do NOT hardcode totals in `.xlsx` RFQ, PO, or 3-way-match sheets.
```
