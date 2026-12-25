# BizCraft Skill Quality Standard (HyperFrames-Grade)

Every domain skill inside `bizcraft` (`accounting-management`, `sales-management`, `crm-management`, `inventory-management`, `procurement-management`, `hr-payroll`, etc.) must meet these 6 engineering bars:

1. **Compact Router `SKILL.md` ($\le 100$ lines)**:
   - Frontmatter `name` matches folder name.
   - Contains only: **CLI alias** (if applicable), **numbered `## Contract`**, **closed-loop `## Work loop`**, and **`## What to read`** routing table.
2. **Shared Company Memory (`.bizcraft.json`)**:
   - Reads standing company context (`currency`, `jurisdiction`, `industry`, `sales_model`, `vat_rate`, `accounting_standard`, `standing_rules`) via `bizcraft-cli.py memory show --json` so no two skills ask the user the same setup questions.
3. **Closed-Loop Gates (`SPEC.md` → Execute → Check → `REVIEW.md`)**:
   - Complex studies, reports, or module designs lock explicit numeric assumptions in `SPEC.md` first and verify cross-tab/cross-statement consistency in `REVIEW.md` before delivery.
4. **Deterministic CLI Checks (`--json` + `Fix:` lines)**:
   - Domain rules that can be checked mechanically (e.g., `DR == CR`, hardcoded spreadsheet totals, negative stock, stage conversion math, duplicate CRM deals) belong in a zero-dependency Python CLI under `scripts/` with unit tests (`test_*.py`).
5. **Presets & Test Corpus (`assets/presets/`, `assets/test-corpus/`)**:
   - Provide clean bilingual (Arabic/English) CSV/template presets and golden pass/fail test fixtures.
6. **Zero Broken Links (`suite-check`)**:
   - Run `python skills/bizcraft/scripts/bizcraft-cli.py suite-check --json` after adding or editing any skill; `error_count` must be `0`.
