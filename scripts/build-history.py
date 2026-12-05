#!/usr/bin/env python3
"""Історія змін (history) з git — читабельний перелік злиттів у гілку `main`.

Навіщо. Готовий продукт не несе в собі історії розробки (docs/history/README.md),
але історія потрібна: щоб бачити, що й коли змінилось, і знайти, ЩО відновлювати.
Джерело істини — сам git; цей скрипт лише робить із нього читабельний вигляд,
тому нічого не пишеться з пам'яті й не дрейфує від реальності.

Що бере. Коміти першого батька (`--first-parent`) гілки: кожне злиття PR — один
рядок, прямий коміт у гілку — теж один рядок. З `--path` — лише ті, що зачепили шлях.

Використання:
    python3 scripts/build-history.py --out docs/history/lab.md \\
        --title "Історія напрацювань ai-lab" [--repo .] [--ref origin/main] [--path P]
    python3 scripts/build-history.py --check docs/history/lab.md   # звірка знімка

--check перегенеровує файл на ТОМУ Ж коміті, що записаний у його штампі, і порівнює.
Новіші злиття самі по собі не роблять знімок «зламаним» — він чесно датований
штампом; ловиться лише розбіжність «файл ≠ git на його ж коміті» (ручна правка,
підміна рядка, пропуск).

Коди виходу: 0 — збігається / записано; 1 — розбіжність; 2 — не ганялось
(обрізаний клон, коміту зі штампу немає, файл без штампу) — це НЕ «пройдено».
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

STAMP = re.compile(
    r"<!-- build-history: repo=(?P<repo>\S+) ref=(?P<sha>[0-9a-f]{40}) "
    r"path=(?P<path>\S+) title=(?P<title>.+?) -->"
)
MERGE_PR = re.compile(r"^Merge PR #(\d+):\s*(.+)$")
MERGE_GH = re.compile(r"^Merge pull request #(\d+) from (\S+)")
SQUASH = re.compile(r"^(.+?)\s*\(#(\d+)\)$")
SHORT = 7  # фіксована довжина короткого хешу в рядках
SAFE_PATH = re.compile(r"^\S+$")
GH_URL = re.compile(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")
MONTHS = ["січень", "лютий", "березень", "квітень", "травень", "червень",
          "липень", "серпень", "вересень", "жовтень", "листопад", "грудень"]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


def entries(repo: Path, sha: str, path: str) -> list[tuple[str, str, str, str]]:
    """[(дата злиття, pr, назва, короткий sha)] від нових до старих. Дата — комітера: для злиття це день, коли зміна ввійшла в гілку, а не коли її написали."""
    sep, end = "\x1f", "\x1e"
    # Повний хеш, обрізаний тут: довжина %h залежить від core.abbrev і розміру клону,
    # тож той самий коміт давав би різний текст у різних клонах (рев'ю 2026-12-05).
    args = ["log", "--first-parent", "--date=short",
            f"--format=%H{sep}%cd{sep}%s{sep}%b{end}", sha]
    if path != ".":
        # :(top) — шлях від кореня репо, а не від поточної теки виклику.
        args += ["--", f":(top){path}"]
    out = []
    for rec in git(repo, *args).split(end):
        rec = rec.strip("\n")
        if not rec:
            continue
        short, date, subj, body = (rec.split(sep) + ["", "", "", ""])[:4]
        pr, title = "", subj.strip()
        if m := MERGE_PR.match(title):
            pr, title = m.group(1), m.group(2)
        elif m := MERGE_GH.match(title):
            pr = m.group(1)
            first = next((ln.strip() for ln in body.splitlines() if ln.strip()), "")
            title = first or m.group(2)
        elif m := SQUASH.match(title):
            title, pr = m.group(1), m.group(2)
        out.append((date, pr, title.replace("\n", " "), short[:SHORT]))
    return out


def render(repo_label: str, sha: str, path: str, title: str,
           rows: list[tuple[str, str, str, str]]) -> str:
    prs = sum(1 for r in rows if r[1])
    lines = [
        f"# {title}",
        "",
        f"<!-- build-history: repo={repo_label} ref={sha} path={path} title={title} -->",
        "> **Згенеровано з git** скриптом `scripts/build-history.py` — руками не правити:",
        "> перегенеруй. Знімок станом на коміт "
        f"`{sha[:12]}`: {len(rows)} змін, з них {prs} — злиття PR.",
        "> Новіші зміни — у `git log --first-parent` або перегенеруй файл.",
        "> Що тут і чого тут немає — `docs/history/README.md`.",
    ]
    # Групуємо за місяцем першої появи: коміт із «чужою» датою (зсув годинника) не
    # розриває місяць на два однакові заголовки. Порядок усередині — як у git.
    groups: dict[str, list[str]] = {}
    for date, pr, name, short in rows:
        tag = f"PR #{pr}" if pr else "прямий коміт"
        groups.setdefault(date[:7], []).append(f"- {date} · {tag} · {name} · `{short}`")
    for ym, items in groups.items():
        y, mth = ym.split("-")
        lines += ["", f"## {MONTHS[int(mth) - 1].capitalize()} {y}", "", *items]
    return "\n".join(lines) + "\n"


def shallow(repo: Path) -> bool:
    return git(repo, "rev-parse", "--is-shallow-repository").strip() == "true"


def repo_label(repo: Path) -> str:
    """owner/name з origin; якщо origin не GitHub — ім'я теки."""
    try:
        url = git(repo, "remote", "get-url", "origin").strip()
    except subprocess.CalledProcessError:
        url = ""
    if m := GH_URL.search(url):
        return f"{m.group(1)}/{m.group(2)}"
    return repo.resolve().name


