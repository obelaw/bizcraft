#!/usr/bin/env python3
"""Unit tests for inventory-cli.py verifying Contract checks IC-01..IC-08 and calculators."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
CLI_PATH = SCRIPTS_DIR / "inventory-cli.py"
CORPUS_DIR = SCRIPTS_DIR.parent / "assets" / "test-corpus"


def run_cli(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), *args, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.returncode, json.loads(proc.stdout)


def build_stock_xlsx(path: Path, hardcoded_total: bool) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheets><sheet name="Stock" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets>
</workbook>"""
    tot_cell = '<c r="D3"><v>2000</v></c>' if hardcoded_total else '<c r="D3"><f>SUM(D2:D2)</f><v>2000</v></c>'
    sheet1 = f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>sku</t></is></c>
      <c r="B1" t="inlineStr"><is><t>on_hand</t></is></c>
      <c r="C1" t="inlineStr"><is><t>unit_cost</t></is></c>
      <c r="D1" t="inlineStr"><is><t>total_value</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>SKU-1</t></is></c>
      <c r="B2"><v>20</v></c>
      <c r="C2"><v>100</v></c>
      <c r="D2"><v>2000</v></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Total</t></is></c>
      <c r="B3" t="inlineStr"><is><t></t></is></c>
      <c r="C3" t="inlineStr"><is><t></t></is></c>
      {tot_cell}
    </row>
  </sheetData>
</worksheet>"""
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/worksheets/sheet1.xml", sheet1)


class InventoryCliTests(unittest.TestCase):
    def test_clean_stock_passes(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "clean-stock.csv"))
        self.assertEqual(code, 0)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["error_count"], 0)
        self.assertEqual(res["total_units_on_hand"], "310.00")
        self.assertEqual(res["total_inventory_valuation"], "7250.00")

    def test_violations_detected(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "violations-stock.csv"), "--as-of", "2026-04-01")
        self.assertEqual(code, 1)
        codes = {v["code"] for v in res["violations"]}
        # IC-01 negative stock, IC-02 rollforward mismatch, IC-03 valuation mismatch, IC-04 NRV<Cost, IC-05 duplicate SKU, IC-07 unapproved count variance
        self.assertTrue({"IC-01", "IC-02", "IC-03", "IC-04", "IC-05", "IC-07"}.issubset(codes))

    def test_xlsx_hardcoded_total_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad_stock.xlsx"
            good = Path(tmp) / "good_stock.xlsx"
            build_stock_xlsx(bad, hardcoded_total=True)
            build_stock_xlsx(good, hardcoded_total=False)

            code_b, res_b = run_cli("check", str(bad))
            self.assertEqual(code_b, 1)
            self.assertTrue(any(v["code"] == "IC-08" for v in res_b["violations"]))

            code_g, res_g = run_cli("check", str(good))
            self.assertEqual(code_g, 0)
            self.assertEqual(res_g["error_count"], 0)

    def test_fifo_wavg_eoq_and_rop_calculators(self) -> None:
        # Houston Electronics classic book test: 100@10, 200@11, 300@12, 400@13 (1000 units = $12,000), issue 550 units -> ending 450
        # Under FIFO: 100*10 + 200*11 + 250*12 = 1000 + 2200 + 3000 = 6200 COGS; Ending = 50*12 + 400*13 = 600 + 5200 = 5800
        code_f, res_f = run_cli("calc", "fifo", "550", "100:10", "200:11", "300:12", "400:13")
        self.assertEqual(code_f, 0)
        self.assertEqual(res_f["cogs"], "6200.00")
        self.assertEqual(res_f["ending_inventory_value"], "5800.00")

        # Weighted Avg: 12000 / 1000 = 12.00 -> 550*12 = 6600 COGS, Ending = 5400
        code_w, res_w = run_cli("calc", "wavg", "550", "100:10", "200:11", "300:12", "400:13")
        self.assertEqual(code_w, 0)
        self.assertEqual(res_w["cogs"], "6600.00")
        self.assertEqual(res_w["ending_inventory_value"], "5400.00")

        # EOQ: D=10000, S=50, H=4 -> sqrt(1,000,000 / 4) = 500 units
        code_e, res_e = run_cli("calc", "eoq", "10000", "50", "4")
        self.assertEqual(code_e, 0)
        self.assertEqual(res_e["eoq_units"], "500.00")

        # ROP: 20/day * 7 days + 30 SS = 170
        code_r, res_r = run_cli("calc", "rop", "20", "7", "30")
        self.assertEqual(code_r, 0)
        self.assertEqual(res_r["reorder_point_units"], "170.00")


if __name__ == "__main__":
    unittest.main()
