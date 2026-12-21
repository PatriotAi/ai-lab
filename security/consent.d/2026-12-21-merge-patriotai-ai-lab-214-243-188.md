# Згода: злиття PatriotAi/ai-lab#214, #243, #188 за кворумом

| rule | until | причина |
|---|---|---|
| github-api-write@put repos/patriotai/ai-lab/pulls/214/merge | 2026-12-22 | Слово власника 2026-12-21 (чат цієї сесії): «ти єдиний merger… зливай за кворумом ≥91, CI, mergeable; виправ безпечне в гілках». Умова: командний marathon-verdict 92/100 на голові e756495 (незалежне рев'ю з прогоном maintain.py verify exit 0 і tests/run-tests.sh 825/0), CI 9/9, mergeable clean, видалення лише заміни рядків, §6 цілий. Squash. |
| github-api-write@put repos/patriotai/ai-lab/pulls/243/merge | 2026-12-22 | Те саме слово власника: «#243 чекпоінт довести до злиття за кворумом+CI наприкінці хвилі». Умова — кворум ≥91 від незалежного рецензента на голові після останніх правок, CI зелений, add-only. Squash. |
| github-api-write@put repos/patriotai/ai-lab/pulls/188/merge | 2026-12-22 | Те саме слово власника. Умова — кворум ≥91 від незалежного рецензента на голові після зведення конфлікту portable-standard (bridge-canary 50/50, maintain.py verify exit 0 — мої прогони), CI зелений, mergeable clean. Squash. |
