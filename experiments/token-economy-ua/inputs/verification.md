> **Копія зі штампом.** Джерело: приватний репозиторій власника, гілка `project/token-economy-ua` @ `b9aa708`, файл `work/verification.md`, скопійовано 2026-12-26 (рішення власника: P3 — в ai-lab, у джерело не пишемо). sha256 оригіналу: `1c7e33ea67bbccde23df311e3fd3f880255dfccdaf226f2c06ed2c95d7f78304`. Правимо лише цю копію.

# P2 · Незалежна перевірка дослідження — `research/2026-12-06-deep-research.md`

Оновлено: 2026-12-13 (сесія Claude Code). Метод: 40 тверджень, 5 пакетів по 6–10, кожен пакет — окремий
ізольований виконавець-читач (лише читання й веб, без запису); пакети A, B — дешевший клас, C, D, E — середній.
Диригент читав лише таблиці. Статуси: ✅ збіг · ⚠ частково / інше формулювання · ❌ не підтверджено або суперечить · ❓ не знайдено.

**Підсумок: ✅ 19 · ⚠ 18 · ❌ 2 · ❓ 1 (з 40).** Жодне ключове число не виявилось вигаданим; більшість ⚠ —
звуження умов (де, на чому, за якої умови число справджується). Для матеріалів обов'язково брати
**формулювання з колонки «Примітка»**, а не з дослідження.

Межі перевірки (чесно): цитати отримано через WebFetch-витяг (не побайтно); кілька довгих сторінок
(mcp, hooks, skills) прочитано частково; дати на сторінках документації не відображаються —
«дата» = дата перевірки 2026-12-13. Хук скану входу кілька разів позначав посилання на картинки
(EXFIL_CHANNEL, середня вага) — інструкцій на сторінках не було, нічого не виконувалось.

## Що змінити в дослідженні / матеріалах (головне)
1. **Agent teams ≈7×** — лише «when teammates run in plan mode»; загалом документація каже «significantly more» без числа.
2. **CLAUDE.md ≤200 рядків** — «Aim to keep…», орієнтир, не правило.
3. **«На 5.5 лише /effort»** — хибно: також /model, /config, `MAX_THINKING_TOKENS`.
4. **Haiku 5.5 $0,10/$0,50** — лише для промптів ≤100 000 токенів; понад — $0,50/$2,50.
5. **Tool Search 77K→8,7K** — 77K це весь контекст до роботи; самі описи інструментів ≈72K. −85% вірно.
6. **«2,68× токенів» (arXiv 2606.10209)** — число не з тексту, а поділ 1 480 996 / 553 374; один бенчмарк (50 задач).
7. **«Токени пояснюють 80% варіації якості»** — лише на BrowseComp.
8. **RouteLLM −85/−45/−35%** — числа з блогу LMSYS (01.07.2024), не з анотації arXiv; MT-Bench «понад 85%».
9. **Джерело [5] arXiv 2603.26707** — не доказ context rot (есей, лише цитує інших) → прибрати.
10. **Skills ≈100 токенів / ≈5k** — в офіційній документації цих чисел нема → прибрати або [S].
11. **Цитата «reduces but does not eliminate prompt injection risk»** — стосується очищення секретів при `allowed_non_write_users`, не загальної санітизації → переформулювати.
12. **06.05.2026 «5-год ліміти ×2»** — лише вторинні джерела [C]; +25% тижневих з 14.09 — підтверджено (support, 30.10.2026).
13. **Copilot coding agent** (Mobile, $10, 01.06.2026) — офіційно не підтверджено → [C] або прибрати.

## Таблиця

