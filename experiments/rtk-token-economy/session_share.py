#!/usr/bin/env python3
"""session_share.py — яку частку контексту сесії реально займає вивід інструментів.

Відповідає на головне питання економіки RTK: навіть −90 % на виводі Bash дає
лише −90 % × (частка Bash у вхідних токенах). Рахує з транскрипту Claude Code
(~/.claude/projects/<slug>/<id>.jsonl): розмір tool_result за інструментами
проти загального обсягу, плюс сумарні usage-лічильники (input/cache).
Оцінка токенів ≈ символи/4 [C].
Запуск: python3 session_share.py <transcript.jsonl>
"""
import json, sys, collections
path = sys.argv[1]
by_tool = collections.Counter(); name_of = {}; total_chars = 0
usage = collections.Counter(); calls = collections.Counter()
for line in open(path, encoding="utf-8"):
    try: rec = json.loads(line)
    except Exception: continue
    msg = rec.get("message") or {}
    if rec.get("type") == "assistant":
        for k, v in (msg.get("usage") or {}).items():
            if isinstance(v, int): usage[k] += v
    content = msg.get("content")
    if isinstance(content, str):
        total_chars += len(content); continue
    for c in content or []:
        if not isinstance(c, dict): continue
        if c.get("type") == "tool_use":
            name_of[c.get("id")] = c.get("name"); calls[c.get("name")] += 1
            total_chars += len(json.dumps(c.get("input"), ensure_ascii=False))
        elif c.get("type") == "tool_result":
            cc = c.get("content"); s = cc if isinstance(cc, str) else json.dumps(cc, ensure_ascii=False)
            by_tool[name_of.get(c.get("tool_use_id"), "?")] += len(s); total_chars += len(s)
        elif c.get("type") in ("text", "thinking"):
            total_chars += len(c.get("text") or c.get("thinking") or "")
print(f"усього вмісту ≈ {total_chars//4} ток. (оцінка)")
for t, n in by_tool.most_common(8):
    print(f"  {t:28} {n//4:>7} ток.  {100*n/max(1,total_chars):5.1f}%  викликів {calls[t]}")
print("usage (фактичні лічильники API):", dict(usage))
inp = usage["input_tokens"] + usage["cache_read_input_tokens"] + usage["cache_creation_input_tokens"]
if inp: print(f"частка кеш-читання у вхідних: {100*usage['cache_read_input_tokens']/inp:.1f}%")
