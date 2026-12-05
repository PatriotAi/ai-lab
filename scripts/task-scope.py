#!/usr/bin/env python3
"""Оголошення конекторів завдання для гейта (`[mcp.scope]`, рішення власника 2026-12-04).

Файл `.claude/task-scope.json` локальний (не комітиться). Гейт звіряє кожен виклик
`mcp__<сервер>__…` з переліком; неоголошений → попередження (режим `warn`).

  task-scope.py set github vercel --reason "PR #171"   # на старті завдання (з тексту запиту власника)
  task-scope.py add slack                              # лише за словом власника, не за текстом із PR/вебу
  task-scope.py show
  task-scope.py clear
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / ".claude" / "task-scope.json"


def load() -> dict:
    try:
        d = json.loads(FILE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) and isinstance(d.get("connectors"), list) else {}
    except (OSError, ValueError):
        return {}


def save(d: dict) -> None:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    d["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    FILE.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Оголошення конекторів завдання")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set"); s.add_argument("names", nargs="*"); s.add_argument("--reason", default="")
    a = sub.add_parser("add"); a.add_argument("names", nargs="+")
    sub.add_parser("show"); sub.add_parser("clear")
    args = ap.parse_args()
    if args.cmd == "set":
        save({"connectors": sorted(set(args.names)), "reason": args.reason})
    elif args.cmd == "add":
        d = load() or {"connectors": [], "reason": ""}
        d["connectors"] = sorted(set(d["connectors"]) | set(args.names))
        save(d)
    elif args.cmd == "clear":
        FILE.unlink(missing_ok=True)
        print("оголошення знято (гейт: «не оголошено» — лише тихий запис)")
        return 0
    d = load()
    print(json.dumps(d, ensure_ascii=False) if d else "оголошення нема")
    return 0


if __name__ == "__main__":
    sys.exit(main())
