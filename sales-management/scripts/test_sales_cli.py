#!/usr/bin/env python3
"""Unit tests for sales-cli.py verifying Contract checks SC-01..SC-08 and calculators."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
CLI_PATH = SCRIPTS_DIR / "sales-cli.py"
CORPUS_DIR = SCRIPTS_DIR.parent / "assets" / "test-corpus"


def run_cli(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(CLI_PATH), *args, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.returncode, json.loads(proc.stdout)


def build_pipeline_xlsx(path: Path, hardcoded_total: bool) -> None:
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
  <sheets><sheet name="Pipeline" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets>
</workbook>"""
    tot_cell = '<c r="C3"><v>5000</v></c>' if hardcoded_total else '<c r="C3"><f>SUM(C2:C2)</f><v>5000</v></c>'
    sheet1 = f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    <row r="1">
      <c r="A1" t="inlineStr"><is><t>deal_id</t></is></c>
      <c r="B1" t="inlineStr"><is><t>stage</t></is></c>
      <c r="C1" t="inlineStr"><is><t>amount</t></is></c>
    </row>
    <row r="2">
      <c r="A2" t="inlineStr"><is><t>OPP-1</t></is></c>
      <c r="B2" t="inlineStr"><is><t>Proposal</t></is></c>
      <c r="C2"><v>5000</v></c>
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


class SalesCliTests(unittest.TestCase):
    def test_clean_pipeline_passes(self) -> None:
        code, res = run_cli("check", str(CORPUS_DIR / "clean-pipeline.csv"), "--as-of", "2026-04-01")
        self.assertEqual(code, 0)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["error_count"], 0)
        self.assertEqual(res["open_pipeline"], "13500.00")
        self.assertEqual(res["weighted_pipeline"], "8400.00")

    def test_violations_detected(self) -> None:
        code, res = run_cli(
            "check",
            str(CORPUS_DIR / "violations-pipeline.csv"),
            "--as-of", "2026-04-01",
            "--max-discount", "10",
            "--min-margin", "20",
        )
        self.assertEqual(code, 1)
        err_codes = {v["code"] for v in res["violations"]}
        warn_codes = {w["code"] for w in res["warnings"]}
        # SC-02 (Discovery in Commit), SC-03 (past-due close date), SC-04 (duplicate open customer+deal), SC-05 (discount & margin breach)
        self.assertTrue({"SC-02", "SC-03", "SC-04", "SC-05"}.issubset(err_codes))
        self.assertIn("SC-07", warn_codes)

    def test_xlsx_hardcoded_total_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad_pipe.xlsx"
            good = Path(tmp) / "good_pipe.xlsx"
            build_pipeline_xlsx(bad, hardcoded_total=True)
            build_pipeline_xlsx(good, hardcoded_total=False)

            code_b, res_b = run_cli("check", str(bad))
            self.assertEqual(code_b, 1)
            self.assertTrue(any(v["code"] == "SC-08" for v in res_b["violations"]))

            code_g, res_g = run_cli("check", str(good))
            self.assertEqual(code_g, 0)
            self.assertEqual(res_g["error_count"], 0)

    def test_discount_impact_and_ltv_cac(self) -> None:
        # 30% margin (100 price, 70 cost), 10% discount -> 33.33% profit drop, +50% volume required
        code, res = run_cli("calc", "discount-impact", "100", "70", "10")
        self.assertEqual(code, 0)
        self.assertEqual(res["gross_profit_drop_pct"], "33.33")
        self.assertEqual(res["required_volume_increase_pct"], "50.00")

        code2, res2 = run_cli("calc", "ltv-cac", "200", "80", "2", "1600")
        self.assertEqual(code2, 0)
        self.assertEqual(res2["ltv"], "8000.00")
        self.assertEqual(res2["ltv_to_cac"], "5.00")
        self.assertEqual(res2["cac_payback_months"], "10.00")


if __name__ == "__main__":
    unittest.main()
