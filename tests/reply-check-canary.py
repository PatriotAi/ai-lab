#!/usr/bin/env python3
"""reply-check-canary.py — канарки automations/reply-check: чиста відповідь мовчить, порушення ловляться.

Друкує «reply-check: N/N» і код 0, якщо всі випадки дали очікуваний результат.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "automations" / "reply-check" / "reply-check.py"
F = "```"
GOOD = f"Зроблено.\n\n**Що потрібно від вас:**\n1. Згода:\n{F}\n- Погоджую злиття ai-lab#1\n{F}\n"


def text_rc(t: str, tmp: Path) -> int:
    p = tmp / "r.md"
    p.write_text(t, encoding="utf-8")
    return subprocess.run([sys.executable, str(HOOK), "--text", str(p)], capture_output=True, check=False).returncode


def hook_out(entries: list[dict], tmp: Path, active: bool = False) -> str:
    tp = tmp / "t.jsonl"
    tp.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in entries), encoding="utf-8")
    inp = json.dumps({"transcript_path": str(tp), "stop_hook_active": active})
    return subprocess.run([sys.executable, str(HOOK)], input=inp, capture_output=True, text=True, check=False).stdout


def a(text: str) -> dict:
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


U = {"type": "user", "message": {"content": "повідомлення власника"}}
TR = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "x"}]}}


def main() -> int:
    r: list[tuple[str, bool]] = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        r.append(("чиста відповідь із блоком «- » і підсумком → 0", text_rc(GOOD, tmp) == 0))
        r.append(("відповідь без блоків → 0", text_rc("Подія без нового — один рядок.", tmp) == 0))
        r.append(("блок без «- » → 1 (R1)", text_rc(GOOD.replace("- Погоджую", "Погоджую"), tmp) == 1))
        r.append(("згода без «Що потрібно від вас» → 1 (R2)",
                  text_rc(GOOD.replace("**Що потрібно від вас:**", "Далі:"), tmp) == 1))
        r.append(("вибір «- так» без підсумку → 1 (R2)", text_rc(f"{F}\n- так, план затверджую\n{F}\n", tmp) == 1))
        r.append(("блок ```bash не чіпається → 0", text_rc(f"{F}bash\ngit status\n{F}\n", tmp) == 0))
        r.append(("вкладений рядок із відступом у пункті → 0",
                  text_rc(GOOD.replace("ai-lab#1\n", "ai-lab#1\n  ще рядок пункту\n"), tmp) == 0))
        bad = GOOD.replace("- Погоджую", "Погоджую")
        r.append(("хук: порушення → decision block", '"decision": "block"' in hook_out([U, a(bad)], tmp)))
        r.append(("хук: stop_hook_active → мовчить", hook_out([U, a(bad)], tmp, active=True) == ""))
        r.append(("хук: старе порушення до повідомлення власника не рахується",
                  hook_out([a(bad), U, a(GOOD)], tmp) == ""))
        r.append(("хук: проміжне повідомлення (до інструмента) не перевіряється — його вже не виправиш",
                  hook_out([U, a(bad), TR, a("готово")], tmp) == ""))
        r.append(("хук: останнє повідомлення після tool_result перевіряється",
                  '"decision"' in hook_out([U, a("думаю"), TR, a(bad)], tmp)))
        meta = {"type": "user", "isMeta": True, "message": {"content": [{"type": "text", "text": "skill"}]}}
        r.append(("хук: isMeta-запис не є межею ходу", '"decision"' in hook_out([U, a(bad), meta], tmp)))
        side = {"type": "assistant", "isSidechain": True, "message": {"content": [{"type": "text", "text": bad}]}}
        r.append(("хук: запис субагента (isSidechain) ігнорується", hook_out([U, a(GOOD), side], tmp) == ""))
        tp = tmp / "junk.jsonl"
        tp.write_text('[1,2]\n"рядок"\n' + json.dumps(a(bad), ensure_ascii=False), encoding="utf-8")
        out = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"transcript_path": str(tp)}),
                             capture_output=True, text=True, check=False)
        r.append(("хук: не-об'єкти в JSONL не валять хук", out.returncode == 0 and '"decision"' in out.stdout))
        # форми з незалежного рецензування #159
        r.append(("картка без маркера згоди (шаблон) → 0",
                  text_rc(f"{F}\n**<Назва дії>**\n- Що зміниться: …\n{F}\n", tmp) == 0))
        r.append(("дерево тек / лог без маркера → 0", text_rc(f"{F}\nautomations/\n  reply-check/\n{F}\n", tmp) == 0))
        r.append(("обхід мовою ```text → 1", text_rc(f"Що потрібно від вас\n{F}text\nПогоджую злиття\n{F}\n", tmp) == 1))
        r.append(("обхід ```markdown → 1", text_rc(f"Що потрібно від вас\n{F}markdown\nПогоджую злиття\n{F}\n", tmp) == 1))
        r.append(("відступ без пункту «- » вище → 1", text_rc(f"Що потрібно від вас\n{F}\n  Погоджую злиття\n{F}\n", tmp) == 1))
        r.append(("продовження пункту табом → 0",
                  text_rc(f"Що потрібно від вас\n{F}\n- Погоджую злиття\n\tдеталь\n{F}\n", tmp) == 0))
        r.append(("блок ~~~ теж перевіряється → 1", text_rc("Що потрібно від вас\n~~~\nПогоджую злиття\n~~~\n", tmp) == 1))
        r.append(("блок із відступом у нумерованому пункті → 0 (хибне з реального корпусу)",
                  text_rc(f"Що потрібно від вас:\n1. Злиття:\n   {F}\n   - Погоджую злиття ai-lab#1\n   {F}\n", tmp) == 0))
        r.append(("текст для чату, що починається «Так,», — не вибір → 0",
                  text_rc(f"{F}\nТак, варіант 1, але з таким вмістом.\n---\nid: 1\n{F}\n", tmp) == 0))
        r.append(("вибір «- так» усередині блоку без підсумку → 1",
                  text_rc(f"{F}\n- так, план затверджую\nдеталь без пункту\n{F}\n", tmp) == 1))
        r.append(("«що потрібно від вас» малими → 0",
                  text_rc(f"що потрібно від вас:\n{F}\n- Погоджую злиття\n{F}\n", tmp) == 0))
        r.append(("хук: сміття на вході → мовчить, код 0",
                  subprocess.run([sys.executable, str(HOOK)], input="не json", capture_output=True,
                                 text=True, check=False).returncode == 0))
    for name, ok in r:
        if not ok:
            print(f"  ❌ {name}")
    passed = sum(ok for _, ok in r)
    print(f"reply-check: {passed}/{len(r)}")
    return 0 if passed == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
