# Згода: злиття PatriotAi/ai-lab#237 за умови кворуму (Muza: source-research-harvest, gmi-audit)

| rule | until | причина |
|---|---|---|
| mcp-merge_pull_request@patriotai/ai-lab#237 | 2026-12-21 | Слово власника 2026-12-20, ключ claude-night-2026-12-20-0019: «Згода власника на PR і merge за кворуму чинна. Ти автор: НЕ зливай, оцінок собі не став, рецензент окрема сесія. Codex не гейт». УМОВНА: зливає не автор, squash; лише після кворуму за docs/owner-decisions.md §5 (рецензент — окрема сесія; security, reviewer, verify кожна ≥91; зелені CI на останньому коміті; verify exit 0; відкритих тредів 0). Гейт умову не перевіряє — її перевіряє той, хто зливає. |
| github-api-write@put repos/patriotai/ai-lab/pulls/237/merge | 2026-12-21 | Те саме слово власника й та сама умова кворуму, що в рядку вище; запасний канал злиття через REST (squash), якщо MCP недоступний. Автор PR не зливає. |
