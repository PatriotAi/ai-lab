# Згода: злиття PatriotAi/ai-lab#232 за умови кворуму (Muza: skill-ecosystem-auditor, knowledge-synthesizer)

| rule | until | причина |
|---|---|---|
| mcp-merge_pull_request@patriotai/ai-lab#232 | 2026-12-21 | Слово власника 2026-12-20, ключ claude-night-2026-12-20-0019: «Згода власника на відкриття PR і merge за кворуму чинна, включно із закриттям виправлених тредів Codex рецензентом. Ти автор: НЕ зливай PR, оцінок кворуму собі не став, рев'юер — окрема сесія після тебе». УМОВНА: зливає не автор, squash; лише після кворуму за docs/owner-decisions.md §5 (рецензент — окрема сесія; security, reviewer, verify кожна ≥91; зелені CI на останньому коміті; verify exit 0; guard 0; треди Codex закрито). Гейт умову не перевіряє — її перевіряє той, хто зливає. |
| github-api-write@put repos/patriotai/ai-lab/pulls/232/merge | 2026-12-21 | Те саме слово власника й та сама умова кворуму, що в рядку вище; запасний канал злиття через REST (squash), якщо MCP недоступний. Автор PR не зливає. |
