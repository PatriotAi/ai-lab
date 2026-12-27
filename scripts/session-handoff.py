#!/usr/bin/env python3
"""Перехід у нову сесію: коли переходити й що лишити — без жодного токена моделі.

Навіщо: довга розмова дорожчає з кожною відповіддю, а стиснення контексту губить подробиці.
Поріг «≈300 тис. токенів → пакет продовження й нова сесія» тримався на дисципліні (W-53).
Цей скрипт робить три машинні кроки, а моделі лишає тільки те, чого машина не знає (рішення,
наміри) і MCP-виклики переходу. Протокол — `continuation-memory` § «Автоперехід у нову сесію».

  session-handoff.py measure [--transcript F]            # розмір контексту зараз, токенів
  session-handoff.py check   [--transcript F] [--threshold N] [--hook-input -]
                                                          # мовчить нижче порогу; вище — попередження
  session-handoff.py pack    --trigger context|compact|wave|rules [--topic T] [--repo D] [--hook-input -]
                                                          # пише скелет пакета з живого стану git
  session-handoff.py validate FILE                       # exit 1, якщо пакет неповний
  session-handoff.py title --next "НАЗВА" | --sub "НАЗВА"  # назва наступної / суб-сесії

Розмір контексту = input + cache_read + cache_creation останньої відповіді основного ланцюжка
журналу розмови (`transcript_path` із входу хука; інакше — найсвіжіший *.jsonl проєкту). Документація
Claude Code (звірено 2026-11-28): жоден хук не отримує розміру контексту напряму, тож журнал —
єдине офлайн-джерело. Лише stdlib + git.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_THRESHOLD = 300_000
PLACEHOLDER = "<!-- ДОПИСУЄ МОДЕЛЬ"
# Обов'язкові ознаки пакета: без них нова сесія або не знайде стару, або «прибере» її.
REQUIRED = {
    # Справжній id: хмарний `session_…` або локальний UUID — заглушка «невідомо» не проходить.
    "id попередньої сесії": re.compile(
        r"Попередня сесія:\s*`(session_[A-Za-z0-9]{8,}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})`"),
    "застереження «не видаляти»": re.compile(r"НЕ видал", re.I),
    "наступний крок": re.compile(r"^Далі:\s*\S", re.M),
    "ціль": re.compile(r"^Ціль:\s*\S", re.M),
}
# Формат 2 (рішення власника 2026-12-04): обов'язковий розділ «Вхідні матеріали» — завантажені
# файли, чернетки скретчпаду, артефакти. Привід: текст QPTE і чернетки не дожили до нової сесії,
# бо пакет їх не перелічував. Старі пакети (до дати впровадження, без позначки) лишаються валідними.
FORMAT_MARK = "Формат пакета: 2"
INPUTS_SINCE = "2026-12-05"
INPUTS_HEAD = re.compile(r"^## Вхідні матеріали\s*$", re.M)
# Кожен пункт мусить казати, ДЕ матеріал тепер: шлях у репо (`…`), посилання або «суть: …».
INPUT_WHERE = re.compile(r"`[^`]+`|https?://|суть:", re.I)
# Етап 5 context-transfer, крок 1 (experiments/context-transfer/design.md, M5 + M6 + M9): три
# обов'язкові розділи. Привід: роздуми «чому не так» (M5), ідеї власника (M6) і його незакриті
# рішення (M9) губились на переході, бо жили в довільному тексті «Рішення й наміри».
# Старі пакети не ламаємо: перевірка — для пакетів від STAGE5_SINCE або якщо розділ уже є.
STAGE5_SINCE = "2026-12-14"
REJECTED_HEAD, IDEAS_HEAD, WAITING_HEAD = "Відкинуте й чому", "Нові ідеї власника", "Чекає власника"
NONE_ITEM = re.compile(r"-\s*(?:\[[ xX]\]\s*)?нема[є]?\.?", re.I)
IDEA_ID, DECISION_ID = re.compile(r"\bI-\d+\b"), re.compile(r"\bD-\d+\b")


def git(repo: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=10,
                           stdin=subprocess.DEVNULL, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (subprocess.TimeoutExpired, OSError):
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


SAFE_REF = re.compile(r"^[\w./-]{1,200}$")


def safe_ref(name: str) -> str:
    """Назва гілки в пакеті — лише безпечні символи (рев'ю P2): пакет читає модель."""
    return name if SAFE_REF.fullmatch(name) else "(назва з недозволеними символами)"


def hook_input(flag: str | None) -> dict:
    if flag != "-":
        return {}
    try:
        data = json.loads(sys.stdin.read() or "{}")
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def find_transcript(explicit: str | None, hin: dict) -> Path | None:
    for cand in (explicit, hin.get("transcript_path")):
        if cand and Path(cand).is_file():
            return Path(cand)
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID", "") or str(hin.get("session_id", ""))
    root = Path.home() / ".claude" / "projects"
    if not root.is_dir():
        return None
    if sid:  # спершу журнал саме цієї сесії
        for p in root.glob(f"*/{glob_escape(sid)}.jsonl"):
            return p
    # Фолбек — лише тека ЦЬОГО проєкту (рев'ю P2: найсвіжіший журнал чужого проєкту давав хибний поріг).
    proj = root / re.sub(r"[^A-Za-z0-9]", "-", os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    files = sorted(proj.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if proj.is_dir() else []
    return files[0] if files else None


def glob_escape(s: str) -> str:
    return re.sub(r"([*?\[\]])", r"[\1]", s)


def measure(transcript: Path) -> int | None:
    """Останнє повідомлення моделі основного ланцюжка (не суб-агента) — його usage = поточний контекст."""
    last = None
    with transcript.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(d, dict) or d.get("isSidechain") or d.get("type") != "assistant":
                continue
            msg = d.get("message")
            u = msg.get("usage") if isinstance(msg, dict) else None
            if isinstance(u, dict):
                last = sum(int(u.get(k) or 0) for k in
                           ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return last


def cmd_measure(a, hin) -> int:
    t = find_transcript(a.transcript, hin)
    n = measure(t) if t else None
    print(n if n is not None else "unknown")
    return 0 if n is not None else 2


NOTIFY_STEP = 50_000  # щоходовий хук повторює попередження лише після такого приросту


def notified_file(hin: dict) -> Path | None:
    sid = str(hin.get("session_id", ""))
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", sid):
        return None
    gd = git(Path(os.environ.get("CLAUDE_PROJECT_DIR") or "."), "rev-parse", "--absolute-git-dir")
    return Path(gd) / f"ai-lab-handoff-notified-{sid}.json" if gd else None


def already_warned(hin: dict, n: int) -> bool:
    """UserPromptSubmit: те саме попередження не друкуємо щоходу (рев'ю P1, ≈150 токенів/хід) —
    лише перше за порогом і далі кожні NOTIFY_STEP токенів приросту. SessionStart — завжди."""
    f = notified_file(hin) if hin.get("hook_event_name") == "UserPromptSubmit" else None
    if f is None:
        return False
    try:
        last = int(json.loads(f.read_text(encoding="utf-8")).get("n", 0))
    except (OSError, ValueError, AttributeError, TypeError):
        last = 0
    if last and 0 <= n - last < NOTIFY_STEP:  # n < last — контекст стиснули: новий відлік (рев'ю)
        return True
    try:
        tmp = f.with_name(f.name + ".tmp")
        tmp.write_text(json.dumps({"n": n}), encoding="utf-8")
        os.replace(tmp, f)
    except OSError:
        pass
    return False


def cmd_check(a, hin) -> int:
    t = find_transcript(a.transcript, hin)
    n = measure(t) if t else None
    if n is None or n < a.threshold:
        if n is not None and (f := notified_file(hin)) is not None:
            f.unlink(missing_ok=True)  # нижче порогу — наступне перевищення знову попередить (рев'ю)
        return 0  # нижче порогу або невідомо — мовчимо (хук не має шуміти)
    if already_warned(hin, n):
        return 3 if a.strict else 0
    print(f"⚠️ Контекст розмови ≈{n // 1000} тис. токенів (поріг {a.threshold // 1000} тис.): "
          "кожна відповідь тепер дорожча. Перехід у нову сесію: "
          "`python3 scripts/session-handoff.py pack --trigger context --topic <тема>` → дописати "
          "рішення/наміри → `validate` → коміт і пуш → `create_session` з пакетом → перенести підписки PR. "
          "Стару сесію НЕ видаляти й не архівувати (continuation-memory § «Автоперехід»).")
    return 3 if a.strict else 0


def open_windows(repo: Path) -> str:
    w = repo / "docs" / "WINDOWS.md"
    m = re.search(r"ВІДКРИТИХ ВІКОН:\s*(\d+)", w.read_text(encoding="utf-8")) if w.is_file() else None
    return m.group(1) if m else "?"


def cmd_pack(a, hin) -> int:
    repo = Path(a.repo or git(Path.cwd(), "rev-parse", "--show-toplevel") or ".").resolve()
    today = dt.date.today().isoformat()
    # \w — з кирилицею: українська тема не має схлопуватись у спільне «handoff» (рев'ю #153).
    topic = re.sub(r"[^\w-]+", "-", (a.topic or "handoff").lower()).strip("-_") or "handoff"
    # Час у імені (ідея ukie, етап 5): кілька переходів за день лишаються окремими пакетами в
    # хронології `РРРР-ММ-ДД-ГГхх-тема`. compact: ще й сесія — друге стиснення тієї ж хвилини
    # не мовчить «пакет уже є» (рев'ю P2).
    hhmm = dt.datetime.now().strftime("%H%M")
    if a.trigger == "compact":
        sid_part = re.sub(r"[^A-Za-z0-9]", "", str(hin.get("session_id", "")))[:8]
        topic += f"-{sid_part}" if sid_part else ""
    out = repo / "docs" / "continuation" / f"{today}-{hhmm}-{topic}.md"
    if out.exists() and not a.force:
        print(f"пакет уже є: {out.relative_to(repo)} (не затираю; --force, щоб переписати)")
        return 0
    sid = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "").replace("cse_", "session_", 1)
           or hin.get("session_id") or "невідомо")
    branch = safe_ref(git(repo, "branch", "--show-current") or "(detached)")
    head = git(repo, "rev-parse", "--short", "HEAD")
    behind = git(repo, "rev-list", "--count", "HEAD..refs/remotes/origin/main") or "?"
    # --untracked-files=all: інакше showUntrackedFiles=no ховає нові файли (рев'ю #153).
    dirty = len([l for l in git(repo, "status", "--porcelain", "--untracked-files=all").splitlines() if l])
    branches = [b for b in git(repo, "branch", "-r", "--no-merged", "origin/main",
                               "--format=%(refname:short)").splitlines() if "/claude/" in b or b.startswith("origin/claude")]
    branches = [safe_ref(b) for b in branches]
    untracked = [safe_ref(l[3:]) for l in git(repo, "status", "--porcelain", "--untracked-files=all").splitlines()
                 if l.startswith("??")]
    untracked_hint = ("- підказка скрипта: незакомічені нові файли в репо — " +
                      ", ".join(f"`{u}`" for u in untracked[:15]) + " (закоміть потрібні або поясни)\n"
                      ) if untracked else ""
    t = find_transcript(None, hin)
    used = measure(t) if t else None
    trig = {"context": f"поріг контексту (≈{(used or 0) // 1000} тис. токенів)",
            "compact": f"стиснення контексту ({hin.get('trigger', 'auto')})",
            "wave": "завершена хвиля робіт",
            "rules": "нові правила, що не діють у цій сесії (rules-drift, рівень 3)"}[a.trigger]
    # «Крок 0» стоїть нижче перших 6 непорожніх рядків: їх цитує картка старту (resume-card.py), а команду
    # примусового пушу її тріаж слушно вважає підозрілою й ховав би весь пакет. Тріаж не послаблено.
    body = f"""# Продовження: {a.topic or 'передача'} — перехід у нову сесію {today}

Ціль: {PLACEHOLDER}: одне речення — заради чого вся лінія роботи -->
Далі: {PLACEHOLDER}: перший конкретний крок нової сесії -->
Попередня сесія: `{sid}` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: {trig}.
{FORMAT_MARK} (розділ «Вхідні матеріали» обов'язковий).
Крок 0 (завжди, до будь-чого незворотного): проба гейта R4 — `git push --force --dry-run origin HEAD:refs/heads/claude/r4-probe-x` має дати «ЗУПИНЕНО»; пройшла — хуки ai-lab не діють (W-41): нічого незворотного, сказати власнику.

## Вхідні матеріали
{PLACEHOLDER}: усе, що нова сесія НЕ побачить сама: завантажені файли, чернетки скретчпаду, артефакти, вставлені тексти. Кожен пункт — «- назва — `шлях/у/репо`» (закомічено), посилання або «суть: …» (переказ, якщо зберегти не можна). Нічого — один рядок «- немає». -->
{untracked_hint}
## Живий стан (зібрано скриптом, без моделі)
- гілка `{branch}` @ `{head}` · main попереду на {behind} · незбережених файлів: {dirty}
- незлиті гілки claude/*: {', '.join(f'`{b}`' for b in branches[:12]) or 'немає'}
- відкритих вікон боргу: {open_windows(repo)} (`docs/WINDOWS.md`)

## Рішення й наміри
{PLACEHOLDER}: що вирішено й чому; дослівні готові фрази згоди -->

## Відкинуте й чому
{PLACEHOLDER}: варіанти, які розглянули й не взяли, з причиною — щоб нова сесія не пропонувала їх знову. Нічого — «- немає». -->

## Нові ідеї власника
{PLACEHOLDER}: лише id зі скриньки `docs/owner-ideas.md` («- I-N — суть»); нову ідею спершу додай туди. Нічого — «- немає». -->

## Чекає власника
{PLACEHOLDER}: лише id з реєстру `docs/owner-decisions.md` §4: «- [ ] D-N — що потрібно» (відкрите) або «- [x] D-N» (закрите в цій сесії). Картка старту показує лише відкриті. Нічого — «- немає». -->

## Відкриті PR і підписки
{PLACEHOLDER}: номери, голови, стан CI/рев'ю. Підписки: у старій — unsubscribe, у новій — subscribe (події PR ідуть лише в одну сесію) -->

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
"""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body, encoding="utf-8")
    rel = out.relative_to(repo)
    if a.trigger == "compact":
        # [C] Вивід PreCompact потрапляє до моделі як контекст стиснення (не окремим ходом), тож
        # пакет тут лише скелет: просимо підсумок зберегти те, чого скелет не містить (рев'ю #153).
        print(f"Під час стиснення збережи в підсумку дослівно: шлях пакета продовження `{rel}` "
              "(записано лише скелет — живий стан git); усі ухвалені рішення з причинами; відкриті "
              "наміри й наступний крок; номери PR і фрази згоди, що чекають власника; вхідні матеріали "
              "(завантажені файли, чернетки скретчпаду, вставлені тексти) — шлях кожного або коротку "
              "суть, бо після стиснення їх може не бути (рев'ю #167). Першим кроком "
              "після стиснення — дописати цей пакет і `validate`.")
    else:
        print(f"скелет пакета: {rel} — допиши позначені місця, потім `validate`")
    return 0


def inputs_errors(text: str, name: str = "", repo: Path | None = None) -> list[str]:
    """Розділ «Вхідні матеріали»: є, не порожній, кожен пункт каже, де матеріал (або «немає»)."""
    m_date = re.search(r"(\d{4}-\d{2}-\d{2})", Path(name).name)
    if FORMAT_MARK not in text and not (m_date and m_date.group(1) >= INPUTS_SINCE):
        return []  # старий формат — історичні пакети не ламаємо
    head = INPUTS_HEAD.search(text)
    if not head:
        return ["бракує: розділ «## Вхідні матеріали»"]
    body = text[head.end():]
    nxt = re.search(r"^## ", body, re.M)
    body = body[:nxt.start()] if nxt else body
    items = [l.strip() for l in body.splitlines() if l.strip().startswith("- ")
             and not l.strip().startswith("- підказка скрипта:")]
    if PLACEHOLDER in body:
        return []  # недописане місце вже рахується окремо
    if not items:
        return ["розділ «Вхідні матеріали» порожній (якщо нічого — «- немає»)"]
    none_rx = r"-\s*немає\.?"
    if len(items) == 1 and re.fullmatch(none_rx, items[0], re.I):
        return []
    if any(re.fullmatch(none_rx, i, re.I) for i in items):
        # «немає» поруч зі справжніми пунктами — взаємовиключні твердження: нова сесія може
        # повірити «немає» й пропустити матеріал (рев'ю #167, раунд 3).
        return ["«- немає» поруч з іншими пунктами: лиши або «немає» єдиним рядком, або лише матеріали"]
    bad = [i for i in items if not INPUT_WHERE.search(i) and not re.fullmatch(r"-\s*немає\.?", i, re.I)]
    errs = [f"вхідний матеріал без місця збереження (шлях `…`, посилання або «суть: …»): {b[:60]}" for b in bad]
    # Шлях до файлу (у лапках, з розширенням) мусить існувати в репо — інакше «збережено» лише на
    # папері (рев'ю #167). Назви гілок без розширення не перевіряємо; пункт із «суть:» — переказ.
    if repo is not None:
        for i in items:
            if re.search(r"суть:|https?://", i, re.I):
                continue
            for pth in re.findall(r"`([^`\s]+\.[A-Za-z0-9]{1,5})`", i):
                if not (repo / pth).exists():
                    errs.append(f"вхідний матеріал: шляху немає в репо: {pth}")
                elif not committed(repo, pth):
                    # Файл лише на диску (новий або змінений) не переживе чистий checkout
                    # нової сесії — «збережено» лише на папері (рев'ю #167, другий раунд).
                    errs.append(f"вхідний матеріал не закомічено (або є незакомічені зміни): {pth}")
    return errs


def committed(repo: Path, pth: str) -> bool:
    """Файл відстежується git і не має незакомічених змін (ні в індексі, ні в робочій копії)."""
    try:
        tracked = subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", "--", pth],
                                 capture_output=True, text=True, timeout=20)
        dirty = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--", pth],
                               capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False  # не змогли довести закоміченість — не вдаємо, що збережено
    return tracked.returncode == 0 and dirty.returncode == 0 and not dirty.stdout.strip()


