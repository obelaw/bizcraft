# Supervising & Auditing Procurement Spreadsheets (RFQ, PO & 3-Way Match)

Playbook for designing, supervising, and auditing Excel / Google Sheets purchasing trackers, RFQ bid comparisons, and landed-cost sheets.

---

## 1. Mandatory Workbook Architecture

1. **Separate Master, Transaction, and Match Tabs**:
   - `Vendor_Master`: `vendor_id`, `vendor_name`, `tax_id`, `wht_rate`, `payment_terms`, `bank_iban`, `approved_status`, `tier`.
   - `P2P_Match_Log`: `po_number`, `line_no`, `vendor`, `sku`, `po_qty`, `po_unit_price`, `grn_qty`, `vendor_invoice_no`, `invoiced_qty`, `invoice_unit_price`, `invoice_net_amount`, `wht_rate`, `wht_amount`, `requested_by`, `approved_by`.
   - `RFQ_Comparison` & `Landed_Cost_Calc` (100% formula-driven; zero hardcoded totals enforced by `PC-08`).
2. **Mandatory Formula Columns**:
   - `Qty_Variance` = `=Invoiced_Qty - GRN_Qty` *(flag if `> 0`)*
   - `Price_Variance_Pct` = `=IF(PO_Price>0, (Invoice_Price - PO_Price)/PO_Price, 0)`
   - `Match_Status` = `=IF(AND(Invoiced_Qty<=GRN_Qty, GRN_Qty<=PO_Qty, Price_Variance_Pct<=Tolerance), "MATCHED", "HOLD")`
   - `Net_Cash_Payout` = `=ROUND(Invoice_Net_Amount + Recoverable_VAT - WHT_Amount, 2)`

---

## 2. Fraud & Error Red Flags in Purchasing Sheets

| Red Flag | Rule Code | Risk & Remediation |
| :--- | :--- | :--- |
| `Invoiced_Qty > GRN_Qty` | `PC-01` | Paying for phantom/undelivered goods; freeze payment until `GRN` is verified. |
| `Invoice_Price > PO_Price` | `PC-02` | Vendor price creep; demand credit note or reject bill. |
| `requested_by == approved_by` or split POs just under limit (e.g., two `$4,900` POs same day to bypass `$5,000` limit) | `PC-03` | Kickback / procurement fraud risk; enforce independent DoA sign-off and audit split orders. |
| Invoice without `po_number` | `PC-04` | Maverick spend bypassing negotiated rates and budget control. |
| Duplicate `(vendor, invoice_no)` | `PC-05` | Double payment leakage; enforce unique composite check before payment run. |
