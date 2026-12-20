#!/usr/bin/env python3
"""status.py — один JSON зі станом марафону навичок для пульта й монітора (контракт `marathon-status.v1`).

ЄДИНА ВІДПОВІДАЛЬНІСТЬ. Звести три локальні входи в один зріз: реєстр (`registry.json`,
`marathon-registry.v1`), стан PR (вихід `pr-status.py`) і вердикти кворуму (вихід `quorum.py`).
Нічого не змінює й у мережу не ходить: живі дані приносить `pr-status.py`, тут лише читання файлів
і, за прапорцем, локального `git log`.

ЩО ЛОВИТЬ (помилка → код 1; зріз однаково пишеться, з `errors`):
- реєстр: не та схема; кількість записів ≠ `total`; дублікати; невідомий статус; `done` без PR;
  `in_progress` без гілки, без PR і без `evidence` (звідки відомо, що навичка в роботі); хеш Muza не 64 hex або розмір не додатне ціле;
- `--repo-root`: тека навички відсутня на диску (melania або `.claude/skills/`);
- `--git-ref`: PR зі статусом `done` не має в історії ref ні коміту злиття «Merge pull request #N »,
  ні squash-коміту із заголовком, що закінчується на «(#N)»;
- стан PR: `done`, а PR не злитий — реєстр бреше; `in_progress`/`queued`, а PR уже злитий — попередження
  (реєстр застарів, це не дефект даних).

  status.py [--registry R] [--pr-status P.json] [--quorum Q.json] [--repo-root DIR] [--git-ref REF] [--out OUT]
Код виходу: 0 — зріз чистий; 1 — зріз записано, але є `errors`; 2 — вхід не прочитано (зріз не записано).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATUSES = ("done", "in_progress", "queued")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def load(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"помилка: {what} не прочитано ({path}): {e}", file=sys.stderr)
        raise SystemExit(2)


def check_registry(reg: dict, errors: list) -> list:
    if reg.get("schema") != "marathon-registry.v1":
        errors.append(f"реєстр: схема {reg.get('schema')!r} ≠ 'marathon-registry.v1'")
    skills = reg.get("skills")
    if not isinstance(skills, list):
        errors.append("реєстр: немає списку skills")
        return []
    total = reg.get("total")
    if not isinstance(total, int) or total != len(skills):
        errors.append(f"реєстр: total={total!r}, а записів {len(skills)}")
    seen = set()
    for s in skills:
        n = s.get("name")
        if not isinstance(n, str) or not NAME_RE.match(n):
            errors.append(f"реєстр: некоректна назва {n!r}")
            continue
        if n in seen:
            errors.append(f"реєстр: дублікат {n}")
        seen.add(n)
        st, pr = s.get("status"), s.get("pr")
        if st not in STATUSES:
            errors.append(f"{n}: невідомий статус {st!r}")
        if pr is not None and (not isinstance(pr, int) or isinstance(pr, bool) or pr <= 0):
            errors.append(f"{n}: pr має бути додатним цілим, а не {pr!r}")
        if st == "done" and not isinstance(pr, int):
            errors.append(f"{n}: статус done без номера PR")
        if st == "in_progress" and not pr and not s.get("branch") and not str(s.get("evidence") or "").strip():
            errors.append(f"{n}: статус in_progress без гілки, без PR і без evidence")
        m = s.get("muza")
        if m is not None:
            if not isinstance(m, dict) or not SHA_RE.match(str(m.get("sha256", ""))):
                errors.append(f"{n}: muza.sha256 не 64 hex")
            b = m.get("bytes") if isinstance(m, dict) else None
            if not isinstance(b, int) or isinstance(b, bool) or b <= 0:
                errors.append(f"{n}: muza.bytes має бути додатним цілим")
    return [s for s in skills if isinstance(s.get("name"), str)]


def check_disk(skills: list, root: Path, errors: list) -> None:
    for s in skills:
        n = s["name"]
        sub = (root / "melania-skills-ecosystem/skills" / n) if s.get("location") == "melania" \
            else (root / ".claude/skills" / n)
        if not (sub / "SKILL.md").is_file():
            errors.append(f"{n}: немає {sub.relative_to(root)}/SKILL.md (location={s.get('location')!r})")


def check_git(skills: list, root: Path, ref: str, errors: list) -> None:
    res = subprocess.run(["git", "-C", str(root), "log", "--format=%s", ref],
                         capture_output=True, text=True, timeout=60, check=False)
    if res.returncode != 0:
        errors.append(f"git log {ref}: {res.stderr.strip()[:160]}")
        return
    subjects = res.stdout.splitlines()
    for s in skills:
        pr = s.get("pr")
        if s.get("status") == "done" and isinstance(pr, int) \
                and not any(x.startswith(f"Merge pull request #{pr} ") or x.rstrip().endswith(f"(#{pr})")
                            for x in subjects):
            errors.append(f"{s['name']}: done, але злиття PR #{pr} немає в історії {ref}")


def waiting_for(pr: dict | None, q: dict | None, pr_no=None) -> str:
    if not pr:
        return f"стан PR #{pr_no} не прочитано (немає pr-status)" if pr_no else "PR ще не відкрито"
    if "error" in pr:
        return "стан PR не прочитано"
    if pr.get("draft"):
        return "чернетка"
    ci = (pr.get("ci") or {}).get("verdict")
    if ci == "red":
        return "CI червоний"
    if ci in ("pending", "none", "incomplete"):
        return f"CI: {ci}"
    if not q:
        return "вердикт рецензента"
    if not q.get("quorum"):
        return "кворум не досягнуто: " + ", ".join(q.get("failed", []) + q.get("unknown", []))
    return "рішення власника про злиття"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--registry", type=Path, default=HERE / "registry.json")
    ap.add_argument("--pr-status", type=Path)
    ap.add_argument("--quorum", type=Path)
    ap.add_argument("--repo-root", type=Path)
    ap.add_argument("--git-ref")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.git_ref and not a.repo_root:
        ap.error("--git-ref потребує --repo-root")

    reg = load(a.registry, "реєстр")
    if not isinstance(reg, dict):
        print("помилка: реєстр не є обʼєктом JSON", file=sys.stderr)
        return 2
    prs = load(a.pr_status, "pr-status").get("prs", {}) if a.pr_status else {}
    qv = load(a.quorum, "quorum").get("latest_by_pr", {}) if a.quorum else {}
    errors: list = []
    warnings: list = []
    skills = check_registry(reg, errors)
    if a.repo_root:
        check_disk(skills, a.repo_root.resolve(), errors)
        if a.git_ref:
            check_git(skills, a.repo_root.resolve(), a.git_ref, errors)

    repo = str(reg.get("repo", ""))
    rows, groups = [], {}
    for s in skills:
        pr_no = s.get("pr")
        key = f"{repo}#{pr_no}" if isinstance(pr_no, int) else None
        p = prs.get(key) if key else None
        q = qv.get(str(pr_no)) if isinstance(pr_no, int) else None
        if p and "error" not in p:
            if s.get("status") == "done" and not p.get("merged"):
                errors.append(f"{s['name']}: у реєстрі done, а PR #{pr_no} не злитий (state={p.get('state')})")
            if s.get("status") != "done" and p.get("merged"):
                warnings.append(f"{s['name']}: PR #{pr_no} уже злитий — онови статус у реєстрі")
        rows.append({
            "name": s["name"], "status": s.get("status"), "plan_wave": s.get("plan_wave"),
            "location": s.get("location"), "pr": pr_no, "branch": s.get("branch"),
            "ci": ((p or {}).get("ci") or {}).get("verdict") if p and "error" not in p else None,
            "quorum": q.get("quorum") if q else None,
        })
        if s.get("status") == "in_progress":
            gk = key or (f"branch:{s['branch']}" if s.get("branch") else f"evidence:{s.get('evidence')}")
            g = groups.setdefault(gk, {"pr": pr_no, "branch": s.get("branch"), "skills": [], "_p": p, "_q": q})
            g["skills"].append(s["name"])

    queue = []
    for g in groups.values():
        p, q = g.pop("_p"), g.pop("_q")
        g["title"] = p.get("title") if p and "error" not in p else None
        g["ci"] = ((p or {}).get("ci") or {}).get("verdict") if p and "error" not in p else None
        g["reviews"] = (p or {}).get("reviews", {}).get("summary") if p and "error" not in p else None
        g["quorum"] = q.get("quorum") if q else None
        g["waiting_for"] = waiting_for(p, q, g["pr"])
        queue.append(g)

    count = {st: sum(1 for s in skills if s.get("status") == st) for st in STATUSES}
    total = reg.get("total") if isinstance(reg.get("total"), int) else len(skills)
    out = {
        "schema": "marathon-status.v1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "marathon": reg.get("marathon"),
        "repo": repo,
        "sources": {"registry": str(a.registry), "registry_updated": reg.get("updated"),
                    "pr_status": str(a.pr_status) if a.pr_status else None,
                    "pr_status_generated_at": load(a.pr_status, "pr-status").get("generated_at") if a.pr_status else None,
                    "quorum": str(a.quorum) if a.quorum else None},
        "progress": {**count, "total": total, "label": f"{count['done']}/{total}",
                     "percent": round(100 * count["done"] / total) if total else 0},
        "skills": rows,
        "review_queue": queue,
        "quorum": list(qv.values()),
        "warnings": warnings,
        "errors": errors,
    }
    text = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    if a.out:
        a.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    for e in errors:
        print(f"помилка: {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
