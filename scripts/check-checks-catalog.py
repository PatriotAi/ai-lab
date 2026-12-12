#!/usr/bin/env python3
"""check-checks-catalog.py — каталог стандартних перевірок H2 не бачить майбутнього й узгоджений.

НАВІЩО. Дерево дій `T` і повний шлях `F` у H2 (дослідження «Вивірений розвиток», крок Ф0.11) беруть
перевірки лише з каталогу. Якщо каталог зібрано з подій після D = 2026-09-01 або він посилається на
механізми, яких до D не було, він налаштований на ті самі рішення, які шляхи мають передбачити
(рев'ю R5). Цього не видно в тексті — тому перевірка машинна (Core Rule 15).

ЩО ПЕРЕВІРЯЄ.
- Формат: обов'язкові поля, нема зайвих, унікальний slug-`id`, `type` ∈ {script, procedure}.
- `catches` — пари `kind/severity`, коди беруться з кодової книги `preregistration.md` (одне джерело).
- `applies_to` і `cost` — коди з таблиць `check-catalog.md` (одне джерело).
- `origin` — `seed:N` з `incident-corpus-seed.md`; дата інциденту (перший день діапазону) < D.
- `script`: `path` існує в останньому коміті першої лінії історії HEAD до D; `run` запускає його
  через `{at}/path` — версію з робочого дерева цього коміту, а не поточну.
  `procedure`: `path` і `run` відсутні — процедура не залежить від файлів репо.
- Покриття: кожен код `kind` і кожен код `applies_to` має хоча б одну перевірку.

Наприкінці друкує матрицю `kind × severity` і sha256 каталогу — для таблиці заморожених інструментів.

Запуск:
    python3 scripts/check-checks-catalog.py [корінь] [--catalog ШЛЯХ] [--legend ШЛЯХ] [--seed ШЛЯХ]
Код виходу: 0 — чисто · 1 — є знахідки · 2 — перевірити неможливо (нема файлу, обрізаний клон,
нема коміту до D).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = "experiments/verified-development"
CATALOG = f"{BASE}/check-catalog.jsonl"
LEGEND = f"{BASE}/check-catalog.md"
SEED = f"{BASE}/incident-corpus-seed.md"
D = dt.date(2026, 9, 1)
YEAR = 2026
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = {"id", "type", "title", "how", "catches", "cost", "applies_to", "origin"}
SCRIPT_ONLY = {"path", "run"}
AT = "{at}"  # мітка робочого дерева коміту до D у `run`
SEED_ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d{2})-(\d{2})")


def load_corpus_module():
    spec = importlib.util.spec_from_file_location("check_corpus", Path(__file__).with_name("check-corpus.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def seed_dates(text: str) -> dict[int, dt.date]:
    """№ інциденту → дата (перший день діапазону, правило H4)."""
    out = {}
    for ln in text.splitlines():
        m = SEED_ROW.match(ln)
        if m:
            try:
                out[int(m.group(1))] = dt.date(YEAR, int(m.group(2)), int(m.group(3)))
            except ValueError:
                pass
    return out


def errors(entries: list[dict], kinds: set[str], sevs: set[str], applies: set[str], costs: set[str],
           seeds: dict[int, dt.date], exists_at_d) -> list[str]:
    errs: list[str] = []
    seen: set[str] = set()
    for n, e in enumerate(entries, 1):
        cid = e.get("id", f"#{n}")
        typ = e.get("type")
        for f in sorted(REQUIRED - set(e)):
            errs.append(f"{cid}: бракує поля `{f}`")
        for f in sorted(set(e) - REQUIRED - SCRIPT_ONLY):
            errs.append(f"{cid}: поле `{f}` поза форматом")
        if not isinstance(cid, str) or not SLUG.match(cid):
            errs.append(f"{cid}: `id` має бути slug (a-z, 0-9, дефіс)")
        elif cid in seen:
            errs.append(f"{cid}: `id` повторюється")
        seen.add(cid)
        for f in ("title", "how"):
            if f in e and (not isinstance(e[f], str) or not e[f].strip()):
                errs.append(f"{cid}: порожнє `{f}`")
        if typ not in ("script", "procedure"):
            errs.append(f"{cid}: `type` «{typ}» — має бути script або procedure")
        elif typ == "procedure":
            for f in sorted(SCRIPT_ONLY & set(e)):
                errs.append(f"{cid}: процедура не може мати `{f}` — вона не залежить від файлів репо")
        else:
            path, run = e.get("path"), e.get("run")
            if not isinstance(path, str) or not path.strip():
                errs.append(f"{cid}: скрипт без `path`")
            elif Path(path).is_absolute() or ".." in Path(path).parts:
                errs.append(f"{cid}: `path` «{path}» виходить за межі репо")
            elif not exists_at_d(path):
                errs.append(f"{cid}: `path` «{path}» не існував у коміті до D ({D}) — механізм із майбутнього")
            # Запускається версія з коміту до D, а не поточна: шлях існував і тоді, але скрипт
            # міг вирости після D (рев'ю Codex до PR #204: run-tests.sh — 943 рядки в fae665c, 3627 нині).
            if not isinstance(run, str) or not isinstance(path, str) or f"{AT}/{path}" not in run:
                errs.append(f"{cid}: `run` має запускати `{AT}/path` — версію з коміту до D, а не поточну")
        catches = e.get("catches")
        if not isinstance(catches, list) or not catches:
            errs.append(f"{cid}: `catches` — непорожній список `kind/severity`")
        else:
            for c in catches:
                k, _, s = str(c).partition("/")
                if k not in kinds or s not in sevs:
                    errs.append(f"{cid}: клас «{c}» поза кодовою книгою (kind × severity)")
        app = e.get("applies_to")
        if not isinstance(app, list) or not app:
            errs.append(f"{cid}: `applies_to` — непорожній список")
        else:
            for a in app:
                if a not in applies:
                    errs.append(f"{cid}: об'єкт «{a}» поза таблицею «Поле `applies_to`»")
        if str(e.get("cost")) not in costs or isinstance(e.get("cost"), bool):
            errs.append(f"{cid}: `cost` «{e.get('cost')}» поза таблицею «Поле `cost`»")
        origin = e.get("origin")
        if not isinstance(origin, list) or not origin:
            errs.append(f"{cid}: `origin` — непорожній список `seed:N`")
            continue
        for o in origin:
            m = re.fullmatch(r"seed:(\d+)", str(o))
            if not m:
                errs.append(f"{cid}: походження «{o}» — очікувано `seed:N`")
            elif int(m.group(1)) not in seeds:
                errs.append(f"{cid}: інциденту {o} нема в насіннєвому корпусі")
            elif seeds[int(m.group(1))] >= D:
                errs.append(f"{cid}: інцидент {o} датований {seeds[int(m.group(1))]} — не раніше D ({D})")
    for k in sorted(kinds):
        if not any(str(c).startswith(k + "/") for e in entries for c in (e.get("catches") or [])):
            errs.append(f"покриття: клас `{k}` не ловить жодна перевірка")
    for a in sorted(applies):
        if not any(a in (e.get("applies_to") or []) for e in entries):
            errs.append(f"покриття: до об'єкта `{a}` не застосовна жодна перевірка")
    return errs


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Каталог перевірок H2 не бачить майбутнього й узгоджений.")
    ap.add_argument("root", nargs="?", default=str(Path(__file__).resolve().parents[1]))
    ap.add_argument("--catalog")
    ap.add_argument("--legend")
    ap.add_argument("--seed")
    args = ap.parse_args(argv[1:])
    root = Path(args.root)
    cc = load_corpus_module()
    paths = {"каталог": Path(args.catalog) if args.catalog else root / CATALOG,
             "опис": Path(args.legend) if args.legend else root / LEGEND,
             "насіннєвий корпус": Path(args.seed) if args.seed else root / SEED,
             "кодова книга": root / cc.CODEBOOK}
    for name, p in paths.items():
        if not p.is_file():
            print(f"⊘ НЕ ГАНЯЛОСЬ: нема файлу ({name}) — {p}")
            return 2
    _, codes, _ = cc.parse_codebook(paths["кодова книга"].read_text(encoding="utf-8"))
    _, legend, _ = cc.parse_codebook(paths["опис"].read_text(encoding="utf-8"))
    kinds, sevs = codes.get("kind", set()), codes.get("severity", set())
    applies, costs = legend.get("applies_to", set()), legend.get("cost", set())
    for name, s in (("kind", kinds), ("severity", sevs), ("applies_to", applies), ("cost", costs)):
        if not s:
            print(f"⊘ НЕ ГАНЯЛОСЬ: таблиця «Поле `{name}`» порожня або відсутня")
            return 2
    seeds = seed_dates(paths["насіннєвий корпус"].read_text(encoding="utf-8"))
    if git(root, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        print("⊘ НЕ ГАНЯЛОСЬ: клон обрізаний або це не git-репо — коміт до D не встановити")
        return 2
    d_commit = git(root, "rev-list", "-1", "--first-parent", f"--before={D}T00:00:00", "HEAD").stdout.strip()
    if not d_commit:
        print(f"⊘ НЕ ГАНЯЛОСЬ: у першій лінії HEAD нема коміту до {D}")
        return 2
    entries = []
    for n, raw in enumerate(paths["каталог"].read_text(encoding="utf-8").splitlines(), 1):
        if raw.strip():
            try:
                entries.append(json.loads(raw))
            except json.JSONDecodeError as exc:
                print(f"  ✗ рядок {n}: не JSON ({exc.msg})")
                return 1
    errs = errors(entries, kinds, sevs, applies, costs, seeds,
                  lambda p: git(root, "cat-file", "-e", f"{d_commit}:{p}").returncode == 0)
    for e in errs:
        print(f"  ✗ {e}")
    print(f"\n  перевірок: {len(entries)} · коміт до D: {d_commit[:7]} · "
          f"sha256 каталогу: {hashlib.sha256(paths['каталог'].read_bytes()).hexdigest()}")
    order = sorted(sevs, key=["low", "medium", "high", "critical"].index) if sevs <= {
        "low", "medium", "high", "critical"} else sorted(sevs)
    print("  покриття kind × severity (скільки перевірок ловить клас):")
    print("    " + " ".join(f"{s:>11}" for s in ["kind \\ sev"] + order))
    for k in sorted(kinds):
        row = [sum(f"{k}/{s}" in (e.get("catches") or []) for e in entries) for s in order]
        print("    " + f"{k:>11} " + " ".join(f"{v:>11}" for v in row))
    if errs:
        print(f"🚩 знахідок у каталозі перевірок: {len(errs)}")
        return 1
    print("✅ каталог перевірок коректний: походження й механізми — до D, коди — з кодової книги")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
