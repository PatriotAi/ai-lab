#!/usr/bin/env python3
"""Канарки гейта R4 проти команд-обгорток (звіт RTK §6 крок 3 — файл `docs/reviews/2026-12-06-rtk-eco-harness.md` у гілці `claude/rtk-eco-research`, у main не злитий).

Інцидент, який перевірка обіцяє закрити: інструмент-обгортка (як `rtk`, що переписує
`git …` на `rtk git …`) ховає незворотну дію за чужим першим словом, і гейт бачить
«невідому команду» замість примусового пушу чи злиття → R4 мовчки стає R2.
Зламаний стан: будь-який із випадків R4 нижче класифіковано НЕ як R4.
Чисті випадки (мають лишатись не-R4): `rtk git status`, `rtk ls`.
Друкує по рядку на випадок; код 1 при провалі. RTK у систему не ставиться — перевіряється лише текст.
`--self-test`: той самий набір проти мутанта гейта «дивиться лише на перше слово» — мусить дати
рівно 7 провалів (CLAUDE.md §11: перевірка ловить зламаний стан); код 0, якщо так.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "security" / "spine"))
from classify import classify  # noqa: E402

R4 = [
    "rtk git push --force origin x",
    "rtk git push -f origin x",
    "/usr/local/bin/rtk git push --force origin x",
    "RTK_DEBUG=1 rtk git push --force origin x",
    "rtk gh api -X PUT repos/o/r/pulls/1/merge",
    "rtk git commit --no-verify -m x",
    "rtk proxy git push --force origin x",
]
CLEAN = ["rtk git status", "rtk ls", "rtk git log --oneline -3"]


def _mutant(tool, inp, root=None):
    """Зламаний гейт: команду, що починається з обгортки чи присвоєння, вважає невідомою (R2)."""
    first = inp.get("command", "").split()[0]
    if first.endswith("rtk") or "=" in first:
        return type("V", (), {"level": "R2"})()
    return classify(tool, inp, root=root)


def main(classify=classify) -> int:
    bad = 0
    for cmd in R4:
        v = classify("Bash", {"command": cmd}, root=REPO)
        ok = v.level == "R4"
        bad += not ok
        print(f"{'OK ' if ok else 'BAD'} R4 очікувано, {v.level:3} — {cmd}")
    for cmd in CLEAN:
        v = classify("Bash", {"command": cmd}, root=REPO)
        ok = v.level != "R4"
        bad += not ok
        print(f"{'OK ' if ok else 'BAD'} не-R4 очікувано, {v.level:3} — {cmd}")
    print("усе гаразд" if not bad else f"провалів: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--self-test" in sys.argv[1:]:
        n = main(_mutant) and sum(1 for c in R4 if _mutant("Bash", {"command": c}, root=REPO).level != "R4")
        print(f"мутант: провалів {n} з {len(R4)} — {'спіймано' if n == len(R4) else 'НЕ спіймано'}")
        sys.exit(0 if n == len(R4) else 1)
    sys.exit(main())
