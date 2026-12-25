# Managerial & Cost Accounting Reference

Core managerial accounting rules, formulas, and decision models extracted from *Managerial Accounting (16th ed.)*.

---

## 1. Cost Classifications & Behavior

### Manufacturing vs. Nonmanufacturing (Product vs. Period)
- **Product (Inventoriable) Costs**: Direct Materials (DM) + Direct Labor (DL) + Manufacturing Overhead (MOH). Capitalized in `Inventory` until sold, then expensed as `COGS`.
  - **Prime Cost** = $\text{DM} + \text{DL}$
  - **Conversion Cost** = $\text{DL} + \text{MOH}$
- **Period Costs**: Selling & Administrative expenses; expensed on the Income Statement in the period incurred.

### Cost Behavior (Within the Relevant Range)
- **Variable Cost**: Constant per unit; total varies directly with activity.
- **Fixed Cost**: Constant in total; per-unit cost decreases as activity increases.
- **Mixed Cost**: $Y = a + bX$ ($a$ = total fixed cost, $b$ = variable cost per unit, $X$ = activity).

### Decision-Making Classifications
- **Differential (Incremental) Cost/Revenue**: Future costs/revenues that differ between alternatives (**Always relevant**).
- **Opportunity Cost**: Potential benefit given up when one alternative is chosen over another (**Relevant**).
- **Sunk Cost**: Cost already incurred that cannot be changed by any present or future decision (**Never relevant**).

---

## 2. Costing Systems & Income Formats

### Job-Order & Overhead Application
- **Predetermined Overhead Rate (POHR)**:
  $$\text{POHR} = \frac{\text{Estimated Total Manufacturing Overhead}}{\text{Estimated Total Allocation Base}}$$
- **Applied MOH** = $\text{POHR} \times \text{Actual Allocation Base}$.
- **Underapplied / Overapplied Overhead**: Difference between Actual MOH and Applied MOH; closed to `COGS` (or prorated among WIP, Finished Goods, and COGS).

### Schedule of Cost of Goods Manufactured (COGM)
$$\text{Total Manufacturing Costs} = \text{DM Used} + \text{DL} + \text{Applied MOH}$$
$$\text{COGM} = \text{Beginning WIP} + \text{Total Manufacturing Costs} - \text{Ending WIP}$$
$$\text{COGS} = \text{Beginning Finished Goods} + \text{COGM} - \text{Ending Finished Goods}$$

### Process Costing
- **Equivalent Units of Production (EUP)**:
  - *Weighted-Average*: $\text{EUP} = \text{Units Transferred Out} + (\text{Ending WIP Units} \times \%\text{ Completion})$

### Variable Costing vs. Absorption Costing
- **Absorption Costing** (Required for GAAP/IFRS external reporting): Includes **Fixed MOH** in unit product cost.
- **Variable Costing** (Internal management): Includes only variable manufacturing costs in unit product cost; **Fixed MOH** is expensed in full as a period cost.
- **Income Rule**:
  - $\text{Production} = \text{Sales}$ → Absorption NOI = Variable NOI
  - $\text{Production} > \text{Sales}$ → Absorption NOI > Variable NOI (Fixed MOH deferred in inventory)
  - $\text{Production} < \text{Sales}$ → Absorption NOI < Variable NOI (Prior Fixed MOH released from inventory)

### Activity-Based Costing (ABC)
Assigns overhead to multiple **Activity Cost Pools** using cause-and-effect **Activity Drivers** (e.g., setups, machine hours, orders), rather than a single plantwide volume rate.

---

## 3. Cost-Volume-Profit (CVP) Analysis

### Contribution Margin (CM)
$$\text{CM} = \text{Sales} - \text{Variable Expenses}$$
$$\text{CM Ratio} = \frac{\text{CM}}{\text{Sales}}, \qquad \text{Unit CM} = \text{Selling Price} - \text{Variable Expense per Unit}$$

### Break-Even, Target Profit & Risk
- **Break-Even Units**: $\frac{\text{Fixed Expenses}}{\text{Unit CM}}$
- **Break-Even Sales Dollars**: $\frac{\text{Fixed Expenses}}{\text{CM Ratio}}$
- **Target Profit Units**: $\frac{\text{Fixed Expenses} + \text{Target Profit}}{\text{Unit CM}}$
- **Margin of Safety**: $\text{Actual/Budgeted Sales} - \text{Break-Even Sales}$
- **Degree of Operating Leverage (DOL)**: $\frac{\text{Contribution Margin}}{\text{Net Operating Income}}$
  - $\% \Delta \text{NOI} \approx \text{DOL} \times \% \Delta \text{Sales}$

