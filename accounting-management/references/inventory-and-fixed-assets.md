# Inventory Valuation & Fixed Assets (Depreciation)

Standard GAAP/IFRS rules extracted from *Accounting Principles (10th ed.)* (Chapters 5, 6, and 10).

---

## 1. Inventory Systems & Cost of Goods Sold (COGS)

### Perpetual vs. Periodic
- **Perpetual System**: Updates `Inventory` and `COGS` continuously on every purchase and sale. Best suited for real-time inventory tracking.
- **Periodic System**: Accumulates purchases in a temporary `Purchases` account and computes COGS at period end via physical count:
  $$\text{COGS} = \text{Beginning Inventory} + \text{Net Purchases} - \text{Ending Inventory}$$

### Cost Flow Assumptions
| Method | Rule | IFRS Status | Notes |
| :--- | :--- | :--- | :--- |
| **Specific Identification** | Tracks exact historical cost of each physical unit | Allowed | Used for serialized, high-value, non-interchangeable items. |
| **FIFO (First-In, First-Out)** | Earliest costs go to COGS; latest costs remain in Ending Inventory | Allowed | Matches typical physical flow; approximates current replacement cost on Balance Sheet. |
| **Weighted-Average Cost** | Allocates cost using moving/weighted average unit cost: $\frac{\text{Cost of Goods Available}}{\text{Units Available}}$ | Allowed | Smooths price fluctuations. |
| **LIFO (Last-In, First-Out)** | Latest costs go to COGS; earliest costs remain in Ending Inventory | **Prohibited** | Allowed under US GAAP only. |

### Valuation Guardrail
- **Lower-of-Cost-or-Market / Net Realizable Value (NRV)**: Inventory must be written down when NRV (or market) falls below carrying cost (`DR Loss / COGS`, `CR Inventory` or `Inventory Allowance`).

---

## 2. Plant Assets & Depreciation

### Initial Recognition (Cost Principle)
Capitalize **all necessary expenditures** to acquire the asset and ready it for its intended use (purchase price, freight, installation, testing). Exclude routine repairs and maintenance (expensed immediately).

### Depreciation Formulas
Let:
- $C$ = Asset Cost
- $S$ = Estimated Salvage (Residual) Value
- $L$ = Useful Life (years or total activity units)
- $\text{Depreciable Cost} = C - S$

| Method | Formula | Behavior & Use Case |
| :--- | :--- | :--- |
| **Straight-Line** | $\text{Annual Depr.} = \frac{C - S}{L}$ | Equal expense per period; prorate by $\frac{\text{months}}{12}$ for partial first/last years. |
| **Units-of-Activity** | $\text{Unit Rate} = \frac{C - S}{\text{Total Est. Units}}$ <br> $\text{Depr.} = \text{Unit Rate} \times \text{Actual Units}$ | Usage-based (machinery, vehicles, aircraft hours). |
| **Declining-Balance (e.g., Double-Declining)** | $\text{Depr.} = \text{Book Value}_{\text{start}} \times \left(\frac{2}{L}\right)$ | Accelerated expense; **ignores $S$ in the rate**, but **must stop** when Book Value reaches $S$ (never depreciate below Salvage Value). |

### Disposal of Plant Assets
1. Record partial-period depreciation up to the disposal date.
2. Remove original `Cost` and `Accumulated Depreciation` from the books.
3. Compute Gain or Loss:
   $$\text{Book Value} = \text{Cost} - \text{Accumulated Depreciation}$$
   $$\text{Gain / (Loss)} = \text{Proceeds} - \text{Book Value}$$
   - If Proceeds > Book Value → `CR Gain on Disposal`
   - If Proceeds < Book Value → `DR Loss on Disposal`

### Intangible Assets
- **Finite Useful Life** (patents, copyrights, software): Amortize systematically (typically straight-line) over shorter of legal or useful life.
- **Indefinite Useful Life** (goodwill, indefinite trademarks): Do **not** amortize; test annually for **impairment**.
