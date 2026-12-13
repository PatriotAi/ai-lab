#!/usr/bin/env python3
"""check-prereg-freeze.py — заморожена пре-реєстрація не правиться після заморозки.

НАВІЩО. Пре-реєстрація (`experiments/*/preregistration.md`) фіксує гіпотези, пороги й
правила аналізу ДО збору даних. Без перевірки «заморозка» — лише слово: пороги можна тихо
підігнати під дані, і в звіті цього не видно (Core Rule 15, «звіт замість доказу»).

ЩО ПЕРЕВІРЯЄТЬСЯ. Якщо в шапці стоїть `**SHA:** <коміт>`, увесь документ — заголовок,
преамбула з правилами, гіпотези, пороги й усе після `## Журнал відхилень`, крім записів
самого журналу, — мусить збігатися з версією в тому коміті (хвіст після журналу —
дванадцяте рев'ю Codex до PR #96). Змінюватися можуть лише ЗНАЧЕННЯ полів статусу й
заморозки: слово статусу з версією й датою (`**Статус:** ЗАМОРОЖЕНО v1.0 (2026-11-01)`), дата
`**Заморожено:**` і `**SHA:**`. Преамбула теж містить правила, і її правка після заморозки
інакше пройшла б мовчки (дев'яте рев'ю Codex до PR #96). Решта рядка поруч із цими полями
теж заморожена: рядок статусу буває змішаним («ЧЕРНЕТКА v0.1. v0.1 виправляє…»), і відкидання
цілого рядка пропускало правку змісту (десяте рев'ю Codex до PR #96). Журнал
відхилень — лише доповнюватися: запис, що вже був у будь-якому коміті після заморозки,
мусить лишатися (восьме рев'ю Codex до PR #96 — інакше відхилення можна тихо прибрати
після аналізу).

Не заморожено (`**SHA:** —`) — чернетка, перевіряти нічого. Але якщо в історії git
файл УЖЕ мав коміт заморозки, а зараз рядка SHA немає чи він пошкоджений — це зняття
заморозки, а не чернетка: інакше достатньо стерти SHA, щоб правки порогів пройшли мовчки
(рев'ю Codex до PR #96). Так само SHA мусить лишатися ПЕРВІСНИМ — тим, що вперше записаний
в історії: підставити SHA пізнішого коміту, де тіло вже змінене, — це перезаморозка без
журналу відхилень (друге рев'ю Codex до PR #96). І файл не може тихо зникнути: заморожена
пре-реєстрація, якої вже немає на своєму шляху (видалена чи перейменована), — знахідка
(третє рев'ю Codex до PR #96). В обрізаному (shallow) клоні історії замало, щоб це довести:
файл, видалений до межі завантаженої історії, просто не видно. Тоді перевірка не виконується
(код 2, «НЕ ГАНЯЛОСЬ»), а не звітує «чисто» (шосте рев'ю Codex до PR #96). Так само, якщо
переданий шлях не є коренем git-репозиторію: порожній результат там нічого не доводить
(сьоме рев'ю Codex до PR #96).

ЗАМОРОЖЕНІ ІНСТРУМЕНТИ (крок Ф0.14, рев'ю перед заморозкою R2). Таблиця під заголовком
`### Заморожені інструменти` фіксує файли виміру поза пре-реєстрацією: шлях у зворотних лапках
і sha256 (64 шістнадцяткові). Після заморозки рядки таблиці лише доповнюються: рядки, що були
в коміті заморозки, лишаються дослівно, тому таблиця вилучена з порівняння тіла й звіряється
окремо. Кожен рядок мусить мати шлях і sha256; файл мусить існувати, а його sha256 — збігатися
з ОСТАННІМ рядком для цього шляху, а сам файл — відстежуватися git. Свідома зміна чи новий
інструмент — новий рядок плюс запис у журналі відхилень, що називає цей шлях; дописаний рядок
без такого запису — знахідка (інакше інструмент можна тихо підмінити чи додати).

ДАНІ ЛИШЕ ПІСЛЯ ЗАМОРОЗКИ (крок Ф0.14, R20). Для пре-реєстрації зі схемою заморозки (у файлі
є поле `**SHA:**`) файли даних у її теці — `corpus.jsonl`, `replay.md`, `results.json`
(результат прогону абляції) — на будь-якій глибині: коміт, що ПЕРШИМ додав такий файл, мусить
мати коміт заморозки серед предків і не бути ним самим. Дані при незамороженій пре-реєстрації
теж знахідка — і закомічені, і лише в робочій теці чи індексі. Пре-реєстрації без поля
`**SHA:**` (старі серії) цим правилом не охоплені. Таблиця інструментів звіряється з КОЖНИМ
закоміченим станом після заморозки (дописаний рядок теж не видаляється), а запис журналу
покриває рядок, лише якщо називає його шлях точно, у зворотних лапках.

Запуск:
    python3 scripts/check-prereg-freeze.py [корінь]
    python3 scripts/check-prereg-freeze.py --sha256 [корінь]   # sha256 файлів таблиці (для коміту заморозки)
Код виходу: 0 — чисто · 1 — тіло змінено після заморозки або заморозку знято ·
2 — перевірити неможливо (коміт заморозки не знайдено, клон обрізаний або це не корінь репо).
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

SHA = re.compile(r"\*\*SHA:\*\*\s*`?([0-9a-f]{7,40})`?")
JOURNAL = "## Журнал відхилень"
TOOLS = "### Заморожені інструменти"
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
TICKED = re.compile(r"`([^`]+)`")
DATA = {"corpus.jsonl", "replay.md", "results.json"}


UPPER = r"[A-ZА-ЯІЇЄҐ'’-]+"
DATE = r"\d{4}-\d{2}-\d{2}"
# Значення, які після заморозки можуть змінюватися: слово статусу з версією й датою, дата
# заморозки, SHA. Решта рядка, навіть поруч із цими полями, заморожена.
FREE = {
    "Статус": rf"{UPPER}(?:\s+{UPPER})*(?:\s+v\d+(?:\.\d+)*)?(?:\s+\({DATE}\))?",
    "Заморожено": rf"—(?:\s+\(ще ні\))?|{DATE}(?:[ T]\d{{2}}:\d{{2}}(?::\d{{2}})?(?:\s?UTC|Z)?)?",
    "SHA": r"—|`?[0-9a-f]{7,40}`?",
}
MASKS = [re.compile(rf"(\*\*{name}:\*\*)\s*(?:{value})") for name, value in FREE.items()]


def section_span(lines: list[str], head: str) -> range:
    """Рядки секції (без її заголовка) до наступного заголовка того ж чи вищого рівня."""
    start = next((i for i, ln in enumerate(lines) if ln.startswith(head)), None)
    if start is None:
        return range(0)
    level = head.split(" ")[0]
    stops = tuple("#" * n + " " for n in range(1, len(level) + 1))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(stops)), len(lines))
    return range(start + 1, end)


def journal_span(lines: list[str]) -> range:
    """Рядки секції журналу відхилень (без її заголовка); порожньо, якщо журналу нема."""
    return section_span(lines, JOURNAL)


def data_row(ln: str, header: str = "Дата") -> bool:
    """Рядок даних таблиці: не шапка і не розділювач. Заглушка «—» теж рядок даних."""
    if not ln.lstrip().startswith("|") or set(ln.replace("|", "").strip()) <= set("-: "):
        return False
    return ln.strip().strip("|").split("|")[0].strip() != header


def tool_rows(text: str) -> list[str]:
    """Рядки даних таблиці «Заморожені інструменти» (без шапки «Шлях» і розділювача)."""
    lines = text.splitlines()
    return [lines[i].strip() for i in section_span(lines, TOOLS) if data_row(lines[i], "Шлях")]


def parse_tool(row: str) -> tuple[str | None, str | None]:
    """(шлях, sha256) рядка таблиці: шлях — перший у зворотних лапках у першій комірці."""
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    path = TICKED.search(cells[0]) if cells else None
    digest = HEX64.search(cells[1]) if len(cells) > 1 else None
    return (path.group(1) if path else None, digest.group(0) if digest else None)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def body(text: str) -> list[str]:
    """Увесь документ, крім записів журналу, із замаскованими значеннями статусу й заморозки.

    Хвіст після журналу теж заморожений: інакше нову секцію з іншим порогом можна дописати
    після `## Журнал відхилень`, і її не бачила б жодна перевірка (дванадцяте рев'ю Codex до PR #96).
    """
    lines = text.splitlines()
    span = journal_span(lines)
    tools = section_span(lines, TOOLS)
    masked = []
    for i, ln in enumerate(lines):
        if i in span and data_row(ln):
            continue
        if i in tools and data_row(ln, "Шлях"):
            continue
        for mask in MASKS:
            ln = mask.sub(r"\1 …", ln)
        masked.append(ln)
    return masked


def journal_rows(text: str) -> list[str]:
    """Записи журналу відхилень: рядки даних таблиці без заглушки «—»."""
    lines = text.splitlines()
    rows = []
    for i in journal_span(lines):
        ln = lines[i]
        if not data_row(ln):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(c in ("—", "") for c in cells):
            continue
        rows.append(ln.strip())
    return rows


def frozen_text(root: Path, sha: str, rel: str) -> str | None:
    run = subprocess.run(["git", "show", f"{sha}:{rel}"], cwd=root,
                         capture_output=True, text=True)
    return run.stdout if run.returncode == 0 else None


def original_freeze(root: Path, rel: str) -> str | None:
    """Первісний SHA заморозки: той, що стоїть у найстарішій версії файлу з рядком SHA."""
    log = subprocess.run(["git", "log", "--reverse", "--format=%H", "--", rel], cwd=root,
                         capture_output=True, text=True)
    for sha in log.stdout.split():
        old = frozen_text(root, sha, rel)
        m = SHA.search(old or "")
        if m:
            return m.group(1)
    return None


def journal_since_freeze(root: Path, rel: str) -> list[str]:
    """Усі записи журналу з комітів, починаючи з першої версії з рядком заморозки."""
    log = subprocess.run(["git", "log", "--reverse", "--format=%H", "--", rel], cwd=root,
                         capture_output=True, text=True)
    seen: list[str] = []
    frozen = False
    for sha in log.stdout.split():
        old = frozen_text(root, sha, rel) or ""
        frozen = frozen or bool(SHA.search(old))
        if frozen:
            seen += [r for r in journal_rows(old) if r not in seen]
    return seen


def tools_since_freeze(root: Path, rel: str) -> list[list[str]]:
    """Стани таблиці інструментів у кожному коміті файлу, починаючи з першої версії із заморозкою."""
    log = run_git(root, "log", "--reverse", "--format=%H", "--", rel)
    states: list[list[str]] = []
    frozen = False
    for sha in log.stdout.split():
        old = frozen_text(root, sha, rel) or ""
        frozen = frozen or bool(SHA.search(old))
        if frozen:
            states.append(tool_rows(old))
    return states


def tools_findings(root: Path, rel: str, text: str, old: str, sha: str) -> list[str]:
    """Таблиця інструментів: лише доповнюється, кожен рядок має шлях і sha256, файли збігаються."""
    out: list[str] = []
    now, then = tool_rows(text), tool_rows(old)
    # Кожен закомічений стан таблиці після заморозки — префікс поточного: інакше дописаний рядок
    # (v3) можна видалити й повернутися до v2 (рев'ю Codex до PR #209).
    for past in [then] + tools_since_freeze(root, rel):
        if now[:len(past)] != past:
            gone = next((r for r, c in zip(past, now + [""] * len(past)) if r != c), past[-1])
            return [f"{rel}: рядок таблиці «Заморожені інструменти» змінено чи видалено після "
                    f"заморозки {sha} — «{gone[:70]}»"]
    # Кожен дописаний рядок забирає СВІЙ запис журналу, доданий після заморозки й названий шляхом:
    # інакше старий запис про v2 покривав би й v3 (рев'ю Codex до PR #209).
    at_freeze = journal_rows(old)
    fresh = [r for r in journal_rows(text) if r not in at_freeze]
    frozen_paths = {parse_tool(r)[0] for r in then}
    latest: dict[str, str] = {}
    for i, row in enumerate(now):
        path, digest = parse_tool(row)
        if not path or not digest:
            out.append(f"{rel}: рядок інструмента без шляху в `…` чи без sha256 — «{row[:70]}»")
            continue
        # Будь-який дописаний після заморозки рядок — і новий хеш, і новий інструмент — лише із
        # записом у журналі, що називає шлях (рев'ю Codex до PR #209: новий шлях проходив мовчки).
        if i >= len(then):
            # Шлях — точно в зворотних лапках, не підрядок: запис про `tool.py.bak` не покриває
            # `tool.py` (рев'ю Codex до PR #209).
            entry = next((r for r in fresh if path in TICKED.findall(r)), None)
            if entry is None:
                what = "новий sha256 для" if path in frozen_paths else "новий інструмент"
                out.append(f"{rel}: {what} {path} дописано без власного запису в журналі відхилень")
            else:
                fresh.remove(entry)
        latest[path] = digest
    for path, digest in latest.items():
        f = root / path
        # У зафіксованому дереві HEAD, а не лише в індексі: доданий `git add`, але не закомічений
        # файл чистий checkout не відтворить (рев'ю Codex до PR #209). Межа [C]: незакомічена зміна
        # вже закоміченого інструмента звіряється за робочою текою — так перевірка працює й до коміту.
        tracked = subprocess.run(["git", "cat-file", "-e", f"HEAD:{path}"], cwd=root,
                                 capture_output=True, text=True).returncode == 0
        if f.is_symlink():
            # Байти цілі посилання читаються з робочої теки, а не з HEAD: чистий checkout їх не
            # відтворить (рев'ю Codex до PR #209). Заморожений інструмент — лише звичайний файл.
            out.append(f"{rel}: заморожений інструмент {path} — символьне посилання; має бути звичайний файл")
        elif not f.is_file():
            out.append(f"{rel}: заморожений інструмент {path} відсутній")
        elif not tracked:
            # Хеш файлу лише з робочої теки нічого не фіксує: чистий checkout його не відтворить
            # (рев'ю Codex до PR #209).
            out.append(f"{rel}: заморожений інструмент {path} не відстежується git (нема в коміті HEAD)")
        elif file_sha256(f) != digest:
            out.append(f"{rel}: sha256 {path} не збігається з таблицею — інструмент змінено "
                       f"після заморозки (зараз {file_sha256(f)[:12]}…, у таблиці {digest[:12]}…)")
    return out


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def data_findings(root: Path, rel: str, freeze: str | None) -> list[str]:
    """Перший коміт кожного файлу даних у теці пре-реєстрації — строго після заморозки."""
    folder = rel.rsplit("/", 1)[0]
    # `-m`: без нього git log не показує diff комітів злиття, і файл, уперше доданий у коміті
    # злиття, проходив би мовчки (рев'ю Codex до PR #209).
    log = run_git(root, "log", "-m", "--no-renames", "--format=", "--name-only", "--diff-filter=A", "--", folder)
    paths = sorted({p.strip() for p in log.stdout.splitlines()
                    if p.strip() and p.strip().rsplit("/", 1)[-1] in DATA})
    out: list[str] = []
    full = resolve(root, freeze) if freeze else None
    if not freeze:
        # До заморозки дані не мусять бути й у робочій теці чи індексі: історія бачить лише
        # коміти, тож незакомічений файл проходив би мовчки (рев'ю Codex до PR #209).
        for f in sorted((root / folder).rglob("*")):
            p = f.relative_to(root).as_posix()
            if f.name in DATA and f.is_file() and p not in paths:
                out.append(f"{rel}: дані {p} є в робочій теці (не закомічено), а пре-реєстрацію "
                           f"не заморожено")
    # Межа — не сам коміт за SHA, а коміт, що ВПЕРШЕ записав рядок `**SHA:** <hex>` в історію:
    # інакше SHA можна вписати заднім числом у тому ж коміті, що додає дані, вказавши на ранішу
    # чернетку (незалежне рев'ю #209). Дані мусять мати цей коміт строго серед предків.
    record = recorded_freeze(root, rel) if freeze else None
    for path in paths:
        # КОЖЕН коміт, що додав файл, а не лише перший за датою: гілка від стану до заморозки може
        # додати ті самі дані пізніше й злитися (незалежне рев'ю #209).
        added = run_git(root, "log", "-m", "--no-renames", "--reverse", "--diff-filter=A", "--format=%H", "--", path)
        for commit in dict.fromkeys(added.stdout.split()):
            if not freeze:
                out.append(f"{rel}: дані {path} додано ({commit[:7]}), а пре-реєстрацію не заморожено")
                break
            if (record is None or commit == record
                    or run_git(root, "merge-base", "--is-ancestor", record, commit).returncode):
                where = (f"запис заморозки {record[:7]}" if record
                         else "закомічений запис заморозки")
                out.append(f"{rel}: дані {path} додано в {commit[:7]}, а коміт заморозки "
                           f"{freeze} ({where}) не серед його предків")
    return out


def recorded_freeze(root: Path, rel: str) -> str | None:
    """Коміт, що вперше записав у файл рядок `**SHA:** <hex>`; None — заморозка лише в робочій теці."""
    log = run_git(root, "log", "--reverse", "--format=%H", "--", rel)
    for sha in log.stdout.split():
        if SHA.search(frozen_text(root, sha, rel) or ""):
            return sha
    return None


def resolve(root: Path, sha: str) -> str:
    run = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"],
                         cwd=root, capture_output=True, text=True)
    return run.stdout.strip() or sha


def historical_paths(root: Path) -> set[str]:
    """Усі шляхи `experiments/**/preregistration.md`, що будь-коли були в історії git."""
    log = subprocess.run(["git", "log", "--format=", "--name-only", "--",
                          ":(glob)experiments/**/preregistration.md"],
                         cwd=root, capture_output=True, text=True)
    return {ln.strip() for ln in log.stdout.splitlines() if ln.strip()}


def print_sha256(root: Path) -> int:
    """Друкує sha256 файлів таблиці для коміту заморозки; відсутній шлях — код 1."""
    rc = 0
    for path in sorted((root / "experiments").rglob("preregistration.md")):
        for row in tool_rows(path.read_text(encoding="utf-8", errors="replace")):
            tool, _ = parse_tool(row)
            if not tool:
                print(f"  ✗ {path.relative_to(root).as_posix()}: рядок без шляху — «{row[:60]}»")
                rc = 1
            elif not (root / tool).is_file():
                print(f"  ✗ {tool}: файлу немає")
                rc = 1
            else:
                print(f"{file_sha256(root / tool)}  {tool}")
    return rc


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--sha256"]
    root = Path(args[0]) if args else Path(__file__).resolve().parents[1]
    if "--sha256" in argv[1:] and root.is_dir():
        return print_sha256(root)
    if not root.is_dir():
        print(f"check-prereg-freeze: немає такої теки: {root}", file=sys.stderr)
        return 2
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root,
                         capture_output=True, text=True)
    if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root.resolve():
        print(f"⊘ НЕ ГАНЯЛОСЬ: {root} — не корінь git-репозиторію; без історії перевірити "
              f"заморозку неможливо")
        return 2
    shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=root,
                             capture_output=True, text=True).stdout.strip()
    if shallow == "true":
        print("⊘ НЕ ГАНЯЛОСЬ: клон обрізаний (shallow) — історії замало, щоб довести, що "
              "заморожені пре-реєстрації не змінені й не зникли; потрібен git fetch --unshallow")
        return 2
    changed: list[str] = []
    missing: list[str] = []
    for path in sorted((root / "experiments").rglob("preregistration.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        m = SHA.search(text)
        rel = path.relative_to(root).as_posix()
        first = original_freeze(root, rel)
        if "**SHA:**" in text:
            changed += data_findings(root, rel, first or (m.group(1) if m else None))
        if not m:
            if first:
                changed.append(f"{rel}: заморозку знято — рядок SHA відсутній чи пошкоджений, "
                               f"а історія вже мала заморозку {first}")
            continue
        if first and resolve(root, first) != resolve(root, m.group(1)):
            changed.append(f"{rel}: SHA заморозки підмінено — первісний {first}, "
                           f"зараз {m.group(1)}")
            continue
        old = frozen_text(root, m.group(1), rel)
        if old is None:
            missing.append(f"{rel}: коміт заморозки {m.group(1)} не знайдено")
            continue
        current = journal_rows(text)
        lost = [r for r in journal_since_freeze(root, rel) if r not in current]
        if lost:
            changed.append(f"{rel}: запис журналу відхилень видалено після заморозки — «{lost[0][:70]}»")
            continue
        now, then = body(text), body(old)
        if now != then:
            diff = next((i for i, (a, b) in enumerate(zip(now, then)) if a != b),
                        min(len(now), len(then)))
            line = next((ln for ln in now[diff:] if ln.strip()), "(рядок видалено)")[:90]
            changed.append(f"{rel}: тіло змінено після заморозки {m.group(1)} — «{line}»")
            continue
        changed += tools_findings(root, rel, text, old, m.group(1))
    for rel in sorted(historical_paths(root)):
        if (root / rel).is_file():
            continue
        first = original_freeze(root, rel)
        if first:
            changed.append(f"{rel}: заморожену пре-реєстрацію (заморозка {first}) "
                           f"видалено або перейменовано")
    for f in missing:
        print(f"  ✗ {f}")
    for f in changed:
        print(f"  ✗ {f}")
    if changed:
        print("\n  Після заморозки гіпотези, пороги й правила аналізу не правляться. "
              "Свідому зміну запиши в «Журнал відхилень», а тіло поверни як було.")
        return 1
    if missing:
        return 2
    print("✅ заморожені пре-реєстрації не змінено після заморозки; інструменти збігаються, "
          "дані — лише після заморозки")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