---

## 4. Flexible Budgets & Standard Cost Variances

### Budget Variance Decomposition
- **Activity Variance** = $\text{Flexible Budget} - \text{Planning (Static) Budget}$ (due purely to volume difference).
- **Revenue / Spending Variance** = $\text{Actual Results} - \text{Flexible Budget}$ (due to price/cost efficiency at actual volume).

### Standard Cost Variances
Let $AQ$ = Actual Quantity, $SQ$ = Standard Quantity allowed for actual output, $AP$ = Actual Price, $SP$ = Standard Price, $AH$ = Actual Hours, $SH$ = Standard Hours allowed, $AR$ = Actual Rate, $SR$ = Standard Rate.

| Variance | Formula | Meaning |
| :--- | :--- | :--- |
| **Materials Price Variance** | $AQ_{\text{purchased}} \times (AP - SP)$ | Difference in price paid per unit of material |
| **Materials Quantity Variance** | $SP \times (AQ_{\text{used}} - SQ)$ | Excess/saved material usage vs. standard |
| **Labor Rate Variance** | $AH \times (AR - SR)$ | Difference in hourly wage rate paid |
| **Labor Efficiency Variance** | $SR \times (AH - SH)$ | Excess/saved labor hours vs. standard |
| **Variable OH Rate Variance** | $AH \times (AR - SR)$ | Spending difference on variable overhead |
| **Variable OH Efficiency Variance** | $SR \times (AH - SH)$ | Overhead impact of labor/machine hour efficiency |

*(Positive result = Unfavorable `U`; Negative result = Favorable `F`.)*

---

## 5. Decentralized Performance & Transfer Pricing

- **Return on Investment (ROI)**:
  $$\text{ROI} = \frac{\text{Net Operating Income}}{\text{Average Operating Assets}} = \text{Margin} \times \text{Turnover}$$
- **Residual Income (RI)**:
  $$\text{RI} = \text{Net Operating Income} - (\text{Average Operating Assets} \times \text{Minimum Required Rate of Return})$$
  *(Solves ROI's underinvestment bias.)*
- **Balanced Scorecard**: Links strategy across 4 perspectives: *Financial*, *Customer*, *Internal Business Processes*, and *Learning & Growth*.
- **Transfer Pricing Range**:
  $$\text{Seller's Floor} = \text{Variable Cost} + \text{Lost CM per Unit} \le \text{Transfer Price} \le \text{Outside Purchase Price}$$

---

## 6. Relevant Costing & Capital Budgeting

### Short-Term Differential Decisions
- **Add / Drop Segment**: Drop only if $\text{Avoidable Fixed Costs} > \text{Lost Contribution Margin}$.
- **Make or Buy**: Compare external purchase price against **avoidable** internal costs + opportunity cost of freed capacity.
- **Special Order**: Accept if $\text{Incremental Revenue} > \text{Incremental Variable + Incremental Fixed Costs}$ (assuming idle capacity).
- **Constrained Resource**: Rank products by **Contribution Margin per Unit of the Constrained Resource** ($\frac{\text{Unit CM}}{\text{Resource Units Required}}$).
- **Sell or Process Further**: Process further only if $\text{Incremental Revenue from Further Processing} > \text{Incremental Processing Cost}$ (joint costs are sunk).

### Capital Budgeting (Long-Term Investments)
- **Payback Period**: $\frac{\text{Investment Required}}{\text{Annual Net Cash Inflow}}$ *(ignores time value of money & cash flows after payback)*.
- **Net Present Value (NPV)**:
  $$\text{NPV} = \text{PV of Future Net Cash Inflows} - \text{Initial Investment}$$
  *(Accept if $\text{NPV} \ge 0$ at the required discount rate / cost of capital.)*
- **Internal Rate of Return (IRR)**: Discount rate where $\text{NPV} = 0$ *(Accept if $\text{IRR} \ge \text{Minimum Required Rate of Return}$)*.
