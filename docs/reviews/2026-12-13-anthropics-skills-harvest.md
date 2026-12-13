# Harvest: `anthropics/skills` ↔ melania-skills-ecosystem — 2026-12-13

**Джерело:** `github.com/anthropics/skills`, коміт `c82f95b` (2026-12-04), 19 навичок + `spec/` (лише посилання на
agentskills.io) + `template/` [E: `git clone --depth 1`, `git log -1`]. Ліцензія всіх 19 навичок — Apache-2.0
[E: `head LICENSE.txt` по кожній теці]. **Тексту не копіюємо:** ідеї переписуються своїми словами українською з
рядком атрибуції → конфлікту з політикою «MIT скрізь» нема (перевірка — `safety-compliance-gate` перед злиттям).
**Канон наш:** `main` = `5976f38` (2026-12-12), MANIFEST 28 навичок / 154 evals [E: `MANIFEST.json`].
**Метод:** дві лінзи (CLAUDE.md §6). Пари `claude-api`↔`llm-api-builder` і `mcp-builder`/`webapp-testing`/
`doc-coauthoring`/решта — 2 виконавці лише-читання дешевшого класу; `skill-creator`, `discernment-nudge` — я.
Ін'єкційного тексту в джерелі не знайдено [C: звіти виконавців + мій перегляд].

## Ключовий факт, що визначає пріоритет
- Канон evals — «для ручного прогону рецензентом» (`melania…/SKILL.md:174`), `pre-delivery-gate` п.3 —
  evals «**концептуально** проходять» [E: grep]. Тобто **154 evals ніколи не виконуються машинно** — розрив із
  нашим же правилом «валідація реальним виконанням, не оцінкою».
- Офіційний `skill-creator` має саме цей механізм: прогін із навичкою vs без (або стара vs нова), grader з
  доказами + критика самих evals, агрегат pass-rate mean±stddev, аналітик (недискримінуючі/флейкові
  assertions), сліпе A/B, оптимізація опису на train/test.
- Обмеження середовища: `claude -p` тут **не автентифікований** [E: `claude -p` → Authentication error], тож
  їхній `run_loop.py` (оптимізація опису) не працює; суб-агенти — працюють [E: 2 виконавці в цій сесії].
  `skill-creator` змонтовано: `/mnt/skills/examples/skill-creator` [E: `ls`] → беремо за посиланням, не копіюємо.

## Карта
✅ покрито · 🟡 частково · ❌ нема · ⏭ поза скоупом / є вбудована навичка акаунта

| Їхня навичка | У нас | Покриття | Рішення |
|---|---|---|---|
| skill-creator — прогін evals, benchmark, grader, A/B | evals лише статично | ❌ | **нова `skill-eval-runner`** (адаптер) |
| skill-creator — оптимізація опису (20 запитів, near-miss, 60/40, ×3) | `skill-creation-guide` § Description Optimization — 4 правила без вимірювання | 🟡 | у `skill-eval-runner` (проксі через суб-агента) |
| claude-api — cost per completed task, порядок «безкоштовне→компроміс» | оцінка ціни за токен | 🟡 | `llm-api-builder` + довідка |
| claude-api — latency (5 важелів, «не відрізнити» в межах шуму) | лише streaming | 🟡 | та сама довідка |
| claude-api — prompt caching (TTL, breakpoints, cache-breakers, перевірка через `usage`) | базовий приклад | 🟡 | та сама довідка |
| claude-api — prompt-audit (keep list, provenance, правка = гіпотеза) | 0 збігів | ❌ | лінза в `skill-ecosystem-auditor` (наші навички = промпти) |
| claude-api — migration-чеклісти, managed agents, OTel, admin API | ні | ⏭ | не зараз (конкретика старіє; перевіряти live) |
| doc-coauthoring — reader test свіжим суб-агентом | 0 збігів | ❌ | режим у `validation-mesh` |
| discernment-nudge — 2–3 конкретні перевірочні питання, раз на чат, чіткі skip-умови | теги [E]/[C]/[S], без запрошення власника перевірити | 🟡 | пункт у `pre-delivery-gate` п.11 |
| webapp-testing | наш ширший; нема `--timeout`, «спершу `--help`, не читай код» | 🟡 | 2 рядки в `webapp-testing` |
| mcp-builder (4 фази + eval 10 QA) | лише NotebookLM-сервери | ⏭ | вбудована є в акаунті → рядок маршруту в `semantic-router` |
| docx/pdf/pptx/xlsx, frontend-design, canvas/algorithmic-art, theme-factory, slack-gif, web-artifacts-builder, internal-comms | — | ⏭ | вбудовані в акаунті; копіювати = дублювання |
| brand-guidelines | — | ⏭ | бренд Anthropic — IP, не імпортувати |
| academy-guide | — | ⏭ | рекламний маршрут на курси, цінності нема |

## Лінза 2 — їхні тези, яких ми самі не використовуємо
1. **«Слабкий assertion, що проходить, гірший за відсутній»** — grader критикує самі evals. У нас схема
   перевіряється, якість assertions — ні.
2. **Baseline обов'язковий:** цінність навички = різниця з «без навички». Ми не міряємо, чи навичка взагалі
   щось додає (кандидати на злиття/депрекейт без даних).
3. **Повторювана робота в прогонах → `scripts/`:** якщо всі прогони пишуть той самий хелпер — винести.
4. **Пояснюй «чому», а не CAPS-MUST:** у нас до 7 CAPS-наказів на SKILL.md (`skill-creation-guide`) [E: grep] —
   помірно, але правило варте рядка в гайді.
5. **Метрика ефективності — ціна за ВИКОНАНЕ завдання**, не за токен: точніше за нашу «економію токенів».

## План (порядок = цінність/вартість)
1. `skill-eval-runner` 0.1.0 — evals-first (TDD), адаптер до канон-схеми, посилання на `skill-creator`.
2. Однорядкові зв'язки: `pre-delivery-gate` п.3 і `melania` (рядок 174) → «прогнано через skill-eval-runner».
3. `llm-api-builder`: `references/cost-latency-caching.md` + рядок у SKILL.md.
4. `skill-ecosystem-auditor`: лінза prompt-audit (кожна вирізка перевіряється п.1).
5. `validation-mesh`: режим reader-test. 6. `pre-delivery-gate` п.11: перевірочні питання.
7. `webapp-testing` (2 рядки), `semantic-router` (рядок mcp-builder).
Кожна навичка: bump + H1 + дата + один CHANGELOG-запис; `maintain.py resync → verify`; гілка + PR = diff.
