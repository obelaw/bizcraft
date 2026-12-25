# Sales Pipeline, Forecasting & Capacity Planning

Operational rules for managing the sales funnel, qualifying deals, forecasting revenue accurately, and planning team capacity.

---

## 1. Standard Pipeline Stages & Exit Criteria

Stages must be defined by **verifiable buyer actions**, not rep feelings:

| Stage | Typical Prob. | Mandatory Exit Criteria |
| :--- | :--- | :--- |
| **1. Lead / Prospect** | 0% | Contact/account matches Ideal Customer Profile (ICP). |
| **2. Qualified (SQL / Discovery)** | 10–20% | Pain/need confirmed; budget range and timeline discussed with a relevant stakeholder. |
| **3. Solution / Demo** | 30–40% | Decision criteria mapped; solution fit confirmed with technical/operational stakeholders. |
| **4. Proposal / Quote** | 50–60% | Formal quote/proposal delivered and reviewed with the **Economic Buyer**. |
| **5. Negotiation / Legal** | 75–90% | Verbal selection confirmed; contract redlines, payment terms, and security/procurement active. |
| **6. Closed Won / Lost** | 100% / 0% | Signed order/contract received (Won) or explicit loss reason logged (Lost). |

---

## 2. Qualification Frameworks

- **BANT** (Transactional / SMB): **B**udget, **A**uthority, **N**eed, **T**imeline.
- **MEDDPICC** (Enterprise / Complex): **M**etrics, **E**conomic Buyer, **D**ecision Criteria, **D**ecision Process, **P**aper Process, **I**dentify Pain, **C**hampion, **C**ompetition.

---

## 3. Forecasting Methodology

### Forecast Categories (Separate from Stage Probability)
- **Closed Won**: Signed contracts/orders already booked in the period.
- **Commit**: High-certainty deals closing this period with confirmed paper process and Economic Buyer sign-off.
- **Best Case**: Solid deals that can close this period if no unexpected procurement/legal delays occur.
- **Pipeline / Upside**: Early-to-mid stage deals in the period; included in weighted pipeline, **not** Commit.

### Forecast Formula
$$\text{Weighted Forecast} = \sum (\text{Deal Amount}_i \times \text{Stage Probability}_i)$$
Compare **Commit + Closed Won** against **Weighted Pipeline** and historical **Win Rate** to catch sandbagging (hiding deals) or happy-ears (over-optimism).

---

## 4. Quota & Rep Capacity Planning

- **Quota-to-OTE Ratio**: Healthy SaaS/B2B benchmark is typically $4\times$–$6\times$ On-Target Earnings (OTE), adjusted for margin and deal complexity.
- **Ramp Time**: New reps rarely produce at 100% in Month 1; model ramp capacity (e.g., 0% M1, 25% M2, 50% M3, 100% M4+) before setting team revenue targets.
- **Over-Assignment Buffer**: Total rep quotas are typically set $10\%$–$20\%$ above the company's top-line revenue target to absorb normal rep attrition and ramp variance.
