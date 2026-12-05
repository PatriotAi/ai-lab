#!/usr/bin/env python3
"""Звіт кандидатів на архівацію сесій (read-only).

Вхід: JSON виводу list_sessions (файл аргументом або stdin). Нічого не архівує.
Кандидат: не ARCHIVED, bucket COMPLETED, без needs_action.
Борг: bucket BLOCKED з needs_action -> перелік для «Черги рішень власника».
"""
import json, sys

def main() -> int:
    raw = open(sys.argv[1]).read() if len(sys.argv) > 1 else sys.stdin.read()
    data = json.loads(raw)
    rows = data.get("ccr", data).get("data", [])
    cand, debt = [], []
    for s in rows:
        if s.get("session_status") == "SESSION_STATUS_ARCHIVED":
            continue
        need = (s.get("post_turn_summary") or {}).get("needs_action")
        b = s.get("status_bucket", "")
        if b.endswith("COMPLETED") and not need:
            cand.append(s)
        elif need:
            debt.append(s)
    print(f"Кандидати на архів: {len(cand)}")
    for s in cand:
        print(f"  {s['id']}  {s.get('title','')[:70]}")
    print(f"Відкриті питання (до черги рішень): {len(debt)}")
    for s in debt:
        print(f"  {s['id']}  {s.get('title','')[:60]} :: {s['post_turn_summary']['needs_action'][:90]}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
