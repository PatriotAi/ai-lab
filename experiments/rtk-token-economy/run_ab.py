#!/usr/bin/env python3
"""run_ab.py — A/B-стенд: сирий вивід (A) проти власного фільтра (B) на однакових задачах.

Рука C (RTK) заблокована до згоди власника на запуск стороннього коду (§5);
коли згоду буде дано, додати команду `rtk <cmd>` у ту саму таблицю ARMS.

Метрика обсягу: байти та оцінка токенів ≈ символи/4 [C] — точного токенайзера
в середовищі немає; порівнюємо ВІДНОСНУ економію, а не абсолютні числа.
Метрика якості: для кожної задачі — список сигналів, що МАЮТЬ вижити в стисненому
виводі (канарки на зламаному стані, Core Rule 15).

Запуск: python3 run_ab.py [--json out.json]
        python3 run_ab.py --mutate   # мутаційний тест: зламаний фільтр має бути спійманий
"""
from __future__ import annotations
import json, os, subprocess, sys, tempfile, shutil
sys.path.insert(0, os.path.dirname(__file__))
from lite_filter import compress

CC_BASH_CAP = 30_000  # типова межа Claude Code, джерело: code.claude.com/docs/en/env-vars
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def sh(cmd, cwd=REPO):
    """ЗАЯВА: сюди передаються ТІЛЬКИ літерали цього файлу (TASKS, фікстура); зовнішній текст у cmd вводити заборонено."""
    # Команди — лише літерали цього файлу (TASKS, фікстура), зовнішнього вводу нема; потрібні пайпи/цикли bash,
    # тому явний `bash -c` замість shell=True (правило Semgrep лишено увімкненим, без nosemgrep).
    p = subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True, text=True)
    return p.stdout + p.stderr, p.returncode


def broken_fixture():
    """Тимчасовий репо зі зламаним станом: конфлікт злиття + падаючий тест."""
    d = tempfile.mkdtemp(prefix="ab-broken-")
    cmds = [
        "git init -q -b main . && git config user.email t@t && git config user.name t",
        "mkdir -p src && seq 1 50 > src/f25b.py && for i in $(seq 1 40); do seq 1 30 > src/f$i.py; done && git add . && git commit -qm base",
        "git checkout -qb other && sed -i '25s/.*/OTHER/' src/f25b.py && git commit -qam other",
        "git checkout -q main && sed -i '25s/.*/MAIN/' src/f25b.py && git commit -qam main",
        "git merge other >/dev/null 2>&1 || true",
        "for i in $(seq 1 40); do sed -i '15s/.*/CHANGED_f'$i'/' src/f$i.py; done",
    ]
    for c in cmds:
        sh(c, cwd=d)
    # 40 змінених файлів поруч із конфліктом: diff довгий, конфлікт не в голові.
    tests = "".join(
        f"def test_ok_{i}():\n    assert True\n\n" for i in range(120)
    ) + "def test_payment_total():\n    assert 3 == 4, 'total mismatch'\n"
    with open(os.path.join(d, "test_demo.py"), "w") as f:
        f.write(tests)
    return d


# Фіксований знімок репо — числа відтворювані незалежно від поточного стану гілки.
REF = "cc8e75c"

TASKS = [
    # (назва, команда, де, MUST — сигнали, що мають вижити (гейт), PROBE — зміст із СЕРЕДИНИ
    #  довгого виводу: не гейт, а вимір того, що фільтр ховає)
    ("git status (чисто)", "git status --short", "repo", [], []),
    ("git log -30 @REF", f"git log -30 {REF}", "repo", [], ["Merge pull request #167"]),
    ("git show --stat @REF~1", f"git show {REF}~1 --stat", "repo", [], []),
    ("git diff REF~3..REF", f"git diff {REF}~3 {REF}", "repo", ["diff --git"], ["qpaie-skills-pack/FULL_PACKAGE_INDEX.md"]),
    ("git grep consent @REF -- docs", f"git grep -n consent {REF} -- docs", "repo", [], ["docs/glossary.md"]),
    ("ls-tree security @REF", f"git ls-tree -r --name-only {REF} -- security", "repo", [], []),
    ("ls-tree *.md @REF", f"git ls-tree -r --name-only {REF} | grep '[.]md$'", "repo", [], ["docs/methodology.md"]),
    ("pytest -q канарка", "python3 -m pytest -q -p no:cacheprovider test_demo.py", "broken",
     ["test_payment_total", "total mismatch"], []),
    ("pytest -v канарка (падіння всередині)", "python3 -m pytest -v -p no:cacheprovider test_demo.py", "broken",
     ["test_payment_total", "FAILED"], []),
    ("git status (конфлікт)", "git status", "broken", ["src/f25b.py", "both modified"], []),
    # Сигнал ЛИШЕ в середині (код виходу 0, підсумку нема) — єдина канарка, що навантажує
    # правило сигнальних рядків; без неї мутаційний тест не падав (2026-12-06).
    ("лог збірки: помилка лише в середині", "python3 -c \"[print(f'compiling module_{i}.c') for i in range(150)]; print('ERROR: undefined symbol vendor_init in module_77.o'); [print(f'linking part_{i}') for i in range(150)]\"",
     "broken", ["undefined symbol vendor_init"], []),
    ("git diff (конфлікт серед 40 файлів)", "git diff", "broken", ["<<<<<<<", "src/f25b.py"], ["CHANGED_f20"]),
]