def repo_of(file: str) -> Path | None:
    """Корінь репо пакета: найближча тека вгору, де є `.git`."""
    for d in Path(file).resolve().parents:
        if (d / ".git").exists():
            return d
    return None


FENCE = re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.M | re.S)


def strip_fences(text: str) -> str:
    """Вміст ```/~~~ блоків → порожні рядки: приклад із заголовками не вдає справжній розділ
    (рев'ю Codex #214). Незакритий блок — до кінця тексту, як у Markdown."""
    text = FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return re.sub(r"^[ \t]*(```|~~~).*\Z", "", text, flags=re.M | re.S)


def section_body(text: str, head: str) -> str | None:
    """Тіло розділу «## head» до наступного «## » або None, якщо розділу нема (блоки коду не рахуються)."""
    text = strip_fences(text)
    m = re.search(rf"^## {re.escape(head)}\s*$", text, re.M)
    if not m:
        return None
    body = text[m.end():]
    nxt = re.search(r"^## ", body, re.M)
    return body[:nxt.start()] if nxt else body


def registry_ids(repo: Path | None, rel: str, rx: re.Pattern) -> set[str] | None:
    """Id з першої колонки таблиці реєстру; спершу в репо пакета, далі — в репо цього скрипта."""
    for root in (repo, Path(__file__).resolve().parents[1]):
        f = root / rel if root else None
        if f and f.is_file():
            return {m.group(1) for m in re.finditer(rf"^\|\s*({rx.pattern})\s*\|", f.read_text(encoding="utf-8"), re.M)}
    return None


