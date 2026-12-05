#!/usr/bin/env python3
"""Канарки scripts/session-hygiene.py: класифікація + попередження про неповний список."""
import json, subprocess, sys, tempfile, pathlib
S = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "session-hygiene.py"
def run(*pages):
    fs = []
    for p in pages:
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(p, f); f.close(); fs.append(f.name)
    return subprocess.run([sys.executable, "-I", str(S), *fs], capture_output=True, text=True).stdout
def row(i, st, b, need=None):
    r = {"id": i, "title": i, "session_status": st, "status_bucket": "SESSION_STATUS_BUCKET_" + b}
    if need: r["post_turn_summary"] = {"needs_action": need}
    return r
I, A = "SESSION_STATUS_IDLE", "SESSION_STATUS_ARCHIVED"
ok = 0; checks = []
out = run({"ccr": {"data": [row("cand", I, "COMPLETED"), row("debt", I, "BLOCKED", "x"),
                             row("arch", A, "COMPLETED"), row("rr", I, "REVIEW_READY")], "has_more": False}})
checks += [("COMPLETED→кандидат", "Кандидати на архів: 1" in out and "cand" in out),
           ("BLOCKED+needs→борг", "(до черги рішень): 1" in out and "debt" in out),
           ("ARCHIVED→пропуск", "arch" not in out),
           ("REVIEW_READY→ні те, ні те", " rr " not in out),
           ("повний список — тиша", "УВАГА" not in out)]
out = run({"ccr": {"data": [row("p1", I, "COMPLETED")], "has_more": True}})
checks.append(("has_more→попередження", "УВАГА: has_more=true" in out))
out = run({"ccr": {"data": [row("p1", I, "COMPLETED")], "has_more": True}},
          {"ccr": {"data": [row("p2", I, "COMPLETED")], "has_more": False}})
checks.append(("дві сторінки склеєно", "Кандидати на архів: 2" in out and "УВАГА" not in out))
for name, good in checks:
    print(("OK " if good else "BAD ") + name); ok += good
print(f"session-hygiene: {ok}/{len(checks)}")
sys.exit(0 if ok == len(checks) else 1)
