# Strategic Sourcing, Vendor Topology, Incoterms & Landed Cost

Commercial frameworks for vendor hierarchy, Approved Vendor List (`AVL`) governance, item purchasing profiles, import landed-cost allocation, and payment-term optimization.

---

## 0. Vendor Topology, AVL Lifecycle & Item Purchasing Profiles

### Multi-Site Vendor Hierarchy
`Vendor Organization` (legal entity + Tax ID) $\to$ `Vendor Site / Branch` (factory/depot) $\to$ `Vendor Contact` $\to$ `Currency, Incoterm & Payment-Term Profile`.

### Approved Vendor List (`AVL`) Status Rules (`PC-09`)
- **`Prospect`** (under evaluation), **`On-Hold`** (quality/expired certification block), and **`Blacklisted`** (permanently disqualified) **cannot** receive Purchase Orders.
- Only **`Approved`** and **`Preferred`** suppliers with valid compliance certifications are eligible for PO commitments.

### Item Purchasing Profile (`PC-10`)
Each supplier-item pair defines: `Supplier Part Number`, **`MOQ` (Minimum Order Quantity)**, `Packaging Unit`, **`Purchasing UOM`** + **`UOM Conversion Factor`** (converting Purchasing UOM e.g. `Pallet = 48 Units` into Inventory Base UOM), `Volume Price Break Matrix`, and `Lead-Time Matrix`.

---

## 1. Incoterms & Title / Risk Transfer Cutoff

| Incoterm | Freight & Insurance Paid By | Risk / Title Transfers to Buyer At | Period-End Inventory Cutoff Rule |
| :--- | :--- | :--- | :--- |
| **EXW (Ex Works)** | Buyer | Seller's factory/warehouse | Book as Buyer's `Inventory In-Transit` upon pickup. |
| **FOB (Free on Board)** | Buyer (main ocean/air) | Loaded on vessel at port of shipment | Book as Buyer's `Inventory In-Transit` once on board. |
| **CIF (Cost, Insurance, Freight)** | Seller (to destination port) | Loaded on vessel at port of shipment | Buyer bears transit risk; verify contract title clause. |
| **DDP (Delivered Duty Paid)** | Seller (including customs) | Buyer's named destination | Seller owns goods in transit; book only upon `GRN` receipt. |

---

## 2. Multi-SKU Landed Cost Allocation (`IAS 2`)

When one shipment invoice covers multiple SKUs, allocate shared landed costs **proportionally** (never dump all freight onto one SKU):
- **Freight / Handling**: Allocate by **Weight (`kg`)** or **Volume (`CBM`)** (or FOB value if homogeneous).
- **Customs Duty**: Apply exact **HS Code tariff %** per SKU.
- **Marine Insurance**: Allocate by **FOB Value** share.
- Use `acct calc penny-alloc` (in `accounting-management`) so allocated landed costs sum back to the exact freight/customs bill down to `0.00`.

---

## 3. Payment Terms (`DPO`) vs. Early-Payment Discounts

Evaluate vendor terms like `2/10 Net 30` (2% discount if paid in 10 days, else full amount in 30 days):
$$\text{Implied Annualized Return} = \left(\frac{d}{1 - d}\right) \times \left(\frac{365}{\text{Net Days} - \text{Discount Days}}\right)$$
- For `2/10 Net 30`: $\frac{0.02}{0.98} \times \frac{365}{20} = \mathbf{37.24\%}$ risk-free annualized return!
- **Rule**: Always take early-payment discounts when Implied APR $>$ company's borrowing rate / cost of capital (provided liquidity permits); otherwise pay on the exact Net due date (never early without discount, never late without negotiation).
