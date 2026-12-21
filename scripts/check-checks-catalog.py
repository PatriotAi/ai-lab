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
- `script`: `path` існує в останньому коміті першої лінії історії HEAD до D (коміт D). `pinned` —
  файли й теки (`тека/`), що їх накладають із коміту D на копію дерева рішення перед запуском; кожен
  існував у коміті D, `path` серед них, і кожен файл тієї ж теки, на який посилається версія
  скрипта з коміту D, теж закріплений (допоміжні файли — рев'ю Codex до PR #204: `run-tests.sh`
  запускає `tests/probe-classify.py`, що виріс після D). `run` — рівно `python3|bash <path> [арг…]`,
  без `;`, `&&`, `|`, підстановок: інакше рядок міг би запустити поточну версію поруч із закріпленою.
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
import shlex
import subprocess
import sys
from pathlib import Path

BASE = "experiments/verified-development"
CATALOG = f"{BASE}/check-catalog.jsonl"
LEGEND = f"{BASE}/check-catalog.md"
SEED = f"{BASE}/incident-corpus-seed.md"
README = f"{BASE}/README.md"
# Склад каталогу, заявлений у рядку 0.11 README: «16 перевірок: 7 скриптів, 9 процедур». Випалий рядок
# каталогу інакше пройшов би, бо інші записи перекривають його покриття (рев'ю Codex до #204);
# після заморозки склад тримає ще й sha256 каталогу в таблиці «Заморожені інструменти».
COMPOSITION = re.compile(r"(\d+) перевірок: (\d+) скрипт\w*, (\d+) процедур\w*")
D = dt.date(2026, 9, 1)
YEAR = 2026
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = {"id", "type", "title", "how", "catches", "cost", "applies_to", "origin"}
SCRIPT_ONLY = {"path", "run", "pinned"}
INTERP = {"python3", "bash"}
SHELL_META = re.compile(r"[;&|`<>]|\$\(")
EXEC_REF = re.compile(r"(?:python3|bash|sh|source|\.)\s+[\"']?(?:\$\{?\w+\}?/)?([\w./-]+\.(?:py|sh))\b")
IMPORT = re.compile(r"^\s*(?:from|import)\s+(\w+)", re.M)
# Шлях, складений через pathlib: `… / "scripts" / "skill_guard.py"` — виклик файлів у чужих теках
# (рев'ю Codex до PR #204: `maintain.py` з коміту D сам знаходить і запускає guard-и навичок).
PATH_JOIN = re.compile(r"((?:/\s*[\"'][\w.-]+[\"']\s*)*/\s*[\"']([\w.-]+\.(?:py|sh))[\"'])")
SEED_ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d{2})-(\d{2})")


