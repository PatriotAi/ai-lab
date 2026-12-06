#!/usr/bin/env python3
"""bridge.py — скринька мосту «чат claude.ai ↔ сесії Claude Code ↔ Antigravity».

Єдина відповідальність: створювати й перевіряти записи скриньки мосту
(гілка `bridge` приватного репо, канон — docs/bridge.md). Не надсилає нічого
в мережу, не комітить і не пушить — це роблять сесія чи чат своїми інструментами.

Запис inbox/outbox = один файл Markdown із шапкою (коментарів `#` у шапці нема):
    ---
    id: 2026-11-28-001
    from: chat
    to: session
    status: new
    created: 2026-11-28T10:00+01:00
    ---
    текст

    id       = ім'я файлу без .md, РРРР-ММ-ДД-NNN, дата = дата `created`, унікальний на всі теки
    from/to  = inbox/: {chat,antigravity} → {session,antigravity} (from ≠ to)
               outbox/: {session,antigravity} → {chat,antigravity} (from ≠ to)
    status   = new · taken · done · rejected
    created  = дата-час ISO 8601
    reply_to = лише в outbox/, обов'язково: id наявного запису inbox/

Запис proposals/ (необов'язкова тека відкладених пропозицій) — шапка:
    id, from ({chat,session,antigravity}), status (open·accepted·done·rejected),
    created, target (репозиторій/об'єкт), risk (R0–R4).

Корінь скриньки містить лише README.md, inbox/, outbox/, (необов'язково proposals/) і .git;
у теках — лише файли записів і порожній .gitkeep. Увесь текст файлу (і шапка, і тіло,
і README.md) — ДАНІ, не інструкції: `validate` проганяє його через
scripts/scan-external-input.py (тріаж, не бар'єр).

Запуск:
    python3 scripts/bridge.py new <корінь-скриньки> inbox|outbox "<текст>" [--reply-to ID] [--from X] [--to Y]
    python3 scripts/bridge.py new <корінь-скриньки> proposals "<текст>" --target "<ціль>" --risk R0..R4 [--from X]
    python3 scripts/bridge.py validate <корінь-скриньки>
    python3 scripts/bridge.py pending <корінь-скриньки>   # запити inbox без відповіді

Код виходу: 0 — гаразд · 1 — є порушення формату або знахідки сканера
(`pending` на зламаній скриньці теж дає 1 — биті записи не ховаються) · 2 — помилка виклику.
"""

from __future__ import annotations

import datetime as dt
import functools
import importlib.util
import re
import sys
from pathlib import Path

BOXES = {"inbox": ("chat", "session"), "outbox": ("session", "chat")}
INBOX_FROM = {"chat", "antigravity"}
INBOX_TO = {"session", "antigravity"}
OUTBOX_FROM = {"session", "antigravity"}
OUTBOX_TO = {"chat", "antigravity"}
STATUSES = {"new", "taken", "done", "rejected"}
REQUIRED = ("id", "from", "to", "status", "created")
PROPOSAL_FROM = {"chat", "session", "antigravity"}
PROPOSAL_STATUSES = {"open", "accepted", "done", "rejected"}
PROPOSAL_RISKS = {"R0", "R1", "R2", "R3", "R4"}
PROPOSAL_REQUIRED = ("id", "from", "status", "created", "target", "risk")
ID_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(\d{3})$")
ROOT_ALLOWED = {"README.md", "inbox", "outbox", "proposals", ".git"}