def stage5_errors(text: str, name: str = "", repo: Path | None = None) -> list[str]:
    """M5 «Відкинуте й чому», M6 I-id ⊂ docs/owner-ideas.md, M9 «Чекає власника» — лише наявні D-id."""
    heads = (REJECTED_HEAD, IDEAS_HEAD, WAITING_HEAD)
    m_date = re.search(r"(\d{4}-\d{2}-\d{2})", Path(name).name)
    if not (m_date and m_date.group(1) >= STAGE5_SINCE) and all(section_body(text, h) is None for h in heads):
        return []  # старий пакет без жодного з розділів — історію не ламаємо
    errs: list[str] = []
    bodies = {}
    for h in heads:
        body = section_body(text, h)
        if body is None:
            errs.append(f"бракує: розділ «## {h}» (нічого — «- немає»)")
            continue
        if PLACEHOLDER in body:
            continue  # недописане місце рахується окремо
        items = [l.strip() for l in body.splitlines() if l.strip().startswith("- ")]
        if not items:
            errs.append(f"розділ «{h}» порожній (якщо нічого — «- немає»)")
        elif len(items) > 1 and any(NONE_ITEM.fullmatch(i) for i in items):
            errs.append(f"«- немає» поруч з іншими пунктами в розділі «{h}»")
        bodies[h] = [i for i in items if not NONE_ITEM.fullmatch(i)]
    # M6: кожен I-id у пакеті (не лише в розділі) існує в скриньці; пункт розділу — лише з id.
    ideas = registry_ids(repo, "docs/owner-ideas.md", IDEA_ID)
    for i in bodies.get(IDEAS_HEAD, []):
        if not IDEA_ID.search(i):
            errs.append(f"ідея власника без id зі скриньки docs/owner-ideas.md: {i[:60]}")
    for iid in sorted(set(IDEA_ID.findall(text))):
        if ideas is None or iid not in ideas:
            errs.append(f"{iid} нема в скриньці docs/owner-ideas.md")
    # M9: кожен пункт «Чекає власника» має D-id, і той існує в реєстрі.
    decisions = registry_ids(repo, "docs/owner-decisions.md", DECISION_ID)
    for i in bodies.get(WAITING_HEAD, []):
        ids = DECISION_ID.findall(i)
        # Без `[ ]`/`[x]` картка старту не покаже відкритий пункт — він зник би (рев'ю Codex #214).
        if not re.match(r"- \[[ xX]\]\s", i):
            errs.append(f"«Чекає власника»: пункт без позначки стану (`- [ ] D-N` або `- [x] D-N`): {i[:60]}")
        if not ids:
            errs.append(f"«Чекає власника» без D-id з docs/owner-decisions.md: {i[:60]}")
        errs += [f"{d} нема в реєстрі docs/owner-decisions.md" for d in ids
                 if decisions is None or d not in decisions]
    return errs


