#!/usr/bin/env python3
"""
inventory-cli.py — Cross-platform Agent-Native CLI for inventory-management (BizCraft Suite).
Zero external dependencies (Python stdlib: decimal, csv, zipfile, xml, json, math).

Commands:
  doctor [--dir <dir>] [--json]
  memory [show|set <key> <val>|add <rule>] [--dir <dir>] [--json]
  check <file.csv|file.xlsx> [--as-of YYYY-MM-DD] [--dead-days 90] [--json]
  calc <eoq|rop|fifo|wavg|turnover> [args...] [--json]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

MEMORY_FILENAME = ".bizcraft.json"
TOTAL_KEYWORDS = (
    "total", "subtotal", "grand total", "total valuation", "inventory total",
    "ending inventory", "إجمالي", "اجمالي", "المجموع", "إجمالي المخزون",
)


def dec(val: Any) -> Decimal:
    s = str(val).strip().replace(",", "").replace("$", "")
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
            "inventory_method": "Weighted-Average",
            "inventory_system": "Perpetual",
            "dead_stock_days": "90",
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
        "skill": "inventory-management",
        "suite": "bizcraft",
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "xlsx_xml_inspector": "ok",
        "decimal_engine": "ok",
        "memory_file": str(mem_path),
        "memory_configured": mem_path.exists(),
        "hint": "Ready." if mem_path.exists() else "Run `memory set inventory_method <FIFO|Weighted-Average>` and `memory set currency <ISO>` once confirmed.",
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
# 2. XLSX & CSV PARSER + INVENTORY CONTRACT CHECKS (IC-01 .. IC-08)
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
                                        "code": "IC-08",
                                        "severity": "error",
                                        "location": f"{sheet_label}!{ref}",
                                        "message": f"Inventory summary/total row contains hardcoded number ({val}) instead of a formula.",
                                        "fix": f"Replace {sheet_label}!{ref} with SUM/SUMIFS/SUMPRODUCT formula.",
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
    dead_days_limit = args.dead_days

    seen_keys: set[tuple[str, str, str]] = set()
    total_units = Decimal("0")
    total_valuation = Decimal("0")

    for row in rows:
        loc = f"row {row.get('__row__', '?')}"
        sku = pick(row, ("sku", "item_code", "product_code"))
        wh = pick(row, ("warehouse", "location", "wh_code", "bin")) or "DEFAULT"
        lot = pick(row, ("lot_number", "batch", "lot"))

        opening_raw = pick(row, ("opening_qty", "beg_qty"))
        in_raw = pick(row, ("in_qty", "received_qty", "receipts"))
        out_raw = pick(row, ("out_qty", "issued_qty", "issues"))
        on_hand_raw = pick(row, ("on_hand", "closing_qty", "qty_on_hand", "system_qty"))
        reserved_raw = pick(row, ("reserved", "reserved_qty", "allocated_qty"))
        avail_raw = pick(row, ("available", "available_qty"))

        cost_raw = pick(row, ("unit_cost", "avg_cost", "cost"))
        val_raw = pick(row, ("total_value", "inventory_value", "extended_cost"))
        nrv_raw = pick(row, ("nrv", "net_realizable_value"))
        write_down_raw = pick(row, ("write_down", "obsolescence_reserve"))

        rop_raw = pick(row, ("reorder_point", "rop"))
        idle_raw = pick(row, ("days_since_last_move", "idle_days", "days_idle"))
        expiry_str = pick(row, ("expiry_date", "expiration_date"))

        counted_raw = pick(row, ("counted_qty", "physical_qty"))
        var_reason = pick(row, ("variance_reason", "reason"))
        approved_by = pick(row, ("approved_by", "approver"))

        # IC-05: Duplicate (SKU, warehouse, lot) in snapshot/count sheets
        is_movement_log = bool(pick(row, ("tx_id", "movement_id", "doc_ref")))
        if sku and not is_movement_log:
            k = (sku.lower(), wh.lower(), lot.lower())
            if k in seen_keys:
                violations.append({
                    "code": "IC-05",
                    "severity": "error",
                    "location": loc,
                    "message": f"Duplicate SKU/location record ({sku} @ {wh}{f' lot {lot}' if lot else ''}).",
                    "fix": "Consolidate duplicate SKU rows per warehouse/lot to prevent double-counting stock valuation.",
                })
            seen_keys.add(k)

        try:
            on_hand = dec(on_hand_raw) if on_hand_raw != "" else Decimal("0")
            reserved = dec(reserved_raw) if reserved_raw != "" else Decimal("0")
            avail = dec(avail_raw) if avail_raw != "" else (on_hand - reserved)

            # IC-01: Negative stock on-hand or available
            if on_hand < 0 or avail < 0:
                violations.append({
                    "code": "IC-01",
                    "severity": "error",
                    "location": loc,
                    "message": f"Negative stock detected for {sku or 'item'} (on_hand={on_hand}, available={avail}).",
                    "fix": "Check for unposted Goods Receipt Note (GRN), wrong cutoff date, or over-allocated reservation.",
                })

            # IC-02: Stock rollforward & reservation math
            if opening_raw != "" and (in_raw != "" or out_raw != "") and on_hand_raw != "":
                expected_close = dec(opening_raw) + dec(in_raw or "0") - dec(out_raw or "0")
                if expected_close != on_hand:
                    violations.append({
                        "code": "IC-02",
                        "severity": "error",
                        "location": loc,
                        "message": f"Rollforward mismatch for {sku}: Opening({opening_raw}) + In({in_raw or 0}) - Out({out_raw or 0}) = {expected_close} != On_Hand({on_hand}).",
                        "fix": "Reconcile receipts, issues, and adjustments so Opening + In - Out equals Closing On-Hand.",
                    })

            if avail_raw != "" and on_hand_raw != "" and (on_hand - reserved) != dec(avail_raw):
                violations.append({
                    "code": "IC-02",
                    "severity": "error",
                    "location": loc,
                    "message": f"Available stock mismatch for {sku}: On_Hand({on_hand}) - Reserved({reserved}) != Available({avail_raw}).",
                    "fix": "Compute Available = On_Hand - Reserved via formula.",
                })

            # IC-03: Unit cost & extended valuation math
            if cost_raw != "":
                unit_cost = dec(cost_raw)
                if unit_cost < 0 or (unit_cost == 0 and on_hand > 0):
                    violations.append({
                        "code": "IC-03",
                        "severity": "error",
                        "location": loc,
                        "message": f"Invalid unit_cost ({cost_raw}) on stocked item {sku} (on_hand={on_hand}).",
                        "fix": "Assign valid landed unit cost (FIFO or Weighted-Average) > 0 for stocked items.",
                    })
                expected_val = (on_hand * unit_cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if val_raw != "":
                    actual_val = dec(val_raw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    if actual_val != expected_val:
                        violations.append({
                            "code": "IC-03",
                            "severity": "error",
                            "location": loc,
                            "message": f"Valuation mismatch for {sku}: On_Hand({on_hand}) * Unit_Cost({unit_cost}) = {q2(expected_val)} != Total_Value({q2(actual_val)}).",
                            "fix": "Replace manual valuation with `=ROUND(On_Hand * Unit_Cost, 2)` and tie total to GL Inventory.",
                        })
                    total_valuation += actual_val
                else:
                    total_valuation += expected_val

                # IC-04: Lower of Cost or NRV (IAS 2)
                if nrv_raw != "" and on_hand > 0:
                    nrv = dec(nrv_raw)
                    wd = dec(write_down_raw) if write_down_raw != "" else Decimal("0")
                    if nrv < unit_cost and wd <= 0:
                        req_wd = (unit_cost - nrv) * on_hand
                        violations.append({
                            "code": "IC-04",
                            "severity": "error",
                            "location": loc,
                            "message": f"IAS 2 breach on {sku}: Unit_Cost({q2(unit_cost)}) > NRV({q2(nrv)}) with no write-down booked.",
                            "fix": f"Book NRV write-down of {q2(req_wd)} (`DR Inventory Write-Down / COGS`, `CR Inventory Allowance`).",
                        })

            # IC-06: Reorder Point & Dead Stock alerts
            if rop_raw != "" and on_hand >= 0:
                rop = dec(rop_raw)
                if avail <= rop:
                    warnings.append({
                        "code": "IC-06",
                        "severity": "warning",
                        "location": loc,
                        "message": f"SKU {sku} available stock ({avail}) is at or below Reorder Point ({rop}).",
                        "fix": "Trigger replenishment Purchase Requisition / Production Order using EOQ.",
                    })

            if idle_raw != "" and on_hand > 0 and int(dec(idle_raw)) >= dead_days_limit:
                warnings.append({
                    "code": "IC-06",
                    "severity": "warning",
                    "location": loc,
                    "message": f"Dead/slow-moving stock on {sku}: {idle_raw} days without movement (on_hand={on_hand}).",
                    "fix": "Review for bundle promotion, liquidation, or obsolescence provision.",
                })

            # IC-07: Cycle count variance governance & expiry check
            if counted_raw != "" and on_hand_raw != "":
                counted = dec(counted_raw)
                if counted != on_hand and (not var_reason or not approved_by):
                    violations.append({
                        "code": "IC-07",
                        "severity": "error",
                        "location": loc,
                        "message": f"Unapproved physical count variance on {sku} (System={on_hand} vs Counted={counted}).",
                        "fix": "Document `variance_reason` and manager `approved_by` before posting shrinkage/surplus to Accounting.",
                    })

            if expiry_str and as_of and on_hand > 0:
                try:
                    exp_date = dt.date.fromisoformat(expiry_str)
                    if exp_date < as_of:
                        violations.append({
                            "code": "IC-07",
                            "severity": "error",
                            "location": loc,
                            "message": f"Expired stock on hand for {sku} (expiry {expiry_str} < {as_of.isoformat()}, qty={on_hand}).",
                            "fix": "Quarantine lot immediately, remove from `available` stock, and record write-off in Accounting.",
                        })
                except ValueError:
                    pass

            if on_hand > 0:
                total_units += on_hand

        except InvalidOperation:
            violations.append({
                "code": "IC-03",
                "severity": "error",
                "location": loc,
                "message": f"Invalid numeric quantity or cost field on {sku or loc}.",
                "fix": "Ensure all quantity and cost fields contain valid numbers.",
            })

    status = "ok" if not violations else "failed"
    emit({
        "status": status,
        "file": str(fpath),
        "rows_checked": len(rows),
        "total_units_on_hand": q2(total_units),
        "total_inventory_valuation": q2(total_valuation),
        "error_count": len(violations),
        "warning_count": len(warnings),
        "violations": violations,
        "warnings": warnings,
    }, args.json)
    return 0 if status == "ok" else 1


# ---------------------------------------------------------------------------
# 3. INVENTORY & REPLENISHMENT CALCULATORS
# ---------------------------------------------------------------------------

def parse_layers(layer_args: list[str]) -> list[list[Decimal]]:
    layers: list[list[Decimal]] = []
    for item in layer_args:
        q_str, c_str = item.split(":", 1)
        layers.append([dec(q_str), dec(c_str)])
    return layers


def cmd_calc(args: argparse.Namespace) -> int:
    k = args.kind
    p = args.params

    if k == "eoq":
        # calc eoq <annual_demand> <order_cost> <holding_cost_per_unit>
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc eoq <annual_demand> <order_cost> <holding_cost_per_unit>"}, args.json)
            return 2
        d, s, h = float(dec(p[0])), float(dec(p[1])), float(dec(p[2]))
        if d <= 0 or s <= 0 or h <= 0:
            emit({"status": "error", "message": "Demand, order_cost, and holding_cost must be > 0"}, args.json)
            return 2
        eoq = math.sqrt((2.0 * d * s) / h)
        orders_per_yr = d / eoq
        annual_cost = (d / eoq) * s + (eoq / 2.0) * h
        emit({
            "status": "ok",
            "eoq_units": q2(Decimal(str(eoq))),
            "orders_per_year": q2(Decimal(str(orders_per_yr))),
            "cycle_days": q2(Decimal(str(365.0 / orders_per_yr))),
            "total_annual_relevant_cost": q2(Decimal(str(annual_cost))),
        }, args.json)
        return 0

    if k == "rop":
        # calc rop <avg_daily_usage> <lead_time_days> [safety_stock]
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc rop <avg_daily_usage> <lead_time_days> [safety_stock]"}, args.json)
            return 2
        usage, lt = dec(p[0]), dec(p[1])
        ss = dec(p[2]) if len(p) > 2 else Decimal("0")
        rop = (usage * lt) + ss
        emit({
            "status": "ok",
            "lead_time_demand": q2(usage * lt),
            "safety_stock": q2(ss),
            "reorder_point_units": q2(rop),
        }, args.json)
        return 0

    if k == "fifo":
        # calc fifo <issue_qty> <qty1:cost1> <qty2:cost2> ...
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc fifo <issue_qty> <qty1:cost1> [qty2:cost2 ...]"}, args.json)
            return 2
        issue = dec(p[0])
        layers = parse_layers(p[1:])
        avail = sum(l[0] for l in layers)
        if issue > avail:
            emit({"status": "failed", "message": f"Issue qty ({issue}) exceeds available stock ({avail})."}, args.json)
            return 1
        rem = issue
        cogs = Decimal("0")
        for layer in layers:
            if rem <= 0:
                break
            take = min(layer[0], rem)
            cogs += take * layer[1]
            layer[0] -= take
            rem -= take
        end_val = sum(l[0] * l[1] for l in layers)
        end_qty = sum(l[0] for l in layers)
        emit({
            "status": "ok",
            "method": "FIFO",
            "issued_qty": q2(issue),
            "cogs": q2(cogs),
            "ending_qty": q2(end_qty),
            "ending_inventory_value": q2(end_val),
        }, args.json)
        return 0

    if k == "wavg":
        # calc wavg <issue_qty> <qty1:cost1> <qty2:cost2> ...
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc wavg <issue_qty> <qty1:cost1> [qty2:cost2 ...]"}, args.json)
            return 2
        issue = dec(p[0])
        layers = parse_layers(p[1:])
        total_q = sum(l[0] for l in layers)
        total_c = sum(l[0] * l[1] for l in layers)
        if issue > total_q or total_q <= 0:
            emit({"status": "failed", "message": f"Issue qty ({issue}) exceeds available stock ({total_q})."}, args.json)
            return 1
        avg_cost = total_c / total_q
        cogs = (issue * avg_cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        end_val = total_c.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) - cogs
        emit({
            "status": "ok",
            "method": "Weighted-Average",
            "weighted_unit_cost": f"{avg_cost:.4f}",
            "issued_qty": q2(issue),
            "cogs": q2(cogs),
            "ending_qty": q2(total_q - issue),
            "ending_inventory_value": q2(end_val),
        }, args.json)
        return 0

    if k == "turnover":
        # calc turnover <annual_cogs> <avg_inventory>
        if len(p) < 2:
            emit({"status": "error", "message": "Usage: calc turnover <annual_cogs> <avg_inventory>"}, args.json)
            return 2
        cogs, avg_inv = dec(p[0]), dec(p[1])
        if avg_inv <= 0 or cogs <= 0:
            emit({"status": "error", "message": "annual_cogs and avg_inventory must be > 0"}, args.json)
            return 2
        turns = cogs / avg_inv
        dii = Decimal("365") / turns
        emit({
            "status": "ok",
            "inventory_turnover": q2(turns),
            "days_in_inventory_dii": q2(dii),
        }, args.json)
        return 0

    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inventory Management Agent CLI (BizCraft)")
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
    p_chk.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD for expiry checks")
    p_chk.add_argument("--dead-days", type=int, default=90, help="Days without movement before dead-stock alert")
    p_chk.add_argument("--json", action="store_true")

    p_calc = sub.add_parser("calc")
    p_calc.add_argument("kind", choices=["eoq", "rop", "fifo", "wavg", "turnover"])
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