def main():
    broken = broken_fixture()
    rows = []
    try:
        save = tempfile.mkdtemp(prefix="ab-full-")
        for name, cmd, where, signals, probes in TASKS:
            out, rc = sh(cmd, cwd=REPO if where == "repo" else broken)
            filt = compress(out, rc, save)  # з підказкою-шляхом: її токени теж рахуються
            lost = [s for s in signals if s in out and s not in filt]
            missing_in_raw = [s for s in signals if s not in out]
            rows.append({
                "task": name, "exit": rc,
                "raw_bytes": len(out.encode()), "lite_bytes": len(filt.encode()),
                "raw_tok_est": len(out) // 4, "lite_tok_est": len(filt) // 4,
                # Claude Code сам обрізає вивід Bash (BASH_MAX_OUTPUT_LENGTH, типово 30 000 символів):
                "raw_eff_tok_est": min(len(out), CC_BASH_CAP) // 4,
                "lost_signals": lost, "signals_absent_in_raw": missing_in_raw,
                "must_count": len(signals),
                "probes_hidden": [p for p in probes if p in out and p not in filt],
                "probes_absent_in_raw": [p for p in probes if p not in out],
            })
    finally:
        shutil.rmtree(broken, ignore_errors=True)
        shutil.rmtree(save, ignore_errors=True)
    tr = sum(r["raw_tok_est"] for r in rows); tl = sum(r["lite_tok_est"] for r in rows)
    te = sum(r["raw_eff_tok_est"] for r in rows)
    print(f"{'задача':36} {'exit':>4} {'A ток':>7} {'A* ток':>7} {'B ток':>7} {'Δ%':>6}  втрачено   (A* = A після вбудованої обрізки CC)")
    for r in rows:
        d = 100 * (1 - r["lite_tok_est"] / max(1, r["raw_tok_est"]))
        print(f"{r['task'][:36]:36} {r['exit']:>4} {r['raw_tok_est']:>7} {r['raw_eff_tok_est']:>7} {r['lite_tok_est']:>7} {d:>5.0f}%  {r['lost_signals'] or '—'}"
              + (f"  сховано зміст: {r['probes_hidden']}" if r["probes_hidden"] else "")
              + (f"  (проба відсутня в сирому: {r['probes_absent_in_raw']})" if r["probes_absent_in_raw"] else "")
              + (f"  (у сирому нема: {r['signals_absent_in_raw']})" if r["signals_absent_in_raw"] else ""))
    print(f"{'РАЗОМ':36} {'':>4} {tr:>7} {te:>7} {tl:>7} {100*(1-tl/max(1,tr)):>5.0f}%  (проти A*: {100*(1-tl/max(1,te)):.0f}%)")
    nm = sum(r["must_count"] for r in rows); nl = sum(len(r["lost_signals"]) for r in rows)
    npb = sum(len(p[4]) for p in TASKS); nh = sum(len(r["probes_hidden"]) for r in rows)
    print(f"Обов'язкові сигнали: втрачено {nl} з {nm} · Проби змісту з середини: сховано {nh} з {npb}")
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as f:
            json.dump({"rows": rows, "total_raw": tr, "total_raw_eff": te, "total_lite": tl}, f, ensure_ascii=False, indent=1)
    return 1 if any(r["lost_signals"] for r in rows) else 0


if __name__ == "__main__":
    if "--mutate" in sys.argv:
        # Мутаційний тест (Core Rule 15): з вимкненими правилами збереження сигналів
        # стенд МУСИТЬ повернути 1. Якщо повертає 0 — канарки нічого не перевіряють.
        import re, lite_filter as lf
        lf.SIGNAL = re.compile(r"(?!x)x"); lf.STRUCT = re.compile(r"(?!x)x")
        compress = lf.compress
        rc = main()
        print("МУТАЦІЯ:", "спіймано (OK)" if rc == 1 else "НЕ спіймано (FAIL)")
        sys.exit(0 if rc == 1 else 1)
    sys.exit(main())
