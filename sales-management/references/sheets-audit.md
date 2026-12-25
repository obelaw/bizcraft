# Supervising & Auditing Sales Spreadsheets & CRM Exports

Playbook for designing, supervising, and auditing Excel / Google Sheets pipeline trackers, quote calculators, and commission sheets.

---

## 1. Mandatory Sales Workbook Structure

1. **Separate Raw Pipeline Log from Summary Dashboards**:
   - `Pipeline_Log` (One row per distinct opportunity: `deal_id`, `customer`, `deal_name`, `stage`, `probability`, `forecast_category`, `list_price`, `discount_pct`, `amount`, `unit_cost`, `close_date`, `next_step`, `approved_by`, `rep`).
   - `Price_Matrix` (Read-only `SKU`, `list_price`, `unit_cost`, `min_margin_pct`, `max_rep_discount_pct`).
   - `Forecast_Summary` & `Rep_Attainment` (100% formula-driven via `SUMIFS` / `SUMPRODUCT` — zero hardcoded numbers, enforced by `SC-08`).
2. **Mandatory Formula Columns (Never Manual)**:
   - `Net Amount` = `=ROUND(List_Price * (1 - Discount_Pct), 2)`
   - `Weighted Amount` = `=ROUND(Net_Amount * Probability, 2)`
   - `Gross Margin %` = `=IF(Net_Amount>0, (Net_Amount - Cost)/Net_Amount, 0)`

---

## 2. Red Flags When Reviewing Rep & Analyst Sheets

| Red Flag | Rule Code | Remediation |
| :--- | :--- | :--- |
| Past-due `close_date` on open deals | `SC-03` | Re-qualify with buyer or mark `Closed Lost` — zombie deals distort coverage. |
| Discovery/SQL deal inside `Commit` | `SC-02` | Downgrade to `Pipeline` until Economic Buyer and legal/procurement are engaged. |
| Discount `> cap` or Margin `< floor` with blank `approved_by` | `SC-05` | Block quote issuance until manager/finance signs off with a documented give-get. |
| Duplicate `(customer, deal_name)` rows | `SC-04` | Deduplicate CRM export before computing coverage or velocity. |
| Hardcoded cell inside Forecast/Total row | `SC-08` | Replace with `SUMIFS` / `SUMPRODUCT`. |
