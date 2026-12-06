#!/usr/bin/env python3
"""lite_filter.py — прототип власного легкого фільтра виводу команд (рука B експерименту).

Одна відповідальність: стиснути вивід команди для моделі, НЕ ховаючи сигналів
(помилки, падіння тестів, конфлікти, шляхи) і зберігши код виходу.

Це ПРОТОТИП експерименту, а не хук: ніде не підключений. Підключення як
PreToolUse/PostToolUse — зміна налаштувань, лише за карткою згоди власника.

Правила (загальні, без знання конкретних команд — на відміну від RTK):
  1. прибрати ANSI-коди;
  2. згорнути поспіль однакові рядки («… ×N»);
  3. якщо рядків ≤ LIMIT — віддати як є;
  4. інакше: голова HEAD + хвіст TAIL + заголовки файлів diff (шляхи) + УСІ сигнальні
     рядки (з ±CTX контексту)
     у порядку появи, пропуски позначено «[… N рядків приховано]»;
  5. повний вивід — у файл, шлях у підказці (повернення без повторного запуску).

Запуск:  python3 lite_filter.py --exit <код> [--save-dir DIR] < вивід
Самотест: python3 lite_filter.py --validate
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import sys

LIMIT, HEAD, TAIL, CTX = 60, 15, 15, 2
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
SIGNAL = re.compile(
    r"(error|fail|failed|failure|traceback|exception|panic|fatal|conflict|"
    r"assert|denied|refused|not found|no such file|segmentation|warning|"
    r"<<<<<<<|>>>>>>>|^E\s|^FAIL|✗|❌)",
    re.IGNORECASE,
)
# Структурні рядки, що несуть ШЛЯХИ (заголовки diff, межі файлів) — завжди лишаються.
STRUCT = re.compile(r"^(diff --git |\+\+\+ |--- a/|rename (from|to) |Binary files )")


def collapse(lines: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(lines):
        j = i
        while j + 1 < len(lines) and lines[j + 1] == lines[i]:
            j += 1
        n = j - i + 1
        out.append(lines[i] if n == 1 else f"{lines[i]}  … ×{n}")
        i = j + 1
    return out


def compress(text: str, exit_code: int, save_dir: str | None = None) -> str:
    raw = ANSI.sub("", text)
    lines = collapse(raw.splitlines())
    footer = f"[exit {exit_code}]" if exit_code != 0 else ""
    if len(lines) <= LIMIT:
        body = "\n".join(lines)
        return body + ("\n" + footer if footer else "")
    keep = set(range(HEAD)) | set(range(len(lines) - TAIL, len(lines)))
    for i, ln in enumerate(lines):
        if STRUCT.match(ln):
            keep.add(i)
        elif SIGNAL.search(ln):
            keep.update(range(max(0, i - CTX), min(len(lines), i + CTX + 1)))
    out, hidden = [], 0
    for i, ln in enumerate(lines):
        if i in keep:
            if hidden:
                out.append(f"[… {hidden} рядків приховано]")
                hidden = 0
            out.append(ln)
        else:
            hidden += 1
    if hidden:
        out.append(f"[… {hidden} рядків приховано]")
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        h = hashlib.sha256(raw.encode()).hexdigest()[:12]
        path = os.path.join(save_dir, f"{h}.log")
        with open(path, "w", encoding="utf-8") as f:
            f.write(raw)
        out.append(f"[повний вивід: {path}]")
    if footer:
        out.append(footer)
    return "\n".join(out)


def _validate() -> int:
    # Зламаний стан: падіння тесту в середині довгого виводу має вижити.
    noisy = [f"test_ok_{i} PASSED" for i in range(300)]
    noisy[150] = "test_payment FAILED - AssertionError: 3 != 4"
    noisy[200] = "CONFLICT (content): Merge conflict in src/app.py"
    res = compress("\n".join(noisy), 1)
    checks = {
        "падіння видно": "test_payment FAILED" in res,
        "конфлікт і шлях видно": "src/app.py" in res,
        "код виходу видно": "[exit 1]" in res,
        "стиснення є": len(res) < len("\n".join(noisy)) / 3,
        "короткий вивід незмінний": compress("a\nb", 0) == "a\nb",
        "шлях файлу в середині diff видно": "b/deep/mid.py" in compress(
            "\n".join(["diff --git a/x b/x"] + ["+x"] * 100 + ["diff --git a/deep/mid.py b/deep/mid.py"] + ["+y"] * 100), 0),
        "ANSI прибрано": compress("\x1b[31mred\x1b[0m", 0) == "red",
        "повтори згорнуто": "×5" in compress("x\n" * 5, 0),
    }
    for k, v in checks.items():
        print(("OK  " if v else "FAIL"), k)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--exit", type=int, default=0)
    ap.add_argument("--save-dir")
    ap.add_argument("--validate", action="store_true")
    a = ap.parse_args()
    if a.validate:
        sys.exit(_validate())
    sys.stdout.write(compress(sys.stdin.read(), a.exit, a.save_dir) + "\n")
