#!/usr/bin/env python3
"""
accounting-cli.py — Cross-platform Agent-Native CLI for accounting-management.
Zero external dependencies (uses Python stdlib: decimal, csv, zipfile, xml, json).

Commands:
  doctor [--dir <dir>] [--json]
  memory [show|set <key> <val>|add <rule>] [--dir <dir>] [--json]
  check <file.csv|file.xlsx> [--mode auto|journal|trial-balance|sheet] [--period YYYY-MM-DD:YYYY-MM-DD] [--json]
  calc <equation|ccc|break-even|depreciation|penny-alloc> [args...] [--json]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

MEMORY_FILENAME = ".bizcraft.json"
LEGACY_MEMORY_FILENAME = ".accounting-memory.json"
CONTRA_KEYWORDS = (
    "allowance", "accumulated", "accum", "return", "discount",
    "drawing", "dividend", "treasury", "contra", "مخصص", "مجمع", "مردودات", "خصم", "مسحوبات",
)
TOTAL_KEYWORDS = (
    "total", "subtotal", "sub-total", "grand total", "net income", "net profit",
    "gross profit", "ebit", "ending balance", "إجمالي", "اجمالي", "المجموع", "صافي",
)


def to_cents(val: Any) -> int:
    if val is None:
        return 0
    s = str(val).strip().replace(",", "").replace("$", "")
    if s in ("", "-", "—"):
        return 0
    d = Decimal(s)
    return int((d * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def fmt_cents(cents: int) -> str:
    return f"{Decimal(cents) / Decimal('100'):.2f}"


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    if "status" in payload:
        print(f"STATUS: {payload['status']}")
    for k, v in payload.items():
        if k in ("status", "violations", "warnings"):
            continue
        print(f"{k}: {v}")
    for item in payload.get("violations", []):
        print(f"[ERROR {item['code']}] ({item['location']}) {item['message']}\n  Fix: {item['fix']}")
    for item in payload.get("warnings", []):
        print(f"[WARN  {item['code']}] ({item['location']}) {item['message']}\n  Fix: {item['fix']}")


# ---------------------------------------------------------------------------
# 1. DOCTOR & MEMORY
# ---------------------------------------------------------------------------

def resolve_memory_path(target_dir: Path) -> Path:
    biz = target_dir / MEMORY_FILENAME
    leg = target_dir / LEGACY_MEMORY_FILENAME
    if leg.exists() and not biz.exists():
        return leg
    return biz


def cmd_doctor(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    mem_path = resolve_memory_path(target_dir)
    optional_pkgs = {
        pkg: importlib.util.find_spec(pkg) is not None
        for pkg in ("openpyxl", "pandas")
    }
    payload = {
        "status": "ok",
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "xlsx_xml_inspector": "ok",
        "decimal_engine": "ok",
        "optional_packages": optional_pkgs,
        "memory_file": str(mem_path),
        "memory_configured": mem_path.exists(),
        "hint": (
            "Ready."
            if mem_path.exists()
            else "No .accounting-memory.json found in target dir; run `memory set currency <ISO>` and `memory set jurisdiction <COUNTRY>` once confirmed with the user."
        ),
    }
    emit(payload, args.json)
    return 0


def load_memory(target_dir: Path) -> dict[str, Any]:
    mem_path = resolve_memory_path(target_dir)
    if mem_path.exists():
        return json.loads(mem_path.read_text(encoding="utf-8"))
    return {
        "profile": {
            "currency": None,
            "jurisdiction": None,
            "accounting_standard": "IFRS",
            "vat_rate": None,
            "inventory_method": None,
            "fiscal_year_start": "01-01",
        },
        "standing_rules": [],
    }


def save_memory(target_dir: Path, data: dict[str, Any]) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    mem_path = target_dir / MEMORY_FILENAME
    mem_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return mem_path


def cmd_memory(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    data = load_memory(target_dir)
    action = args.action
    if action == "show":
        emit({"status": "ok", "file": str(target_dir / MEMORY_FILENAME), **data}, args.json)
        return 0
    if action == "set":
        if len(args.params) < 2:
            emit({"status": "error", "message": "Usage: memory set <key> <value>"}, args.json)
            return 2
        key, val = args.params[0], " ".join(args.params[1:])
        data.setdefault("profile", {})[key] = val
        path = save_memory(target_dir, data)
        emit({"status": "ok", "updated": {key: val}, "file": str(path)}, args.json)
        return 0
    if action == "add":
        if not args.params:
            emit({"status": "error", "message": "Usage: memory add \"<standing rule>\""}, args.json)
            return 2
        rule = " ".join(args.params).strip()
        rules = data.setdefault("standing_rules", [])
        if rule not in rules:
            rules.append(rule)
        path = save_memory(target_dir, data)
        emit({"status": "ok", "added_rule": rule, "file": str(path)}, args.json)
        return 0
    emit({"status": "error", "message": f"Unknown memory action: {action}"}, args.json)
    return 2


# ---------------------------------------------------------------------------
# 2. XLSX & CSV PARSING + CONTRACT CHECKS (AC-01 .. AC-08)
# ---------------------------------------------------------------------------

def parse_xlsx_sheets(xlsx_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """
    Inspects .xlsx directly via stdlib zipfile + ElementTree.
    Returns (first_sheet_table_rows, hardcoded_total_violations).
    """
    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    hardcoded_issues: list[dict[str, str]] = []
    extracted_rows: list[dict[str, Any]] = []

    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("main:si", ns):
                texts = [t.text or "" for t in si.findall(".//main:t", ns)]
                shared_strings.append("".join(texts))

        sheet_files = sorted(
            name for name in zf.namelist()
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
        )

        for idx, sfile in enumerate(sheet_files):
            sheet_label = f"Sheet{idx + 1}"
            root = ET.fromstring(zf.read(sfile))
            grid_rows: list[list[tuple[str, str, bool]]] = []

            for row_el in root.findall(".//main:sheetData/main:row", ns):
                row_cells: list[tuple[str, str, bool]] = []
                for c_el in row_el.findall("main:c", ns):
                    ref = c_el.attrib.get("r", "")
                    ctype = c_el.attrib.get("t", "")
                    f_el = c_el.find("main:f", ns)
                    v_el = c_el.find("main:v", ns)
                    is_el = c_el.find("main:is", ns)
                    has_formula = f_el is not None
                    val = ""
                    if ctype == "s" and v_el is not None and v_el.text is not None:
                        s_idx = int(v_el.text)
                        val = shared_strings[s_idx] if 0 <= s_idx < len(shared_strings) else ""
                    elif ctype == "inlineStr" and is_el is not None:
                        val = "".join(t.text or "" for t in is_el.findall(".//main:t", ns))
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text
                    row_cells.append((ref, val.strip(), has_formula))

                if row_cells:
                    grid_rows.append(row_cells)
                    # Check AC-08: Total row with hardcoded numeric value instead of formula
                    row_text = " ".join(v.lower() for _, v, _ in row_cells if v)
                    if any(kw in row_text for kw in TOTAL_KEYWORDS):
                        for ref, val, has_formula in row_cells:
                            if not val or has_formula:
                                continue
                            try:
                                num = Decimal(val.replace(",", ""))
                                if num != 0:
                                    hardcoded_issues.append({
                                        "code": "AC-08",
                                        "severity": "error",
                                        "location": f"{sheet_label}!{ref}",
                                        "message": f"Total/summary row contains hardcoded number ({val}) instead of a formula.",
                                        "fix": f"Replace {sheet_label}!{ref} with a dynamic SUM/SUMIFS formula and add a zero-check cell (=Total_DR - Total_CR).",
                                    })
                            except InvalidOperation:
                                pass

            # Extract tabular dict rows from the first sheet with headers
            if idx == 0 and len(grid_rows) >= 2:
                headers = [ re.sub(r"\s+", "_", v.lower()) for _, v, _ in grid_rows[0] ]
                for r_i, r_cells in enumerate(grid_rows[1:], start=2):
                    # Skip summary/total rows when building line-item records
                    first_vals = " ".join(v.lower() for _, v, _ in r_cells[:2])
                    if any(kw == first_vals.strip() or first_vals.strip().startswith(kw + " ") for kw in ("total", "grand total", "إجمالي", "المجموع")):
                        continue
                    rec: dict[str, Any] = {"__row__": r_i}
                    for col_i, (_, val, _) in enumerate(r_cells):
                        key = headers[col_i] if col_i < len(headers) and headers[col_i] else f"col_{col_i}"
                        rec[key] = val
                    extracted_rows.append(rec)

    return extracted_rows, hardcoded_issues


def parse_csv_rows(csv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, raw in enumerate(reader, start=2):
            norm = {re.sub(r"\s+", "_", (k or "").strip().lower()): (v or "").strip() for k, v in raw.items()}
            first_text = " ".join(list(norm.values())[:2]).lower().strip()
            if first_text in ("total", "totals", "grand total", "إجمالي", "المجموع"):
                continue
            norm["__row__"] = idx
            rows.append(norm)
    return rows


def pick_field(row: dict[str, Any], candidates: tuple[str, ...]) -> str:
    for c in candidates:
        if c in row and str(row[c]).strip() != "":
            return str(row[c]).strip()
    return ""


def cmd_check(args: argparse.Namespace) -> int:
    fpath = Path(args.file)
    if not fpath.exists():
        emit({"status": "error", "message": f"File not found: {fpath}"}, args.json)
        return 2

    violations: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    if fpath.suffix.lower() == ".xlsx":
        rows, xlsx_issues = parse_xlsx_sheets(fpath)
        violations.extend(xlsx_issues)
    else:
        rows = parse_csv_rows(fpath)

    mode = args.mode
    if mode == "auto":
        sample_keys = set(rows[0].keys()) if rows else set()
        if sample_keys & {"entry_id", "voucher", "journal_id", "date", "entry_date"}:
            mode = "journal"
        elif sample_keys & {"debit", "dr", "credit", "cr"}:
            mode = "trial-balance"
        else:
            mode = "sheet"

    period_range: tuple[dt.date, dt.date] | None = None
    if args.period:
        try:
            s_str, e_str = args.period.split(":", 1)
            period_range = (dt.date.fromisoformat(s_str), dt.date.fromisoformat(e_str))
        except ValueError:
            emit({"status": "error", "message": "Invalid --period format. Expected YYYY-MM-DD:YYYY-MM-DD"}, args.json)
            return 2

    total_dr = 0
    total_cr = 0
    by_entry: dict[str, list[tuple[int, int, int]]] = defaultdict(list)
    seen_codes: list[str] = []

    for row in rows:
        rnum = row.get("__row__", "?")
        loc = f"row {rnum}"
        acc_code = pick_field(row, ("account_code", "code", "account_no", "gl_code"))
        acc_name = pick_field(row, ("account", "account_name", "name"))
        dr_raw = pick_field(row, ("debit", "dr", "debit_amount"))
        cr_raw = pick_field(row, ("credit", "cr", "credit_amount"))
        entry_id = pick_field(row, ("entry_id", "voucher", "voucher_no", "journal_id", "ref"))
        date_str = pick_field(row, ("date", "entry_date", "transaction_date"))
        narration = pick_field(row, ("narration", "description", "memo"))

        if acc_code:
            seen_codes.append(acc_code)

        if mode in ("journal", "trial-balance"):
            try:
                dr = to_cents(dr_raw)
                cr = to_cents(cr_raw)
            except InvalidOperation:
                violations.append({
                    "code": "AC-03",
                    "severity": "error",
                    "location": loc,
                    "message": f"Non-numeric Debit/Credit value (debit='{dr_raw}', credit='{cr_raw}').",
                    "fix": "Ensure Debit and Credit columns contain valid numeric amounts only.",
                })
                continue

            if dr < 0 or cr < 0:
                violations.append({
                    "code": "AC-03",
                    "severity": "error",
                    "location": loc,
                    "message": f"Negative Debit or Credit detected (DR={fmt_cents(dr)}, CR={fmt_cents(cr)}).",
                    "fix": "Never post negative Debits/Credits; use positive amounts on the opposite side or post a Storno reversal entry.",
                })

            if mode == "journal" and dr > 0 and cr > 0:
                violations.append({
                    "code": "AC-04",
                    "severity": "error",
                    "location": loc,
                    "message": f"Single journal line carries both Debit ({fmt_cents(dr)}) and Credit ({fmt_cents(cr)}).",
                    "fix": "Split into separate Debit and Credit lines or record the net amount on one side.",
                })

            if mode == "journal":
                if not date_str:
                    warnings.append({
                        "code": "AC-05",
                        "severity": "warning",
                        "location": loc,
                        "message": "Journal line is missing an effective transaction date.",
                        "fix": "Provide an explicit ISO date (YYYY-MM-DD) within an open fiscal period.",
                    })
                elif period_range:
                    try:
                        d_obj = dt.date.fromisoformat(date_str)
                        if not (period_range[0] <= d_obj <= period_range[1]):
                            violations.append({
                                "code": "AC-05",
                                "severity": "error",
                                "location": loc,
                                "message": f"Transaction date {date_str} falls outside open period {args.period}.",
                                "fix": "Book into the correct open fiscal period or record an accrual/deferral adjustment.",
                            })
                    except ValueError:
                        warnings.append({
                            "code": "AC-05",
                            "severity": "warning",
                            "location": loc,
                            "message": f"Unrecognized date format '{date_str}'.",
                            "fix": "Format transaction dates as YYYY-MM-DD.",
                        })

                if not narration:
                    warnings.append({
                        "code": "AC-05",
                        "severity": "warning",
                        "location": loc,
                        "message": "Journal line has no narration/description.",
                        "fix": "Add an audit-ready narration referencing the business event and source document.",
                    })

            if mode == "trial-balance" and acc_code and (dr > 0 or cr > 0):
                is_contra = any(kw in acc_name.lower() for kw in CONTRA_KEYWORDS)
                lead = acc_code[0]
                net = dr - cr
                if not is_contra:
                    if lead in ("1", "5", "6", "7") and net < 0:
                        warnings.append({
                            "code": "AC-06",
                            "severity": "warning",
                            "location": loc,
                            "message": f"Account {acc_code} ({acc_name}) has a Credit balance ({fmt_cents(-net)}) despite Debit-normal class.",
                            "fix": "Verify for misposted credits/overdrafts, or mark clearly as a contra-asset/expense recovery account.",
                        })
                    elif lead in ("2", "3", "4") and net > 0:
                        warnings.append({
                            "code": "AC-06",
                            "severity": "warning",
                            "location": loc,
                            "message": f"Account {acc_code} ({acc_name}) has a Debit balance ({fmt_cents(net)}) despite Credit-normal class.",
                            "fix": "Verify for duplicate payments/mispostings, or name explicitly as a contra account (e.g., Sales Returns, Drawings).",
                        })

            total_dr += dr
            total_cr += cr
            if entry_id:
                by_entry[entry_id].append((rnum, dr, cr))

    # AC-07: Summary / Header account posting check (e.g., 1000 posted when 1010 exists)
    code_set = set(seen_codes)
    for code in sorted(code_set):
        if len(code) == 4 and code.endswith("00"):
            prefix = code[:2]
            children = [c for c in code_set if c != code and c.startswith(prefix)]
            if children:
                violations.append({
                    "code": "AC-07",
                    "severity": "error",
                    "location": f"account {code}",
                    "message": f"Summary/header account {code} appears alongside child detail accounts ({', '.join(children[:3])}).",
                    "fix": f"Remove direct postings/balances on summary account {code}; post exclusively to leaf detail accounts.",
                })

    # AC-02: Per-voucher balance & >=2 lines
    for eid, lines in by_entry.items():
        e_dr = sum(x[1] for x in lines)
        e_cr = sum(x[2] for x in lines)
        if len(lines) < 2:
            violations.append({
                "code": "AC-02",
                "severity": "error",
                "location": f"entry {eid} (row {lines[0][0]})",
                "message": f"Journal entry '{eid}' has only 1 line.",
                "fix": "Every double-entry voucher requires at least 2 lines (Debit and Credit).",
            })
        if e_dr != e_cr:
            diff = e_dr - e_cr
            violations.append({
                "code": "AC-02",
                "severity": "error",
                "location": f"entry {eid}",
                "message": f"Journal entry '{eid}' is unbalanced: DR={fmt_cents(e_dr)}, CR={fmt_cents(e_cr)} (Diff={fmt_cents(diff)}).",
                "fix": f"Adjust lines in entry '{eid}' so total Debits equal total Credits.",
            })

    # AC-01: Grand Zero-Sum parity
    if mode in ("journal", "trial-balance"):
        diff = total_dr - total_cr
        if diff != 0:
            abs_diff = abs(diff)
            hint = "Recheck line items so total Debits equal total Credits."
            if abs_diff <= 2:
                hint = "Rounding drift of 0.01–0.02 detected; run `calc penny-alloc` to distribute rounding remainder cleanly."
            elif abs_diff % 9 == 0:
                hint = f"Imbalance ({fmt_cents(diff)}) is divisible by 9 — inspect for a transposition error (swapped adjacent digits) or slide error."
            violations.append({
                "code": "AC-01",
                "severity": "error",
                "location": "file_totals",
                "message": f"Zero-sum invariant failed: Total DR={fmt_cents(total_dr)} != Total CR={fmt_cents(total_cr)} (Diff={fmt_cents(diff)}).",
                "fix": hint,
            })

    status = "ok" if not violations else "failed"
    payload = {
        "status": status,
        "file": str(fpath),
        "mode": mode,
        "rows_checked": len(rows),
        "total_debit": fmt_cents(total_dr),
        "total_credit": fmt_cents(total_cr),
        "imbalance": fmt_cents(total_dr - total_cr),
        "error_count": len(violations),
        "warning_count": len(warnings),
        "violations": violations,
        "warnings": warnings,
    }
    emit(payload, args.json)
    return 0 if status == "ok" else 1


# ---------------------------------------------------------------------------
# 3. DETERMINISTIC CALCULATORS
# ---------------------------------------------------------------------------

def cmd_calc(args: argparse.Namespace) -> int:
    kind = args.kind
    p = args.params

    if kind == "equation":
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc equation <Assets> <Liabilities> <Equity> [Rev] [Exp] [Div]"}, args.json)
            return 2
        vals = [to_cents(x) for x in p] + [0, 0, 0]
        a, l, e, rev, exp, div = vals[:6]
        rhs = l + e + rev - exp - div
        diff = a - rhs
        status = "ok" if diff == 0 else "failed"
        emit({
            "status": status,
            "assets": fmt_cents(a),
            "rhs_total": fmt_cents(rhs),
            "imbalance": fmt_cents(diff),
        }, args.json)
        return 0 if diff == 0 else 1

    if kind == "ccc":
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc ccc <DII> <DSO> <DPO>"}, args.json)
            return 2
        dii, dso, dpo = Decimal(p[0]), Decimal(p[1]), Decimal(p[2])
        ccc = dii + dso - dpo
        emit({"status": "ok", "dii": str(dii), "dso": str(dso), "dpo": str(dpo), "ccc_days": f"{ccc:.2f}"}, args.json)
        return 0

    if kind == "break-even":
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc break-even <fixed_costs> <unit_price> <unit_var_cost> [target_profit]"}, args.json)
            return 2
        fc, price, vc = Decimal(p[0]), Decimal(p[1]), Decimal(p[2])
        target = Decimal(p[3]) if len(p) > 3 else Decimal("0")
        cm = price - vc
        if cm <= 0 or price <= 0:
            emit({"status": "error", "message": "Unit contribution margin and price must be > 0"}, args.json)
            return 2
        cm_ratio = cm / price
        be_units = fc / cm
        be_sales = fc / cm_ratio
        target_units = (fc + target) / cm
        emit({
            "status": "ok",
            "unit_cm": f"{cm:.2f}",
            "cm_ratio_pct": f"{(cm_ratio * 100):.2f}",
            "break_even_units": f"{be_units:.2f}",
            "break_even_sales": f"{be_sales:.2f}",
            "target_profit_units": f"{target_units:.2f}",
        }, args.json)
        return 0

    if kind == "depreciation":
        if len(p) < 4:
            emit({"status": "error", "message": "Usage: calc depreciation <sl|ddb> <cost> <salvage> <life_years>"}, args.json)
            return 2
        method, cost, salvage, life = p[0].lower(), to_cents(p[1]), to_cents(p[2]), int(p[3])
        schedule: list[dict[str, Any]] = []
        bv = cost
        if method == "sl":
            base = cost - salvage
            annual = base // life
            rem = base - (annual * life)
            for y in range(1, life + 1):
                dep = annual + (1 if y <= rem else 0)
                bv -= dep
                schedule.append({"year": y, "depreciation": fmt_cents(dep), "ending_book_value": fmt_cents(bv)})
        elif method == "ddb":
            rate = Decimal(2) / Decimal(life)
            for y in range(1, life + 1):
                dep = int((Decimal(bv) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
                if bv - dep < salvage:
                    dep = max(0, bv - salvage)
                bv -= dep
                schedule.append({"year": y, "depreciation": fmt_cents(dep), "ending_book_value": fmt_cents(bv)})
        else:
            emit({"status": "error", "message": "Method must be 'sl' or 'ddb'"}, args.json)
            return 2
        emit({"status": "ok", "method": method, "schedule": schedule}, args.json)
        return 0

    if kind == "penny-alloc":
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc penny-alloc <total_amount> <weight1> <weight2> ..."}, args.json)
            return 2
        total_cents = to_cents(p[0])
        weights = [Decimal(w) for w in p[1:]]
        w_sum = sum(weights)
        if w_sum <= 0:
            emit({"status": "error", "message": "Sum of weights must be > 0"}, args.json)
            return 2
        exact = [(Decimal(total_cents) * w) / w_sum for w in weights]
        floors = [int(x) for x in exact]
        rem = total_cents - sum(floors)
        order = sorted(range(len(weights)), key=lambda i: (exact[i] - floors[i]), reverse=True)
        for i in range(rem):
            floors[order[i]] += 1
        emit({
            "status": "ok",
            "total": fmt_cents(total_cents),
            "allocated": [fmt_cents(c) for c in floors],
            "sum_check": fmt_cents(sum(floors)),
        }, args.json)
        return 0

    emit({"status": "error", "message": f"Unknown calc type: {kind}"}, args.json)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Accounting Management Agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check environment and accounting memory readiness")
    p_doc.add_argument("--dir", default=".", help="Target project directory")
    p_doc.add_argument("--json", action="store_true", help="Output JSON")

    p_mem = sub.add_parser("memory", help="Read or update standing accounting profile & rules")
    p_mem.add_argument("action", nargs="?", default="show", choices=["show", "set", "add"])
    p_mem.add_argument("params", nargs="*")
    p_mem.add_argument("--dir", default=".", help="Target project directory")
    p_mem.add_argument("--json", action="store_true", help="Output JSON")

    p_chk = sub.add_parser("check", help="Validate CSV/XLSX journal, trial balance, or workbook against Contract")
    p_chk.add_argument("file", help="Path to .csv or .xlsx file")
    p_chk.add_argument("--mode", default="auto", choices=["auto", "journal", "trial-balance", "sheet"])
    p_chk.add_argument("--period", default=None, help="Open period range YYYY-MM-DD:YYYY-MM-DD")
    p_chk.add_argument("--json", action="store_true", help="Output JSON")

    p_calc = sub.add_parser("calc", help="Deterministic minor-unit accounting calculators")
    p_calc.add_argument("kind", choices=["equation", "ccc", "break-even", "depreciation", "penny-alloc"])
    p_calc.add_argument("params", nargs="*")
    p_calc.add_argument("--json", action="store_true", help="Output JSON")

    return parser


def main() -> int:
    # Windows pipes default to a legacy code page, which breaks Arabic text and symbols in the output.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "doctor":
        return cmd_doctor(args)
    if args.command == "memory":
        return cmd_memory(args)
    if args.command == "check":
        return cmd_check(args)
    if args.command == "calc":
        return cmd_calc(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