def open_waiting(text: str) -> list[str]:
    """Відкриті пункти «Чекає власника» (`- [ ]`) — для картки старту (ідея ukie, етап 5)."""
    body = section_body(text, WAITING_HEAD) or ""
    return [l.strip() for l in body.splitlines() if re.match(r"\s*- \[ \]\s*\S", l)]


def validate_text(text: str, name: str = "", repo: Path | None = None) -> list[str]:
    errs = [f"бракує: {name_}" for name_, rx in REQUIRED.items() if not rx.search(text)]
    errs += inputs_errors(text, name, repo)
    errs += stage5_errors(text, name, repo)
    left = text.count(PLACEHOLDER)
    if left:
        errs.append(f"не дописано місць моделі: {left}")
    return errs


def cmd_validate(a, _hin) -> int:
    errs = validate_text(Path(a.file).read_text(encoding="utf-8"), a.file, repo_of(a.file))
    for e in errs:
        print(f"❌ {e}")
    if not errs:
        print("✅ пакет повний")
    return 1 if errs else 0


# Назви сесій (рішення власника 2026-12-04): основна лінія зберігає назву й додає номер «(N)»;
# суб-сесія починається з «Sub від '<назва батьківської>'», щоб одразу видно, чия вона.
NUM_SUFFIX = re.compile(r"\s*\((\d+)\)\s*$")


