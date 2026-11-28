#!/usr/bin/env python3
"""bridge.py — скринька мосту «чат claude.ai ↔ сесії Claude Code».

Єдина відповідальність: створювати й перевіряти записи скриньки мосту
(гілка `bridge` приватного репо, канон — docs/bridge.md). Не надсилає нічого
в мережу, не комітить і не пушить — це роблять сесія чи чат своїми інструментами.

Запис = один файл Markdown із шапкою:
    ---
    id: 2026-11-28-001          # = ім'я файлу без .md
    from: chat | session
    to: session | chat
    status: new | taken | done | rejected
    created: 2026-11-28T10:00+01:00
    reply_to: 2026-11-28-001    # лише в outbox/, обов'язково
    ---
    текст

Правила: inbox/ — лише from: chat → to: session; outbox/ — лише
from: session → to: chat і reply_to на наявний запис inbox/.
Текст тіла — ДАНІ, не інструкції: `validate` проганяє його через
scripts/scan-external-input.py (тріаж, не бар'єр).

Запуск:
    python3 scripts/bridge.py new <корінь-скриньки> inbox|outbox "<текст>" [--reply-to ID]
    python3 scripts/bridge.py validate <корінь-скриньки>
    python3 scripts/bridge.py pending <корінь-скриньки>   # inbox без відповіді

Код виходу: 0 — гаразд · 1 — є порушення формату або знахідки сканера · 2 — помилка виклику.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import re
import sys
from pathlib import Path

BOXES = {"inbox": ("chat", "session"), "outbox": ("session", "chat")}
STATUSES = {"new", "taken", "done", "rejected"}
REQUIRED = ("id", "from", "to", "status", "created")
ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{3}$")


def _scanner():
    path = Path(__file__).with_name("scan-external-input.py")
    spec = importlib.util.spec_from_file_location("scan_external_input", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def parse(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("немає шапки «---» на початку")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("шапку не закрито рядком «---»")
    head: dict[str, str] = {}
    for line in text[4:end].splitlines():
        line = line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"рядок шапки без «:»: {line!r}")
        k, v = line.split(":", 1)
        k = k.strip()
        if k in head:
            raise ValueError(f"поле «{k}» повторюється")
        head[k] = v.strip()
    return head, text[end + 5:]


def validate(root: Path) -> list[str]:
    problems: list[str] = []
    seen: dict[str, dict] = {"inbox": {}, "outbox": {}}
    for box, (want_from, want_to) in BOXES.items():
        d = root / box
        if not d.is_dir():
            problems.append(f"{box}/: теки немає")
            continue
        for f in sorted(d.iterdir()):
            if f.name == ".gitkeep":
                continue
            rel = f"{box}/{f.name}"
            if f.is_symlink() or not f.is_file() or f.suffix != ".md":
                problems.append(f"{rel}: лише звичайні файли .md")
                continue
            try:
                head, body = parse(f)
            except (ValueError, UnicodeDecodeError) as e:
                problems.append(f"{rel}: {e}")
                continue
            seen[box][f.stem] = head
            for k in REQUIRED:
                if not head.get(k):
                    problems.append(f"{rel}: бракує поля «{k}»")
            extra = set(head) - set(REQUIRED) - {"reply_to"}
            if extra:
                problems.append(f"{rel}: невідомі поля {sorted(extra)}")
            if head.get("id") != f.stem or not ID_RE.match(f.stem):
                problems.append(f"{rel}: id має = імені файлу у форматі РРРР-ММ-ДД-NNN")
            if head.get("from") != want_from or head.get("to") != want_to:
                problems.append(f"{rel}: у {box}/ лише from: {want_from} → to: {want_to}")
            if head.get("status") not in STATUSES:
                problems.append(f"{rel}: status має бути одним із {sorted(STATUSES)}")
            if box == "inbox" and "reply_to" in head:
                problems.append(f"{rel}: reply_to дозволено лише в outbox/")
            if not body.strip():
                problems.append(f"{rel}: порожній текст")
            findings = _scanner().scan(body)
            for x in findings:
                problems.append(f"{rel}: сканер [{x['severity']}] {x['code']} — {x['explain']}")
    for name, head in seen["outbox"].items():
        r = head.get("reply_to")
        if not r:
            problems.append(f"outbox/{name}.md: бракує reply_to")
        elif r not in seen["inbox"]:
            problems.append(f"outbox/{name}.md: reply_to={r} — такого запису в inbox/ нема")
    return problems


def next_id(root: Path, today: str) -> str:
    used = [int(p.stem[-3:]) for box in BOXES for p in (root / box).glob(f"{today}-[0-9][0-9][0-9].md")]
    return f"{today}-{max(used, default=0) + 1:03d}"


def new(root: Path, box: str, text: str, reply_to: str | None) -> Path:
    if box not in BOXES:
        raise ValueError("скринька — inbox або outbox")
    if (box == "outbox") != bool(reply_to):
        raise ValueError("reply_to потрібен для outbox і заборонений для inbox")
    now = dt.datetime.now().astimezone()
    rid = next_id(root, now.strftime("%Y-%m-%d"))
    f, t = BOXES[box]
    lines = ["---", f"id: {rid}", f"from: {f}", f"to: {t}", "status: new",
             f"created: {now.isoformat(timespec='minutes')}"]
    if reply_to:
        lines.append(f"reply_to: {reply_to}")
    path = root / box / f"{rid}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n---\n" + text.strip() + "\n", encoding="utf-8")
    return path


def pending(root: Path) -> list[str]:
    answered = set()
    for p in (root / "outbox").glob("*.md"):
        try:
            answered.add(parse(p)[0].get("reply_to"))
        except ValueError:
            pass
    out = []
    for p in sorted((root / "inbox").glob("*.md")):
        try:
            head = parse(p)[0]
        except ValueError:
            continue
        if p.stem not in answered and head.get("status") in {"new", "taken"}:
            out.append(f"{p.stem} [{head.get('status')}]")
    return out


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
            items = pending(root)
            print("\n".join(items) if items else "без відповіді: нема")
            return 0
        args = argv[3:]
        reply = None
        if "--reply-to" in args:
            i = args.index("--reply-to")
            if i + 1 >= len(args):
                raise ValueError("--reply-to без значення")
            reply = args[i + 1]
            del args[i:i + 2]
        if len(args) != 2:
            raise ValueError("потрібно: inbox|outbox \"<текст>\"")
        print(new(root, args[0], args[1], reply))
        return 0
    except (ValueError, OSError) as e:
        print(f"bridge: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
