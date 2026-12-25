# Replenishment, EOQ, Safety Stock & ABC-XYZ Classification

Quantitative models for preventing stockouts without trapping excess working capital (`DII` / `CCC`).

---

## 1. Reorder Point (ROP) & Safety Stock

- **Deterministic Reorder Point**:
  $$\text{ROP} = (\text{Average Daily Demand} \times \text{Lead Time in Days}) + \text{Safety Stock}$$
- **Safety Stock (Demand & Lead-Time Variability)**:
  - *Practical Max-Average Rule*: $\text{SS} = (\text{Max Daily Usage} \times \text{Max Lead Time}) - (\text{Avg Daily Usage} \times \text{Avg Lead Time})$
  - *Statistical Rule (Normal Demand, fixed LT)*: $\text{SS} = Z \times \sigma_d \times \sqrt{L}$ *(where $Z = 1.65$ for $95\%$ service level, $2.05$ for $98\%$, $2.33$ for $99\%$).*

---

## 2. Economic Order Quantity (EOQ)

Balances **Ordering/Setup Cost ($S$)** against **Annual Holding Cost per Unit ($H$)**:

$$\text{EOQ} = \sqrt{\frac{2 \times D \times S}{H}}$$

- $D$ = Annual demand (units)
- $S$ = Fixed cost per purchase order or production setup
- $H$ = Annual holding cost per unit (warehousing, insurance, obsolescence, cost of capital = $i \times \text{Unit Cost}$)
- **Total Relevant Annual Cost** = $\left(\frac{D}{\text{EOQ}} \times S\right) + \left(\frac{\text{EOQ}}{2} \times H\right)$ *(at optimal EOQ, annual ordering cost equals annual holding cost)*.

---

## 3. ABC-XYZ Matrix (Prioritizing Control & Cash)

Combine **ABC (Annual Consumption Value = Annual Units $\times$ Unit Cost)** with **XYZ (Demand Volatility)**:

| Class | Value Share | SKU Share | Cycle Count Frequency | Replenishment Policy |
| :--- | :--- | :--- | :--- | :--- |
| **A Items** | ~70–80% of value | ~10–20% of SKUs | Monthly / Weekly | Tight `ROP` + `EOQ`, frequent vendor reviews, low buffer on `AX`, careful forecast on `AZ`. |
| **B Items** | ~15–20% of value | ~20–30% of SKUs | Quarterly | Automated `Min-Max` / `ROP`. |
| **C Items** | ~5–10% of value | ~50–70% of SKUs | Semi-Annual / Annual | Two-bin or bulk periodic orders to minimize ordering admin cost ($S$). |

- **X**: Stable demand (low coefficient of variation) → lean safety stock.
- **Y**: Seasonal / trend demand → seasonal `ROP` profiles.
- **Z**: Erratic / lumpy demand → make-to-order where possible, or higher safety stock only on high-margin critical spares.
