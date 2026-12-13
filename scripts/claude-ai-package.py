#!/usr/bin/env python3
"""claude-ai-package.py — пакет перенесення харнесу ai-lab у claude.ai (zip для власника).

Єдина відповідальність: зібрати з поточного дерева репо zip, який власник вручну переносить
у claude.ai, і довести машинно, що він свіжий (штамп переносного стандарту й версії навичок
= стан диска). Раніше пакет збирався руками в сесії (2026-12-13) — повторювана дія → скрипт.

Склад zip (тека верхнього рівня `claude-ai-harness-<дата>/`):
  0-ІНСТРУКЦІЯ.md               — покрокова інструкція перенесення (генерується)
  1-навички-skill/*.skill       — навички melania — канонічним `maintain.py package <name>` (CLAUDE.md §8);
                                  навички лабораторії поза melania — тією ж політикою тут
                                  (без крапкових шляхів і evals/); симлінки назовні — відмова
  2-персональні-уподобання.txt  — `--prefs FILE` (текст власника) з блоком «РОБОЧИЙ СТАНДАРТ»,
                                  заміненим на свіжий; без `--prefs` — лише свіжий блок
  3-знання-проєкту.md           — `docs/portable-harness-muse.md` (переносне ядро для іншого ШІ)
  4-перевірка-актуальності.txt  — запит для чату claude.ai і очікувані відповіді (штамп, версії)

Команди:
  build  [--out DIR] [--prefs FILE] [--date YYYY-MM-DD]   зібрати zip і одразу звірити його
  verify ZIP                                               звірити наявний zip зі станом диска
  check-prefs FILE                                         чи свіжий штамп у тексті уподобань

Код виходу: 0 — свіже; 1 — розбіжність (кожна названа); 2 — помилка входу.
Мережі й секретів немає; пишеться лише `--out` і `melania-skills-ecosystem/dist/` (так працює
канонічний пакувальник; тека в .gitignore). Межа: доводить свіжість ПАКЕТА; що власник
справді вставив у claude.ai — з репо не видно (крок 4 інструкції перевіряє це в чаті).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTION_HEAD = "## Робочий стандарт щозапиту"
STAMP_RE = re.compile(r"sha256:([0-9a-f]{12})")
BLOCK_HEAD = "РОБОЧИЙ СТАНДАРТ (діє на кожен запит)."
# Навички, версії яких власник звіряє в чаті claude.ai (ядро маршрутизації й гейтів).
KEY_SKILLS = (
    "ai-core-runtime", "semantic-router", "rlm-harness", "continuation-memory",
    "melania-skill-master-administrator", "pre-delivery-gate", "validation-mesh",
)
VERSION_RE = re.compile(r"^\s*version:\s*['\"]?([0-9][0-9A-Za-z.\-+]*)", re.M)


class PackError(Exception):
    """Збірку зупинено: пакувати небезпечно (напр. симлінк за межі навички)."""


# ── стан диска ─────────────────────────────────────────────────────────────
def section_stamp(root: Path) -> str:
    """Той самий алгоритм, що й scripts/check-portable-standard.py (штамп секції CLAUDE.md)."""
    lines = (root / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith(SECTION_HEAD)), None)
    if start is None:
        raise SystemExit(f"✗ у CLAUDE.md нема секції «{SECTION_HEAD}»")
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    text = "\n".join(l.rstrip() for l in lines[start:end]).strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def paste_block(root: Path) -> str:
    doc = (root / "docs" / "portable-standard.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- BEGIN PASTE -->\s*```text\n(.*?)\n```\s*<!-- END PASTE -->", doc, re.S)
    if not m:
        raise SystemExit("✗ docs/portable-standard.md: нема блоку BEGIN/END PASTE")
    return m.group(1).strip()


def skill_dirs(root: Path) -> list[Path]:
    """Теки навичок (симлінки розв'язано). Тека-симлінк за межі репо — відмова (PackError)."""
    base, top = root / ".claude" / "skills", root.resolve()
    out = []
    for p in sorted(base.iterdir()):
        if not (p / "SKILL.md").is_file():
            continue
        r = p.resolve()
        if top not in r.parents:
            raise PackError(f".claude/skills/{p.name}: тека навички поза репозиторієм → {r}")
        out.append(r)
    return out


def skill_version(d: Path) -> str | None:
    m = VERSION_RE.search((d / "SKILL.md").read_text(encoding="utf-8"))
    return m.group(1) if m else None


def disk_versions(root: Path) -> dict[str, str]:
    out = {}
    for name in KEY_SKILLS:
        d = root / ".claude" / "skills" / name
        v = skill_version(d) if (d / "SKILL.md").is_file() else None
        if not v:
            raise SystemExit(f"✗ навичка {name}: не знайдено SKILL.md або поля version")
        out[name] = v
    return out


# ── збірка ─────────────────────────────────────────────────────────────────
def skill_files(d: Path, name: str) -> dict[str, bytes]:
    """Вміст .skill: та сама політика, що maintain.py package (без крапкових шляхів і evals/).

    Симлінк, ціль якого поза текою навички, — відмова: пакет іде в claude.ai, і так можна
    ненавмисно передати локальний файл (напр. секрет) під безневинною назвою.
    """
    root = d.resolve()
    out: dict[str, bytes] = {}
    for f in sorted(d.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(d)
        if any(p.startswith(".") for p in rel.parts) or rel.parts[0] == "evals":
            continue
        if root not in f.resolve().parents:   # файл-симлінк або тека-симлінк назовні
            raise PackError(f"{name}/{rel.as_posix()}: симлінк за межі навички → {f.resolve()}")
        out[f"{name}/{rel.as_posix()}"] = f.read_bytes()
    return out


def melania_package(root: Path, d: Path, name: str) -> bytes | None:
    """Навичка melania → канонічний пакувальник `maintain.py package` (CLAUDE.md §8); інакше None."""
    eco = (root / "melania-skills-ecosystem").resolve()
    tool = eco / "scripts" / "maintain.py"
    if not tool.is_file() or d.parent != eco / "skills":
        return None
    r = subprocess.run([sys.executable, str(tool), "package", name], capture_output=True, text=True)
    out = eco / "dist" / f"{name}.skill"
    if r.returncode != 0 or not out.is_file():
        raise PackError(f"{name}: maintain.py package не зібрав навичку (код {r.returncode}): "
                        f"{(r.stdout + r.stderr).strip()[-200:]}")
    return out.read_bytes()


def skill_bytes(d: Path, name: str, root: Path | None = None) -> bytes:
    """Melania — канонічним maintain.py; навички лабораторії (поза melania) — тією ж політикою тут.

    Перевірка симлінків (skill_files) іде для всіх ДО пакування: maintain.py її не має.
    """
    files = skill_files(d, name)
    canon = melania_package(root, d, name) if root is not None else None
    if canon is not None:
        return canon
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, data in files.items():
            z.writestr(arc, data)
    return buf.getvalue()


def block_span(text: str) -> tuple[int, int] | None:
    """Межі блоку «РОБОЧИЙ СТАНДАРТ…»: від заголовка до першого порожнього рядка або кінця."""
    i = text.find(BLOCK_HEAD)
    if i < 0:
        return None
    m = re.compile(r"\n[ \t]*\n").search(text, i)
    return i, (m.start() if m else len(text))


def merge_prefs(prefs: str | None, block: str) -> str:
    """Замінити блок «РОБОЧИЙ СТАНДАРТ…» у тексті власника на свіжий; решту не чіпати."""
    if not prefs:
        return block + "\n"
    # CRLF/CR → \n. Через --prefs файл читається read_text(), що вже нормалізує кінці рядків
    # (перевірено 2026-12-13); це страховка для прямого виклику з рядком, а не виправлення бага.
    prefs = prefs.replace("\r\n", "\n").replace("\r", "\n")
    span = block_span(prefs)
    if span is None:
        return prefs.rstrip() + "\n\n" + block + "\n"
    i, j = span
    tail = prefs[j:] if j < len(prefs) else "\n"
    return prefs[:i] + block + tail


def checks_text(stamp: str, versions: dict[str, str]) -> str:
    vs = "\n".join(f"- {k} {v}" for k, v in versions.items())
    return (
        "ЗАПИТ ДЛЯ НОВОГО ЧАТУ claude.ai (вставте як є):\n\n"
        "Назви: (1) 12 символів після «sha256:» у блоці «РОБОЧИЙ СТАНДАРТ» моїх персональних "
        "уподобань; (2) версії навичок " + ", ".join(versions) + " з їхніх SKILL.md. "
        "Лише значення, без пояснень. Чого не бачиш — напиши «НЕ БАЧУ».\n\n"
        f"ОЧІКУВАНІ ВІДПОВІДІ:\n- штамп {stamp}\n{vs}\n\n"
        "Усе збіглося → перенесення актуальне. Будь-що інше → «НЕ ЗБІГАЄТЬСЯ»: повторіть крок "
        "інструкції для того, що не збіглось (штамп → крок 2; версія → крок 1).\n"
    )


def instruction_text(n_skills: int, has_prefs: bool) -> str:
    prefs_note = ("текст файлу 2 — ваші уподобання з оновленим блоком «РОБОЧИЙ СТАНДАРТ»; "
                  "замініть ним УВЕСЬ вміст поля") if has_prefs else (
                  "файл 2 містить лише свіжий блок «РОБОЧИЙ СТАНДАРТ»; у полі замініть старий "
                  "блок цим (решту своїх пунктів лишіть)")
    return (
        "# Перенесення харнесу ai-lab у claude.ai\n\n"
        f"1. **Навички** ({n_skills} файлів у `1-навички-skill/`): claude.ai → Налаштування → "
        "Можливості → Навички → завантажте кожен `.skill` (наявну — замінити).\n"
        f"2. **Уподобання**: Налаштування → Профіль → персональні уподобання; {prefs_note}.\n"
        "3. **Знання проєкту** (за бажанням): у проєкті claude.ai → Знання → додайте "
        "`3-знання-проєкту.md`.\n"
        "4. **Перевірка**: відкрийте НОВИЙ чат, вставте запит із `4-перевірка-актуальності.txt`, "
        "порівняйте відповідь з очікуваною.\n\n"
        "Межа: з репозиторію не видно, що саме вставлено в claude.ai, — це доводить лише крок 4.\n"
    )


def build(root: Path, out_dir: Path, prefs_path: Path | None, day: str) -> Path:
    muse = root / "docs" / "portable-harness-muse.md"
    if not muse.is_file():
        print("✗ нема docs/portable-harness-muse.md (файл 3) — його вносить PR #215; "
              "збирайте пакет із main після злиття", file=sys.stderr)
        raise SystemExit(2)   # помилка входу, не розбіжність
    prefs = prefs_path.read_text(encoding="utf-8") if prefs_path else None
    stamp, block, versions = section_stamp(root), paste_block(root), disk_versions(root)
    top = f"claude-ai-harness-{day}"
    skills = skill_dirs(root)
    od = out_dir.resolve()
    inside = [d for d in skills if od == d or d in od.parents]
    if inside:   # zip у теці навички потрапив би в неї саму при наступній збірці/звірці
        raise PackError(f"--out усередині навички {inside[0].name}: оберіть теку поза .claude/skills")
    packed = {d.name: skill_bytes(d, d.name, root) for d in skills}   # PackError — до запису zip
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{top}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{top}/0-ІНСТРУКЦІЯ.md", instruction_text(len(skills), prefs is not None))
        for name, data in packed.items():
            z.writestr(f"{top}/1-навички-skill/{name}.skill", data)
        z.writestr(f"{top}/2-персональні-уподобання.txt", merge_prefs(prefs, block))
        z.writestr(f"{top}/3-знання-проєкту.md", muse.read_bytes())
        z.writestr(f"{top}/4-перевірка-актуальності.txt", checks_text(stamp, versions))
    return out


# ── звірка ─────────────────────────────────────────────────────────────────
def prefs_problems(text: str, stamp: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    span = block_span(text)
    if span is None:
        return ["у тексті уподобань нема блоку «РОБОЧИЙ СТАНДАРТ»"]
    stamps = STAMP_RE.findall(text[span[0]:span[1]])   # лише в межах блоку
    if not stamps:
        return ["у блоці «РОБОЧИЙ СТАНДАРТ» нема штампа sha256:<12 hex>"]
    if stamps[0] != stamp:
        return [f"штамп уподобань sha256:{stamps[0]} ≠ поточний sha256:{stamp} — блок застарів"]
    return []


def verify(root: Path, zpath: Path) -> list[str]:
    probs: list[str] = []
    stamp, versions = section_stamp(root), disk_versions(root)
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        def one(suffix: str) -> str | None:
            hit = [n for n in names if n.endswith(suffix)]
            if len(hit) != 1:
                probs.append(f"у zip має бути рівно один «…{suffix}», знайдено {len(hit)}")
                return None
            return z.read(hit[0]).decode("utf-8")
        def raw(suffix: str) -> bytes | None:
            hit = [n for n in names if n.endswith(suffix)]
            return z.read(hit[0]) if len(hit) == 1 else None
        prefs = one("/2-персональні-уподобання.txt")
        if prefs is not None:
            probs += prefs_problems(prefs, stamp)
        checks = one("/4-перевірка-актуальності.txt")
        if checks is not None:
            if f"- штамп {stamp}" not in checks:
                probs.append(f"файл 4: очікуваний штамп ≠ поточний {stamp}")
            for k, v in versions.items():
                if f"- {k} {v}\n" not in checks:
                    probs.append(f"файл 4: версія {k} ≠ диск ({v})")
        muse = one("/3-знання-проєкту.md")
        disk_muse = root / "docs" / "portable-harness-muse.md"
        if muse is not None and not disk_muse.is_file():
            probs.append("нема docs/portable-harness-muse.md на диску — файл 3 нема з чим звірити")
        elif muse is not None and raw("/3-знання-проєкту.md") != disk_muse.read_bytes():   # байти: CRLF не губиться
            probs.append("файл 3 ≠ docs/portable-harness-muse.md на диску")
        guide = one("/0-ІНСТРУКЦІЯ.md")
        n_sk = len(skill_dirs(root))
        if guide is not None and guide not in (instruction_text(n_sk, True), instruction_text(n_sk, False)):
            probs.append("файл 0 (інструкція) ≠ поточна версія скрипта — пакет застарілий або змінений")
        packed = {Path(n).stem for n in names if n.endswith(".skill")}
        dirs = {d.name: d for d in skill_dirs(root)}
        want = set(dirs)
        if packed != want:
            probs.append(f"навички в zip ≠ диск: бракує {sorted(want - packed)}, зайві {sorted(packed - want)}")
        # Вміст, не лише шляхи: застарілий SKILL.md при свіжому файлі 4 — теж розбіжність.
        for n in names:
            stem = Path(n).stem
            if n.endswith(".skill") and stem in dirs:
                with zipfile.ZipFile(io.BytesIO(z.read(n))) as inner:
                    got = {i: inner.read(i) for i in inner.namelist() if not i.endswith("/")}
                try:
                    exp = skill_files(dirs[stem], stem)
                except PackError as e:
                    probs.append(str(e)); continue
                if got != exp:
                    diff = sorted(set(got) ^ set(exp)) or sorted(k for k in exp if got.get(k) != exp[k])
                    probs.append(f"{stem}.skill: вміст ≠ диск ({diff[0]})")
        for n in names:
            if n.endswith(".skill"):
                inner = zipfile.ZipFile(io.BytesIO(z.read(n))).namelist()
                # Та сама межа, що й у збірці: evals/ — лише верхній рівень навички (як maintain.py).
                bad = [i for i in inner if any(p.startswith(".") for p in i.split("/"))
                       or i.split("/")[1:2] == ["evals"]]
                if bad:
                    probs.append(f"{Path(n).name}: крапкові шляхи чи evals/ ({bad[0]}) — стор відхилить")
    return probs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="корінь репо (для тестів)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--out", type=Path, default=ROOT / "dist")
    b.add_argument("--prefs", type=Path); b.add_argument("--date", default=date.today().isoformat())
    v = sub.add_parser("verify"); v.add_argument("zip", type=Path)
    c = sub.add_parser("check-prefs"); c.add_argument("file", type=Path)
    a = ap.parse_args()

    if a.cmd == "check-prefs":
        if not a.file.is_file():
            print(f"✗ нема файлу {a.file}", file=sys.stderr); return 2
        probs = prefs_problems(a.file.read_text(encoding="utf-8"), section_stamp(a.root))
    else:
        if a.cmd == "build":
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
                print(f"✗ --date має бути YYYY-MM-DD, отримано {a.date!r}", file=sys.stderr); return 2
            if a.prefs and not a.prefs.is_file():
                print(f"✗ нема файлу {a.prefs}", file=sys.stderr); return 2
            try:
                zpath = build(a.root, a.out, a.prefs, a.date)
            except PackError as e:
                print(f"✗ збірку зупинено: {e}", file=sys.stderr); return 1
            print(f"зібрано: {zpath}")
        else:
            zpath = a.zip
            if not zpath.is_file():
                print(f"✗ нема файлу {zpath}", file=sys.stderr); return 2
            if not zipfile.is_zipfile(zpath):
                print(f"✗ {zpath} — не zip або пошкоджений", file=sys.stderr); return 2
        try:
            probs = verify(a.root, zpath)
        except zipfile.BadZipFile as e:
            print(f"✗ пошкоджений архів {zpath}: {e}", file=sys.stderr); return 2
        except PackError as e:
            print(f"✗ {e}", file=sys.stderr); return 1
    for p in probs:
        print(f"✗ {p}")
    if not probs:
        print(f"✅ свіже: штамп sha256:{section_stamp(a.root)} і версії ключових навичок = диск")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
