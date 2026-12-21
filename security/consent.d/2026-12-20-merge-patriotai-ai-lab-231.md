# Згода: злиття PatriotAi/ai-lab#231 за умови кворуму (Muza: workflow-orchestration, validation-mesh)

| rule | until | причина |
|---|---|---|
| mcp-merge_pull_request@patriotai/ai-lab#231 | 2026-12-21 | Слово власника 2026-12-20, ключ claude-night-2026-12-20-0019: «Згода власника на відкриття PR і на merge за умови кворуму+зелених checks є (автономне правило 13:44/13:55 і нічний марафон)… Merge — лише після її вердикту ≥91 по кожній оцінці і зелених checks». УМОВНА: зливає не автор; лише після кворуму за docs/owner-decisions.md §5 (рецензент — окрема сесія; security, reviewer, verify кожна ≥91; зелені CI на останньому коміті; verify exit 0; guard 0; треди Codex закрито). Гейт умову не перевіряє — її перевіряє той, хто зливає. |
| github-api-write@put repos/patriotai/ai-lab/pulls/231/merge | 2026-12-21 | Те саме слово власника й та сама умова кворуму, що в рядку вище; запасний канал злиття через REST, якщо MCP недоступний. Автор PR не зливає. |
