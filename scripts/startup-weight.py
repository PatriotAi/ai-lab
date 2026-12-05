#!/usr/bin/env python3
"""startup-weight.py — з чого складається «вага старту» нової сесії (контекст до першого слова).

Єдина відповідальність: розкласти стартовий контекст сесії Claude Code на складники за журналом
розмови (`~/.claude/projects/<slug>/<id>.jsonl`) і оцінити токени кожного. Нічого не змінює.

Звідки числа:
  * загальний розмір старту — usage першого виклику моделі (input + cache_creation + cache_read) [точно];
  * частина, яку кеш уже мав з інших сесій (cache_read першого виклику), — це спільний префікс
    середовища: системний промпт + схеми інструментів; у журнал він НЕ пишеться;
  * решта (cache_creation) — повідомлення старту: вкладення журналу (`type: attachment` до першої
    відповіді) + текст запиту. Їх розкладаємо за типом вкладення.
  * токени складника = a·(ASCII-символи) + b·(не-ASCII символи); для переліку імен інструментів —
    окрема ставка (ідентифікатори з UUID ріжуться на дрібні токени). Ставки ВИМІРЯНІ напряму
    2026-12-04 (приріст контексту від виводу відомого тексту; `docs/reviews/2026-12-04-startup-weight.md`)
    і задаються прапорцями — регресія по всій сесії виявилась нестійкою (ставки «стрибали» в рази).
    Перевірка: сума оцінок складників проти фактичного cache_creation першого виклику (похибка в звіті).

  startup-weight.py [--transcript F] [--json] [--rate-ascii 0.35 --rate-nonascii 0.53 --rate-names 0.71]
  startup-weight.py --validate          # самотест (зокрема на зламаному калібруванні)

Лише stdlib. Код виходу: 0 — успіх · 1 — самотест упав · 2 — немає журналу/даних.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import pathlib
import sys
import tempfile

LABELS = {  # тип вкладення → зрозуміла назва
    "deferred_tools_delta": "перелік імен відкладених інструментів (конектори)",
    "skill_listing": "перелік навичок з описами",
    "instructions": "CLAUDE.md і правила проєкту",
    "mcp_instructions_delta": "інструкції серверів конекторів",
    "prompt_snapshot": "системний промпт",
    "hook_additional_context": "вивід SessionStart-хука (пам'ять, картка, стан)",
    "hook_success": "службові записи хуків",
    "agent_listing_delta": "перелік типів суб-агентів",
    "environment": "опис середовища",
    "tool_hosts_notice": "примітка про машини/хости",
    "user": "текст першого повідомлення",
}
# hook_success — сирий stdout хука; його зміст уже є в hook_additional_context (дубль у журналі).
DUPLICATES = {"hook_success"}
# prompt_snapshot — знімок системного промпту: він у спільному префіксі (cache_read), не в повідомленнях.
IN_PREFIX = {"prompt_snapshot"}
# Поля, що реально рендеряться в контекст (решта — службові дублі: списки імен поруч із рядками).
RENDERED = {"deferred_tools_delta": ("addedLines",), "agent_listing_delta": ("addedLines",),
            "mcp_instructions_delta": ("addedBlocks",), "skill_listing": ("content",)}
SKIP_KEYS = {"type", "uuid", "parentUuid", "timestamp", "sessionId", "id", "tool_use_id", "cwd",
             "gitBranch", "version", "userType", "isSidechain", "requestId", "promptId"}


def text_of(o) -> str:
    if isinstance(o, str):
        return o
    if isinstance(o, list):
        return "".join(text_of(x) for x in o)
    if isinstance(o, dict):
        # Міркування попередніх викликів у контекст не повертаються — їх не рахуємо.
        if o.get("type") in ("thinking", "redacted_thinking"):
            return ""
        return "".join(text_of(v) for k, v in o.items() if k not in SKIP_KEYS)
    return ""


def split_chars(s: str) -> tuple[int, int]:
    a = sum(1 for c in s if c < "\x80")
    return a, len(s) - a


def find_transcript(path: str | None) -> pathlib.Path | None:
    if path:
        p = pathlib.Path(path)
        return p if p.is_file() else None
    base = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude") / "projects"
    # Лише журнали ПОТОЧНОГО проєкту (тека = шлях cwd, де не-літери/цифри → «-»): новіший журнал
    # іншого проєкту дав би чужий склад старту (рев'ю #167). Нема теки — явний --transcript.
    proj = base / re.sub(r"[^A-Za-z0-9]", "-", os.getcwd())
    files = sorted(proj.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def parse(records: list[dict]) -> dict:
    """Стартові складники + пари (приріст контексту, новий текст) для калібрування."""
    components: dict[str, str] = {}
    first = None
    pairs: list[tuple[int, str]] = []
    prev_ctx = None
    buf = ""
    seen: set[str] = set()
    for d in records:
        if d.get("isSidechain"):
            continue
        t = d.get("type")
        if t == "assistant":
            msg = d.get("message", {})
            u = msg.get("usage") or {}
            mid = msg.get("id")
            if mid in seen:  # той самий виклик, розбитий на кілька записів
                buf += text_of(msg.get("content"))
                continue
            seen.add(mid)
            ctx = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
            if first is None:
                first = {"context": ctx, "cache_creation": u.get("cache_creation_input_tokens", 0),
                         "cache_read": u.get("cache_read_input_tokens", 0)}
            elif buf:
                pairs.append((ctx - prev_ctx, buf))
            prev_ctx = ctx
            buf = text_of(msg.get("content"))
        elif t == "user":
            txt = text_of(d.get("message", {}).get("content"))
            if first is None:
                components["user"] = components.get("user", "") + txt
            else:
                buf += txt
        elif t == "attachment":
            att = d.get("attachment") or {}
            fields = RENDERED.get(att.get("type"))
            txt = text_of([att.get(k) for k in fields]) if fields else text_of(att)
            if first is None:
                k = att.get("type", "?")
                components[k] = components.get(k, "") + txt
            else:
                buf += txt
    return {"first": first, "components": components, "pairs": pairs}


RATES = {"ascii": 0.35, "nonascii": 0.53, "names": 0.71}  # виміряно 2026-12-04, див. docstring


def analyze(records: list[dict], rates: dict | None = None) -> dict:
    rates = rates or RATES
    p = parse(records)
    if not p["first"]:
        raise ValueError("у журналі немає жодного виклику моделі")
    a, b = rates["ascii"], rates["nonascii"]
    comps, prefix = [], []
    for k, txt in p["components"].items():
        if k in DUPLICATES:
            continue
        asc, non = split_chars(txt)
        tok = rates["names"] * len(txt) if k == "deferred_tools_delta" else a * asc + b * non
        item = {"key": k, "label": LABELS.get(k, k), "chars": len(txt), "tokens": round(tok)}
        (prefix if k in IN_PREFIX else comps).append(item)
    comps.sort(key=lambda c: -c["tokens"])
    est = sum(c["tokens"] for c in comps)
    f = p["first"]
    sys_prompt = sum(c["tokens"] for c in prefix)
    return {"first": f, "rate_ascii": a, "rate_nonascii": b, "components": comps,
            "system_prompt_estimate": sys_prompt,
            "tool_schemas_estimate": max(0, f["cache_read"] - sys_prompt),
            "messages_estimate": est,
            "calibration_error": (est - f["cache_creation"]) / f["cache_creation"] if f["cache_creation"] else None}


def render(r: dict) -> str:
    f = r["first"]
    lines = ["# Вага старту сесії", "",
             f"Контекст першого виклику: **{f['context']:,}** токенів = спільний префікс середовища "
             f"(системний промпт + схеми інструментів, з кешу) **{f['cache_read']:,}** + повідомлення старту "
             f"**{f['cache_creation']:,}**.",
             f"Ставки: {r['rate_ascii']:.2f} ток/ASCII-символ · {r['rate_nonascii']:.2f} ток/не-ASCII символ "
             f"(перелік імен — окремо); сума оцінок складників {r['messages_estimate']:,} проти фактичних "
             f"{f['cache_creation']:,} (похибка {r['calibration_error']:+.0%}).", "",
             "| Складник | символів | ≈ токенів | частка старту |", "|---|---|---|---|"]
    for c in r["components"]:
        lines.append(f"| {c['label']} | {c['chars']:,} | {c['tokens']:,} | {c['tokens'] / f['context']:.0%} |")
    sp, ts = r["system_prompt_estimate"], r["tool_schemas_estimate"]
    lines.append(f"| схеми завантажених інструментів (з кешу; = префікс − системний промпт) | — | {ts:,} | "
                 f"{ts / f['context']:.0%} |")
    lines.append(f"| системний промпт (оцінка з prompt_snapshot) | — | {sp:,} | {sp / f['context']:.0%} |")
    return "\n".join(lines)


# ───────────────────────────────── самотест ─────────────────────────────────

def _synthetic(a: float, b: float, startup: dict[str, str], noise_free: bool = True) -> list[dict]:
    """Журнал, де токени рахуються рівно як a·ascii + b·nonascii — калібрування мусить їх відновити."""
    tok = lambda s: round(a * split_chars(s)[0] + b * split_chars(s)[1])
    recs = []
    for k, txt in startup.items():
        field = RENDERED.get(k, ("content",))[0]
        att = {"type": k, field: txt}
        if k in RENDERED:
            att["addedNames"] = "дубль " * 50  # службове поле поруч — не має рахуватись
        recs.append({"type": "attachment", "attachment": att})
    base = 50_000
    cc = sum(tok(t) for t in startup.values())
    ctx = base + cc
    recs.append({"type": "assistant", "message": {"id": "m0", "content": [{"type": "text", "text": "ok"}],
                                                  "usage": {"input_tokens": 0, "cache_creation_input_tokens": cc,
                                                            "cache_read_input_tokens": base}}})
    chunks = ["English tool output line " * 80, "Український вивід інструмента " * 60,
              "mixed змішаний text текст " * 90, "x" * 4000, "щ" * 3000, ("abc " * 300) + ("їжак " * 200)]
    prev_text = "ok"
    for i, ch in enumerate(chunks, 1):
        recs.append({"type": "user", "message": {"content": [{"type": "tool_result", "content": ch}]}})
        ctx += tok(prev_text) + tok(ch)
        recs.append({"type": "assistant", "message": {"id": f"m{i}", "content": [{"type": "text", "text": "ok"}],
                                                      "usage": {"input_tokens": 0, "cache_creation_input_tokens": 0,
                                                                "cache_read_input_tokens": ctx}}})
    return recs


def validate() -> int:
    failed = 0

    def check(name: str, ok: bool) -> None:
        nonlocal failed
        print(("✅ " if ok else "❌ ") + name)
        failed += not ok

    startup = {"deferred_tools_delta": "mcp__Server__tool_name\n" * 400,
               "instructions": "Правила лабораторії українською. " * 300,
               "skill_listing": "- skill: опис навички description " * 200}
    rates = {"ascii": 0.27, "nonascii": 0.55, "names": 0.27}
    r = analyze(_synthetic(0.27, 0.55, startup), rates)
    check(f"сума складників = cache_creation за вірних ставок (похибка {r['calibration_error']:+.2%})",
          abs(r["calibration_error"]) < 0.01)
    expect = max(startup, key=lambda k: 0.27 * split_chars(startup[k])[0] + 0.55 * split_chars(startup[k])[1])
    check("найбільший складник визначено", r["components"][0]["key"] == expect)
    check("спільний префікс = cache_read першого виклику", r["first"]["cache_read"] == 50_000)
    # Зламаний стан: хибні ставки (×2) мусять проявитись похибкою суми, а не пройти мовчки.
    rb = analyze(_synthetic(0.27, 0.55, startup), {k: v * 2 for k, v in rates.items()})
    check(f"хибні ставки спіймано (похибка {rb['calibration_error']:+.0%})", abs(rb["calibration_error"]) > 0.5)
    # Дублі журналу (hook_success) не рахуються двічі.
    dup = _synthetic(0.27, 0.55, startup)
    dup.insert(0, {"type": "attachment", "attachment": {"type": "hook_success", "stdout": "x" * 50_000}})
    rd = analyze(dup, rates)
    check("дубль hook_success не входить у суму", abs(rd["calibration_error"]) < 0.01)
    try:
        analyze([{"type": "attachment", "attachment": {"type": "x", "content": "y"}}])
        check("журнал без виклику → помилка", False)
    except ValueError:
        check("журнал без виклику → помилка", True)
    # Реальний журнал, якщо є: похибка калібрування ≤ 15 %.
    t = find_transcript(None)
    if t:
        try:
            rr = analyze([json.loads(l) for l in t.read_text(encoding="utf-8").splitlines() if l.strip()])
            print(f"ℹ️ реальний журнал: похибка суми {rr['calibration_error']:+.0%} (інформаційно)")
        except ValueError as exc:
            print(f"ℹ️ реальний журнал не придатний для калібрування: {exc}")
    print("самотест:", "OK" if not failed else f"{failed} провал(ів)")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--transcript")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--rate-ascii", type=float, default=RATES["ascii"])
    ap.add_argument("--rate-nonascii", type=float, default=RATES["nonascii"])
    ap.add_argument("--rate-names", type=float, default=RATES["names"])
    a = ap.parse_args()
    if a.validate:
        return validate()
    t = find_transcript(a.transcript)
    if not t:
        print("журнал розмови не знайдено", file=sys.stderr)
        return 2
    try:
        r = analyze([json.loads(l) for l in t.read_text(encoding="utf-8").splitlines() if l.strip()],
                    {"ascii": a.rate_ascii, "nonascii": a.rate_nonascii, "names": a.rate_names})
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"дані: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
