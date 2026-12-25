# Supervising & Auditing Inventory Spreadsheets (Excel / Google Sheets / CSV)

Playbook for designing, supervising, and auditing warehouse stock cards, valuation schedules, and physical count workbooks.

---

## 1. Mandatory Workbook Architecture

1. **Separate Master, Movements, and Snapshot Tabs**:
   - `Item_Master`: `sku`, `item_name`, `uom`, `category`, `abc_class`, `lead_time_days`, `safety_stock`, `reorder_point`.
   - `Stock_Movements` (Append-only ledger): `tx_id`, `date`, `tx_type` (`GRN`, `ISSUE`, `TRANSFER_OUT`, `TRANSFER_IN`, `ADJUSTMENT`), `sku`, `warehouse`, `lot_number`, `in_qty`, `out_qty`, `unit_cost`, `doc_ref`, `approved_by`.
   - `Stock_Valuation` (100% formula-driven): computes `Opening`, `In`, `Out`, `On_Hand`, `Reserved`, `Available`, `Unit_Cost`, `Total_Value`, and `GL_Tie_Out_Check`.
2. **Mandatory Formula & Control Cells (`IC-02`, `IC-03`, `IC-08`)**:
   - `On_Hand` = `=Opening_Qty + SUMIFS(In) - SUMIFS(Out)`
   - `Available` = `=On_Hand - Reserved`
   - `Total_Value` = `=ROUND(On_Hand * Unit_Cost, 2)`
   - `GL_Check` = `=ROUND(SUM(Total_Value) - GL_Inventory_Balance, 2)` → must equal `0.00`.

---

## 2. Classic Warehouse Sheet Red Flags

| Red Flag | Rule Code | Root Cause & Fix |
| :--- | :--- | :--- |
| Negative `on_hand` or `available` | `IC-01` | Sales/issues posted before `GRN`, wrong warehouse code, or UoM conversion bug (e.g., `Box` received as `1` instead of `12` pieces). |
| `Opening + In - Out != Closing` | `IC-02` | Manual overwrite on `On_Hand` cell or filtered/deleted movement rows. |
| `Unit_Cost > NRV` without write-down | `IC-04` | Overstated Balance Sheet asset (IAS 2 violation); book obsolescence allowance. |
| Duplicate `SKU` in same warehouse | `IC-05` | Split naming/casing (`SKU-01` vs `sku-01`); normalize master codes. |
| Count variance posted without `variance_reason` / `approved_by` | `IC-07` | Weak internal control (theft/shrinkage risk); enforce segregation of duties between counter and approver. |
