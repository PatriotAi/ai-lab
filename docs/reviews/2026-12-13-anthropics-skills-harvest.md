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
  evals «**концептуально** проходять» [E: `git show 5976f38:melania-skills-ecosystem/skills/pre-delivery-gate/SKILL.md | grep -n концептуально` → рядок 38; melania — рядок 174 «для ручного прогону рецензентом»]. Тобто **154 evals ніколи не виконуються машинно** — розрив із
  нашим же правилом «валідація реальним виконанням, не оцінкою».
- Офіційний `skill-creator` має саме цей механізм: прогін із навичкою vs без (або стара vs нова), grader з
  доказами + критика самих evals, агрегат pass-rate mean±stddev, аналітик (недискримінуючі/флейкові
  assertions), сліпе A/B, оптимізація опису на train/test.
- Обмеження середовища: `claude -p` тут **не автентифікований** [E: `timeout 60 claude -p --output-format text "Reply OK"` → «Authentication error · Claude Code isn't signed in inside this container», повторено при перевірці рев'ю], тож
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
| discernment-nudge — 2–3 конкретні перевірочні питання, раз на чат, чіткі skip-умови | теги [E]/[C]/[S], без запрошення власника перевірити | 🟡 | пункт у `pre-delivery-gate` п.12 |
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
5. `validation-mesh`: режим reader-test. 6. `pre-delivery-gate` п.12: перевірочні питання.
7. `webapp-testing` (2 рядки), `semantic-router` (рядок mcp-builder).
Кожна навичка: bump + H1 + дата + один CHANGELOG-запис; `maintain.py resync → verify`; гілка + PR = diff.

---

## Частина 2 — інші джерела (розширення запиту власника того ж дня)
**Метод:** 3 дослідники лише-читання (середній клас, бо треба судження про ліцензії й скрипти) паралельно; клони —
у `/tmp/research-*`, код не запускався; ліцензії — з файлів LICENSE. Ін'єкцій не знайдено [C: звіти дослідників].
**Звірка звітів grep-ом перед імпортом** спростувала частину «прогалин» [E: grep у сесії]: тест під тиском уже є
(`skill-ecosystem-auditor` § «Тест навичок субагентом під тиском»), таблиця раціоналізацій — у `skill-creation-guide`,
intake-аудит чужих скілів — Блок C `safety-compliance-gate`, spec-first — `ai-dev-workflow`, diagnose-петля —
`surgical-code-refactoring`. Тому з них взято лише відсутні деталі.

### Реєстр походження (provenance)
| Джерело | Ліцензія | Скрипти / ризик | Що взяли (своїми словами) | Куди |
|---|---|---|---|---|
| anthropics/skills `skill-creator` @c82f95b | Apache-2.0 | Python, локальні; `claude -p` | прогін з/без, оцінювач із доказами, критика evals, A/B, train/test для опису | **нова** `skill-eval-runner` |
| anthropics/skills `discernment-nudge` | Apache-2.0 | нема | 2–3 конкретні перевірочні питання, раз на розмову, винятки | `pre-delivery-gate` п.12 |
| anthropics/skills `claude-api` (prompt-audit, cost, latency, caching) | Apache-2.0 | нема (довідки) | provenance + keep list; ціна виконаного завдання; 5 важелів; кеш-брейкери | `skill-ecosystem-auditor`, `llm-api-builder` |
| anthropics/skills `doc-coauthoring` | Apache-2.0 | нема | reader test свіжим агентом | `validation-mesh` |
| anthropics/skills `webapp-testing` | Apache-2.0 | `with_server.py` (локальний) | `--help` замість читання коду, `--timeout` | `webapp-testing` |
| anthropics/skills `mcp-builder` | Apache-2.0 | — | лише маршрут на вбудовану навичку | `semantic-router` |
| agentskills.io specification | — (документ) | — | `name` без `--` і = теці, версія в `metadata`, `compatibility` ≤ 500, тіло < ~5000 ток. | `skill-creation-guide` |
| obra/superpowers | MIT | shell/Node локальні, без мережі [C] | свіжість доказу; стоп після 3 невдалих фіксів | `pre-delivery-gate`, `surgical-code-refactoring` |
| mattpocock/skills (grill-me, handoff) | MIT | хук git, без мережі [C] | допит по одному питанню; пакет — знімок, без секретів | `ai-dev-workflow`, `continuation-memory` |
| humanlayer/12-factor-agents | Apache-2.0 | нема | стеля однакових помилок; стан із журналу | `rlm-harness`, `continuation-memory` |
| Anthropic engineering (context engineering) | стаття | — | очистка tool-результатів; мінімум інструкцій + правило під провал | `rlm-harness/references` |
| NVIDIA SkillSpector | Apache-2.0 | великий Python-пакет — **не запускати** | таксономія червоних прапорів intake | `safety-compliance-gate` Блок C |
| trailofbits/skills | **CC BY-SA 4.0** | частина мережева | лише ідея «недовірений текст PR → агент у CI» (без тексту) | `safety-compliance-gate` Блок C |
| Agent-Skills-for-Context-Engineering | MIT | приклад з `curl` (не запускали) | «поверхня інструкцій» як привілейована зміна | `safety-compliance-gate` Блок C |
| skills.sh / SkillsMP / Skills Directory / AgenticSkills | різні / не вказано | CLI skills.sh — телеметрія за замовч. | датований зріз якості каталогів | `skill-marketplace-distribution/references` |

### Свідомо НЕ взяли
- **caveman** (стислий режим, Apache-2.0): `compress.py` шле текст файлів зовнішньому провайдеру; стислий вивід суперечить
  вимозі власника пояснювати жаргон. **alirezarezvani/claude-skills** — ідея «2+1 запити на навичку» вже в Режимі C.
- **Референсні MCP-сервери** (memory, fetch, git, time, filesystem, sequentialthinking): stdio, з телефона як конектор
  не працюють і дублюють наявне; сторонні «memory»-сервери — ризик (особисті дані + канал ін'єкції).
- **Творчі/офісні навички Anthropic** — уже вбудовані в акаунт; **brand-guidelines** — чужий бренд; **academy-guide** — нема цінності.
- **find-skills** (встановлення невідомих скілів CLI) — суперечить Блоку C.

### Дія власника (не можу зробити сам)
- **Context7** (документація бібліотек за версіями, MIT, віддалений MCP) — єдиний знайдений конектор із високою цінністю
  для телефона; вмикає лише власник (`docs/connectors.md`). Навички вже кажуть «якщо підключено» — без нього нічого не ламається.
