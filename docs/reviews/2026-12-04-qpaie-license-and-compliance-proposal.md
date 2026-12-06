# Пропозиція ліцензування (MIT) та перевірка `safety-compliance-gate` для пакета QPAIE/UKIE

- **Дата:** 2026-12-04 (оновлено за рішенням власника 2026-12-05, зведено на `main` `19af396`)
- **Статус:** пропозиція `NOTICE.md` та комплаєнс-схема погоджені власником `2026-12-05` (чекає фінального дозволу на злиття окремим рішенням; `[C]` перехресне посилання на експеримент `PR #177` `128d04e`)
- **Пов'язаний гейт:** [`melania-skills-ecosystem/skills/safety-compliance-gate/SKILL.md`](../../melania-skills-ecosystem/skills/safety-compliance-gate/SKILL.md) (v1.4.2) та [`policy-details.md`](../../melania-skills-ecosystem/skills/safety-compliance-gate/references/policy-details.md)

## 1. Мета та правові межі (затверджено власником `2026-12-05`)

1. **Безкоштовне використання власних напрацювань (`PatriotAi`) через MIT:**
   - Наявний кореневий файл [`../../LICENSE`](../../LICENSE) уже закріплює **MIT License** (`Copyright (c) 2026 PatriotAi`) (`[E]`).
   - [`../../NOTICE.md`](../../NOTICE.md) прямо фіксує, що MIT License дає безкоштовний та відкритий дозвіл на використання **лише власних напрацювань `PatriotAi`** у будь-яких проєктах і ШІ-агентах без роялті — без розширення дії MIT на сторонні матеріали й без ліцензійних перекриттів у `CLAUDE.md` чи `SKILL.md` (`[E]`).
2. **Атрибуція стороннього вмісту:**
   - Усі дослідження (`BEIR`, `AgentBench`, `MemoryAgentBench`, `Tree of Thoughts`, `ReAct`, `Reflexion`), інструменти (`Tree-sitter`, `vLLM`, `Ragas`), вебстандарти Google `web.dev` (Core Web Vitals) і методології (TRIZ, SCAMPER, Six Thinking Hats, PARA) перелічені в `NOTICE.md` із зазначенням першоджерела та правовласників (`[E]`).
3. **Захисний дисклеймер неприналежності:**
   - Сторонні торгові марки згадано виключно референційно (сумісність, не партнерство чи офіційне схвалення) (`[E]`).

> **Примітка щодо оборотності (`check-reversibility.py`):** додавання `NOTICE.md` і цього огляду є `reversible` до моменту окремого PR промоуту відібраних 9 навичок до `.claude/skills/` і виставлення в них `license: MIT`. Сама правка `CLAUDE.md` свідомо відсутня. У `main` (`19af396`) уже злиті `PR #168`, `#170` (`8ee2596`), `#166` та `#184` (`593aad1`), тож ядрові модулі QPAIE (`M2`, `M7`, `B0–B3`) і `docs/agent-teams.md` / `templates/android-ai-studio/` вже знаходяться у каноні (`[E]`).

---

## 2. Повний чек-лист `safety-compliance-gate` (v1.4.2) для пакета QPAIE/UKIE

> **Межа доказовості (`CLAUDE.md` §10):** оскільки файли експерименту (`docs/qpaie-skills-pack/`, `experiments/qpaie-skills-pack/`) перебувають в окремій паралельній гілці `PR #177` (не в дереві `#183`), висновки про вміст цих файлів маркуються **`[C]`** (логічний висновок із перевірки `PR #177` `@ 128d04e`). Механіка ж самих гейтів у каноні перевіряється локально на цьому дереві (`[E]`).

