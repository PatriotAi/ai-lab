#!/usr/bin/env python3
"""handoff-threshold-sim.py — чи економний поріг переходу в нову сесію (≈300 тис. токенів)?

Єдина відповідальність: порахувати вартість ЗАВЕРШЕНОГО завдання за різних порогів переходу
T на моделі «кожен виклик перечитує весь контекст» з параметрами, виміряними на реальних
сесіях (`docs/reviews/2026-12-04-handoff-threshold.data.json`). Рішень не приймає й порогу не
змінює — лише числа для власника (звіт `docs/reviews/2026-12-04-handoff-threshold.md`).

Модель (вартість у $ за цінами, ПІДІГНАНИМИ з cost_usd сесій; цін у коді немає — закон
не-старіння):
  виклик:   cr·ctx  +  cw·g  +  out·o  +  q·cw·ctx      (q — частка «холодного кешу» на виклик)
  ріст:     ctx += g за виклик роботи
  перехід:  k_pack викликів пакета за поточного ctx  →  нова сесія: запис базового префікса
            (base_uncached за ціною cw) + k_re викликів орієнтації, що додають R до бази B
  стиснення: на autocompact (784 тис.) — один виклик підсумку, ctx → B + summary
  політики: fixed    — перехід щойно ctx ≥ T (посеред кроку: половина кроку — переробка);
            boundary — при ctx ≥ T дороблюємо крок і переходимо, ЛИШЕ якщо решта роботи
                       окупає перехід (інакше доробляємо задачу без переходу).

  handoff-threshold-sim.py fit                 # підгонка цін і параметрів із даних
  handoff-threshold-sim.py sweep [--json]      # таблиця T × профіль задачі × політика
  handoff-threshold-sim.py --validate          # самотест (зокрема на навмисно зламаній моделі)

Код виходу: 0 — успіх · 1 — самотест упав · 2 — помилка виклику/даних. Лише stdlib.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "reviews" / "2026-12-04-handoff-threshold.data.json"

THRESHOLDS = [200_000, 250_000, 300_000, 350_000, 400_000, 450_000, 500_000, 600_000, 700_000, None]
PROFILES = {  # кількість викликів РОБОТИ (без пакета й орієнтації)
    "коротка (100 викл.)": 100,
    "середня (250)": 250,
    "довга (500)": 500,
    "дуже довга (1000)": 1000,
    "лінія на день (2000)": 2000,
}


# ───────────────────────── підгонка цін і параметрів ─────────────────────────

def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    a = copy.deepcopy(a)
    b = b[:]
    n = len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        b[i], b[p] = b[p], b[i]
        if abs(a[i][i]) < 1e-12:
            raise ValueError("вироджена система — замало різноманітних сесій для підгонки")
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            for c in range(i, n):
                a[r][c] -= f * a[i][c]
            b[r] -= f * b[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (b[i] - sum(a[i][c] * x[c] for c in range(i + 1, n))) / a[i][i]
    return x


def fit_prices(sessions: list[dict]) -> dict:
    """$/млн токенів для cache_read, cache_write, output — найменші квадрати по cost_usd.

    Некешований вхід у даних мізерний і з рештою колінеарний (підгонка дає для нього від'ємну
    ціну), тому в підгонку не входить і лягає в залишок. Ціна виходу на 8 сесіях погано
    визначена ([?] у звіті); якщо вийде від'ємною — фіксуємо 0 і підганяємо дві ціни.
    """
    y = [s["cost_usd"] for s in sessions]
    cols = [[s["cache_read"] / 1e6 for s in sessions], [s["cache_write"] / 1e6 for s in sessions],
            [s["output"] / 1e6 for s in sessions]]

    def ls(k: int) -> list[float]:
        a = [[sum(cols[i][r] * cols[j][r] for r in range(len(y))) for j in range(k)] for i in range(k)]
        b = [sum(cols[i][r] * y[r] for r in range(len(y))) for i in range(k)]
        return _solve(a, b)

    x = ls(3)
    if x[2] < 0:
        x = ls(2) + [0.0]
    pred = [sum(cols[i][r] * x[i] for i in range(3)) for r in range(len(y))]
    resid = max(abs(p - c) / c for p, c in zip(pred, y))
    return {"cr": x[0], "cw": x[1], "out": x[2], "max_rel_error": resid}


def fit_params(data: dict) -> dict:
    """Параметри моделі з даних. Кожен — з поміткою, звідки він (для звіту)."""
    base = data["base_context"]
    b = base["first_call_context"]
    sessions = data["sessions"]
    r_start = b + 30_000  # початок сегмента після орієнтації (R≈30 тис., див. нижче)
    growth, outs, q = [], [], []
    for s in sessions:
        if s["context_end"] < r_start + 50_000:
            continue  # стартова сесія без роботи — не про ріст
        n_calls = 2 * s["cache_read"] / (r_start + s["context_end"])
        growth.append((s["context_end"] - r_start) / n_calls)
        outs.append(s["output"] / n_calls)
        rewrites = max(0.0, s["cache_write"] - base["first_call_cache_creation"] - (s["context_end"] - r_start))
        q.append(rewrites / s["cache_read"])
    med = lambda v: sorted(v)[len(v) // 2]
    return {
        "B": b,
        "base_uncached": base["first_call_cache_creation"],
        "g": med(growth),
        "g_range": (min(growth), max(growth)),
        "o": med(outs),
        "q": med(q),
        "q_range": (min(q), max(q)),
        "R": 30_000,       # [C] старт сесії debt-sweep-2: 132→174 тис. за ~42 виклики, частина — справжня робота
        "k_re": 25,        # [C] там само; узято нижче за 42, бо частина викликів — робота
        "k_pack": 15,      # [S] пакет: pack → дописати → validate → коміт → пуш → create_session → підписки
        "pack_growth": 15_000,  # [S]
        "pack_out": 5_000,      # [S] токенів виходу на написання пакета
        "step": 20,        # [S] викликів на один «крок/хвилю» роботи
        "redo": 0.5,       # [S] частка незавершеного кроку, що переробляється при переході посеред кроку
        "autocompact": data["autocompact"]["threshold"],
        "summary": 40_000,      # [S] розмір підсумку після стиснення
        "summary_out": 10_000,  # [S]
    }


# ───────────────────────────────── симуляція ─────────────────────────────────

def transition_cost(p: dict, price: dict, c: float) -> tuple[float, float]:
    """Вартість переходу з контексту c → (вартість, новий ctx): k_pack викликів пакета,
    запис базового префікса, k_re викликів орієнтації. Єдине джерело для симулятора й формули."""
    cr, cw, po = price["cr"] / 1e6, price["cw"] / 1e6, price["out"] / 1e6

    def call(cc: float, grow: float, out: float) -> float:
        return cr * cc + cw * grow + po * out + p["q"] * cw * cc

    h = 0.0
    cc = c
    for _ in range(p["k_pack"]):
        h += call(cc, p["pack_growth"] / p["k_pack"], p["pack_out"] / p["k_pack"])
        cc += p["pack_growth"] / p["k_pack"]
    h += p["base_uncached"] * cw
    cc = p["B"]
    for _ in range(p["k_re"]):
        h += call(cc, p["R"] / p["k_re"], p["o"])
        cc += p["R"] / p["k_re"]
    return h, cc


def transition_fixed(p: dict, price: dict) -> float:
    """A у H(T) = A + k_pack·p_eff·T — частина вартості переходу, що від T не залежить.

    Закрита форма суми з transition_cost(): пакет (зростання контексту під час пакета, запис
    і вихід його токенів), запис базового префікса, орієнтація (зростання від B до B+R, запис
    R, вихід). Рев'ю #167: попередня A брала лише префікс і читання орієнтації — T* занижувався.
    """
    cr, cw, po = price["cr"] / 1e6, price["cw"] / 1e6, price["out"] / 1e6
    p_eff = cr + p["q"] * cw
    kp, kr = p["k_pack"], p["k_re"]
    pack = (p_eff * p["pack_growth"] * (kp - 1) / 2 + cw * p["pack_growth"] + po * p["pack_out"]
            if kp else 0.0)
    reorient = (p_eff * (kr * p["B"] + p["R"] * (kr - 1) / 2) + cw * p["R"] + kr * po * p["o"]
                if kr else 0.0)
    return p["base_uncached"] * cw + pack + reorient


def simulate(work: int, threshold: int | None, p: dict, price: dict,
             policy: str = "fixed", _break: str | None = None) -> dict:
    """Очікувана вартість ($) виконання `work` викликів роботи. Детерміновано (середні)."""
    cr, cw, po = price["cr"] / 1e6, price["cw"] / 1e6, price["out"] / 1e6
    ctx = float(p["B"])
    cost = p["base_uncached"] * cw  # перший старт (однаковий для всіх T)
    handoffs = compactions = 0
    done = 0
    peak = ctx

    def call(c: float, grow: float, out: float) -> float:
        return cr * c + cw * grow + po * out + p["q"] * cw * c

    def handoff_cost(c: float) -> tuple[float, float]:
        """Вартість переходу з контексту c → (вартість, новий ctx)."""
        if _break == "free_handoff":
            return 0.0, p["B"]
        return transition_cost(p, price, c)

    def breakeven_calls(c: float) -> float:
        """Скільки викликів роботи має лишитись, щоб перехід з контексту c окупився."""
        h, new = handoff_cost(c)
        saving_per_call = (cr + p["q"] * cw) * (c - new)
        return math.inf if saving_per_call <= 0 else h / saving_per_call

    in_step = 0       # викликів у поточному кроці (крок = step викликів)
    guard = 0
    while done < work:
        guard += 1
        if guard > 50 * work + 10_000:
            raise RuntimeError("симуляція не сходиться — перевір параметри")
        cost += call(ctx, p["g"], p["o"])
        ctx += p["g"]
        done += 1
        in_step += 1
        if in_step >= p["step"]:
            in_step = 0
        peak = max(peak, ctx)
        remaining = work - done
        if remaining <= 0:
            break
        # Поріг, нижчий за стартовий контекст нової сесії (B+R), недосяжний: перехід нічого
        # не дасть і зациклився б — такий T поводиться як «без переходу».
        feasible = threshold is not None and threshold > p["B"] + p["R"]
        if feasible and ctx >= threshold:
            if policy == "fixed":
                # перехід посеред кроку: частина зробленого в кроці переробляється
                lost = int(round(p["redo"] * in_step))
                h, ctx = handoff_cost(ctx)
                cost += h
                handoffs += 1
                done -= lost
                in_step = 0
                continue
            if policy == "boundary" and in_step == 0 and remaining > breakeven_calls(ctx):
                h, ctx = handoff_cost(ctx)
                cost += h
                handoffs += 1
                continue
        if ctx >= p["autocompact"]:
            cost += call(ctx, p["summary"], p["summary_out"])
            ctx = p["B"] + p["summary"]
            cost += p["base_uncached"] * cw  # новий префікс після стиснення пишеться в кеш
            compactions += 1
    return {"cost": cost, "handoffs": handoffs, "compactions": compactions, "peak": peak}


def segment_cost(p: dict, price: dict, x: float) -> float:
    """Гладка середня ціна виклику на сегменті з робочою «кімнатою» x (модель з docstring нижче)."""
    cr, cw = price["cr"] / 1e6, price["cw"] / 1e6
    p_eff = cr + p["q"] * cw
    start = p["B"] + p["R"]
    h = transition_cost(p, price, start + x)[0]
    return p_eff * (start + x / 2) + p["g"] * h / x


def analytic_optimum(p: dict, price: dict) -> float:
    """Квадратно-кореневе правило (аналог EOQ) з урахуванням того, що H залежить від T.

    Середня ціна виклику на сегменті f(x) = p_eff·(S + x/2) + g·H(S+x)/x, де S = B+R, а
    H(T) = A + k_pack·p_eff·T (A — частина, що від T не залежить). Тоді
    g·H/x = g·(A + k_pack·p_eff·S)/x + g·k_pack·p_eff — останній доданок від x не залежить,
    тож f'(x) = 0 дає x* = √(2·g·(A + k_pack·p_eff·S) / p_eff), T* = S + x*.
    Підставляти повний H(T*) у звичайну формулу EOQ не можна: це завищує T* (рев'ю #167).
    """
    cr, cw = price["cr"] / 1e6, price["cw"] / 1e6
    p_eff = cr + p["q"] * cw
    start = p["B"] + p["R"]
    a = transition_fixed(p, price)
    x = math.sqrt(2 * p["g"] * (a + p["k_pack"] * p_eff * start) / p_eff)
    return start + x


# ─────────────────────────────────── вивід ───────────────────────────────────

def sweep(p: dict, price: dict) -> dict:
    out = {}
    for name, work in PROFILES.items():
        rows = {}
        for pol in ("fixed", "boundary"):
            for t in THRESHOLDS:
                rows[f"{pol}:{t}"] = simulate(work, t, p, price, pol)
        out[name] = rows
    return out


def fmt_t(t: int | None) -> str:
    return "без переходу" if t is None else f"{t // 1000} тис."


def render(p: dict, price: dict, res: dict) -> str:
    lines = ["# Симуляція порогу переходу", ""]
    lines.append(f"Ціни (підгонка, $/млн): читання кешу {price['cr']:.3f} · запис у кеш {price['cw']:.2f} · "
                 f"вихід {price['out']:.2f}; макс. похибка підгонки {price['max_rel_error']:.0%}")
    lines.append(f"Параметри: B={p['B']:,} · g={p['g']:.0f}/виклик (діапазон {p['g_range'][0]:.0f}–{p['g_range'][1]:.0f}) · "
                 f"q={p['q']:.4f} (діапазон {p['q_range'][0]:.4f}–{p['q_range'][1]:.4f}) · R={p['R']:,} · "
                 f"k_re={p['k_re']} · k_pack={p['k_pack']} · крок={p['step']}")
    lines.append(f"Аналітичний оптимум (квадратно-кореневе правило): T* ≈ {analytic_optimum(p, price) / 1000:.0f} тис.")
    lines.append("")
    for name, rows in res.items():
        best = min(r["cost"] for r in rows.values())
        lines.append(f"## {name}")
        lines.append("| T | fixed $ | Δ до найкращого | переходів | boundary $ | Δ | переходів |")
        lines.append("|---|---|---|---|---|---|---|")
        for t in THRESHOLDS:
            f, b = rows[f"fixed:{t}"], rows[f"boundary:{t}"]
            extra = f" (+{f['compactions']} стисн.)" if f["compactions"] else ""
            lines.append(f"| {fmt_t(t)} | {f['cost']:.2f} | +{f['cost'] / best - 1:.0%} | {f['handoffs']}{extra} | "
                         f"{b['cost']:.2f} | +{b['cost'] / best - 1:.0%} | {b['handoffs']} |")
        lines.append("")
    return "\n".join(lines)


def sensitivity(p: dict, price: dict) -> str:
    """Як зсувається найкращий поріг (fixed і boundary) від кожного припущення ×0.5 / ×2."""
    work = PROFILES["довга (500)"]
    keys = ["g", "q", "R", "k_re", "k_pack", "step", "B"]
    lines = ["| параметр | ×0.5 → найкращий T | базово | ×2 → найкращий T |", "|---|---|---|---|"]

    def best_t(pp: dict, pol: str) -> str:
        costs = {t: simulate(work, t, pp, price, pol)["cost"] for t in THRESHOLDS}
        return fmt_t(min(costs, key=costs.get))

    base_f, base_b = best_t(p, "fixed"), best_t(p, "boundary")
    for k in keys:
        cells = []
        for m in (0.5, 2):
            pp = dict(p)
            pp[k] = type(p[k])(p[k] * m) if k not in ("q", "g") else p[k] * m
            cells.append(f"{best_t(pp, 'fixed')} / {best_t(pp, 'boundary')}")
        lines.append(f"| {k} | {cells[0]} | {base_f} / {base_b} | {cells[1]} |")
    return "\n".join(lines)


# ───────────────────────────────── самотест ─────────────────────────────────

def _checks(sim) -> list[tuple[str, bool]]:
    """Перевірки властивостей моделі. `sim` — функція симуляції (справжня або зламана)."""
    price = {"cr": 0.2, "cw": 8.0, "out": 12.0, "in": 8.0}
    p = {"B": 130_000, "base_uncached": 60_000, "g": 1400.0, "o": 400.0, "q": 0.005,
         "R": 30_000, "k_re": 25, "k_pack": 15, "pack_growth": 15_000, "pack_out": 5_000,
         "step": 20, "redo": 0.5, "autocompact": 784_000, "summary": 40_000, "summary_out": 10_000}
    res = []
    # 1. Задача, що вміщається під найнижчий поріг, коштує однаково за будь-якого T.
    short = [sim(40, t, p, price)["cost"] for t in THRESHOLDS]
    res.append(("коротка задача не залежить від T", max(short) - min(short) < 1e-9))
    # 2. Дорогий перехід (×100 накладних) → найкращим має стати «без переходу».
    pricey = dict(p, k_re=2500, k_pack=1500)
    costs = {t: sim(1000, t, pricey, price)["cost"] for t in THRESHOLDS}
    res.append(("дорогий перехід → найкраще без переходу", min(costs, key=costs.get) is None))
    # 3. Майже безкоштовний перехід → найнижчий поріг не гірший за найвищий.
    free = dict(p, base_uncached=0, R=0, k_re=0, k_pack=0, pack_growth=0, pack_out=0, redo=0.0)
    lo, hi = sim(1000, THRESHOLDS[0], free, price)["cost"], sim(1000, THRESHOLDS[-2], free, price)["cost"]
    res.append(("безкоштовний перехід → низький поріг вигідніший", lo < hi))
    # 4. Аналітичний оптимум близький до чисельного (сітка 25 тис.). Крива симуляції — «пилка»
    #    (дискретні кроки й переходи), тож допуск широкий; точність формули перевіряє 4б.
    grid = list(range(175_000, 800_000, 25_000))
    num = min(grid, key=lambda t: sim(3000, t, p, price, "fixed")["cost"])
    ana = analytic_optimum(p, price)
    res.append((f"аналітичний T*≈{ana / 1000:.0f} тис. ≈ чисельний {num / 1000:.0f} тис. (±20%)",
                abs(num - ana) / ana < 0.20))
    # 4б. Формула справді мінімізує гладку вартість сегмента f(x) (перебір із кроком 1 тис.).
    #     Стара формула (повний H(T) у звичайному EOQ, рев'ю #167) давала +7…14 % — тут падає.
    xs = range(10_000, 1_500_000, 1_000)
    x_num = min(xs, key=lambda x: segment_cost(p, price, x))
    x_ana = ana - p["B"] - p["R"]
    res.append((f"формула T* мінімізує вартість сегмента (x*≈{x_ana / 1000:.0f} тис. ≈ перебір "
                f"{x_num / 1000:.0f} тис., ±1%)", abs(x_num - x_ana) / x_ana < 0.01))
    # 4в. Закрита форма H(T) = A + k_pack·p_eff·T збігається з фактичною вартістю переходу
    #     симулятора (рев'ю #167: A без витрат пакета й запису орієнтації — тут падає).
    p_eff = (price["cr"] + p["q"] * price["cw"]) / 1e6
    gaps = [abs(transition_fixed(p, price) + p["k_pack"] * p_eff * t - transition_cost(p, price, t)[0])
            / transition_cost(p, price, t)[0] for t in (250_000, 400_000, 700_000)]
    res.append(("формула H(T) = вартість переходу симулятора (±0.1%)", max(gaps) < 1e-3))
    # 5. Межова політика на довгій задачі не дорожча за фіксовану при тому самому T.
    worse = [t for t in THRESHOLDS[:-1]
             if sim(500, t, p, price, "boundary")["cost"] > sim(500, t, p, price, "fixed")["cost"] * 1.02]
    res.append(("boundary ≤ fixed (+2%) на довгій задачі", not worse))
    # 6. Підгонка цін відновлює відомі ціни з синтетичних сесій.
    synth = []
    for i, (crd, cwd, o, inp) in enumerate([(30e6, 4e5, 9e4, 1e3), (6e6, 1e5, 1.5e4, 2e3), (1e8, 5e5, 1.3e5, 5e3),
                                            (4.4e7, 1.2e6, 1e5, 400), (2.2e7, 3.7e5, 9e4, 1e5)]):
        c = crd / 1e6 * 0.2 + cwd / 1e6 * 8.0 + o / 1e6 * 12.0
        synth.append({"cache_read": crd, "cache_write": cwd, "output": o, "input": inp, "cost_usd": c})
    fp = fit_prices(synth)
    res.append(("підгонка цін відновлює синтетичні (±1%)",
                abs(fp["cr"] - 0.2) < 0.002 and abs(fp["cw"] - 8.0) < 0.08 and abs(fp["out"] - 12.0) < 0.12))
    return res


def validate() -> int:
    failed = 0
    for name, ok in _checks(simulate):
        print(("✅ " if ok else "❌ ") + name)
        failed += not ok
    # Мутаційна перевірка: на навмисно зламаній моделі (перехід «безкоштовний») перевірки
    # ЗОБОВ'ЯЗАНІ впасти — інакше вони нічого не доводять (CLAUDE.md §11).
    broken = lambda w, t, p, pr, pol="fixed": simulate(w, t, p, pr, pol, _break="free_handoff")
    caught = [n for n, ok in _checks(broken) if not ok]
    ok = bool(caught)
    print(("✅ " if ok else "❌ ") + f"зламана модель спіймана ({len(caught)} перевір.)")
    failed += not ok
    # Реальні дані читаються й підгонка сходиться (похибка ≤ 15%).
    try:
        data = json.loads(DATA.read_text(encoding="utf-8"))
        fp = fit_prices(data["sessions"])
        ok = (fp["max_rel_error"] <= 0.15 and fp["cr"] > 0 and fp["cw"] > fp["cr"]
              and fp["out"] >= 0)
        print(("✅ " if ok else "❌ ") + f"підгонка на реальних даних (похибка {fp['max_rel_error']:.0%})")
        failed += not ok
    except (OSError, ValueError, KeyError) as exc:
        print(f"❌ дані: {exc}")
        failed += 1
    print("самотест:", "OK" if not failed else f"{failed} провал(ів)")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["fit", "sweep"], default="sweep")
    ap.add_argument("--data", default=str(DATA))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--validate", action="store_true")
    a = ap.parse_args()
    if a.validate:
        return validate()
    try:
        data = json.loads(pathlib.Path(a.data).read_text(encoding="utf-8"))
        price = fit_prices(data["sessions"])
        p = fit_params(data)
    except (OSError, ValueError, KeyError) as exc:
        print(f"дані: {exc}", file=sys.stderr)
        return 2
    if a.cmd == "fit":
        print(json.dumps({"price_per_mtok": price, "params": p}, ensure_ascii=False, indent=2))
        return 0
    res = sweep(p, price)
    if a.json:
        print(json.dumps({"price": price, "params": p, "results": {
            k: {kk: vv for kk, vv in v.items()} for k, v in res.items()}}, ensure_ascii=False, indent=2))
        return 0
    print(render(p, price, res))
    print("## Чутливість (довга задача; найкращий T: fixed / boundary)")
    print(sensitivity(p, price))
    return 0


if __name__ == "__main__":
    sys.exit(main())