def load_corpus_module():
    spec = importlib.util.spec_from_file_location("check_corpus", Path(__file__).with_name("check-corpus.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def seed_dupes(text: str) -> list[int]:
    """Номери інцидентів, що трапляються в корпусі більше одного разу."""
    nums = [int(m.group(1)) for ln in text.splitlines() if (m := SEED_ROW.match(ln))]
    return sorted({n for n in nums if nums.count(n) > 1})


def seed_dates(text: str) -> dict[int, dt.date]:
    """№ інциденту → дата (перший день діапазону, правило H4).

    Дубль номера не перезаписує дату: інакше дописаний рядок «№13 від 08-31» підмінив би
    інцидент після D на «до D» (рев'ю Codex до PR #204). Дублі звітує `seed_dupes`.
    """
    out = {}
    for ln in text.splitlines():
        m = SEED_ROW.match(ln)
        if m and int(m.group(1)) not in out:
            try:
                out[int(m.group(1))] = dt.date(YEAR, int(m.group(2)), int(m.group(3)))
            except ValueError:
                pass
    return out


def git_glob(pattern: str) -> re.Pattern:
    """Шаблон за семантикою `:(glob)` у git: `*` і `?` не перетинають `/`, `**/` — будь-яка глибина.

    Python `fnmatch` пускає `*` через `/`: `tests/*` «закріпив» би `tests/sub/x.py`, якого git checkout
    не накладе (рев'ю Codex до #204).
    """
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out, i = out + "/.*", i + 3
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def covered(path: str, pinned: list[str]) -> bool:
    """Шлях закріплено: збіг, тека `x/` чи шаблон з `*` (семантика `:(glob)` у git checkout)."""
    return any(path == p or (p.endswith("/") and path.startswith(p))
               or ("*" in p and git_glob(p).match(path)) for p in pinned)


def helpers(path: str, text: str, exists_at_d, d_files=()) -> set[str]:
    """Файли тієї ж теки, що й `path`, які запускає чи імпортує версія скрипта з коміту D.

    Лише в контексті виконання: після `python3|bash|sh|source|.` (з можливим `$VAR/`) чи як
    `import`/`from … import` сусіднього модуля. Згадка в тексті повідомлення чи docstring — не
    допоміжний файл. Будь-якої теки — шлях, складений через pathlib (`… / "scripts" / "skill_guard.py"`):
    кожен файл коміту D, чий шлях закінчується цими частинами. Межа [C]: шлях, зібраний у змінній
    чи рядковою склейкою, евристика не бачить.
    """
    folder = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
    refs = set(EXEC_REF.findall(text))
    refs |= {m + ".py" for m in IMPORT.findall(text)}
    out = set()
    for ref in refs:
        ref = ref.lstrip("./") if ref.startswith("./") else ref
        for cand in (ref, folder + ref):
            if cand != path and cand.startswith(folder) and exists_at_d(cand):
                out.add(cand)
    # Тестовий помічник будь-якої теки (шлях від кореня з сегментом `tests`), що його запускає скрипт:
    # тести — частина перевірки, а не перевірюваний код (рев'ю Codex до PR #204: `run-tests.sh` з
    # коміту D запускає `security/tests/test-standalone.sh`, який виріс після D). Перевірюваний код
    # (`security/spine/classify.py`) береться з дерева рішення — так і має бути.
    # Лише для shell-скриптів: у Python рядок «bash tests/…» — це текст повідомлення (security-drift.py),
    # а справжній запуск іде списком аргументів subprocess. Межа [C]: такий запуск евристика не бачить.
    for ref in EXEC_REF.findall(text) if path.endswith(".sh") else ():
        ref = ref[2:] if ref.startswith("./") else ref
        if ref != path and "tests" in Path(ref).parts[:-1] and exists_at_d(ref):
            out.add(ref)
    for join, _ in PATH_JOIN.findall(text):
        tail = "/" + "/".join(re.findall(r"[\"']([\w.-]+)[\"']", join))
        out |= {f for f in d_files if f != path and f.endswith(tail)}
    return out


def run_errors(cid: str, path: str, run) -> list[str]:
    """`run` запускає саме `path` інтерпретатором, без складених команд."""
    if not isinstance(run, str) or not run.strip():
        return [f"{cid}: скрипт без `run`"]
    if SHELL_META.search(run) or "\n" in run or "\r" in run:
        return [f"{cid}: `run` — одна команда без `;`, `&&`, `|`, переносів рядка, перенаправлень і підстановок"]
    try:
        tokens = shlex.split(run)
    except ValueError:
        return [f"{cid}: `run` не розбирається як команда"]
    if len(tokens) < 2 or tokens[0] not in INTERP or tokens[1] != path:
        return [f"{cid}: `run` має бути `python3|bash {path} …` — запуск саме закріпленого файлу"]
    return []


def errors(entries: list[dict], kinds: set[str], sevs: set[str], applies: set[str], costs: set[str],
           seeds: dict[int, dt.date], exists_at_d, read_at_d=lambda p: "", d_files=()) -> list[str]:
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
            elif any(c in path for c in "*?["):
                # Шаблон у `path` оболонка розгорне й у файли дерева рішення після D (рев'ю Codex до #204);
                # шаблони — лише в `pinned`.
                errs.append(f"{cid}: `path` «{path}» — шаблон; шаблони дозволено лише в `pinned`")
            elif not exists_at_d(path):
                errs.append(f"{cid}: `path` «{path}» не існував у коміті до D ({D}) — механізм із майбутнього")
            elif d_files and path not in d_files:
                # Тека в `path`: `python3 scripts/` запустить `__main__.py`, доданий після D, — overlay-режим
                # git checkout не прибирає файлів рішення, яких не було в D (рев'ю Codex до #204).
                errs.append(f"{cid}: `path` «{path}» — не файл коміту D (тека?); має бути файл")
            else:
                errs += run_errors(cid, path, run)
                # Запускається версія з коміту D, а не поточна: скрипт і його допоміжні файли могли
                # вирости після D (рев'ю Codex до PR #204: run-tests.sh — 943 рядки в fae665c, 3627 нині).
                pinned = e.get("pinned")
                if not isinstance(pinned, list) or not pinned or not all(isinstance(x, str) for x in pinned):
                    errs.append(f"{cid}: `pinned` — непорожній список файлів і тек із коміту D")
                else:
                    for x in pinned:
                        if Path(x).is_absolute() or ".." in Path(x).parts or not exists_at_d(x.rstrip("/")):
                            # Шаблон (`skills/*/scripts/skill_guard.py`) мусить збігатися хоч з одним файлом
                            # коміту D: інакше закріплення порожнє (рев'ю Codex до #204 — guard-и maintain.py).
                            errs.append(f"{cid}: закріплений «{x}» не існував у коміті D")
                    if not covered(path, pinned):
                        errs.append(f"{cid}: `path` не серед `pinned` — запуститься поточна версія")
                    for h in sorted(helpers(path, read_at_d(path), exists_at_d, d_files)):
                        if not covered(h, pinned):
                            errs.append(f"{cid}: допоміжний файл {h} не закріплено — запуститься його поточна версія")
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
             "кодова книга": root / cc.CODEBOOK,
             "README дослідження": root / README}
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
    seed_text = paths["насіннєвий корпус"].read_text(encoding="utf-8")
    seeds = seed_dates(seed_text)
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
    d_files = git(root, "ls-tree", "-r", "--name-only", d_commit).stdout.split()
    errs = errors(entries, kinds, sevs, applies, costs, seeds,
                  lambda p: (any(git_glob(p).match(f) for f in d_files) if "*" in p
                             else git(root, "cat-file", "-e", f"{d_commit}:{p}").returncode == 0),
                  lambda p: git(root, "show", f"{d_commit}:{p}").stdout, d_files)
    m = COMPOSITION.search(paths["README дослідження"].read_text(encoding="utf-8"))
    n_script = sum(e.get("type") == "script" for e in entries)
    n_proc = sum(e.get("type") == "procedure" for e in entries)
    if not m:
        errs.append("склад: README не заявляє «N перевірок: S скриптів, P процедур» — склад нема з чим звірити")
    elif (int(m[1]), int(m[2]), int(m[3])) != (len(entries), n_script, n_proc):
        errs.append(f"склад: README заявляє {m[1]} перевірок ({m[2]} скриптів, {m[3]} процедур), "
                    f"у каталозі {len(entries)} ({n_script} скриптів, {n_proc} процедур)")
    errs += [f"насіннєвий корпус: номер інциденту {n} повторюється — дата неоднозначна"
             for n in seed_dupes(seed_text)]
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
