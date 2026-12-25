---
name: bizcraft
description: >-
  Umbrella entry point and orchestrator for the BizCraft Business Operations Skill Suite
  (Accounting, Sales, CRM, Inventory, Procurement, HR & ERP Modeling). Read first when a request
  spans multiple business departments, sets company-wide profile/policies, builds a full business
  or feasibility study, or authors/validates skills inside the BizCraft suite.
---

**Running the CLI:** every `biz <command>` here means `python <SKILL_DIR>/scripts/bizcraft-cli.py <command>`, where `<SKILL_DIR>` is this skill's folder.

# BizCraft (`bizcraft`)

**BizCraft** is an agent-native business operations suite where departments share one company profile (`.bizcraft.json`), strict domain contracts, deterministic CLI validators, and clean cross-department handoffs (`CRM → Sales → Inventory/Ops → Accounting`).

## Suite Contract

1. **Single Source of Company Context**: Every domain skill reads `.bizcraft.json` (`biz memory show --dir <project> --json`) for `currency`, `jurisdiction`, `accounting_standard`, `vat_rate`, `sales_model`, and `standing_rules`—never ask the user twice across skills, and never guess local tax laws.
2. **Department Boundary Integrity**: Sales `Bookings` $\ne$ `Billings` $\ne$ Accounting `Revenue` (`IFRS 15`); CRM leads map to one canonical `Party / Customer`; vendor payouts require `3-Way Match` (`PO + GRN + Invoice`). Never let operational modules mutate General Ledger history directly ([references/cross-domain-handoffs.md](references/cross-domain-handoffs.md)).
3. **Closed-Loop Delivery**: Multi-department studies, business plans, spreadsheets, and ERP designs start with explicit numeric assumptions (`SPEC.md`), run domain CLI checks (`--json` with `0` errors), and verify cross-department tie-outs before replying (`REVIEW.md`).
4. **HyperFrames-Grade Skill Bar**: Every new skill added to BizCraft (`crm-management`, `inventory-management`, etc.) must pass `biz suite-check --json` ([references/skill-standard.md](references/skill-standard.md)).

## Work loop

- **First**, `biz memory show --dir <project> --json` (and `biz doctor --dir <project> --json` on first turn). Persist any standing business facts or rules the user states (`biz memory set <key> <val>` / `biz memory add "<rule>"`).
- **Route to domain skill(s)**: load the specialized skill(s) from the table below. When a task crosses departments (e.g., *"Sales discount impact on Gross Margin & Cash Conversion Cycle"*), read [references/cross-domain-handoffs.md](references/cross-domain-handoffs.md) alongside both domain skills so numbers tie out end-to-end.
- **Authoring / updating a BizCraft skill**: follow [references/skill-standard.md](references/skill-standard.md), then run `biz suite-check --json` and ensure `error_count == 0`.

## Which skill or reference to read

| The request | Read |
| --- | --- |
| Financial accounting, reports, journal entries, Excel sheet audit, cost/CVP/NPV, tax/FX | `../accounting-management/SKILL.md` |
| Sales pipeline, forecasting, pricing/margins, discount governance, commissions, GTM | `../sales-management/SKILL.md` |
| Inventory valuation (`IAS 2`), warehouse control, `EOQ`/`ROP`/`ABC`, cycle counts, stock sheets | `../inventory-management/SKILL.md` |
| Purchasing, RFQs, vendor scoring, PO governance, 3-Way Match (`PO+GRN+Bill`), landed cost | `../procurement-management/SKILL.md` |
| Cross-department workflows (`CRM ↔ Sales ↔ Inventory ↔ Procurement ↔ HR ↔ Accounting`) | `references/cross-domain-handoffs.md` |
| Authoring, upgrading, or linting a skill in the BizCraft monorepo (`crm-management`, etc.) | `references/skill-standard.md` |
