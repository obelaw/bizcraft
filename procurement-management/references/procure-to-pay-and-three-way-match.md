# Procure-to-Pay (P2P) Lifecycle & Three-Way Match Control

Internal controls (COSO) and accounting handoffs from requisition to vendor disbursement.

---

## 1. The 7-Step Procure-to-Pay (P2P) Cycle

1. **Purchase Requisition (`PR`)**: Triggered by Inventory `ROP` or department budget need. Specifies item/spec, quantity, and required date.
2. **Sourcing / `RFQ`**: Obtain competitive bids (e.g., $\ge 3$ quotes above threshold) evaluated on **Total Cost of Ownership (TCO)**, lead time, and quality.
3. **Purchase Order (`PO`)**: Binding commercial contract authorized per the **Delegation of Authority (`DoA`)** matrix (`requested_by != approved_by`).
4. **Goods Receipt Note (`GRN`) / Service Entry Sheet (`SES`)**: Warehouse/receiver performs **blind count & quality check** against PO (without seeing vendor invoice prices).
5. **Vendor Invoice Ingestion & 3-Way Match**: AP/Procurement matches **PO + GRN + Vendor Bill**:
   - $\text{Invoiced Qty} \le \text{GRN Accepted Qty} \le \text{PO Qty (within tolerance)}$
   - $\text{Invoice Unit Price} \le \text{PO Unit Price (within tolerance)}$
6. **Accounting Accrual & Tax Booking**: Book Inventory/Expense, Recoverable Input VAT, WHT Payable, and Net Accounts Payable.
7. **Payment Run**: Disburse to verified vendor bank account (`IBAN` changes require out-of-band dual verification to prevent BEC invoice fraud).

---

## 2. GRN / IR Clearing Accounting Mechanics

In perpetual ERP systems, goods receipt and vendor billing happen on different dates:

| Event | Debit (`DR`) | Credit (`CR`) |
| :--- | :--- | :--- |
| **1. Goods Received (`GRN` at PO Cost)** | `1210 Merchandise Inventory` | `2190 GRN/IR Clearing (Unbilled Receipts)` |
| **2. Matched Vendor Invoice Arrives** | `2190 GRN/IR Clearing` + `1320 Input VAT` | `2010 Accounts Payable` (+ `PPV` / `Inventory` if minor price diff) |
| **3. Vendor Payment (with WHT)** | `2010 Accounts Payable (Gross)` | `1010 Cash/Bank (Net)` + `2320 WHT Payable` |
| **Advance Deposit Before Delivery** | `1340 Vendor Advances (Asset)` | `1010 Cash/Bank` *(cleared against `2010 AP` after GRN + Match)* |

---

## 3. Commitment Integrity, Budget Lock & Compensating Documents

Once a `PurchaseOrder` transitions to **Approved**, it freezes a **Budget Lock** against the originating Cost Center (`CapEx` or `OpEx`) and locks core fields in place:
- **Locked Fields**: `Supplier`, `Item & Purchasing UOM`, `Ordered Quantity`, `Agreed Unit Price`, and `Cost Center` (never overwrite history).
- **Three Compensating Strategies** (never `DELETE` or mutate approved POs/Bills):
  1. **Change Order**: Separate versioned document (`PO #2000-1`) passing through the full DoA approval matrix to amend open unreceived quantities, dates, or terms.
  2. **Debit Note + Return to Vendor (`RTV`)**: Triggered on `QualityRejectionRecorded`, transit damage, or vendor price overcharge—authorizes physical return (`RTV`) and deducts payable balance.
  3. **Credit Note**: Supplier-issued credit memo reducing the amount owed on a matched/disputed `VendorBill`.
