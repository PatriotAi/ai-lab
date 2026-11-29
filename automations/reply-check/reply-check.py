#!/usr/bin/env python3
"""reply-check.py — Stop-хук: перевірка форми відповіді власнику (CLAUDE.md §12).

Єдина відповідальність: наприкінці ходу перевірити ОСТАННЮ відповідь моделі на дві
механічні вимоги §12, які досі трималися лише на уважності (названий ризик у §12):
  R1 готова відповідь для копіювання — блок коду без мови, кожен непорожній рядок
     починається з «- » (директива власника 2026-11-29);
  R2 відповідь, що просить власника про згоду/вибір (у блоці є «Погоджую», «так»/«ні»),
     містить частину «Що потрібно від вас».
Порушення → {"decision":"block","reason":…}: модель дописує виправлення в тому ж ході.
Один раз: при stop_hook_active=true хук мовчить (без зациклення).

ЧЕСНА МЕЖА: перевіряє ФОРМУ, не зміст. Підсумок можна написати формально, а блок —
без «- » із мовою (```bash) хук свідомо не чіпає: це команди, не відповідь власнику.

Вхід: JSON Stop-хука в stdin (transcript_path, stop_hook_active).
Ручний запуск: reply-check.py --text <файл>  (код 0 — гаразд, 1 — порушення).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^```([^\n`]*)\n(.*?)^```", re.MULTILINE | re.DOTALL)
ASK = re.compile(r"Погоджую|^-\s*(так|ні)\b", re.MULTILINE | re.IGNORECASE)


def problems(text: str) -> list[str]:
    out: list[str] = []
    asks = False
    for lang, body in FENCE.findall(text):
        if lang.strip():
            continue  # команди/код із мовою — не відповідь власнику
        lines = [ln for ln in body.splitlines() if ln.strip()]
        if not lines:
            continue
        if ASK.search(body):
            asks = True
        bad = [ln for ln in lines if not ln.startswith("- ") and not ln.startswith("  ")]
        if bad:
            out.append(f"R1: у блоці для копіювання рядок без «- » на початку: {bad[0][:60]!r}")
    if asks and "Що потрібно від вас" not in text:
        out.append("R2: відповідь просить згоди/вибору, але без частини «Що потрібно від вас»")
    return out


def last_reply(transcript: Path) -> str:
    entries = []
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    texts: list[str] = []
    for e in reversed(entries):
        msg = e.get("message") or {}
        content = msg.get("content")
        if e.get("type") == "user":
            if isinstance(content, str) or any(
                isinstance(c, dict) and c.get("type") == "text" for c in content or []
            ):
                break  # справжнє повідомлення власника — межа ходу
            continue
        if e.get("type") == "assistant" and isinstance(content, list):
            texts[:0] = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
    return "\n".join(texts)


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "--text":
        probs = problems(Path(argv[2]).read_text(encoding="utf-8"))
        for p in probs:
            print(p)
        return 1 if probs else 0
    try:
        hook = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # не наш вхід — не заважаємо
    if hook.get("stop_hook_active"):
        return 0
    tp = hook.get("transcript_path")
    if not tp or not Path(tp).is_file():
        return 0
    probs = problems(last_reply(Path(tp)))
    if probs:
        print(json.dumps({"decision": "block", "reason": "Форма відповіді (CLAUDE.md §12): "
                          + "; ".join(probs) + ". Виправ у цьому ж ході."}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
