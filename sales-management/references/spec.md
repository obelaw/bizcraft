# Sales & Go-To-Market Specification Gate (`SPEC.md`)

Before building any sales forecast, quota/capacity plan, pricing & discount matrix, Go-To-Market (GTM) study, or CRM/Sales module design, write a concise **`SPEC.md`** locking every assumption into an explicit number or rule.

---

## Mandatory `SPEC.md` Template

```markdown
# Sales Spec: <Title>

## 1. Commercial & Market Context
- Sales Motion: <B2B Enterprise | SMB | SaaS | Retail / Distribution | Services>
- Currency & Tax Rule: <ISO Currency (net of VAT/Sales Tax)>
- Planning Window / As-Of Date: <YYYY-MM-DD to YYYY-MM-DD>

## 2. Pricing, Margin & Discount Guardrails
- Gross Margin Floor: <e.g., 30% minimum>
- Max Rep Discount Without Approval: <e.g., 10% (above requires Manager/Finance + documented give-get)>
- Payment & Credit Policy: <e.g., Net 30 subject to Accounting credit check; >$50k requires 30% advance>

## 3. Funnel & Capacity Assumptions
- Target Revenue / Bookings Quota: <explicit number>
- Assumed Win Rate & Avg Deal Size (ACV): <explicit % and amount>
- Avg Sales Cycle & New-Rep Ramp Schedule: <days + ramp % by month>

## 4. Banned Defaults (Never Guess)
- Do NOT fabricate TAM/SAM/SOM, conversion rates, or churn without labelling as explicit assumptions.
- Do NOT mix pass-through VAT into Bookings, Pipeline, or Commission bases.
- Do NOT put early-stage (<50% probability) deals into `Commit`.
- Do NOT hardcode totals or weighted pipeline in `.xlsx` workbooks.
```