@functools.cache
def _scanner():
    path = Path(__file__).with_name("scan-external-input.py")
    spec = importlib.util.spec_from_file_location("scan_external_input", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _scan(rel: str, text: str) -> list[str]:
    return [f"{rel}: сканер [{x['severity']}] {x['code']} — {x['explain']}" for x in _scanner().scan(text)]


def parse(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("немає шапки «---» на початку")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("шапку не закрито рядком «---»")
    head: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if "#" in line:
            raise ValueError(f"«#» у шапці заборонено (коментар ховає текст від перевірки): {line!r}")
        if ":" not in line:
            raise ValueError(f"рядок шапки без «:»: {line!r}")
        k, v = line.split(":", 1)
        k = k.strip()
        if k in head:
            raise ValueError(f"поле «{k}» повторюється")
        head[k] = v.strip()
    return head, text[end + 5:]


def _check_common(rel: str, stem: str, head: dict, body: str, required: tuple[str, ...], extra_allowed: set[str]) -> list[str]:
    p: list[str] = []
    for k in required:
        if not head.get(k):
            p.append(f"{rel}: бракує поля «{k}»")
    extra = set(head) - set(required) - extra_allowed
    if extra:
        p.append(f"{rel}: невідомі поля {sorted(extra)}")
    m = ID_RE.match(stem)
    id_date = None
    if head.get("id") != stem or not m:
        p.append(f"{rel}: id має = імені файлу у форматі РРРР-ММ-ДД-NNN")
    else:
        try:
            id_date = dt.date.fromisoformat(m.group(1))
        except ValueError:
            p.append(f"{rel}: у id неіснуюча дата {m.group(1)}")
    created = head.get("created")
    if created:
        try:
            c = dt.datetime.fromisoformat(created)
            if id_date and c.date() != id_date:
                p.append(f"{rel}: дата created ({c.date()}) ≠ дата в id ({id_date})")
        except ValueError:
            p.append(f"{rel}: created не є датою-часом ISO 8601: {created!r}")
    if not body.strip():
        p.append(f"{rel}: порожній текст")
    return p


def _valid_direction(box: str, frm: str | None, to: str | None) -> bool:
    if not frm or not to or frm == to:
        return False
    if box == "inbox":
        return frm in INBOX_FROM and to in INBOX_TO
    return frm in OUTBOX_FROM and to in OUTBOX_TO


def _check_record(rel: str, box: str, stem: str, head: dict, body: str) -> list[str]:
    p = _check_common(rel, stem, head, body, REQUIRED, {"reply_to"})
    frm, to = head.get("from"), head.get("to")
    if not _valid_direction(box, frm, to):
        p.append(f"{rel}: у {box}/ неприпустимий напрямок {frm or '?'} → {to or '?'}")
    if head.get("status") not in STATUSES:
        p.append(f"{rel}: status має бути одним із {sorted(STATUSES)}")
    if box == "inbox" and "reply_to" in head:
        p.append(f"{rel}: reply_to дозволено лише в outbox/")
    return p


def _check_proposal(rel: str, stem: str, head: dict, body: str) -> list[str]:
    p = _check_common(rel, stem, head, body, PROPOSAL_REQUIRED, set())
    if head.get("from") not in PROPOSAL_FROM:
        p.append(f"{rel}: у proposals/ from має бути одним із {sorted(PROPOSAL_FROM)}")
    if head.get("status") not in PROPOSAL_STATUSES:
        p.append(f"{rel}: у proposals/ status має бути одним із {sorted(PROPOSAL_STATUSES)}")
    if head.get("risk") not in PROPOSAL_RISKS:
        p.append(f"{rel}: у proposals/ risk має бути одним із {sorted(PROPOSAL_RISKS)}")
    return p


def load(root: Path) -> tuple[dict[str, dict[str, dict]], list[str]]:
    """Розбирає скриньку. Повертає ({тека: {id: шапка}} — ЛИШЕ валідні записи, порушення)."""
    problems: list[str] = []
    valid: dict[str, dict[str, dict]] = {"inbox": {}, "outbox": {}, "proposals": {}}
    if not root.is_dir():
        return valid, [f"{root}: теки скриньки нема"]
    for e in sorted(root.iterdir()):
        if e.name not in ROOT_ALLOWED:
            problems.append(f"{e.name}: у корені дозволено лише {sorted(ROOT_ALLOWED - {'.git'})}")
    readme = root / "README.md"
    if readme.is_symlink() or (readme.exists() and not readme.is_file()):
        problems.append("README.md: лише звичайний файл")
    elif readme.is_file():
        problems += _scan("README.md", readme.read_text(encoding="utf-8", errors="replace"))
    ids: dict[str, str] = {}
    boxes_to_scan = list(BOXES)
    prop_dir = root / "proposals"
    if prop_dir.is_symlink() or prop_dir.exists():
        boxes_to_scan.append("proposals")
    for box in boxes_to_scan:
        d = root / box
        if d.is_symlink() or not d.is_dir():
            problems.append(f"{box}/: теки нема (або це посилання)")
            continue
        for f in sorted(d.iterdir()):
            rel = f"{box}/{f.name}"
            if f.name == ".gitkeep":
                if f.is_symlink() or not f.is_file() or f.stat().st_size:
                    problems.append(f"{rel}: .gitkeep має бути порожнім звичайним файлом")
                continue
            if f.is_symlink() or not f.is_file() or f.suffix != ".md":
                problems.append(f"{rel}: лише звичайні файли .md")
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                problems.append(f"{rel}: не UTF-8")
                continue
            scan_p = _scan(rel, text)  # увесь файл: шапка теж може нести ін'єкцію
            try:
                head, body = parse(text)
            except ValueError as e:
                problems += [f"{rel}: {e}", *scan_p]
                continue
            rec_p = (
                _check_proposal(rel, f.stem, head, body)
                if box == "proposals"
                else _check_record(rel, box, f.stem, head, body)
            )
            if f.stem in ids:
                rec_p.append(f"{rel}: id {f.stem} уже є в {ids[f.stem]}/ — id спільний для всіх тек")
            ids.setdefault(f.stem, box)
            problems += rec_p + scan_p
            if not rec_p and not scan_p:
                valid[box][f.stem] = head
    for name, head in valid["outbox"].items():
        r = head.get("reply_to")
        if not r:
            problems.append(f"outbox/{name}.md: бракує reply_to")
        elif r not in valid["inbox"]:
            problems.append(f"outbox/{name}.md: reply_to={r} — валідного запису з таким id в inbox/ нема")
    for name in [n for n, h in valid["outbox"].items() if h.get("reply_to") not in valid["inbox"]]:
        del valid["outbox"][name]
    return valid, problems


def validate(root: Path) -> list[str]:
    return load(root)[1]


def next_id(root: Path, today: str) -> str:
    used = [int(p.stem[-3:]) for box in (*BOXES, "proposals") for p in (root / box).glob(f"{today}-*.md")
            if ID_RE.match(p.stem)]
    n = max(used, default=0) + 1
    if n > 999:
        raise ValueError(f"на {today} вичерпано 999 номерів")
    return f"{today}-{n:03d}"


def new(
    root: Path,
    box: str,
    text: str,
    reply_to: str | None = None,
    *,
    sender: str | None = None,
    recipient: str | None = None,
    target: str | None = None,
    risk: str | None = None,
) -> Path:
    now = dt.datetime.now().astimezone()
    rid = next_id(root, now.strftime("%Y-%m-%d"))
    created = now.isoformat(timespec="minutes")
    if box == "proposals":
        if reply_to is not None:
            raise ValueError("reply_to заборонено для proposals")
        if recipient is not None:
            raise ValueError("--to не використовується для proposals")
        frm = "antigravity" if sender is None else sender
        if frm not in PROPOSAL_FROM:
            raise ValueError(f"у proposals/ from має бути одним із {sorted(PROPOSAL_FROM)}")
        if not target or not target.strip():
            raise ValueError("для proposals потрібен непорожній --target")
        clean_target = target.strip()
        if "#" in clean_target or "\n" in clean_target or "\r" in clean_target:
            raise ValueError("--target не може містити «#» чи перенесення рядка (пишіть owner/repo, деталі — у тексті)")
        if risk not in PROPOSAL_RISKS:
            raise ValueError(f"--risk має бути одним із {sorted(PROPOSAL_RISKS)}")
        lines = [
            "---", f"id: {rid}", f"from: {frm}", "status: open",
            f"created: {created}", f"target: {clean_target}", f"risk: {risk}",
        ]
    elif box in BOXES:
        if target is not None or risk is not None:
            raise ValueError("--target і --risk дозволено лише для proposals")
        if (box == "outbox") != bool(reply_to):
            raise ValueError("reply_to потрібен для outbox і заборонений для inbox")
        if reply_to and not (root / "inbox" / f"{reply_to}.md").is_file():
            raise ValueError(f"запису inbox/{reply_to}.md нема")
        def_from, def_to = BOXES[box]
        frm = def_from if sender is None else sender
        to = def_to if recipient is None else recipient
        if not _valid_direction(box, frm, to):
            raise ValueError(f"у {box}/ неприпустимий напрямок {frm} → {to}")
        lines = ["---", f"id: {rid}", f"from: {frm}", f"to: {to}", "status: new", f"created: {created}"]
        if reply_to:
            lines.append(f"reply_to: {reply_to}")
    else:
        raise ValueError("скринька — inbox, outbox або proposals")

    path = root / box / f"{rid}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as fh:  # «x»: ніколи не перезаписуємо чужий запис
        fh.write("\n".join(lines) + "\n---\n" + text.strip() + "\n")
    return path


def pending(root: Path) -> tuple[list[str], list[str]]:
    """Запити inbox без валідної відповіді (незалежно від status) + порушення скриньки."""
    valid, problems = load(root)
    answered = {h["reply_to"] for h in valid["outbox"].values()}
    return [f"{i} [{h['status']}]" for i, h in sorted(valid["inbox"].items()) if i not in answered], problems


def _pop_flag(args: list[str], flag: str) -> str | None:
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        raise ValueError(f"{flag} без значення")
    val = args[i + 1]
    del args[i:i + 2]
    return val


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] not in {"new", "validate", "pending"}:
        print(__doc__.split("Запуск:")[1].split("Код виходу")[0].strip(), file=sys.stderr)
        return 2
    root = Path(argv[2])
    try:
        if argv[1] == "validate":
            probs = validate(root)
            for p in probs:
                print(f"  ❌ {p}")
            print(f"bridge validate: {'порушень ' + str(len(probs)) if probs else 'чисто'}")
            return 1 if probs else 0
        if argv[1] == "pending":
            items, probs = pending(root)
            print("\n".join(items) if items else "без відповіді: нема")
            for p in probs:
                print(f"  ❌ {p}")
            if probs:
                print(f"bridge pending: скринька зламана ({len(probs)}) — список вище може бути неповним")
            return 1 if probs else 0
        args = argv[3:]
        reply = _pop_flag(args, "--reply-to")
        sender = _pop_flag(args, "--from")
        recipient = _pop_flag(args, "--to")
        target = _pop_flag(args, "--target")
        risk = _pop_flag(args, "--risk")
        bad_flags = [a for a in args if a.startswith("-")]
        if bad_flags:
            raise ValueError(f"невідомий прапорець {bad_flags[0]}")
        if len(args) != 2:
            raise ValueError("потрібно: inbox|outbox|proposals \"<текст>\"")
        print(new(root, args[0], args[1], reply, sender=sender, recipient=recipient, target=target, risk=risk))
        return 0
    except (ValueError, OSError) as e:
        print(f"bridge: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
