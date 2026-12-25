#!/usr/bin/env python3
"""
sales-cli.py — Cross-platform Agent-Native CLI for sales-management (BizCraft Suite).
Zero external dependencies (Python stdlib: decimal, csv, zipfile, xml, json).

Commands:
  doctor [--dir <dir>] [--json]
  memory [show|set <key> <val>|add <rule>] [--dir <dir>] [--json]
  check <file.csv|file.xlsx> [--as-of YYYY-MM-DD] [--max-discount 10] [--min-margin 20] [--json]
  calc <margin|discount-impact|velocity|coverage|ltv-cac> [args...] [--json]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

MEMORY_FILENAME = ".bizcraft.json"
EARLY_STAGES = {"lead", "prospect", "mql", "sql", "discovery", "qualified", "1", "2"}
CLOSED_WON_STAGES = {"closed won", "closed_won", "won"}
CLOSED_LOST_STAGES = {"closed lost", "closed_lost", "lost"}
TOTAL_KEYWORDS = (
    "total", "subtotal", "grand total", "weighted pipeline", "forecast total",
    "commit total", "quota total", "إجمالي", "اجمالي", "المجموع",
)


def dec(val: Any) -> Decimal:
    s = str(val).strip().replace(",", "").replace("$", "").replace("%", "")
    if s in ("", "-", "—"):
        return Decimal("0")
    return Decimal(s)


def q2(d: Decimal) -> str:
    return f"{d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}"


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
# 1. DOCTOR & SHARED BIZCRAFT MEMORY
# ---------------------------------------------------------------------------

def load_memory(target_dir: Path) -> dict[str, Any]:
    path = target_dir / MEMORY_FILENAME
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "profile": {
            "currency": None,
            "jurisdiction": None,
            "sales_model": None,
            "vat_rate": None,
            "max_rep_discount_pct": "10",
            "min_gross_margin_pct": "20",
        },
        "standing_rules": [],
    }


def save_memory(target_dir: Path, data: dict[str, Any]) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / MEMORY_FILENAME
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def cmd_doctor(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    mem_path = target_dir / MEMORY_FILENAME
    emit({
        "status": "ok",
        "skill": "sales-management",
        "suite": "bizcraft",
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "xlsx_xml_inspector": "ok",
        "decimal_engine": "ok",
        "memory_file": str(mem_path),
        "memory_configured": mem_path.exists(),
        "hint": "Ready." if mem_path.exists() else "Run `memory set sales_model <B2B|SaaS|Retail>` and `memory set currency <ISO>` once confirmed.",
    }, args.json)
    return 0


def cmd_memory(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    data = load_memory(target_dir)
    if args.action == "show":
        emit({"status": "ok", "file": str(target_dir / MEMORY_FILENAME), **data}, args.json)
        return 0
    if args.action == "set":
        if len(args.params) < 2:
            emit({"status": "error", "message": "Usage: memory set <key> <value>"}, args.json)
            return 2
        key, val = args.params[0], " ".join(args.params[1:])
        data.setdefault("profile", {})[key] = val
        saved = save_memory(target_dir, data)
        emit({"status": "ok", "updated": {key: val}, "file": str(saved)}, args.json)
        return 0
    if args.action == "add":
        if not args.params:
            emit({"status": "error", "message": "Usage: memory add \"<standing rule>\""}, args.json)
            return 2
        rule = " ".join(args.params).strip()
        rules = data.setdefault("standing_rules", [])
        if rule not in rules:
            rules.append(rule)
        saved = save_memory(target_dir, data)
        emit({"status": "ok", "added_rule": rule, "file": str(saved)}, args.json)
        return 0
    return 2


# ---------------------------------------------------------------------------
# 2. XLSX & CSV PARSER + SALES CONTRACT CHECKS (SC-01 .. SC-08)
# ---------------------------------------------------------------------------

def parse_xlsx(xlsx_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    hardcoded_issues: list[dict[str, str]] = []
    extracted_rows: list[dict[str, Any]] = []

    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("main:si", ns):
                shared_strings.append("".join((t.text or "") for t in si.findall(".//main:t", ns)))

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
                    has_formula = c_el.find("main:f", ns) is not None
                    v_el = c_el.find("main:v", ns)
                    is_el = c_el.find("main:is", ns)
                    val = ""
                    if ctype == "s" and v_el is not None and v_el.text is not None:
                        s_idx = int(v_el.text)
                        val = shared_strings[s_idx] if 0 <= s_idx < len(shared_strings) else ""
                    elif ctype == "inlineStr" and is_el is not None:
                        val = "".join((t.text or "") for t in is_el.findall(".//main:t", ns))
                    elif v_el is not None and v_el.text is not None:
                        val = v_el.text
                    row_cells.append((ref, val.strip(), has_formula))

                if row_cells:
                    grid_rows.append(row_cells)
                    row_text = " ".join(v.lower() for _, v, _ in row_cells if v)
                    if any(kw in row_text for kw in TOTAL_KEYWORDS):
                        for ref, val, has_formula in row_cells:
                            if not val or has_formula:
                                continue
                            try:
                                if Decimal(val.replace(",", "")) != 0:
                                    hardcoded_issues.append({
                                        "code": "SC-08",
                                        "severity": "error",
                                        "location": f"{sheet_label}!{ref}",
                                        "message": f"Summary/forecast row contains hardcoded number ({val}) instead of a formula.",
                                        "fix": f"Replace {sheet_label}!{ref} with SUM/SUMIFS/SUMPRODUCT (e.g., weighted pipeline = Amount * Probability).",
                                    })
                            except InvalidOperation:
                                pass

            if idx == 0 and len(grid_rows) >= 2:
                headers = [re.sub(r"\s+", "_", v.lower()) for _, v, _ in grid_rows[0]]
                for r_i, r_cells in enumerate(grid_rows[1:], start=2):
                    first_vals = " ".join(v.lower() for _, v, _ in r_cells[:2]).strip()
                    if any(first_vals == kw or first_vals.startswith(kw + " ") for kw in ("total", "grand total", "إجمالي", "المجموع")):
                        continue
                    rec: dict[str, Any] = {"__row__": r_i}
                    for col_i, (_, val, _) in enumerate(r_cells):
                        key = headers[col_i] if col_i < len(headers) and headers[col_i] else f"col_{col_i}"
                        rec[key] = val
                    extracted_rows.append(rec)

    return extracted_rows, hardcoded_issues


def parse_csv(csv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, raw in enumerate(csv.DictReader(f), start=2):
            norm = {re.sub(r"\s+", "_", (k or "").strip().lower()): (v or "").strip() for k, v in raw.items()}
            first_text = " ".join(list(norm.values())[:2]).lower().strip()
            if first_text in ("total", "totals", "grand total", "إجمالي", "المجموع"):
                continue
            norm["__row__"] = idx
            rows.append(norm)
    return rows


def pick(row: dict[str, Any], keys: tuple[str, ...]) -> str:
    for k in keys:
        if k in row and str(row[k]).strip() != "":
            return str(row[k]).strip()
    return ""


def cmd_check(args: argparse.Namespace) -> int:
    fpath = Path(args.file)
    if not fpath.exists():
        emit({"status": "error", "message": f"File not found: {fpath}"}, args.json)
        return 2

    violations: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    if fpath.suffix.lower() == ".xlsx":
        rows, xlsx_issues = parse_xlsx(fpath)
        violations.extend(xlsx_issues)
    else:
        rows = parse_csv(fpath)

    as_of = dt.date.fromisoformat(args.as_of) if args.as_of else None
    max_disc = Decimal(str(args.max_discount))
    min_margin = Decimal(str(args.min_margin))

    seen_ids: set[str] = set()
    seen_open_pairs: set[tuple[str, str]] = set()
    open_pipeline = Decimal("0")
    weighted_pipeline = Decimal("0")
    closed_won_total = Decimal("0")

    for row in rows:
        loc = f"row {row.get('__row__', '?')}"
        deal_id = pick(row, ("deal_id", "opportunity_id", "opp_id", "quote_id", "order_id"))
        customer = pick(row, ("customer", "account", "account_name", "company"))
        deal_name = pick(row, ("deal_name", "opportunity", "opportunity_name", "title"))
        stage = pick(row, ("stage", "pipeline_stage", "status")).lower()
        forecast_cat = pick(row, ("forecast_category", "forecast")).lower()
        amt_raw = pick(row, ("amount", "net_amount", "deal_value", "acv", "net_price"))
        prob_raw = pick(row, ("probability", "prob", "win_prob", "stage_prob"))
        close_str = pick(row, ("close_date", "expected_close_date", "target_close"))
        next_step = pick(row, ("next_step", "next_action"))
        days_stage_raw = pick(row, ("days_in_stage", "stage_age_days"))

        list_raw = pick(row, ("list_price", "gross_price"))
        disc_raw = pick(row, ("discount_pct", "discount"))
        cost_raw = pick(row, ("unit_cost", "cogs", "cost"))
        approved_by = pick(row, ("approved_by", "approver"))
        inc_tax = pick(row, ("includes_tax", "tax_inclusive")).lower()

        is_won = stage in CLOSED_WON_STAGES
        is_lost = stage in CLOSED_LOST_STAGES
        is_open = bool(stage) and not (is_won or is_lost)

        # SC-04: Duplicate IDs or duplicate active (customer, deal_name)
        if deal_id:
            if deal_id in seen_ids:
                violations.append({
                    "code": "SC-04",
                    "severity": "error",
                    "location": loc,
                    "message": f"Duplicate deal/order identifier '{deal_id}'.",
                    "fix": "Ensure each opportunity, quote, or order has a unique ID.",
                })
            seen_ids.add(deal_id)

        if is_open and customer and deal_name:
            pair = (customer.lower(), deal_name.lower())
            if pair in seen_open_pairs:
                violations.append({
                    "code": "SC-04",
                    "severity": "error",
                    "location": loc,
                    "message": f"Duplicate open opportunity for '{customer}' / '{deal_name}'.",
                    "fix": "Merge or close duplicate open opportunities so pipeline coverage is not inflated.",
                })
            seen_open_pairs.add(pair)

        # SC-01: Amount & Probability validation
        amt = Decimal("0")
        if amt_raw != "":
            try:
                amt = dec(amt_raw)
                if amt <= 0 and (is_open or is_won):
                    violations.append({
                        "code": "SC-01",
                        "severity": "error",
                        "location": loc,
                        "message": f"Open or Won deal has non-positive amount ({amt_raw}).",
                        "fix": "Enter a positive net deal amount (excluding VAT) or mark zero-value records appropriately.",
                    })
            except InvalidOperation:
                violations.append({
                    "code": "SC-01",
                    "severity": "error",
                    "location": loc,
                    "message": f"Invalid numeric amount '{amt_raw}'.",
                    "fix": "Provide a valid numeric amount.",
                })

        prob = Decimal("0")
        if prob_raw != "":
            try:
                prob = dec(prob_raw)
                if prob < 0 or prob > 100:
                    violations.append({
                        "code": "SC-01",
                        "severity": "error",
                        "location": loc,
                        "message": f"Stage probability ({prob_raw}%) is outside 0..100.",
                        "fix": "Constrain probability between 0 and 100.",
                    })
            except InvalidOperation:
                violations.append({
                    "code": "SC-01",
                    "severity": "error",
                    "location": loc,
                    "message": f"Invalid probability '{prob_raw}'.",
                    "fix": "Use numeric percentage 0..100.",
                })

        # SC-02: Stage vs Forecast Category mismatch
        if forecast_cat == "commit":
            if stage in EARLY_STAGES or (prob_raw != "" and prob < Decimal("50")):
                violations.append({
                    "code": "SC-02",
                    "severity": "error",
                    "location": loc,
                    "message": f"Deal in early stage '{stage}' (prob={prob}%) is classified as 'Commit'.",
                    "fix": "Move deal out of Commit into Pipeline/Best Case until Economic Buyer sign-off and paper process are active.",
                })
        if is_won and prob_raw != "" and prob != Decimal("100"):
            warnings.append({
                "code": "SC-02",
                "severity": "warning",
                "location": loc,
                "message": f"Closed Won deal has probability {prob}% instead of 100%.",
                "fix": "Set Closed Won probability to 100%.",
            })

        # SC-03: Past-due close date & missing next step on open deals
        if is_open:
            if close_str and as_of:
                try:
                    cdate = dt.date.fromisoformat(close_str)
                    if cdate < as_of:
                        violations.append({
                            "code": "SC-03",
                            "severity": "error",
                            "location": loc,
                            "message": f"Open deal has past-due close_date ({close_str} < {as_of.isoformat()}).",
                            "fix": "Re-qualify and push close_date to a realistic future period, or mark Closed Lost.",
                        })
                except ValueError:
                    warnings.append({
                        "code": "SC-03",
                        "severity": "warning",
                        "location": loc,
                        "message": f"Unrecognized close_date format '{close_str}'.",
                        "fix": "Use ISO date YYYY-MM-DD.",
                    })
            if "next_step" in row and not next_step:
                warnings.append({
                    "code": "SC-03",
                    "severity": "warning",
                    "location": loc,
                    "message": "Open deal is missing a documented next_step.",
                    "fix": "Log a concrete, dated buyer-facing next action.",
                })

        # SC-05: Discount authority & Gross Margin floor
        try:
            list_p = dec(list_raw) if list_raw else Decimal("0")
            cost_v = dec(cost_raw) if cost_raw else Decimal("0")
            net_p = amt if amt > 0 else Decimal("0")
            disc_pct = dec(disc_raw) if disc_raw else (
                ((list_p - net_p) / list_p * Decimal("100")) if (list_p > 0 and net_p > 0 and list_p >= net_p) else Decimal("0")
            )
            if list_p > 0 and net_p == 0 and disc_raw != "":
                net_p = list_p * (Decimal("1") - disc_pct / Decimal("100"))

            if disc_pct > max_disc and not approved_by:
                violations.append({
                    "code": "SC-05",
                    "severity": "error",
                    "location": loc,
                    "message": f"Discount ({q2(disc_pct)}%) exceeds threshold ({q2(max_disc)}%) without `approved_by` sign-off.",
                    "fix": "Reduce discount within rep authority or record manager/finance approval in `approved_by` with a documented give-get.",
                })

            if cost_raw != "" and net_p > 0:
                margin_pct = ((net_p - cost_v) / net_p) * Decimal("100")
                if margin_pct < min_margin and not approved_by:
                    violations.append({
                        "code": "SC-05",
                        "severity": "error",
                        "location": loc,
                        "message": f"Gross margin ({q2(margin_pct)}%) breaches margin floor ({q2(min_margin)}%).",
                        "fix": "Raise net selling price, reduce scope/cost, or obtain explicit executive approval.",
                    })
        except InvalidOperation:
            pass

        # SC-06: Tax mixed into pipeline/revenue amount
        if inc_tax in ("true", "yes", "1") and "net_amount" not in row:
            violations.append({
                "code": "SC-06",
                "severity": "error",
                "location": loc,
                "message": "Deal amount is marked tax-inclusive without a separate net_amount column.",
                "fix": "Record pipeline and bookings net of pass-through VAT/Sales Tax.",
            })

        # SC-07: Stalled deal warning
        if is_open and days_stage_raw:
            try:
                if int(dec(days_stage_raw)) > 45:
                    warnings.append({
                        "code": "SC-07",
                        "severity": "warning",
                        "location": loc,
                        "message": f"Deal stalled in stage '{stage}' for {days_stage_raw} days (>45d).",
                        "fix": "Inspect buyer engagement; escalate to Economic Buyer or close-lost.",
                    })
            except InvalidOperation:
                pass

        if is_open and amt > 0:
            open_pipeline += amt
            weighted_pipeline += amt * (prob / Decimal("100"))
        elif is_won and amt > 0:
            closed_won_total += amt

    status = "ok" if not violations else "failed"
    emit({
        "status": status,
        "file": str(fpath),
        "rows_checked": len(rows),
        "open_pipeline": q2(open_pipeline),
        "weighted_pipeline": q2(weighted_pipeline),
        "closed_won_total": q2(closed_won_total),
        "error_count": len(violations),
        "warning_count": len(warnings),
        "violations": violations,
        "warnings": warnings,
    }, args.json)
    return 0 if status == "ok" else 1


# ---------------------------------------------------------------------------
# 3. COMMERCIAL CALCULATORS
# ---------------------------------------------------------------------------

def cmd_calc(args: argparse.Namespace) -> int:
    k = args.kind
    p = args.params

    if k == "margin":
        # calc margin <cost> <selling_price>
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc margin <cost> <selling_price>"}, args.json)
            return 2
        cost, price = dec(p[0]), dec(p[1])
        if price <= 0:
            emit({"status": "error", "message": "Selling price must be > 0"}, args.json)
            return 2
        gp = price - cost
        margin_pct = (gp / price) * Decimal("100")
        markup_pct = ((gp / cost) * Decimal("100")) if cost > 0 else Decimal("0")
        emit({
            "status": "ok",
            "cost": q2(cost),
            "price": q2(price),
            "gross_profit": q2(gp),
            "gross_margin_pct": q2(margin_pct),
            "markup_pct": q2(markup_pct),
        }, args.json)
        return 0

    if k == "discount-impact":
        # calc discount-impact <list_price> <unit_cost> <discount_pct>
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc discount-impact <list_price> <unit_cost> <discount_pct>"}, args.json)
            return 2
        lp, cost, disc = dec(p[0]), dec(p[1]), dec(p[2])
        old_gp = lp - cost
        new_price = lp * (Decimal("1") - disc / Decimal("100"))
        new_gp = new_price - cost
        if old_gp <= 0 or new_gp <= 0:
            emit({
                "status": "failed",
                "new_price": q2(new_price),
                "new_gross_profit": q2(new_gp),
                "message": "Discount wipes out gross profit completely (selling at or below cost).",
            }, args.json)
            return 1
        gp_drop_pct = ((old_gp - new_gp) / old_gp) * Decimal("100")
        req_vol_increase_pct = ((old_gp / new_gp) - Decimal("1")) * Decimal("100")
        emit({
            "status": "ok",
            "old_price": q2(lp),
            "new_price": q2(new_price),
            "old_margin_pct": q2((old_gp / lp) * Decimal("100")),
            "new_margin_pct": q2((new_gp / new_price) * Decimal("100")),
            "gross_profit_drop_pct": q2(gp_drop_pct),
            "required_volume_increase_pct": q2(req_vol_increase_pct),
        }, args.json)
        return 0

    if k == "velocity":
        # calc velocity <qualified_opps> <avg_deal_size> <win_rate_pct> <cycle_days>
        if len(p) < 4:
            emit({"status": "error", "message": "Usage: calc velocity <opps> <avg_deal_size> <win_rate_pct> <cycle_days>"}, args.json)
            return 2
        opps, acv, wr, days = dec(p[0]), dec(p[1]), dec(p[2]) / Decimal("100"), dec(p[3])
        if days <= 0:
            emit({"status": "error", "message": "cycle_days must be > 0"}, args.json)
            return 2
        vel_daily = (opps * acv * wr) / days
        emit({
            "status": "ok",
            "velocity_per_day": q2(vel_daily),
            "velocity_per_30d_month": q2(vel_daily * Decimal("30")),
        }, args.json)
        return 0

    if k == "coverage":
        # calc coverage <open_pipeline> <remaining_quota> [win_rate_pct]
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc coverage <open_pipeline> <remaining_quota> [win_rate_pct]"}, args.json)
            return 2
        pipe, quota = dec(p[0]), dec(p[1])
        wr = (dec(p[2]) / Decimal("100")) if len(p) > 2 else Decimal("0.25")
        ratio = (pipe / quota) if quota > 0 else Decimal("0")
        req_ratio = (Decimal("1") / wr) if wr > 0 else Decimal("0")
        emit({
            "status": "ok",
            "coverage_ratio": q2(ratio),
            "required_coverage_for_win_rate": q2(req_ratio),
            "healthy": ratio >= req_ratio,
        }, args.json)
        return 0

    if k == "ltv-cac":
        # calc ltv-cac <arpa_monthly> <gross_margin_pct> <monthly_churn_pct> <cac>
        if len(p) < 4:
            emit({"status": "error", "message": "Usage: calc ltv-cac <arpa_monthly> <gross_margin_pct> <monthly_churn_pct> <cac>"}, args.json)
            return 2
        arpa, gm, churn, cac = dec(p[0]), dec(p[1]) / Decimal("100"), dec(p[2]) / Decimal("100"), dec(p[3])
        if churn <= 0 or cac <= 0 or arpa * gm <= 0:
            emit({"status": "error", "message": "arpa, gross_margin, churn, and cac must be > 0"}, args.json)
            return 2
        monthly_gm = arpa * gm
        ltv = monthly_gm / churn
        ratio = ltv / cac
        payback = cac / monthly_gm
        emit({
            "status": "ok",
            "ltv": q2(ltv),
            "cac": q2(cac),
            "ltv_to_cac": q2(ratio),
            "cac_payback_months": q2(payback),
        }, args.json)
        return 0

    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Sales Management Agent CLI (BizCraft)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor")
    p_doc.add_argument("--dir", default=".")
    p_doc.add_argument("--json", action="store_true")

    p_mem = sub.add_parser("memory")
    p_mem.add_argument("action", nargs="?", default="show", choices=["show", "set", "add"])
    p_mem.add_argument("params", nargs="*")
    p_mem.add_argument("--dir", default=".")
    p_mem.add_argument("--json", action="store_true")

    p_chk = sub.add_parser("check")
    p_chk.add_argument("file")
    p_chk.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD for past-due close checks")
    p_chk.add_argument("--max-discount", type=float, default=10.0, help="Max rep discount %% without approval")
    p_chk.add_argument("--min-margin", type=float, default=20.0, help="Minimum gross margin %% floor")
    p_chk.add_argument("--json", action="store_true")

    p_calc = sub.add_parser("calc")
    p_calc.add_argument("kind", choices=["margin", "discount-impact", "velocity", "coverage", "ltv-cac"])
    p_calc.add_argument("params", nargs="*")
    p_calc.add_argument("--json", action="store_true")

    return parser


def main() -> int:
    # Windows pipes default to a legacy code page, which breaks Arabic text and symbols in the output.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args()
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
