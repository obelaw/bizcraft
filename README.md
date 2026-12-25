# BizCraft — Agent-Native Business Operations Skill Suite

**BizCraft** (`bizcraft.obelaw.com`) is an open-source, deterministic **Business Operations Skill Suite** by **Obelaw** for AI coding agents (**Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **GitHub Copilot**, and any `SKILL.md`-compatible agent).

Every domain skill combines **compact router instructions (`< 55` lines)**, **IFRS / US GAAP & COSO domain invariants**, **bilingual CSV/Excel presets**, and **zero-dependency Python stdlib CLI validators** that inspect `.csv` and `.xlsx` files directly and emit structured `--json` violations with actionable `Fix:` hints.

---

## Quick Install

Install with [`craft-skills`](https://github.com/komtcho/craft-skills), which locks each skill to an exact commit in `craft-skills.json`:

```bash
npx craft-skills add obelaw/bizcraft/bizcraft
npx craft-skills add obelaw/bizcraft/accounting-management
npx craft-skills add obelaw/bizcraft/sales-management
npx craft-skills add obelaw/bizcraft/inventory-management
npx craft-skills add obelaw/bizcraft/procurement-management
```

Always include the skill folder in the path: `obelaw/bizcraft` alone would install the whole repository as a single skill. Add `-a claude` (or `cursor`, `codex`, ...) to choose the agent, and run `npx craft-skills install` to restore the locked versions after cloning a project.

Or install with `skills`:

```bash
# Install the entire BizCraft suite
npx skills add obelaw/bizcraft

# Or install a single domain skill
npx skills add obelaw/bizcraft --skill accounting-management
```

---

## Included Skills (`v0.3.0`)

| Skill | Entry Point | CLI Validator & Contract | Scope |
| :--- | :--- | :--- | :--- |
| **`bizcraft`** *(Umbrella)* | [`bizcraft/SKILL.md`](./bizcraft/SKILL.md) | `bizcraft-cli.py` (`BC-01..04`) | Shared company profile (`.bizcraft.json`), cross-department ACL handoffs (`CRM → Sales → Inventory ↔ Procurement → Accounting`), and suite linter. |
| **`accounting-management`** | [`accounting-management/SKILL.md`](./accounting-management/SKILL.md) | `accounting-cli.py` (`AC-01..08`) | CPA & Financial Controller workflows (IFRS/GAAP), COA, journal entries, period close, 4-statement articulation, Excel hardcoded-total detection, CVP/NPV, FX/VAT/WHT, Penny Allocation. |
| **`sales-management`** | [`sales-management/SKILL.md`](./sales-management/SKILL.md) | `sales-cli.py` (`SC-01..08`) | Pipeline & `Commit` hygiene (`MEDDPICC`/`BANT`), gross margin vs. markup protection, discount-to-volume impact math, approval matrices, commissions, `LTV:CAC`. |
| **`inventory-management`** | [`inventory-management/SKILL.md`](./inventory-management/SKILL.md) | `inventory-cli.py` (`IC-01..08`) | Perpetual stock rollforwards & reservations, `IAS 2` `FIFO`/`Weighted-Average` & `NRV` write-downs, `EOQ`/`ROP`/`ABC-XYZ` replenishment, `FEFO` expiry & blind cycle counts. |
| **`procurement-management`** | [`procurement-management/SKILL.md`](./procurement-management/SKILL.md) | `procurement-cli.py` (`PC-01..10`) | End-to-end P2P (`PR → RFQ → PO → GRN → 3-Way Match`), Approved Vendor List (`AVL` & `MOQ`), Maker-Checker `DoA`, `Incoterms` landed cost, `GRN/IR Clearing`, early-discount APR. |

---

## Repository Structure

```text
bizcraft/
├── .claude-plugin/plugin.json       # Multi-skill plugin manifest
├── .github/workflows/ci.yml         # Automated suite linter & CLI unit tests
├── bizcraft/                        # Umbrella orchestrator + shared .bizcraft.json CLI
├── accounting-management/           # Financial & managerial accounting skill + CLI + presets
├── sales-management/                # Commercial & RevOps skill + CLI + presets
├── inventory-management/            # Inventory & WMS skill + CLI + presets
├── procurement-management/          # Purchasing, AVL & 3-Way Match skill + CLI + presets
├── LICENSE                          # MIT License
└── README.md
```

---

## Local Verification & Testing

Zero `pip` or `npm` dependencies required (runs on Python 3.10+ standard library across Windows, macOS, and Linux):

```bash
# 1. Lint all skills in the suite (frontmatter, router density, relative link integrity)
python bizcraft/scripts/bizcraft-cli.py suite-check --json

# 2. Run all deterministic CLI unit test suites (CSV + .xlsx XML inspection + calculators)
python accounting-management/scripts/test_accounting_cli.py -v
python sales-management/scripts/test_sales_cli.py -v
python inventory-management/scripts/test_inventory_cli.py -v
python procurement-management/scripts/test_procurement_cli.py -v
```

---

## نبذة بالعربية

**BizCraft** هي منظومة مهارات مفتوحة المصدر من **Obelaw** لتحويل وكلاء البرمجة والذكاء الاصطناعي إلى مراقب مالي ومدير عمليات حتمي عبر إدارات **المحاسبة، المبيعات، المخزون، والمشتريات**، مع ذاكرة شركة مشتركة (`.bizcraft.json`) وفواحص آلية لملفات `.xlsx` و`.csv`. الموقع: [bizcraft.obelaw.com](https://bizcraft.obelaw.com).

## License

Released under the [MIT License](./LICENSE) © 2026 [Obelaw](https://obelaw.com).
