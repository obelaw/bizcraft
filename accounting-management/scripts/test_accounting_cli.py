#!/usr/bin/env python3
"""Unit tests for accounting-cli.py verifying Contract checks AC-01..AC-08 and calculators."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
CLI_PATH = SCRIPTS_DIR / "accounting-cli.py"
CORPUS_DIR = SCRIPTS_DIR.parent / "assets" / "test-corpus"


def run_cli(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), *args, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    data = json.loads(proc.stdout)
    return proc.returncode, data


def build_minimal_xlsx(path: Path, hardcoded_total: bool) -> None:
    """Creates a minimal valid .xlsx file to test AC-08 formula vs hardcoded total inspection."""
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
  <sheets><sheet name="TB" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets>
</workbook>"""
    total_cells = (
        '<c r="B4"><v>1000</v></c><c r="C4"><v>1000</v></c>'
        if hardcoded_total
        else '<c r="B4"><f>SUM(B2:B3)</f><v>1000</v></c><c r="C4"><f>SUM(C2:C3)</f><v>1000</v></c>'
    )
    sheet1 = f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>account_name</t></is></c>
      <c r="B1" t="inlineStr"><is><t>debit</t></is></c>
      <c r="C1" t="inlineStr"><is><t>credit</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>Cash</t></is></c>
      <c r="B2"><v>1000</v></c>
      <c r="C2"><v>0</v></c>
    </row>
    <row r="3">
      <c r="A3" t="inlineStr"><is><t>Revenue</t></is></c>
      <c r="B3"><v>0</v></c>
      <c r="C3"><v>1000</v></c>
    </row>
    <row r="4">
      <c r="A4" t="inlineStr"><is><t>Total</t></is></c>
      {total_cells}
    </row>
  </sheetData>
</worksheet>"""
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/worksheets/sheet1.xml", sheet1)


class AccountingCliTests(unittest.TestCase):
    def test_doctor_and_memory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, doc = run_cli("doctor", "--dir", tmp)
            self.assertEqual(code, 0)
            self.assertFalse(doc["memory_configured"])

            code, _ = run_cli("memory", "set", "currency", "EGP", "--dir", tmp)
            self.assertEqual(code, 0)
            code, _ = run_cli("memory", "add", "Always use perpetual weighted-average", "--dir", tmp)
            self.assertEqual(code, 0)

            code, mem = run_cli("memory", "show", "--dir", tmp)
            self.assertEqual(code, 0)
            self.assertEqual(mem["profile"]["currency"], "EGP")
            self.assertIn("Always use perpetual weighted-average", mem["standing_rules"])

    def test_arabic_output_is_utf8(self) -> None:
        rule = "استخدم المتوسط المرجح دائمًا"
        with tempfile.TemporaryDirectory() as tmp:
            code, res = run_cli("memory", "add", rule, "--dir", tmp)
            self.assertEqual(code, 0)
            self.assertEqual(res["added_rule"], rule)

    def test_clean_journal_passes(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "clean-journal.csv"), "--period", "2026-03-01:2026-03-31")
        self.assertEqual(code, 0)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["imbalance"], "0.00")
        self.assertEqual(res["error_count"], 0)

    def test_out_of_period_detected(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "clean-journal.csv"), "--period", "2026-04-01:2026-04-30")
        self.assertEqual(code, 1)
        codes = {v["code"] for v in res["violations"]}
        self.assertIn("AC-05", codes)

    def test_transposition_and_summary_account_detected(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "transposition-error-tb.csv"))
        self.assertEqual(code, 1)
        by_code = {v["code"]: v for v in res["violations"]}
        self.assertIn("AC-01", by_code)
        self.assertIn("divisible by 9", by_code["AC-01"]["fix"])
        self.assertIn("AC-07", by_code)

    def test_xlsx_hardcoded_total_vs_formula(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_xlsx = Path(tmp) / "bad.xlsx"
            good_xlsx = Path(tmp) / "good.xlsx"
            build_minimal_xlsx(bad_xlsx, hardcoded_total=True)
            build_minimal_xlsx(good_xlsx, hardcoded_total=False)

            code_bad, res_bad = run_cli("check", str(bad_xlsx))
            self.assertEqual(code_bad, 1)
            self.assertTrue(any(v["code"] == "AC-08" for v in res_bad["violations"]))

            code_good, res_good = run_cli("check", str(good_xlsx))
            self.assertEqual(code_good, 0)
            self.assertEqual(res_good["error_count"], 0)

    def test_penny_allocation_exact_conservation(self) -> None:
        code, res = run_cli("calc", "penny-alloc", "100.00", "1", "1", "1")
        self.assertEqual(code, 0)
        self.assertEqual(res["sum_check"], "100.00")
        self.assertEqual(sorted(res["allocated"]), ["33.33", "33.33", "33.34"])


if __name__ == "__main__":
    unittest.main()
