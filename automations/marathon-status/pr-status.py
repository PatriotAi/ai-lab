#!/usr/bin/env python3
"""pr-status.py — живий стан PR марафону (перевірки й рев'ю) через `gh api` → JSON `marathon-pr-status.v1`.

ЄДИНА ВІДПОВІДАЛЬНІСТЬ. Для кожного PR прочитати рівно три ендпоїнти, лише GET:
  repos/{o}/{r}/pulls/{n} · repos/{o}/{r}/commits/{sha}/check-runs · repos/{o}/{r}/pulls/{n}/reviews
Нічого не змінює: жодного `-X`, `-f`, `--input`, коментарів, злиття. Що тред Codex закрито,
цим шляхом не видно (потрібен інший ендпоїнт) — це береться з вердикту рецензента (`quorum.py`).

FAIL-OPEN, АЛЕ НАЗВАНО. Збій одного PR чи репо (немає доступу, мережа) не валить решту: у записі
`error` із причиною, у stderr — «без даних: …». Зовнішній текст (назва PR, імена перевірок, логіни) —
дані: керівні, bidi- і невидимі символи вичищено, довжину обрізано.

  pr-status.py --json OUT [--registry registry.json] [OWNER/REPO#N ...]
Код виходу: 0 — JSON записано (навіть якщо частина PR з помилкою); 2 — помилка аргументів.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

CTRL_RE = re.compile(r"[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
TARGET_RE = re.compile(r"^([A-Za-z0-9-]{1,39})/([A-Za-z0-9._-]{1,100})#([1-9][0-9]{0,6})$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
OK = {"success", "neutral", "skipped"}
RED = {"failure", "timed_out", "action_required", "startup_failure"}
MAX_PAGES = 10


def clean(text, limit: int = 120) -> str:
    text = CTRL_RE.sub(" ", str(text or ""))
    return text if len(text) <= limit else text[: limit - 1] + "…"


def gh(path: str):
    # Лише GET: метод не задається, тіла немає. Шлях будується з перевірених частин.
    res = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github+json", path],
                         capture_output=True, text=True, timeout=60, check=False)
    if res.returncode != 0:
        tail = (res.stderr or res.stdout).strip().splitlines()[-1:] or ["gh api failed"]
        raise RuntimeError(clean(tail[0], 200))
    return json.loads(res.stdout or "null")


def paged(path: str, key: str | None = None) -> list:
    items: list = []
    for page in range(1, MAX_PAGES + 1):
        chunk = gh(f"{path}?per_page=100&page={page}")
        chunk = (chunk or {}).get(key) or [] if key else (chunk or [])
        items += chunk
        if len(chunk) < 100:
            break
    return items


def ci_summary(runs: list) -> dict:
    latest: dict = {}
    for r in runs:  # повторні прогони мають ту саму назву — лишається новіший (більший id)
        name = clean(r.get("name"), 80)
        if name not in latest or (r.get("id") or 0) > (latest[name].get("id") or 0):
            latest[name] = r
    failed = sorted(n for n, r in latest.items() if r.get("conclusion") in RED)
    pending = sorted(n for n, r in latest.items() if r.get("status") != "completed")
    other = sorted(n for n, r in latest.items()
                   if r.get("status") == "completed" and r.get("conclusion") not in OK | RED)
    if not latest:
        verdict = "none"
    elif failed:
        verdict = "red"
    elif pending:
        verdict = "pending"
    elif other:
        verdict = "incomplete"  # cancelled / stale — не червоне, але й не зелене
    else:
        verdict = "green"
    return {"verdict": verdict, "total": len(latest), "failed": failed, "pending": pending, "other": other}


def review_summary(reviews: list) -> dict:
    last: dict = {}
    for rv in reviews:  # API віддає в хронологічному порядку; COMMENTED не скасовує рішення
        who = clean((rv.get("user") or {}).get("login"), 60)
        state = clean(rv.get("state"), 30)
        if state == "COMMENTED" and last.get(who) in ("APPROVED", "CHANGES_REQUESTED"):
            continue
        last[who] = state
    codex = {k: v for k, v in last.items() if "codex" in k.lower()}
    return {
        "latest_by_reviewer": last,
        "summary": {"approved": sorted(k for k, v in last.items() if v == "APPROVED"),
                    "changes_requested": sorted(k for k, v in last.items() if v == "CHANGES_REQUESTED"),
                    "codex": codex, "count": len(reviews)},
    }


def pr_state(owner: str, repo: str, n: int) -> dict:
    try:
        p = gh(f"repos/{owner}/{repo}/pulls/{n}")
        sha = str((p.get("head") or {}).get("sha") or "")
        if not SHA_RE.match(sha):
            raise RuntimeError("некоректний head.sha у відповіді")
        runs = paged(f"repos/{owner}/{repo}/commits/{sha}/check-runs", key="check_runs")
        reviews = paged(f"repos/{owner}/{repo}/pulls/{n}/reviews")
    except (RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired, OSError, AttributeError) as e:
        return {"error": clean(e, 200)}
    return {
        "number": n, "repo": f"{owner}/{repo}", "title": clean(p.get("title"), 100),
        "state": clean(p.get("state"), 10), "merged": bool(p.get("merged")), "draft": bool(p.get("draft")),
        "author": clean((p.get("user") or {}).get("login"), 40),
        "head_ref": clean((p.get("head") or {}).get("ref"), 100), "head_sha": sha,
        "mergeable_state": clean(p.get("mergeable_state"), 20),
        "updated_at": clean(p.get("updated_at"), 25),
        "ci": ci_summary(runs), "reviews": review_summary(reviews),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", required=True, type=Path)
    ap.add_argument("--registry", type=Path, help="узяти репо й номери PR з registry.json")
    ap.add_argument("targets", nargs="*", help="OWNER/REPO#N")
    a = ap.parse_args()
    targets = list(a.targets)
    if a.registry:
        try:
            reg = json.loads(a.registry.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"помилка: реєстр не прочитано: {e}", file=sys.stderr)
            return 2
        for s in reg.get("skills", []):
            if isinstance(s.get("pr"), int):
                targets.append(f"{reg.get('repo')}#{s['pr']}")
    targets = list(dict.fromkeys(targets))
    bad = [t for t in targets if not TARGET_RE.match(t)]
    if bad or not targets:
        print(f"помилка: некоректні цілі {bad or '(порожньо)'}; формат OWNER/REPO#N", file=sys.stderr)
        return 2
    out = {"schema": "marathon-pr-status.v1",
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "prs": {}}
    for t in targets:
        o, r, n = TARGET_RE.match(t).groups()
        out["prs"][t] = pr_state(o, r, int(n))
    a.json.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    failed = [t for t, v in out["prs"].items() if "error" in v]
    print(f"PR прочитано: {len(targets) - len(failed)}/{len(targets)}"
          + (f" · без даних: {', '.join(failed)}" if failed else ""), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