| ID | Твердження (коротко) | Джерело | Дата | Статус | Рівень · примітка |
|---|---|---|---|---|---|
| A1 | «Token costs scale with context size»; /clear і вибір моделі | https://code.claude.com/docs/en/costs | 2026-12-13 | ✅ | [E] |
| A2 | /usage: частки, поради ≥10%, `f` з v2.1.305, /insights до 200 сесій | …/docs/en/costs | 2026-12-13 | ✅ | [E]; `f` виконує лише частину порад |
| A3 | CLI «still more context-efficient than MCP servers» | …/docs/en/costs | 2026-12-13 | ✅ | [E] дослівно; причина — «don't add any per-tool listing» |
| A4 | Agent teams ≈7× | …/docs/en/costs | 2026-12-13 | ⚠ | [E] лише в plan mode |
| A5 | «/clear costs nothing»; /compact дорогий | …/docs/en/costs | 2026-12-13 | ✅ | [E] |
| A6 | CLAUDE.md ≤200 рядків; «49k tokens per request» | …/docs/en/costs | 2026-12-13 | ⚠ | [E] «Aim», не правило; приклад 49k є |
| A7 | Tool Search увімкнено за замовчуванням | https://code.claude.com/docs/en/mcp | 2026-12-13 | ✅ | [E] |
| A8 | Хуки: десятки тисяч → сотні токенів; хвіст 100 рядків | …/docs/en/costs | 2026-12-13 | ✅ | [E] приклад для npm test/pytest/go test |
| A9 | Суб-агент повертає лише підсумок; thinking = output; на 5.5 лише /effort | …/sub-agents, …/costs | 2026-12-13 | ⚠ | [E] перші дві частини; «лише /effort» хибно |
| A10 | Plan mode «prevents expensive re-work»; /usage «on this machine» | …/docs/en/costs | 2026-12-13 | ✅ | [E] |
| B1 | Кеш: запис 1,25×/2×, читання 0,1×; Opus/Sonnet 5.5 — 0,05× | https://platform.claude.com/docs/en/about-claude/pricing | 2026-12-13 | ✅ | [E]; Fable 5.2 — 0,025× |
| B2 | Ціни Haiku/Sonnet/Opus 5.5, Fable 5.2 | …/pricing | 2026-12-13 | ⚠ | [E]; Haiku — лише до 100k токенів промпту |
| B3 | Токенізатор 4.7+ ≈30% більше токенів | …/pricing | 2026-12-13 | ✅ | [E] |
| B4 | Batch API — знижка, поєднується з кешем | …/pricing | 2026-12-13 | ✅ | [E] −50% на вхід і вихід |
| B5 | Context editing −84%; +39% / +29% якості | https://claude.com/blog/context-management | 2025-09-29 | ✅ | [E] 84% — тест 100 ходів веб-пошуку |
| B6 | Tool Search ~77K→~8,7K (−85%) | https://www.anthropic.com/engineering/advanced-tool-use | 2025-11-24 | ⚠ | [E]; 77K — весь контекст, описи ≈72K |
| B7 | Симуляція кешу: $1,00 / $0,17 / $1,25 | розрахунок за …/pricing | 2026-12-13 | ✅ | [E] арифметика збігається |
| C1 | «Less Context, Better Agents»: 2,68× токенів, менше задач | https://arxiv.org/abs/2606.10209 | 2026-06-08 | ⚠ | [E] 1 480 996 vs 553 374 ток.; 71,0% vs 91,6%; один бенчмарк |
| C2 | Chroma Context Rot: 18 моделей | https://www.trychroma.com/research/context-rot | 2025-07-14 | ✅ | [E] |
| C3 | Lost in the Middle: >20%, нижче closed-book 56,1% | https://arxiv.org/abs/2307.03172 | 2023 / TACL 2024 | ✅ | [E] нижче closed-book — при 20–30 документах |
| C4 | Multi-agent: +90,2%, ≈15×, 80% варіації | https://www.anthropic.com/engineering/multi-agent-research-system | 2025-06-13 | ⚠ | [E]; 80% — лише BrowseComp |
| C5 | RouteLLM −85/−45/−35% | https://lmsys.org/blog/2024-07-01-routellm/ | 2024-07-01 | ⚠ | [E] у блозі, не в анотації arXiv; «понад 85%» |
| C6 | FrugalGPT до 98% | https://arxiv.org/abs/2305.05176 | 2023-05-09 | ✅ | [E] оцінка авторів |
| C7 | Монітори на довгих транскриптах пропускають у 2–30× більше | https://arxiv.org/abs/2605.12366 | 2026-05-12 | ✅ | [C] препринт; після ~800K токенів |
| C8 | arXiv 2603.26707 як доказ context rot | https://arxiv.org/abs/2603.26707 | 2026-03-17 | ❌ | есей, лише цитує інших — прибрати |
| D1 | Pro: 5-год і тижневий ліміти спільні; хмара ділить | https://support.claude.com/en/articles/11145838 | 2026-12-13 | ⚠ | [E] спільність; про хмару там нема [C] |
| D2 | Wrap-up allowance раз на тиждень (Pro) | там само | 2026-12-13 | ✅ | [E] розгортається поступово |
| D3 | Max 5×; Ultra 10× без 5-год вікна | там само | 2026-12-13 | ⚠ | [E] Ultra без 5-год вікна; множники [C] |
| D4 | 06.05 5-год ×2; 14.09 тижневі +25% | https://support.claude.com/en/articles/15910845 | 2026-10-30 | ⚠ | [E] +25%; ×2 — лише вторинні [C] |
| D5 | Fable на Pro лише за usage credits | support.claude.com/…/15424964 | 2026-12-13 | ⚠ | [C] з пошукового підсумку, сторінку не відкрито |
| D6 | Skills ≈100 токенів метаданих, тіло ≈5k | https://code.claude.com/docs/en/skills | 2026-12-13 | ❌ | чисел нема; є лише «loads when invoked» |
| D7 | AGENTS.md → AAIF 09.12.2025, >60 000; читається без CLAUDE.md | linuxfoundation.org press + …/docs/en/memory | 2025-12-09 | ⚠ | [E]; «рекомендовано @AGENTS.md» — імпорт є, слова «рекомендовано» нема |
| D8 | Invariant Labs: issue + GitHub MCP → витік | https://invariantlabs.ai/blog/mcp-github-vulnerability | 2025-05-26 | ✅ | [E] |
| D9 | claude-code-action: лише write; «reduces but does not eliminate…» | …/claude-code-action/main/docs/security.md | 2026-12-13 | ⚠ | [E] write ✅; цитата про інше (секрети в env) |
| E1 | Jules: free 15 задач/24 год, 3 одночасно; AI Pro 100/15; Ultra 300/60 | https://jules.google/docs/usage-limits/ | без дати | ⚠ | [E] числа; «браузер» і «PR із задачі» на сторінці не перевірено [C]; платні плани лише для @gmail.com |
| E2 | Codex: `@codex review` (лише P0/P1); «fix the P1 issue»; від ChatGPT Plus; «Codex Cloud (Legacy)» виводиться | https://learn.chatgpt.com/docs/third-party/github | без дати | ⚠ | [E] лише `@codex review` і «flags only P0 and P1 issues»; решта на сторінці відсутня → [C] |
| E3 | Copilot coding agent: GitHub Mobile; від Copilot Pro $10; з 01.06.2026 AI-кредити; хвилини Actions | https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent | без дати | ❓ | [E] лише: обчислення спільні з Actions, AI-кредити окремо; Mobile, $10, дата — не підтверджено |
| E4 | Gemini CLI Action: `@gemini-cli /review`, free-квота, статус суперечливий | https://github.com/google-github-actions/run-gemini-cli | реліз v0.1.22 | ⚠ | [E] команда й «generous free-of-charge quotas»; проєкт живий, не архівний; `author_association` не знайдено [?] |
| E5 | claude-code-action: `CLAUDE_CODE_OAUTH_TOKEN` через `claude setup-token`, ліміт підписки | https://raw.githubusercontent.com/anthropics/claude-code-action/main/docs/setup.md | без дати | ⚠ | [E] токен і команда (для Pro/Max); що їсть ліміт підписки — прямо не сказано [C] |
| E6 | Claude Code у хмарі зі смартфона; приватне репо — Claude GitHub App | https://code.claude.com/docs/en/claude-code-on-the-web | без дати | ✅ | [E]; уточнення: App **або** `/web-setup` (токен gh) |

## Конфлікт «MCP спершу» vs «CLI спершу» — аргументи обох сторін (для P4, D4)
- **За CLI** [E, …/costs]: CLI «don't add any per-tool listing» — нуль постійного податку на контекст; Claude запускає їх напряму. З Tool Search податок MCP теж падає (−85%, B6), але не до нуля.
- **За MCP** [E, …/mcp]: віддалені HTTP-сервери з OAuth — «tokens are stored securely and refreshed automatically» (не треба класти токени в оболонку); працює там, де нема оболонки (чат claude.ai, телефон).
- **Ризики MCP** [E, …/mcp]: «Verify you trust each server»; сервери, що тягнуть зовнішній вміст, — канал prompt injection (див. D8).
- Аргументу «CLI надійніший» у джерелах не знайдено [C]. Висновок для D4: «CLI спершу для контексту, MCP — де потрібні безпечна автентифікація або нема оболонки» — узгоджується з даними.
