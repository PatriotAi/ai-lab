#!/usr/bin/env python3
"""probe-consent-dir.py — стенд: згода окремим файлом у `security/consent.d/` (W-14).

НАВІЩО. Кожна згода дописувалась рядком в одну таблицю `security/consent.md`, тож
паралельні PR щоразу конфліктували в ній (W-14; злиття 2026-12-04…05). Тепер нова
згода — окремий файл `consent.d/<дата>-<ціль>.md` з тим самим форматом рядка: файли з
різними іменами конфлікту не дають. Стенд доводить, що тека діє ТАК САМО, як consent.md
(ціль, строк, довжина причини), і що гейт НЕ читає з неї зайвого: посилань, підтек,
README.md, не-`.md` файлів.

ЯК ПЕРЕВІРЯЄ. Копія `security/` у тимчасовій теці без справжніх згод; для кожного випадку
— власний набір файлів; справжній `pretooluse.py` отримує JSON злиття PR на stdin.
`--mutants` вносить поломки в копію гейта й вимагає, щоб стенд кожну спіймав.

Запуск: python3 tests/probe-consent-dir.py [--mutants] [--verbose]
Код виходу: 0 — усе збігається (і всі мутанти спіймані); 1 — ні.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = datetime.now(timezone.utc).date()
T, Y = TODAY.isoformat(), (TODAY - timedelta(days=1)).isoformat()
WHY = "тестова причина, довша за двадцять символів"
# Назви збираються зі шматків: стенд не має тригерити те, що вимірює.
TOOL = "mcp__github__" + "merge_pull_request"
R = "mcp-" + "merge_pull_request"
HEAD = "| rule | until | причина |\n|---|---|---|\n"


def row(scope: str, until: str = T) -> str:
    return f"| {R}@{scope} | {until} | {WHY} |\n"


# (назва, {відносний шлях у security/: вміст або None = посилання на consent.d/ok.md поза текою}, PR, очікуване)
CASES = [
    ("без згод злиття блокується", {}, 45, "deny"),
    ("файл у consent.d відкриває свою ціль", {"consent.d/a.md": HEAD + row("patriotai/ai-lab#45")}, 45, "allow"),
    ("файл у consent.d не відкриває іншу ціль", {"consent.d/a.md": HEAD + row("patriotai/ai-lab#45")}, 46, "deny"),
    ("прострочений файл не діє", {"consent.d/a.md": HEAD + row("patriotai/ai-lab#45", Y)}, 45, "deny"),
    ("коротка причина не діє",
     {"consent.d/a.md": HEAD + f"| {R}@patriotai/ai-lab#45 | {T} | коротко |\n"}, 45, "deny"),
    ("README.md у теці не читається", {"consent.d/README.md": HEAD + row("patriotai/ai-lab#45")}, 45, "deny"),
    ("не-.md файл не читається", {"consent.d/a.txt": HEAD + row("patriotai/ai-lab#45")}, 45, "deny"),
    ("підтека не читається", {"consent.d/sub/a.md": HEAD + row("patriotai/ai-lab#45")}, 45, "deny"),
    ("файл-посилання не читається", {"consent.d/link.md": None}, 45, "deny"),
    ("consent.md і далі діє поруч із текою",
     {"consent.md": HEAD + row("patriotai/ai-lab#45"), "consent.d/b.md": HEAD + row("patriotai/ai-lab#7")}, 45, "allow"),
    ("друга згода в теці знаходиться (не лише перший файл)",
     {"consent.d/a.md": HEAD + row("patriotai/ai-lab#7"), "consent.d/b.md": HEAD + row("patriotai/ai-lab#45")}, 45, "allow"),
    ("битий файл (не UTF-8) не ламає решту",
     {"consent.d/a.md": b"\xff\xfe\x00bad", "consent.d/b.md": HEAD + row("patriotai/ai-lab#45")}, 45, "allow"),
]

MUTANTS = [
    ("тека згод не читається", "security/spine/pretooluse.py",
     "if CONSENT_DIR.is_dir() and not CONSENT_DIR.is_symlink():", "if False:"),
    ("посилання в теці читаються", "security/spine/pretooluse.py",
     "and p.is_file() and not p.is_symlink())", "and p.exists())"),
    ("README.md читається", "security/spine/pretooluse.py",
     'if p.suffix == ".md" and p.name != "README.md"', 'if p.suffix == ".md"'),
    ("читається будь-який файл", "security/spine/pretooluse.py",
     'if p.suffix == ".md" and p.name != "README.md"', "if True"),
    ("битий файл обриває пошук", "security/spine/pretooluse.py",
     "        except (OSError, UnicodeDecodeError):\n            continue",
     "        except (OSError, UnicodeDecodeError):\n            return None"),
    ("consent.md більше не читається", "security/spine/pretooluse.py",
     "files = [CONSENT] if CONSENT.is_file() and not CONSENT.is_symlink() else []", "files = []"),
]


def build(tmp: Path) -> Path:
    sb = tmp / "repo"
    shutil.copytree(ROOT / "security", sb / "security",
                    ignore=shutil.ignore_patterns("audit", "tests", "consent.md", "consent.d"))
    return sb


def place(sb: Path, files: dict, tmp: Path) -> None:
    sec = sb / "security"
    (sec / "consent.md").unlink(missing_ok=True)
    shutil.rmtree(sec / "consent.d", ignore_errors=True)
    (sec / "consent.d").mkdir()
    for rel, body in files.items():
        p = sec / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if body is None:                       # посилання на чинну згоду поза текою
            outside = tmp / "outside.md"
            outside.write_text(HEAD + row("patriotai/ai-lab#45"), encoding="utf-8")
            p.symlink_to(outside)
        elif isinstance(body, bytes):
            p.write_bytes(body)
        else:
            p.write_text(body, encoding="utf-8")


def decide(sb: Path, pr: int) -> str:
    payload = json.dumps({"tool_name": TOOL,
                          "tool_input": {"owner": "patriotai", "repo": "ai-lab", "pullNumber": pr}})
    res = subprocess.run([sys.executable, str(sb / "security" / "spine" / "pretooluse.py")],
                         input=payload, capture_output=True, text=True, cwd=sb, timeout=60)
    out = res.stdout.strip()
    if not out:
        return "allow"
    try:
        return json.loads(out)["hookSpecificOutput"]["permissionDecision"]
    except (ValueError, KeyError, TypeError):
        return "?"


def run(sb: Path, tmp: Path, verbose: bool) -> int:
    bad = 0
    for name, files, pr, want in CASES:
        place(sb, files, tmp)
        got = decide(sb, pr)
        if got != want:
            bad += 1
        if verbose:
            print(f"  {'✅' if got == want else '❌'} {name}" + ("" if got == want else f": очік={want} факт={got}"))
    return bad


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutants", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv[1:])
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sb = build(tmp)
        bad = run(sb, tmp, a.verbose and not a.mutants)
        if not a.mutants:
            print(f"  згода окремим файлом: {len(CASES) - bad}/{len(CASES)} випадків збігаються")
            return 1 if bad else 0
        if bad:
            print(f"  ❌ на цілому коді {bad}/{len(CASES)} не збігаються — прогін недійсний")
            return 1
        survived = []
        for name, rel, old, new in MUTANTS:
            path = sb / rel
            original = path.read_text(encoding="utf-8")
            if old not in original:
                survived.append(f"{name} (цільовий рядок не знайдено)")
                continue
            path.write_text(original.replace(old, new, 1), encoding="utf-8")
            try:
                if run(sb, tmp, False) == 0:
                    survived.append(name)
            finally:
                path.write_text(original, encoding="utf-8")
        print(f"  мутанти теки згод: спіймано {len(MUTANTS) - len(survived)} · вижило {len(survived)}")
        for s in survived:
            print(f"    вижив: {s}")
        return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
