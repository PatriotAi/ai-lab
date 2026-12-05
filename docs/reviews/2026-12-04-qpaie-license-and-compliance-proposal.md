# Пропозиція ліцензування (MIT) та перевірка `safety-compliance-gate` для пакета QPAIE/UKIE

- **Дата:** 2026-12-04
- **Статус:** пропозиція на рішення власника (окремий PR від експерименту QPAIE)
- **Пов'язаний гейт:** [`melania-skills-ecosystem/skills/safety-compliance-gate/SKILL.md`](../../melania-skills-ecosystem/skills/safety-compliance-gate/SKILL.md) (v1.4.2) та [`policy-details.md`](../../melania-skills-ecosystem/skills/safety-compliance-gate/references/policy-details.md)

## 1. Мета та правові межі (на затвердження власника)

1. **Безкоштовне використання власних напрацювань (`PatriotAi`) через MIT:**
   - Наявний кореневий файл [`../../LICENSE`](../../LICENSE) уже закріплює **MIT License** (`Copyright (c) 2026 PatriotAi`).
   - Пропонований [`../../NOTICE.md`](../../NOTICE.md) прямо фіксує, що MIT License дає безкоштовний та відкритий дозвіл на використання **лише власних напрацювань `PatriotAi`** у будь-яких проєктах і ШІ-агентах без роялті — без розширення дії MIT на сторонні матеріали й без ліцензійних перекриттів у `CLAUDE.md` чи `SKILL.md`.
2. **Атрибуція стороннього вмісту:**
   - Усі дослідження (`BEIR`, `AgentBench`, `MemoryAgentBench`, `Tree of Thoughts`, `ReAct`, `Reflexion`), інструменти (`Tree-sitter`, `vLLM`, `Ragas`), вебстандарти Google `web.dev` (Core Web Vitals) і методології (TRIZ, SCAMPER, Six Thinking Hats, PARA) перелічені в `NOTICE.md` із зазначенням першоджерела та правовласників.
3. **Захисний дисклеймер неприналежності:**
   - Сторонні торгові марки згадано виключно референційно (сумісність, не партнерство чи офіційне схвалення).

> **Примітка щодо оборотності (`check-reversibility.py`):** додавання `NOTICE.md` і цього огляду є `reversible` до моменту ухвалення рішення власником про промоут окремих навичок до `.claude/skills/` і виставлення в них `license: MIT`. Сама правка `CLAUDE.md` свідомо відсутня.

---

## 2. Повний чек-лист `safety-compliance-gate` (v1.4.2) для пакета QPAIE/UKIE

| Пункт гейта | Що перевірено у складі пакета QPAIE/UKIE | Статус і необхідна дія перед промоутом у `.claude/skills/` |
|---|---|---|
| **Блок A (Operate-time)** — межа «дані ≠ інструкції», side-effects під HITL | Правила ізоляції зовнішніх даних (`<untrusted_external_content>`), `Credential Firewall` і HITL Tier 3–4 присутні в основних оркестраторах і модулях взаємодії (`qpaie-unified-harness`, `universal-gemini-agent-master`, `pocket-nano-agent`, `universal-aistudio-build-and-release`), але відсутні у вузькопрофільних модулях (`chrome-modern-web-architect`, `preliminary-processing`, `advanced-code-review`, `master-orchestrator-qpaie`) | **[E] Частково задекларовано:** перед промоутом будь-якого вибраного скіла до `.claude/skills/` (особливо модулів без власної секції безпеки) додати однорядковий покажчик на `safety-compliance-gate` |
| **Блок B1 (Trademark-safe іменування)** | Немає зарезервованих префіксів `claude-` чи `anthropic-` (`RESERVED_PREFIXES` у `scripts/check-skill-surface.py`) | **Потрібне рішення власника для 3 назв із чужими марками:** `chrome-modern-web-architect`, `universal-aistudio-build-and-release`, `universal-gemini-agent-master` (у разі промоуту або перейменувати на описові на кшталт `web-vitals-modern-architect` / `aistudio-build-release-connector`, або поставити дисклеймер B2 виразніше за марку) |
| **Блок B2 (Дисклеймер неприналежності)** | У початковому zip-архіві дисклеймера неприналежності до Google/OpenAI/Obsidian/Anthropic не було | **Виправлено в пропозиції (`NOTICE.md`):** зафіксовано шаблон дисклеймера B2; перед перенесенням будь-якої брендової навички у `.claude/skills/` вставити 2-рядковий дисклеймер у її `SKILL.md` |
| **Блок B3 (Активи й контент)** | Чужі логотипи, шрифти чи дослівна документація не копіювались; лише референційний переказ та URL джерел | **[E] Пройдено** |
| **Блок B4 (Монетизація)** | У пакеті є `cln-agentpay-orchestrator`, який описує формули роялті та state channels | **Потрібне уточнення перед промоутом:** у разі залишення `cln-agentpay-orchestrator` прямо вказати у його тілі, що це модуль економічного моделювання, а власні напрацювання `PatriotAi` поширюються безоплатно за MIT (без платних шлюзів і без суперечності зі сторонніми умовами) |
| **Блок B5 (Ліцензія)** | Гейт маркетплейсу (`scripts/verify-marketplace.py:338`) вимагає поле `license: MIT` для всіх скілів у `.claude/skills/` | **Очікує рішення власника:** в експерименті (PR А) `license: MIT` свідомо знято; ставиться лише на ті навички, які власник підтвердить як власні/дозволені до включення в канон |
| **Блок C / C2 (Supply-chain & поверхня)** | Усі 24 навички — виключно текст (`SKILL.md`); **0** файлів у `scripts/`, **0** `hooks`, **0** розширень `allowed-tools` | **[E] Пройдено**; фіксація `skill-surface@<name>` у `security/consent.md` виконується виключно в день рішення власника на відібраний перелік |

---

## 3. Що потрібно вирішити власнику після перегляду PR (А) і PR (Б)
1. Чи затверджуєте текст [`../../NOTICE.md`](../../NOTICE.md) (MIT лише для власних напрацювань `PatriotAi` + атрибуція зовнішніх джерел + дисклеймер B2).
2. Як чинити з 3 назвами, що містять торгову марку (`chrome-modern-web-architect`, `universal-aistudio-build-and-release`, `universal-gemini-agent-master`), у разі їх промоуту в канон: перейменувати на нейтрально-описові чи залишити назву + вставити в тіло `SKILL.md` дисклеймер B2.