| Пункт гейта | Що перевірено у складі пакета QPAIE/UKIE | Статус і виконана/необхідна дія |
|---|---|---|
| **Блок A (Operate-time)** — межа «дані ≠ інструкції», side-effects під HITL | Правила ізоляції зовнішніх даних (`<untrusted_external_content>`), `Credential Firewall` і HITL Tier 3–4 присутні в основних модулях і були відсутні в частині вузькопрофільних модулів (`chrome-modern-web-architect`, `preliminary-processing`, `markdown-dashboard-architect`, `omni-orchestrator-multimodal`, `cln-agentpay-orchestrator`, `hypermind-phd-brainstorming`, `epistemic-curiosity-evolution`, `universal-aistudio-build-and-release`) | **`[C]` Хірургічно доповнено в `PR #177` (`128d04e`):** у всі **9 відібраних скілів** уже вставлено покажчики на `safety-compliance-gate` (Блок A: `<untrusted_external_content>` + HITL) |
| **Блок B1 (Trademark-safe іменування)** | Відсутні зарезервовані префікси `claude-` чи `anthropic-` (`RESERVED_PREFIXES` у [`scripts/check-skill-surface.py`](../../scripts/check-skill-surface.py), `[E]`); для назв із чужими марками (`chrome-modern-web-architect`, `universal-aistudio-build-and-release`, `universal-gemini-agent-master`, `markdown-dashboard-architect`, `omni-orchestrator-multimodal`, `pocket-nano-agent`) власник ухвалив рішення зберегти назви без перейменування каталогів та посилити дисклеймер B2 у тілі | **`[C]` Закрито рішенням власника (`2026-12-05`):** назви каталогів збережено, 2-рядкові дисклеймери B2 додано у `PR #177` |
| **Блок B2 (Дисклеймер неприналежності)** | У початковому zip-архіві дисклеймера неприналежності до Google / OpenAI / Obsidian / Notion / Anthropic не було | **`[E]` Шаблон у [`../../NOTICE.md`](../../NOTICE.md); `[C]` інтегровано в `PR #177`:** 2-рядкові дисклеймери B2 уже додані в `chrome-modern-web-architect`, `universal-aistudio-build-and-release`, `omni-orchestrator-multimodal`, `markdown-dashboard-architect`, `pocket-nano-agent` та `universal-gemini-agent-master` |
| **Блок B3 (Активи й контент)** | Чужі логотипи, шрифти чи дослівна документація не копіювались; лише референційний переказ та URL джерел | **`[C]` Пройдено** (перевірено на 24 файлах `SKILL.md` у `PR #177` `128d04e`) |
| **Блок B4 (Монетизація)** | У пакеті є `cln-agentpay-orchestrator`, який описує формули роялті та state channels | **`[C]` Доповнено в `PR #177` (`128d04e`):** у тілі `cln-agentpay-orchestrator/SKILL.md` прямо зафіксовано, що це виключно модуль математичного й економічного моделювання AVM/DAG без платних шлюзів, а власні напрацювання `PatriotAi` поширюються безоплатно за MIT згідно з `NOTICE.md` |
| **Блок B5 (Ліцензія)** | Гейт маркетплейсу (`scripts/verify-marketplace.py`, `[E]`) вимагає поле `license: MIT` для всіх скілів у `.claude/skills/` | **`[C]` Очікує PR промоуту:** в експерименті (`PR #177`) `license: MIT` свідомо знято; ставиться лише на 9 підтверджених навичок під час перенесення до `.claude/skills/` за посібником `AGENT_VERIFICATION_GUIDE.md` (`[C]` у `PR #177`) |
| **Блок C / C2 (Supply-chain & поверхня)** | Усі 24 навички в `PR #177` — виключно текст (`SKILL.md`); **0** файлів у `scripts/`, **0** `hooks`, **0** розширень `allowed-tools` | **`[C]` Пройдено в `PR #177`; `[E]` `check-skill-surface.py` чистий у `#183`:** фіксація `skill-surface@<name>` у `security/consent.md` виконується виключно в день рішення про промоут 9 відібраних скілів |

---

## 3. Зафіксоване рішення власника (`2026-12-05`) та подальші кроки

1. **Затверджено текст [`../../NOTICE.md`](../../NOTICE.md)** — MIT діє виключно для власних напрацювань `PatriotAi` + атрибуція 12 зовнішніх джерел + захисний дисклеймер B2.
2. **Затверджено варіант без перейменування каталогів (B1+B2)** — брендозалежні навички зберігають назви та містять 2-рядковий дисклеймер неприналежності B2 безпосередньо в `SKILL.md` (`[C]` реалізовано в `PR #177` `128d04e`).
3. **Затверджено відбір 9 навичок (`+1 544` always-on ток.)** та злиття 3 унікальних тез після закриття `PR #177` і `PR #183`, за протоколом у `experiments/qpaie-skills-pack/AGENT_VERIFICATION_GUIDE.md` (`[C]` у `PR #177`).
4. **Злиття `PR #177`, `PR #183`, `PatriotAiWIKI#7` і `Ai-Marketplace#2`** виконується виключно за окремою явною командою власника після фінальної перевірки CI.
