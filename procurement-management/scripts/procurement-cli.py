#!/usr/bin/env python3
"""
procurement-cli.py — Cross-platform Agent-Native CLI for procurement-management (BizCraft Suite).
Zero external dependencies (Python stdlib: decimal, csv, zipfile, xml, json).

Commands:
  doctor [--dir <dir>] [--json]
  memory [show|set <key> <val>|add <rule>] [--dir <dir>] [--json]
  check <file.csv|file.xlsx> [--as-of YYYY-MM-DD] [--price-tol-pct 1.0] [--qty-tol-pct 0.0] [--approval-threshold 5000] [--json]
  calc <three-way-match|landed-cost|early-discount|vendor-score> [args...] [--json]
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
TOTAL_KEYWORDS = (
    "total", "subtotal", "grand total", "po total", "landed cost total",
    "spend total", "invoice total", "إجمالي", "اجمالي", "المجموع",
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
            "vat_rate": None,
            "wht_rate": None,
            "po_approval_threshold": "5000",
            "price_tolerance_pct": "1.0",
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
        "skill": "procurement-management",
        "suite": "bizcraft",
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "xlsx_xml_inspector": "ok",
        "decimal_engine": "ok",
        "memory_file": str(mem_path),
        "memory_configured": mem_path.exists(),
        "hint": "Ready." if mem_path.exists() else "Run `memory set currency <ISO>` and `memory set jurisdiction <COUNTRY>` once confirmed.",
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
# 2. XLSX & CSV PARSER + PROCUREMENT CONTRACT CHECKS (PC-01 .. PC-08)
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
                                        "code": "PC-08",
                                        "severity": "error",
                                        "location": f"{sheet_label}!{ref}",
                                        "message": f"Procurement summary/total row contains hardcoded number ({val}) instead of a formula.",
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

    price_tol = Decimal(str(args.price_tol_pct)) / Decimal("100")
    qty_tol = Decimal(str(args.qty_tol_pct)) / Decimal("100")
    appr_thresh = Decimal(str(args.approval_threshold))
    as_of = dt.date.fromisoformat(args.as_of) if args.as_of else None
    avl_allowed = {"approved", "preferred"}

    seen_vendor_bills: set[tuple[str, str]] = set()
    total_po_spend = Decimal("0")
    total_invoiced = Decimal("0")

    for row in rows:
        loc = f"row {row.get('__row__', '?')}"
        po_no = pick(row, ("po_number", "po_id", "po_no"))
        line_no = pick(row, ("line_no", "line", "item_line")) or "1"
        vendor = pick(row, ("vendor", "supplier", "vendor_name", "vendor_id"))
        inv_no = pick(row, ("vendor_invoice_no", "invoice_no", "bill_no"))
        po_exempt = pick(row, ("po_exempt", "exempt")).lower() in ("true", "yes", "1")
        is_advance = pick(row, ("advance_payment", "is_advance")).lower() in ("true", "yes", "1")

        po_qty_raw = pick(row, ("po_qty", "ordered_qty"))
        po_price_raw = pick(row, ("po_unit_price", "po_price", "contract_price"))
        grn_qty_raw = pick(row, ("grn_qty", "received_qty"))
        inv_qty_raw = pick(row, ("invoiced_qty", "billed_qty", "inv_qty"))
        inv_price_raw = pick(row, ("invoice_unit_price", "inv_price", "billed_price"))
        inv_amt_raw = pick(row, ("invoice_net_amount", "net_amount", "po_amount", "amount"))

        requester = pick(row, ("requested_by", "requester", "buyer"))
        approver = pick(row, ("approved_by", "approver"))

        inc_rec_vat = pick(row, ("includes_recoverable_vat",)).lower() in ("true", "yes", "1")
        wht_rate_raw = pick(row, ("wht_rate", "wht_pct"))
        wht_amt_raw = pick(row, ("wht_amount", "wht_deducted"))

        promised_str = pick(row, ("promised_date", "expected_delivery_date"))
        delivered_str = pick(row, ("actual_delivery_date", "grn_date", "received_date"))
        vendor_status = pick(row, ("vendor_status", "supplier_status", "avl_status")).lower()
        cert_exp_str = pick(row, ("cert_expiry", "certification_expiry"))
        moq_raw = pick(row, ("moq", "min_order_qty"))

        # PC-09: Approved Vendor List (AVL) & Certification Expiry Rule
        if vendor_status and vendor_status not in avl_allowed:
            violations.append({
                "code": "PC-09",
                "severity": "error",
                "location": loc,
                "message": f"AVL breach: Supplier '{vendor or 'unknown'}' has status '{vendor_status}' (must be Approved or Preferred).",
                "fix": "Block PO/bill for Blacklisted, On-Hold, or Prospect suppliers; complete formal vendor onboarding or re-approval first.",
            })

        if cert_exp_str and as_of:
            try:
                if dt.date.fromisoformat(cert_exp_str) < as_of:
                    violations.append({
                        "code": "PC-09",
                        "severity": "error",
                        "location": loc,
                        "message": f"Supplier compliance certification expired ({cert_exp_str} < {as_of.isoformat()}).",
                        "fix": "Place vendor On-Hold until renewed compliance certification is verified.",
                    })
            except ValueError:
                pass

        # PC-05: Duplicate vendor invoice check (only when single-line or line 1 without line column)
        if vendor and inv_no:
            bill_key = (vendor.lower(), inv_no.lower(), line_no)
            if bill_key in seen_vendor_bills:
                violations.append({
                    "code": "PC-05",
                    "severity": "error",
                    "location": loc,
                    "message": f"Duplicate vendor bill line detected ({vendor} / invoice '{inv_no}' / line {line_no}).",
                    "fix": "Block duplicate vendor invoice entry to prevent double payment.",
                })
            seen_vendor_bills.add(bill_key)

        # PC-04: No-PO-No-Pay (Maverick spend)
        if inv_no and not po_no and not po_exempt:
            violations.append({
                "code": "PC-04",
                "severity": "error",
                "location": loc,
                "message": f"Vendor invoice '{inv_no}' ({vendor or 'unknown'}) has no linked `po_number` and is not marked `po_exempt`.",
                "fix": "Enforce No-PO-No-Pay: link an approved PO or document explicit policy exemption (`po_exempt=true` for utilities/rent/statutory fees).",
            })

        try:
            po_qty = dec(po_qty_raw) if po_qty_raw != "" else Decimal("0")
            po_price = dec(po_price_raw) if po_price_raw != "" else Decimal("0")
            grn_qty = dec(grn_qty_raw) if grn_qty_raw != "" else Decimal("0")
            inv_qty = dec(inv_qty_raw) if inv_qty_raw != "" else Decimal("0")
            inv_price = dec(inv_price_raw) if inv_price_raw != "" else Decimal("0")
            net_amt = dec(inv_amt_raw) if inv_amt_raw != "" else (
                (inv_qty * inv_price) if (inv_qty > 0 and inv_price > 0) else (po_qty * po_price)
            )

            # PC-01: 3-Way Match Quantity checks & PC-10 MOQ constraint
            if moq_raw != "" and po_qty > 0:
                moq = dec(moq_raw)
                if po_qty < moq:
                    violations.append({
                        "code": "PC-10",
                        "severity": "error",
                        "location": loc,
                        "message": f"PO Qty ({po_qty}) is below supplier Minimum Order Quantity MOQ ({moq}).",
                        "fix": "Increase order quantity to meet item purchasing profile MOQ or log an approved supplier waiver.",
                    })

            if inv_qty_raw != "" and grn_qty_raw != "" and not is_advance:
                if inv_qty > grn_qty:
                    violations.append({
                        "code": "PC-01",
                        "severity": "error",
                        "location": loc,
                        "message": f"3-Way Match quantity breach on {po_no or inv_no}: Invoiced Qty ({inv_qty}) > GRN Received Qty ({grn_qty}).",
                        "fix": "Place invoice on payment hold; never pay for unreceived goods (or classify explicitly as `advance_payment=true` to Vendor Advances).",
                    })

            if grn_qty_raw != "" and po_qty_raw != "" and po_qty > 0:
                max_allowed_qty = po_qty * (Decimal("1") + qty_tol)
                if grn_qty > max_allowed_qty:
                    violations.append({
                        "code": "PC-01",
                        "severity": "error",
                        "location": loc,
                        "message": f"Over-delivery on {po_no}: GRN Qty ({grn_qty}) exceeds PO Qty ({po_qty}) above tolerance ({q2(qty_tol*100)}%).",
                        "fix": "Return excess unapproved goods to vendor or issue an approved PO amendment.",
                    })

            # PC-02: 3-Way Match Price & Extended Amount checks
            if inv_price_raw != "" and po_price_raw != "" and po_price > 0:
                max_price = po_price * (Decimal("1") + price_tol)
                if inv_price > max_price:
                    violations.append({
                        "code": "PC-02",
                        "severity": "error",
                        "location": loc,
                        "message": f"3-Way Match price breach on {po_no or inv_no}: Invoice Price ({q2(inv_price)}) > PO Price ({q2(po_price)}) beyond {q2(price_tol*100)}% tolerance.",
                        "fix": "Hold invoice and request a vendor credit note for the price overcharge, or approve a formal PO price revision.",
                    })

            if inv_qty_raw != "" and inv_price_raw != "" and inv_amt_raw != "":
                expected_net = (inv_qty * inv_price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                actual_net = net_amt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if expected_net != actual_net:
                    violations.append({
                        "code": "PC-02",
                        "severity": "error",
                        "location": loc,
                        "message": f"Invoice line extension mismatch: {inv_qty} * {q2(inv_price)} = {q2(expected_net)} != {q2(actual_net)}.",
                        "fix": "Correct invoice net amount formula `=ROUND(Invoiced_Qty * Invoice_Unit_Price, 2)`.",
                    })

            # PC-03: Segregation of Duties & Approval Threshold
            if requester and approver and requester.strip().lower() == approver.strip().lower():
                violations.append({
                    "code": "PC-03",
                    "severity": "error",
                    "location": loc,
                    "message": f"Maker-Checker violation: `{requester}` both requested/bought and approved {po_no or inv_no}.",
                    "fix": "Require an independent authorized manager in `approved_by` (Segregation of Duties).",
                })

            if net_amt >= appr_thresh and ("approved_by" in row or "approver" in row) and not approver:
                violations.append({
                    "code": "PC-03",
                    "severity": "error",
                    "location": loc,
                    "message": f"Order/bill amount ({q2(net_amt)}) >= threshold ({q2(appr_thresh)}) is missing `approved_by`.",
                    "fix": "Obtain authorized approval according to the Delegation of Authority (DoA) matrix.",
                })

            # PC-06: Recoverable VAT in Landed Cost / Missing WHT
            if inc_rec_vat:
                violations.append({
                    "code": "PC-06",
                    "severity": "error",
                    "location": loc,
                    "message": "Recoverable Input VAT is mixed into unit/landed cost.",
                    "fix": "Book recoverable Input VAT to `1320 Input VAT Receivable` and exclude it from inventory/asset cost.",
                })

            if wht_rate_raw != "" and dec(wht_rate_raw) > 0 and net_amt > 0:
                wht_amt = dec(wht_amt_raw) if wht_amt_raw != "" else Decimal("0")
                if wht_amt <= 0:
                    violations.append({
                        "code": "PC-06",
                        "severity": "error",
                        "location": loc,
                        "message": f"Statutory WHT rate ({wht_rate_raw}%) specified on {inv_no or po_no} but `wht_amount` is 0/missing.",
                        "fix": "Deduct Withholding Tax from net vendor payout and credit `2320 WHT Payable`.",
                    })

            # PC-07: Vendor OTIF / Late delivery warning
            if promised_str and delivered_str:
                try:
                    p_d = dt.date.fromisoformat(promised_str)
                    a_d = dt.date.fromisoformat(delivered_str)
                    if a_d > p_d:
                        late_days = (a_d - p_d).days
                        warnings.append({
                            "code": "PC-07",
                            "severity": "warning",
                            "location": loc,
                            "message": f"Late vendor delivery on {po_no or vendor}: {late_days} days past promised date ({promised_str}).",
                            "fix": "Log OTIF miss in vendor scorecard and review lead-time / safety-stock buffer in Inventory.",
                        })
                except ValueError:
                    pass

            if po_qty > 0 and po_price > 0:
                total_po_spend += po_qty * po_price
            if inv_no and net_amt > 0:
                total_invoiced += net_amt

        except InvalidOperation:
            violations.append({
                "code": "PC-02",
                "severity": "error",
                "location": loc,
                "message": "Non-numeric quantity, price, or amount in procurement record.",
                "fix": "Ensure all quantity and monetary fields contain valid numeric values.",
            })

    status = "ok" if not violations else "failed"
    emit({
        "status": status,
        "file": str(fpath),
        "rows_checked": len(rows),
        "total_po_spend": q2(total_po_spend),
        "total_invoiced_net": q2(total_invoiced),
        "error_count": len(violations),
        "warning_count": len(warnings),
        "violations": violations,
        "warnings": warnings,
    }, args.json)
    return 0 if status == "ok" else 1


# ---------------------------------------------------------------------------
# 3. PROCUREMENT & AP CALCULATORS
# ---------------------------------------------------------------------------

def cmd_calc(args: argparse.Namespace) -> int:
    k = args.kind
    p = args.params

    if k == "three-way-match":
        # calc three-way-match <po_qty> <po_price> <grn_qty> <inv_qty> <inv_price> [price_tol_pct]
        if len(p) < 5:
            emit({"status": "error", "message": "Usage: calc three-way-match <po_qty> <po_price> <grn_qty> <inv_qty> <inv_price> [price_tol_pct]"}, args.json)
            return 2
        po_q, po_p, grn_q, inv_q, inv_p = dec(p[0]), dec(p[1]), dec(p[2]), dec(p[3]), dec(p[4])
        tol = (dec(p[5]) / Decimal("100")) if len(p) > 5 else Decimal("0.01")
        reasons: list[str] = []
        if inv_q > grn_q:
            reasons.append(f"Invoiced qty ({inv_q}) exceeds received GRN qty ({grn_q})")
        if grn_q > po_q:
            reasons.append(f"Received GRN qty ({grn_q}) exceeds ordered PO qty ({po_q})")
        if po_p > 0 and inv_p > po_p * (Decimal("1") + tol):
            reasons.append(f"Invoice unit price ({q2(inv_p)}) exceeds PO price ({q2(po_p)}) beyond {q2(tol*100)}% tolerance")
        verdict = "MATCHED" if not reasons else "HOLD"
        emit({
            "status": "ok" if verdict == "MATCHED" else "failed",
            "verdict": verdict,
            "approved_payable_net": q2(min(inv_q, grn_q) * min(inv_p, po_p * (Decimal("1") + tol))) if verdict == "MATCHED" else "0.00",
            "billed_net": q2(inv_q * inv_p),
            "hold_reasons": reasons,
        }, args.json)
        return 0 if verdict == "MATCHED" else 1

    if k == "landed-cost":
        # calc landed-cost <fob_total> <freight> <customs> <insurance> <non_rec_tax> <units>
        if len(p) < 6:
            emit({"status": "error", "message": "Usage: calc landed-cost <fob_total> <freight> <customs> <insurance> <non_rec_tax> <units>"}, args.json)
            return 2
        fob, frt, cust, ins, tax, units = dec(p[0]), dec(p[1]), dec(p[2]), dec(p[3]), dec(p[4]), dec(p[5])
        if units <= 0:
            emit({"status": "error", "message": "units must be > 0"}, args.json)
            return 2
        total_lc = fob + frt + cust + ins + tax
        unit_lc = total_lc / units
        uplift_pct = (((total_lc - fob) / fob) * Decimal("100")) if fob > 0 else Decimal("0")
        emit({
            "status": "ok",
            "fob_total": q2(fob),
            "total_landed_cost": q2(total_lc),
            "unit_landed_cost": f"{unit_lc:.4f}",
            "landed_uplift_pct": q2(uplift_pct),
        }, args.json)
        return 0

    if k == "early-discount":
        # calc early-discount <discount_pct> <discount_days> <net_days>
        if len(p) < 3:
            emit({"status": "error", "message": "Usage: calc early-discount <discount_pct> <discount_days> <net_days>"}, args.json)
            return 2
        d_pct, d_days, net_days = dec(p[0]) / Decimal("100"), dec(p[1]), dec(p[2])
        if net_days <= d_days or d_pct <= 0 or d_pct >= 1:
            emit({"status": "error", "message": "Require 0 < discount_pct < 100 and net_days > discount_days"}, args.json)
            return 2
        apr = (d_pct / (Decimal("1") - d_pct)) * (Decimal("365") / (net_days - d_days)) * Decimal("100")
        emit({
            "status": "ok",
            "terms": f"{p[0]}/{p[1]} Net {p[2]}",
            "implied_annualized_return_pct": q2(apr),
            "recommendation": "Take early discount if implied return exceeds cost of capital / borrowing rate.",
        }, args.json)
        return 0

    if k == "vendor-score":
        # calc vendor-score <quality_0_100> <otif_0_100> <price_0_100> <service_0_100>
        if len(p) < 4:
            emit({"status": "error", "message": "Usage: calc vendor-score <quality> <otif> <price> <service>"}, args.json)
            return 2
        qual, otif, prc, srv = dec(p[0]), dec(p[1]), dec(p[2]), dec(p[3])
        score = (qual * Decimal("0.35")) + (otif * Decimal("0.30")) + (prc * Decimal("0.25")) + (srv * Decimal("0.10"))
        tier = (
            "A (Strategic Preferred)" if score >= 85
            else "B (Approved)" if score >= 70
            else "C (Probation / Corrective Action)" if score >= 55
            else "D (Disqualify / Replace)"
        )
        emit({"status": "ok", "weighted_score": q2(score), "tier": tier}, args.json)
        return 0

    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Procurement Management Agent CLI (BizCraft)")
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
    p_chk.add_argument("--as-of", default=None, help="Reference date YYYY-MM-DD for vendor certification expiry checks")
    p_chk.add_argument("--price-tol-pct", type=float, default=1.0)
    p_chk.add_argument("--qty-tol-pct", type=float, default=0.0)
    p_chk.add_argument("--approval-threshold", type=float, default=5000.0)
    p_chk.add_argument("--json", action="store_true")

    p_calc = sub.add_parser("calc")
    p_calc.add_argument("kind", choices=["three-way-match", "landed-cost", "early-discount", "vendor-score"])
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
