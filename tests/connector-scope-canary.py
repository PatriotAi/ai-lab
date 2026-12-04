#!/usr/bin/env python3
"""Канарки `security/spine/connector_scope.py` (CLAUDE.md §11: зламаний стан ловить, чистий мовчить).

Інциденти, які перевірка обіцяє закрити (план `docs/reviews/2026-12-04-connector-scope-plan.md`):
  1. виклик НЕоголошеного конектора проходить без сліду → має бути `scope-warn`;
  2. UUID-префікс сервера обходить звірку → без мапи = неоголошений;
  3. модуль змінює рішення гейта в режимі `warn` → рішення має лишитись тим самим.
Чисті випадки (мають мовчати): оголошений, `always`, режим `off`, не-MCP.
Друкує по рядку на випадок; код 1 при провалі.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "security" / "spine"))
import connector_scope as cs  # noqa: E402

UUID = "6e22d245-a39b-4517-8f5f-e8fdb26d7905"


def pol(mode="warn", uuid_names=None):
    return {"mcp": {"scope": {"mode": mode, "file": "scope.json", "always": ["claude-code-remote"],
                              "uuid_names": uuid_names or {}}}}


def main() -> int:
    bad = 0

    def case(name, got, want):
        nonlocal bad
        ok = (got[0] if got else None) == want
        bad += not ok
        print(f"{'OK' if ok else 'BAD'}\t{name}\tхотів={want}\tмаю={got[0] if got else None}")

    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        case("нема оголошення → тихий запис", cs.check("mcp__Slack__slack_read_channel", pol(), root), "scope-undeclared")
        (root / "scope.json").write_text(json.dumps({"connectors": ["github", "Hugging-Face"]}))
        case("неоголошений Slack → попередження", cs.check("mcp__Slack__slack_read_channel", pol(), root), "scope-warn")
        case("оголошений (інший регістр/розділювач) → тиша", cs.check("mcp__Hugging_Face__hf_fs", pol(), root), None)
        case("always (сервіс сесії) → тиша", cs.check("mcp__claude-code-remote__get_session", pol(), root), None)
        case("режим off → тиша", cs.check("mcp__Slack__slack_read_channel", pol("off"), root), None)
        case("не-MCP → тиша", cs.check("Bash", pol(), root), None)
        case("UUID без мапи → попередження", cs.check(f"mcp__{UUID}__list_projects", pol(), root), "scope-warn")
        (root / "scope.json").write_text(json.dumps({"connectors": ["vercel"]}))
        case("UUID з мапою на оголошений → тиша",
             cs.check(f"mcp__{UUID}__list_projects", pol(uuid_names={UUID: "Vercel"}), root), None)
        (root / "scope.json").write_text("{битий")
        case("битий файл = не оголошено", cs.check("mcp__Slack__x_read", pol(), root), "scope-undeclared")

    # Рішення гейта не змінюється (режим warn): незворотне MCP лишається deny, читання — allow.
    def gate(tool, inp):
        r = subprocess.run([sys.executable, str(REPO / "security" / "spine" / "pretooluse.py")],
                           input=json.dumps({"tool_name": tool, "tool_input": inp}),
                           capture_output=True, text=True, cwd=REPO)
        return r.stdout.strip()

    out = gate("mcp__NoSuchServer__merge_pull_request", {"owner": "o", "repo": "r", "pullNumber": 999999})
    ok = '"deny"' in out
    bad += not ok
    print(f"{'OK' if ok else 'BAD'}\tнезворотне MCP лишається deny\t{out[:80]}")
    scope_file = REPO / ".claude" / "task-scope.json"
    saved = scope_file.read_text(encoding="utf-8") if scope_file.exists() else None
    try:
        scope_file.unlink(missing_ok=True)
        out = gate("mcp__NoSuchServer__list_things", {})
        ok = out == ""
        bad += not ok
        print(f"{'OK' if ok else 'BAD'}\tбез оголошення — тиша й без рішення\t{out[:80]}")
        # Через міст хуку (stderr глушиться, рев'ю #172): попередження мусить бути в stdout
        # як systemMessage і БЕЗ permissionDecision.
        scope_file.parent.mkdir(parents=True, exist_ok=True)
        scope_file.write_text(json.dumps({"connectors": ["github"]}), encoding="utf-8")
        r = subprocess.run(["bash", str(REPO / "security" / "hooks" / "pre-tool-use.sh")],
                           input=json.dumps({"tool_name": "mcp__NoSuchServer__list_things", "tool_input": {}}),
                           capture_output=True, text=True, cwd=REPO)
        out = r.stdout.strip()
        ok = '"systemMessage"' in out and "permissionDecision" not in out and "NoSuchServer" in out
        bad += not ok
        print(f"{'OK' if ok else 'BAD'}\tнеоголошений через міст хуку — видиме systemMessage, рішення не змінено\t{out[:80]}")
    finally:
        if saved is None:
            scope_file.unlink(missing_ok=True)
        else:
            scope_file.write_text(saved, encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
