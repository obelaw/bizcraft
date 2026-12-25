#!/usr/bin/env python3
"""
bizcraft-cli.py — Umbrella CLI for the BizCraft Business Operations Skill Suite.
Manages shared company memory (.bizcraft.json) across all BizCraft skills
(Accounting, Sales, CRM, Inventory, Procurement, HR) and validates the suite.

Commands:
  doctor [--dir <project_dir>] [--json]
  memory [show|set <key> <val>|add <rule>] [--dir <project_dir>] [--json]
  suite-check [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

BIZCRAFT_MEMORY_FILE = ".bizcraft.json"
LEGACY_ACCT_MEMORY_FILE = ".accounting-memory.json"

DEFAULT_PROFILE: dict[str, Any] = {
    "company_name": None,
    "industry": None,
    "sales_model": None,          # e.g., B2B, B2C, SaaS, Retail, Manufacturing, Services
    "currency": None,             # ISO 4217 e.g., EGP, SAR, AED, USD
    "jurisdiction": None,         # Country / Tax Authority e.g., Egypt (ETA), Saudi Arabia (ZATCA)
    "accounting_standard": "IFRS",
    "vat_rate": None,
    "wht_rate": None,
    "inventory_method": None,     # FIFO, Weighted-Average, N/A
    "fiscal_year_start": "01-01",
}


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    print(f"STATUS: {payload.get('status', 'ok')}")
    for k, v in payload.items():
        if k == "status":
            continue
        print(f"{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v}")


def suite_root() -> Path:
    # e:/OBELAW/skills/bizcraft/scripts/bizcraft-cli.py -> e:/OBELAW/skills
    return Path(__file__).resolve().parents[2]


def load_shared_memory(target_dir: Path) -> tuple[Path, dict[str, Any]]:
    biz_path = target_dir / BIZCRAFT_MEMORY_FILE
    legacy_path = target_dir / LEGACY_ACCT_MEMORY_FILE
    data: dict[str, Any] = {"profile": dict(DEFAULT_PROFILE), "standing_rules": []}

    if legacy_path.exists() and not biz_path.exists():
        raw = json.loads(legacy_path.read_text(encoding="utf-8"))
        data["profile"].update(raw.get("profile", {}))
        data["standing_rules"] = list(raw.get("standing_rules", []))
        return biz_path, data

    if biz_path.exists():
        raw = json.loads(biz_path.read_text(encoding="utf-8"))
        data["profile"].update(raw.get("profile", {}))
        data["standing_rules"] = list(raw.get("standing_rules", []))
    return biz_path, data


def save_shared_memory(target_dir: Path, data: dict[str, Any]) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    biz_path = target_dir / BIZCRAFT_MEMORY_FILE
    biz_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return biz_path


def discover_skills(root: Path) -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        skill_md = child / "SKILL.md"
        if not skill_md.exists():
            continue
        lines = skill_md.read_text(encoding="utf-8").splitlines()
        refs_dir = child / "references"
        scripts_dir = child / "scripts"
        presets_dir = child / "assets" / "presets"
        skills.append({
            "skill": child.name,
            "skill_md_lines": len(lines),
            "references_count": len(list(refs_dir.glob("*.md"))) if refs_dir.exists() else 0,
            "scripts_count": len([p for p in scripts_dir.iterdir() if p.is_file()]) if scripts_dir.exists() else 0,
            "presets_count": len([p for p in presets_dir.iterdir() if p.is_file()]) if presets_dir.exists() else 0,
        })
    return skills


def cmd_doctor(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    root = suite_root()
    biz_path = target_dir / BIZCRAFT_MEMORY_FILE
    skills = discover_skills(root)
    payload = {
        "status": "ok",
        "suite": "bizcraft",
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "suite_root": str(root),
        "installed_skills": [s["skill"] for s in skills],
        "shared_memory_file": str(biz_path),
        "shared_memory_configured": biz_path.exists(),
        "hint": (
            "BizCraft suite ready."
            if biz_path.exists()
            else "Run `memory set currency <ISO>` and `memory set jurisdiction <COUNTRY>` once confirmed with the user."
        ),
    }
    emit(payload, args.json)
    return 0


def cmd_memory(args: argparse.Namespace) -> int:
    target_dir = Path(args.dir).resolve()
    biz_path, data = load_shared_memory(target_dir)

    if args.action == "show":
        emit({"status": "ok", "file": str(biz_path), **data}, args.json)
        return 0
    if args.action == "set":
        if len(args.params) < 2:
            emit({"status": "error", "message": "Usage: memory set <key> <value>"}, args.json)
            return 2
        key, val = args.params[0], " ".join(args.params[1:])
        data.setdefault("profile", {})[key] = val
        saved = save_shared_memory(target_dir, data)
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
        saved = save_shared_memory(target_dir, data)
        emit({"status": "ok", "added_rule": rule, "file": str(saved)}, args.json)
        return 0
    return 2


def cmd_suite_check(args: argparse.Namespace) -> int:
    root = suite_root()
    skills = discover_skills(root)
    violations: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

    for info in skills:
        sdir = root / info["skill"]
        smd = sdir / "SKILL.md"
        text = smd.read_text(encoding="utf-8")

        if not text.startswith("---\n"):
            violations.append({
                "skill": info["skill"],
                "code": "BC-01",
                "message": "SKILL.md is missing YAML frontmatter.",
                "fix": "Add `---\\nname: ...\\ndescription: ...\\n---` at the top of SKILL.md.",
            })
        else:
            fm_end = text.find("\n---", 4)
            fm = text[4:fm_end] if fm_end != -1 else ""
            m_name = re.search(r"^name:\s*(\S+)", fm, re.MULTILINE)
            if not m_name or m_name.group(1).strip() != info["skill"]:
                violations.append({
                    "skill": info["skill"],
                    "code": "BC-02",
                    "message": "Frontmatter `name` does not match skill directory name.",
                    "fix": f"Set `name: {info['skill']}` in {info['skill']}/SKILL.md.",
                })

        if info["skill_md_lines"] > 130:
            warnings.append({
                "skill": info["skill"],
                "code": "BC-03",
                "message": f"SKILL.md is {info['skill_md_lines']} lines (target <= 100 lines for router density).",
                "fix": "Move detailed tables/examples into `references/*.md` and route via `## What to read`.",
            })

        for match in link_pattern.finditer(text):
            target = match.group(1).strip()
            if "://" in target or target.startswith("#"):
                continue
            clean_rel = target.split("#", 1)[0]
            if clean_rel and not (sdir / clean_rel).exists():
                violations.append({
                    "skill": info["skill"],
                    "code": "BC-04",
                    "message": f"Broken relative link in SKILL.md: '{target}'.",
                    "fix": f"Create {(sdir / clean_rel)} or fix the link path.",
                })

    status = "ok" if not violations else "failed"
    emit({
        "status": status,
        "suite": "bizcraft",
        "skills_checked": len(skills),
        "skills": skills,
        "error_count": len(violations),
        "warning_count": len(warnings),
        "violations": violations,
        "warnings": warnings,
    }, args.json)
    return 0 if status == "ok" else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="BizCraft Suite Umbrella CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor")
    p_doc.add_argument("--dir", default=".")
    p_doc.add_argument("--json", action="store_true")

    p_mem = sub.add_parser("memory")
    p_mem.add_argument("action", nargs="?", default="show", choices=["show", "set", "add"])
    p_mem.add_argument("params", nargs="*")
    p_mem.add_argument("--dir", default=".")
    p_mem.add_argument("--json", action="store_true")

    p_chk = sub.add_parser("suite-check")
    p_chk.add_argument("--json", action="store_true")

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
    if args.command == "suite-check":
        return cmd_suite_check(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
