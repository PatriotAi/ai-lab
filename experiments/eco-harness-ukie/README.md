# Eco-Harness (UKIE) — вхідний пакет власника і вердикти (2026-12-06)

Джерело: архів власника `UKIE_Eco_Harness_Ultimate.zip` (35 файлів) + окремий `eco-browser-harness` SKILL.md,
вкладені в чат 2026-12-06. Це той самий текст Eco-Harness, що загубився 12-05 (ідея I-3, дія D-11).
Збережено дослівно в `source/` — лише прибрано пробіли в кінці рядків (вимога pre-commit); хеші файлів після нормалізації й хеш оригінального zip — `SHA256SUMS`; `sb-autosave.sh` лежить як `.txt` — **дані, не виконувати**.
Скан на ін'єкцію (`scripts/scan-external-input.py`): загроз нема; 4 позначки — хибні (описова згадка «системний промпт», тег `<details>`).

## Рішення власника 2026-12-06 (дослівно)
- «Погоджую: правки webapp-testing з eco-browser (networkidle, блокування трафіку, перехоплення JSON, evaluateAll) окремим PR»
- «Погоджую: ідеї ukie (архів сесії, відкриті пункти на старті) — в етап 5 context-transfer»
- «Погоджую: 10 нових навичок покласти в архів пакета з вердиктами; n8n — злити тези в n8n-orchestrator»

## Перетин із PR #177 (інша сесія, `feature/qpaie-unified-skills-and-bridges`)
22 з 32 навичок архіву вже в #177 (`experiments/qpaie-skills-pack/skills/`) з рішенням власника 2026-12-05.
Версії відрізняються в обидва боки (#177 додав дисклеймери/«НЕ використовуй»; архів — формат «Pure Markdown»).
**Звести — справа сесії #177; тут не чіпати.** Порівняння: `diff` кожного `source/skills/<n>.md` з гілкою #177.

## Вердикти по 10 навичках, яких нема в #177
| навичка | перетин із каноном | вердикт |
|---|---|---|
| eco-browser-automation (+ `eco-browser-harness.SKILL.md`) | webapp-testing, collaborative-browser | тези → `webapp-testing` (networkidle зависає на сайтах із постійними з'єднаннями; блокування медіа/трекерів; перехоплення JSON-відповідей; `evaluateAll`). Lightpanda, SQLite-кеш селекторів, «85–98 % економії» — специфікація без коду, [S], не брати |
| ukie-eco-orchestrator (+ `CLAUDE.zip.md`, `sb-autosave.sh.txt`) | continuation-memory, пакет переходу | ідеї → етап 5: архів сесії `YYYY-MM-DD-HHmm_тема.md`; на старті — лише відкриті `- [ ]`. Скрипт не брати: виклик `claude -p` (мережа), `/tmp` без захисту, хуки = R4 |
| n8n-workflow-architect | n8n-orchestrator | дубль → унікальні тези злити в `n8n-orchestrator` |
| autonomous-spark-orchestrator | ai-core-runtime, rlm-harness, workflow-orchestration | дубль → архів |
| core-analytical-assistant | rlm-harness, knowledge-synthesizer | дубль → архів |
| strategic-perspectives-ideation | knowledge-synthesizer, hypermind (#177) | дубль → архів |
| gpt-actions-schema-architect | нема (OpenAPI для GPT Actions) | архів; кандидат в експеримент за потреби GPT-взаємодії |
| frontend-expo-architect | pwa-to-android-app, `templates/android-ai-studio/` | архів; брати, якщо мобільний агент піде нативним шляхом |
| audio-stt-architect | нема | архів (нема проєкту-споживача) |
| microservices-docker-devops | нема | архів (нема проєкту-споживача) |
