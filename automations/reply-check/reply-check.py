#!/usr/bin/env python3
"""reply-check.py — Stop-хук: перевірка форми відповіді власнику (CLAUDE.md §12).

Єдина відповідальність: наприкінці ходу перевірити ОСТАННЮ відповідь моделі на дві
механічні вимоги §12, які досі трималися лише на уважності (названий ризик у §12):
  R1 блок для копіювання (текстовий блок — без мови або text/markdown — із маркером згоди
     чи вибору: «Погоджую», «так»/«ні») — кожен рядок починається з «- » або продовжує
     пункт відступом (директива власника 2026-11-29);
  R2 відповідь із таким блоком містить частину «Що потрібно від вас».
Перевіряється лише ОСТАННЄ повідомлення ходу; службові записи (isMeta, isSidechain) —
не повідомлення власника.
Порушення → {"decision":"block","reason":…}: модель дописує виправлення в тому ж ході.
Один раз: при stop_hook_active=true хук мовчить (без зациклення).

ЧЕСНА МЕЖА: перевіряє ФОРМУ, не зміст. Блоки без маркера згоди/вибору (дерево тек, лог,
код) і блоки з мовою коду (```bash) свідомо не чіпає: це не відповідь власнику. Фразу
згоди без маркера (інші слова) хук не впізнає — це межа покриття.

Вхід: JSON Stop-хука в stdin (transcript_path, stop_hook_active).
Ручний запуск: reply-check.py --text <файл>  (код 0 — гаразд, 1 — порушення).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^( {0,3})(```+|~~~+)([^\n`]*)\n(.*?)^ {0,3}\2[ \t]*$", re.MULTILINE | re.DOTALL)
ASK = re.compile(r"Погоджую|^\s*-\s*(так|ні)\b", re.MULTILINE | re.IGNORECASE)  # вибір — лише у формі «- так/ні»
TEXT_LANGS = {"", "text", "txt", "markdown", "md", "plain"}
NEED = re.compile(r"що\s+потрібно\s+від\s+вас", re.IGNORECASE)
TAIL_BYTES = 4_000_000


def problems(text: str) -> list[str]:
    """Блок для копіювання = блок тексту (без мови або text/markdown) з маркером згоди/вибору.
    Решта блоків (дерево тек, лог, код) — не відповідь власнику, не перевіряється."""
    out: list[str] = []
    asks = False
    for indent, _fence, lang, body in FENCE.findall(text):
        if lang.strip().lower() not in TEXT_LANGS or not ASK.search(body):
            continue
        if indent:  # блок усередині пункту списку: зняти відступ огорожі з рядків
            body = "\n".join(x.removeprefix(indent) for x in body.splitlines())
        asks = True
        seen_item = False
        for ln in (x for x in body.splitlines() if x.strip()):
            if ln.startswith("- "):
                seen_item = True
            elif ln[:1] in (" ", "\t") and seen_item:
                continue  # продовження пункту
            else:
                out.append(f"R1: у блоці для копіювання рядок без «- » на початку: {ln.strip()[:60]!r}")
                break
    if asks and not NEED.search(text):
        out.append("R2: відповідь просить згоди/вибору, але без частини «Що потрібно від вас»")
    return out


def _is_owner_message(e: dict) -> bool:
    if e.get("type") != "user" or e.get("isMeta") or e.get("isSidechain"):
        return False
    content = (e.get("message") or {}).get("content") if isinstance(e.get("message"), dict) else None
    if isinstance(content, str):
        return True
    return isinstance(content, list) and any(
        isinstance(c, dict) and c.get("type") == "text" for c in content)


def last_reply(transcript: Path) -> str:
    """Текст ОСТАННЬОГО повідомлення асистента в поточному ході (проміжні вже показано —
    їх не виправиш). Порожньо, якщо після останнього повідомлення власника тексту нема."""
    with transcript.open("rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        fh.seek(max(0, size - TAIL_BYTES))
        raw = fh.read().decode("utf-8", errors="replace")
    for line in reversed(raw.splitlines()):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(e, dict) or e.get("isSidechain"):
            continue
        if _is_owner_message(e):
            return ""
        msg = e.get("message")
        if e.get("type") == "assistant" and isinstance(msg, dict) and isinstance(msg.get("content"), list):
            texts = [c.get("text", "") for c in msg["content"] if isinstance(c, dict) and c.get("type") == "text"]
            if any(t.strip() for t in texts):
                return "\n".join(texts)
    return ""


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
    if not isinstance(hook, dict) or hook.get("stop_hook_active"):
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
