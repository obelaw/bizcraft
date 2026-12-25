#!/usr/bin/env python3
"""Unit tests for procurement-cli.py verifying Contract checks PC-01..PC-08 and calculators."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
CLI_PATH = SCRIPTS_DIR / "procurement-cli.py"
CORPUS_DIR = SCRIPTS_DIR.parent / "assets" / "test-corpus"


def run_cli(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), *args, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.returncode, json.loads(proc.stdout)


def build_p2p_xlsx(path: Path, hardcoded_total: bool) -> None:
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
  <sheets><sheet name="POs" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets>
</workbook>"""
    tot_cell = '<c r="C3"><v>3000</v></c>' if hardcoded_total else '<c r="C3"><f>SUM(C2:C2)</f><v>3000</v></c>'
    sheet1 = f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>po_number</t></is></c>
      <c r="B1" t="inlineStr"><is><t>vendor</t></is></c>
      <c r="C1" t="inlineStr"><is><t>po_amount</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>PO-1</t></is></c>
      <c r="B2" t="inlineStr"><is><t>Vendor A</t></is></c>
      <c r="C2"><v>3000</v></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Total</t></is></c>
      <c r="B3" t="inlineStr"><is><t></t></is></c>
      {tot_cell}
    </row>
  </sheetData>
</worksheet>"""
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/worksheets/sheet1.xml", sheet1)


class ProcurementCliTests(unittest.TestCase):
    def test_clean_p2p_passes(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "clean-p2p.csv"))
        self.assertEqual(code, 0)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["error_count"], 0)
        self.assertEqual(res["total_invoiced_net"], "6000.00")

    def test_violations_detected(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "violations-p2p.csv"))
        self.assertEqual(code, 1)
        err_codes = {v["code"] for v in res["violations"]}
        warn_codes = {w["code"] for w in res["warnings"]}
        # PC-01..PC-06 + PC-09 (Blacklisted AVL) + PC-10 (po_qty < moq)
        self.assertTrue({"PC-01", "PC-02", "PC-03", "PC-04", "PC-05", "PC-06", "PC-09", "PC-10"}.issubset(err_codes))
        self.assertIn("PC-07", warn_codes)

    def test_xlsx_hardcoded_total_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad_p2p.xlsx"
            good = Path(tmp) / "good_p2p.xlsx"
            build_p2p_xlsx(bad, hardcoded_total=True)
            build_p2p_xlsx(good, hardcoded_total=False)

            code_b, res_b = run_cli("check", str(bad))
            self.assertEqual(code_b, 1)
            self.assertTrue(any(v["code"] == "PC-08" for v in res_b["violations"]))

            code_g, res_g = run_cli("check", str(good))
            self.assertEqual(code_g, 0)
            self.assertEqual(res_g["error_count"], 0)

    def test_calculators(self) -> None:
        # 2/10 Net 30 -> 37.24% annualized return
        code_d, res_d = run_cli("calc", "early-discount", "2", "10", "30")
        self.assertEqual(code_d, 0)
        self.assertEqual(res_d["implied_annualized_return_pct"], "37.24")

        # 3-way match HOLD when invoiced 100 > received 80
        code_m, res_m = run_cli("calc", "three-way-match", "100", "50", "80", "100", "50")
        self.assertEqual(code_m, 1)
        self.assertEqual(res_m["verdict"], "HOLD")

        # Landed cost: 10000 FOB + 1200 freight + 800 customs + 200 ins + 0 tax = 12200 / 100 units = 122.0000 (22% uplift)
        code_l, res_l = run_cli("calc", "landed-cost", "10000", "1200", "800", "200", "0", "100")
        self.assertEqual(code_l, 0)
        self.assertEqual(res_l["total_landed_cost"], "12200.00")
        self.assertEqual(res_l["landed_uplift_pct"], "22.00")


if __name__ == "__main__":
    unittest.main()