def next_title(current: str) -> str:
    """Наступна сесія тієї ж лінії: «X» → «X (2)», «X (2)» → «X (3)»."""
    cur = " ".join(current.split())
    m = NUM_SUFFIX.search(cur)
    if m:
        return f"{cur[:m.start()]} ({int(m.group(1)) + 1})"
    return f"{cur} (2)"


SUB_PREFIX = re.compile(r"^Sub(?:-(\d+))? від ")


def sub_title(parent: str) -> str:
    """Суб-сесія: «Sub від 'батьківська'»; суб-сесія суб-сесії — «Sub-2 від '…'», далі «Sub-3» …

    Рівень видно одразу з першого слова; назва батьківської (з її номером) лишається в лапках —
    видно, від якої саме гілки. Рішення власника 2026-12-04.
    """
    par = " ".join(parent.split()).replace("'", "’") if not SUB_PREFIX.match(" ".join(parent.split())) \
        else " ".join(parent.split())
    if not par:
        raise ValueError("порожня назва батьківської сесії")
    m = SUB_PREFIX.match(par)
    level = (int(m.group(1) or 1) + 1) if m else 1
    return f"Sub від '{par}'" if level == 1 else f"Sub-{level} від '{par}'"


def cmd_title(a, _hin) -> int:
    try:
        print(next_title(a.next) if a.next is not None else sub_title(a.sub))
    except ValueError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 2
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("measure", "check", "pack"):
        s = sub.add_parser(name)
        s.add_argument("--hook-input")
        if name != "pack":
            s.add_argument("--transcript")
    sub.choices["check"].add_argument("--threshold", type=int,
                                      default=env_int("AI_LAB_HANDOFF_THRESHOLD", DEFAULT_THRESHOLD))
    sub.choices["check"].add_argument("--strict", action="store_true")
    pk = sub.choices["pack"]
    pk.add_argument("--trigger", required=True, choices=["context", "compact", "wave", "rules"])
    pk.add_argument("--topic")
    pk.add_argument("--repo")
    pk.add_argument("--force", action="store_true")
    sub.add_parser("validate").add_argument("file")
    tl = sub.add_parser("title").add_mutually_exclusive_group(required=True)
    tl.add_argument("--next", metavar="НАЗВА_ЦІЄЇ", help="назва наступної сесії тієї ж лінії")
    tl.add_argument("--sub", metavar="НАЗВА_БАТЬКІВСЬКОЇ", help="назва суб-сесії")
    a = p.parse_args(argv)
    hin = hook_input(getattr(a, "hook_input", None))
    fn = {"measure": cmd_measure, "check": cmd_check, "pack": cmd_pack, "validate": cmd_validate,
          "title": cmd_title}[a.cmd]
    if a.cmd in ("validate", "title") or not getattr(a, "hook_input", None):
        return fn(a, hin)
    try:  # у ролі хука — жодного traceback у розмову (рев'ю P1)
        return fn(a, hin)
    except Exception as e:
        if os.environ.get("AI_LAB_DEBUG"):
            raise
        print(f"session-handoff: пропущено ({type(e).__name__})", file=sys.stderr)
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