def main() -> int:
    try:
        return run()
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        # Збій git (не репо, невідомий ref, git відсутній) — це «не ганялось», а не
        # «розбіжність»: код 1 зарезервовано за справжньою розбіжністю з git.
        err = getattr(e, "stderr", "") or str(e)
        print(f"⊘ git не відпрацював — звірку/генерацію не ганяли: {err.strip()[:300]}",
              file=sys.stderr)
        return 2


def run() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", help="куди записати знімок")
    ap.add_argument("--check", metavar="FILE", help="звірити наявний знімок з git")
    ap.add_argument("--repo", default=".", help="тека git-репозиторію")
    ap.add_argument("--repo-label", default=None,
                    help="ім'я репо у штампі (owner/name); типово — з origin")
    ap.add_argument("--ref", default="HEAD", help="гілка або коміт (типово HEAD)")
    ap.add_argument("--path", default=".", help="лише зміни, що зачепили цей шлях")
    ap.add_argument("--title", default="Історія змін")
    a = ap.parse_args()
    repo = Path(a.repo)

    if a.check:
        text = Path(a.check).read_text(encoding="utf-8")
        m = STAMP.search(text)
        if not m:
            print(f"⊘ {a.check}: немає штампу build-history — звірку не ганяли", file=sys.stderr)
            return 2
        if shallow(repo):
            print("⊘ клон обрізаний (shallow) — звірку не ганяли; потрібен git fetch --unshallow",
                  file=sys.stderr)
            return 2
        sha = m["sha"]
        if subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{sha}^{{commit}}"],
                          capture_output=True).returncode:
            print(f"⊘ коміту {sha[:12]} зі штампу немає в цьому клоні — звірку не ганяли",
                  file=sys.stderr)
            return 2
        want = render(m["repo"], sha, m["path"], m["title"], entries(repo, sha, m["path"]))
        if want == text:
            print(f"✅ {a.check}: збігається з git на {sha[:12]}")
            return 0
        a_l, w_l = text.splitlines(), want.splitlines()
        diff = next((i for i, (x, y) in enumerate(zip(a_l, w_l)) if x != y), min(len(a_l), len(w_l)))
        print(f"❌ {a.check}: розходиться з git на {sha[:12]} з рядка {diff + 1}\n"
              f"   у файлі: {a_l[diff] if diff < len(a_l) else '<кінець файлу>'}\n"
              f"   з git:   {w_l[diff] if diff < len(w_l) else '<кінець файлу>'}", file=sys.stderr)
        return 1

    if not a.out:
        ap.error("потрібен --out або --check")
    # Штамп читається регулярним виразом: пробіл у шляху чи «-->»/перенос у назві
    # зробили б файл, який --check не прочитає. Відмовляємо до запису.
    if not SAFE_PATH.match(a.path):
        print(f"⊘ --path без пробілів, отримано: {a.path!r}", file=sys.stderr)
        return 2
    if "-->" in a.title or "\n" in a.title or not a.title.strip():
        print("⊘ --title не може бути порожнім і містити «-->» чи перенос рядка", file=sys.stderr)
        return 2
    if shallow(repo):
        print("⊘ клон обрізаний (shallow) — історія була б неповною; потрібен git fetch --unshallow",
              file=sys.stderr)
        return 2
    sha = git(repo, "rev-parse", f"{a.ref}^{{commit}}").strip()
    label = a.repo_label or repo_label(repo)
    if not SAFE_PATH.match(label):
        print(f"⊘ --repo-label без пробілів, отримано: {label!r}", file=sys.stderr)
        return 2
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    rows = entries(repo, sha, a.path)
    Path(a.out).write_text(render(label, sha, a.path, a.title, rows), encoding="utf-8")
    print(f"✅ {a.out}: {len(rows)} змін станом на {sha[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
