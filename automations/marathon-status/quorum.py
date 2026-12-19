#!/usr/bin/env python3
"""quorum.py — кворум злиття навички марафону з вердиктів рецензента в `docs/reviews/*.md` → JSON.

ЄДИНА ВІДПОВІДАЛЬНІСТЬ. Знайти в документах рев'ю блоки вердикту й порахувати кворум за
формулою, прийнятою власником (2026-12-19, ключ claude-night-2026-12-20-0019). Кворум є лише
тоді, коли пройдено ВСІ вісім критеріїв:
  C1 security ≥ 91 · C2 reviewer ≥ 91 · C3 verify ≥ 91 (з 100)
  C4 рецензент не автор · C5 CI зелений · C6 `maintain.py verify` без помилок
  C7 guard: 0 втрачено · C8 треди Codex закрито (0 відкритих)
Бракує поля чи тип не той → критерій `unknown`, і кворуму НЕМАЄ (fail-closed).
Нічого не змінює й у мережу не ходить.

ФОРМАТ БЛОКУ (у будь-якому .md; JSON усередині огородженого блоку з міткою `marathon-verdict`):
    ```marathon-verdict
    {"pr": 231, "skills": ["workflow-orchestration"], "date": "2026-12-20",
     "author": "session_…", "reviewer": "session_…",
     "scores": {"security": 93, "reviewer": 92, "verify": 95},
     "ci": "green", "maintain_verify_errors": 0, "guard_lost": 0, "codex_threads_open": 0}
    ```
`--pr-status` (вихід pr-status.py): живий CI перекриває задекларований — задекларовано green, а
живий red → C5 провалено з поясненням.

  quorum.py [--pr-status P.json] [--require N] [--json OUT] [ШЛЯХ ...]   (типово docs/reviews/)
Код виходу: 0 — розібрано; 1 — є зіпсований блок АБО `--require N` без кворуму; 2 — помилка аргументів.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

BLOCK_RE = re.compile(r"^```marathon-verdict[ \t]*\n(.*?)^```[ \t]*$", re.DOTALL | re.MULTILINE)
CTRL_RE = re.compile(r"[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
THRESHOLD = 91
SCORES = ("security", "reviewer", "verify")
CRITERIA = {
    "C1": "security ≥ 91", "C2": "reviewer ≥ 91", "C3": "verify ≥ 91",
    "C4": "рецензент не автор", "C5": "CI зелений", "C6": "maintain.py verify без помилок",
    "C7": "guard: 0 втрачено", "C8": "треди Codex закрито",
}


def clean(text, limit: int = 120) -> str:
    text = CTRL_RE.sub(" ", str(text or ""))
    return text if len(text) <= limit else text[: limit - 1] + "…"


def is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_count(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def zero(v) -> str:
    return "unknown" if not is_count(v) else ("pass" if v == 0 else "fail")


def evaluate(v: dict, live) -> dict:  # live: dict · None (без pr-status) · False (PR у ньому немає)
    res, notes = {}, []
    scores = v.get("scores") if isinstance(v.get("scores"), dict) else {}
    for code, key in zip(("C1", "C2", "C3"), SCORES):
        s = scores.get(key)
        res[code] = "unknown" if not is_num(s) or not 0 <= s <= 100 else ("pass" if s >= THRESHOLD else "fail")
    a, r = v.get("author"), v.get("reviewer")
    if not isinstance(a, str) or not isinstance(r, str) or not a.strip() or not r.strip():
        res["C4"] = "unknown"
    else:
        res["C4"] = "fail" if a.strip().lower() == r.strip().lower() else "pass"
    declared = v.get("ci")
    res["C5"] = "unknown" if not isinstance(declared, str) else ("pass" if declared == "green" else "fail")
    if live is False:
        notes.append("живого CI для цього PR у pr-status немає — взято задекларований")
    elif live is not None:
        if "error" in live:
            res["C5"] = "unknown"
            notes.append(f"живий CI не прочитано: {clean(live['error'], 120)}")
        else:
            lv = (live.get("ci") or {}).get("verdict")
            if lv != "green":
                if declared == "green":
                    notes.append(f"задекларовано green, а живий CI — {lv}")
                res["C5"] = "fail"
            else:
                res["C5"] = "pass"
    res["C6"] = zero(v.get("maintain_verify_errors"))
    res["C7"] = zero(v.get("guard_lost"))
    res["C8"] = zero(v.get("codex_threads_open"))
    return {
        "criteria": res, "notes": notes,
        "failed": [f"{k} {CRITERIA[k]}" for k, x in res.items() if x == "fail"],
        "unknown": [f"{k} {CRITERIA[k]}" for k, x in res.items() if x == "unknown"],
        "quorum": all(x == "pass" for x in res.values()),
    }


def files_of(paths: list[Path]) -> list[Path]:
    out = []
    for p in paths:
        out += sorted(p.rglob("*.md")) if p.is_dir() else [p]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="*", type=Path)
    ap.add_argument("--pr-status", type=Path)
    ap.add_argument("--require", type=int, metavar="N")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    paths = a.paths or [Path(__file__).resolve().parents[2] / "docs" / "reviews"]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"помилка: немає {missing}", file=sys.stderr)
        return 2
    live_prs = {}
    if a.pr_status:
        try:
            live_prs = json.loads(a.pr_status.read_text(encoding="utf-8")).get("prs", {})
        except (OSError, json.JSONDecodeError) as e:
            print(f"помилка: pr-status не прочитано: {e}", file=sys.stderr)
            return 2

    verdicts, broken = [], []
    for f in files_of(paths):
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            broken.append({"file": str(f), "error": clean(e, 160)})
            continue
        for i, m in enumerate(BLOCK_RE.finditer(text)):
            line = text.count("\n", 0, m.start()) + 1
            try:
                v = json.loads(m.group(1))
                if not isinstance(v, dict):
                    raise TypeError("блок не є обʼєктом JSON")
                pr = v.get("pr")
                if not isinstance(pr, int) or isinstance(pr, bool) or pr <= 0:
                    raise ValueError("поле pr має бути додатним цілим")
            except (json.JSONDecodeError, ValueError, TypeError) as e:
                broken.append({"file": f"{f}:{line}", "error": clean(e, 160)})
                continue
            live = next((x for k, x in live_prs.items() if k.endswith(f"#{pr}")), False) if a.pr_status else None
            skills = v.get("skills") if isinstance(v.get("skills"), list) else []
            verdicts.append({
                "pr": pr, "skills": [clean(s, 64) for s in skills], "date": clean(v.get("date"), 25),
                "author": clean(v.get("author"), 80), "reviewer": clean(v.get("reviewer"), 80),
                "source": f"{f}:{line}", "_order": (str(v.get("date") or ""), str(f), i),
                **evaluate(v, live),
            })
    latest: dict = {}
    for v in sorted(verdicts, key=lambda x: x["_order"]):
        latest[str(v["pr"])] = v  # новіший за датою (далі — файл, позиція) перекриває старіший
    for v in verdicts:
        v["superseded"] = latest[str(v["pr"])] is not v
        v.pop("_order")
    out = {"schema": "marathon-quorum.v1", "threshold": THRESHOLD, "criteria": CRITERIA,
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "verdicts": verdicts, "latest_by_pr": latest, "broken": broken}
    text = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    if a.json:
        a.json.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    for b in broken:
        print(f"зіпсований вердикт: {b['file']} — {b['error']}", file=sys.stderr)
    rc = 1 if broken else 0
    if a.require is not None:
        v = latest.get(str(a.require))
        if not v or not v["quorum"]:
            why = "вердикту немає" if not v else "; ".join(v["failed"] + v["unknown"] + v["notes"])
            print(f"кворуму для PR #{a.require} немає: {why}", file=sys.stderr)
            rc = 1
        else:
            print(f"кворум для PR #{a.require}: є", file=sys.stderr)
    return rc


if __name__ == "__main__":
    sys.exit(main())
