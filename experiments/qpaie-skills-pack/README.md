# Експеримент: Інтеграція та відбір 24 навичок пакета QPAIE/UKIE

- **Дата:** 2026-12-04
- **Статус:** у роботі (очікує рішення власника щодо відбору перед промоутом у `.claude/skills/`)
- **Гіпотеза:** Якщо просіяти 24 дедупліковані навички пакета `QPAIE/UKIE` (`docs/qpaie-skills-pack/`) крізь таблицю перетинів із наявними 35 навичками `PatriotAi/ai-lab` до перенесення у `.claude/skills/`, ми уникнемо колізій тригерів (`semantic-router`, `rlm-harness`, `ai-core-runtime`) і зменшимо додаткову вагу always-on на сесію на **57–75%** (`+1 003` або `+1 695` токенів замість `+3 935`), не втрачаючи жодної унікальної можливості.
- **Метрика успіху:** 0 конфліктів тригерів із `semantic-router` і `rlm-harness`; підтверджений власником список (`Лишити` / `Злити` / `Відкинути`); точна оцінка додаткових always-on токенів у сесії.

## Дизайн (найменший крок)
- **Довідники (`docs/qpaie-skills-pack/`):** збережено 4 канонічні специфікації пакета (`FULL_PACKAGE_INDEX.md`, `00-INTEGRATION-GUIDE.md`, `QPAIE_README_Human_and_AI.md`, `QPAIE_Universal_AI_Efficiency_Skill_v1.1.md`).
- **Навички-кандидати (`experiments/qpaie-skills-pack/skills/<name>/SKILL.md`):** усі 24 файли розміщено ізольовано в експерименті **без** автоматичного підключення у `.claude/skills/`, **без** нових записів у `security/consent.md` / `SURFACE.json` та **без** зміни ліцензії чи `CLAUDE.md`.
- **Промоут:** лише після явного вибору власника («які саме навички беремо / зливаємо / відкидаємо») і реєстрації вибраних `skill-surface@<name>` у `security/consent.md` датою ухвалення рішення. Перед перенесенням у `.claude/skills/` у `chrome-modern-web-architect` і `universal-aistudio-build-and-release` слід замінити або прибрати згадки відсутніх у `ai-lab` зовнішніх скілів (`frontend-expo-architect`, `eco-browser-automation`, `microservices-docker-devops`).

## Кроки
1. Дедуплікувати 24 навички та звести 4 довідники з архіву в `experiments/qpaie-skills-pack/skills/` та `docs/qpaie-skills-pack/`.
2. Побудувати повну таблицю перетинів усіх 24 навичок із наявними 35 навичками (`melania-skills-ecosystem/` + `.claude/skills/`) і оцінку додаткових токенів always-on на сесію (`UTF-8 байти / 3.6`).
3. Подати PR (А) на перегляд власнику без злиття; ліцензування та атрибуцію стороннього вмісту винести в окремий PR (Б).

## Рішення дизайну і незворотність
- **Ізоляція 24 навичок в `experiments/qpaie-skills-pack/skills/` замість прямого запису в `.claude/skills/`.** незворотність: `reversible` — каталог експерименту не змінює активної поверхні навичок, індексу `skills/README.md`, маркетплейсу чи `CLAUDE.md`; будь-яку навичку можна прибрати або перенести в `.claude/skills/` одним комітом.
- **Збереження вихідного frontmatter без автоматичного приписування ліцензії MIT.** незворотність: `reversible` — остаточні умови використання та атрибуція сторонніх методологій подаються окремим PR (Б) на рішення власника.

---

## Оцінка додаткових токенів на сесію

> **[E] Методика заміру:** розмір у токенах оцінено по реальних файлах на диску (`UTF-8 байти / 3.6`, де `always-on` = `len(name + "\n" + description) / 3.6`): наявні 35 скілів мають сумарно `~11 298` токенів за полями опису та `~13 453` токенів за повним frontmatter, що узгоджується зі значенням `~12 000` токенів у `docs/marketplace.md`. Повний текст `SKILL.md` вантажиться лише за викликом.

| Сценарій підключення | К-сть навичок | Always-on (`name + description`) | Повний YAML frontmatter | Повний текст (при виклику) | Приріст до бази `~11 298` ток. |
|---|---:|---:|---:|---:|---:|
| База `ai-lab` (`main`, 6 бандлів) | 35 | ~11 298 | ~13 453 | — | 0% |
| Усі 24 навички QPAIE без фільтру | +24 | **+3 935** | +4 167 | 49 523 | **+34.8%** |
| **Рекомендовано (10 `Лишити`)** | +10 | **+1 695** | +1 792 | 16 129 | **+15.0%** (економія 56.9% проти 24) |
| **Мінімальне ядро (6 суто нових ніш)** | +6 | **+1 003** | +1 061 | 7 193 | **+8.9%** (економія 74.5% проти 24) |
| Корисні злиття (`6 Злити` в наявні) | +0 окремих | **+0** | +0 | 13 134 (фрагментами) | **+0%** окремих тригерів |
| Відхилені (`8 Відкинути` — дублі/архів) | 0 | **−1 203** (зекономлено) | −1 280 | 20 260 (уникаємо) | 0% |

---

## Повна таблиця перетинів 24 навичок із наявними в `ai-lab` та рішення

| # | Навичка (`experiments/qpaie-skills-pack/skills/`) | Always-on / повна (ток.) | Перетин із наявними навичками `ai-lab` та всередині пакета | Що унікальне / корисне | Рекомендоване рішення |
|---:|---|---:|---|---|---|
| 1 | `chrome-modern-web-architect` | 188 / 1 715 | Слабкий (`webapp-testing`, `pwa-to-android-app` тестують/пакують, але не проєктують оптимізацію рендерингу; у `docs/reviews/2026-11-28-agent-skills-map.md` §19 продуктивність була поза скоупом) | Єдина специфікація Core Web Vitals (`LCP`, `INP`, `CLS`), SSR/CSR/SSG/ISR, `fetchpriority` | **Лишити** (нова ніша) |
| 2 | `universal-aistudio-build-and-release` | 179 / 941 | Частковий з `pwa-to-android-app` (Capacitor PWA→APK) та `github-collab` | Нативна збірка саме з Google AI Studio (Kotlin / Jetpack Compose / Web Applet) у APK/ZIP + webhook | **Лишити** (нова платформа) |
| 3 | `markdown-dashboard-architect` | 96 / 1 275 | Немає (найближче `publish` робить лише Canva+Vercel, а не PKM) | Obsidian, PARA+ сховища, Dataview/DQL, DataviewJS, Callouts, Docs-as-Code дашборди | **Лишити** (нова ніша) |
| 4 | `omni-orchestrator-multimodal` | 158 / 980 | Немає прямого (частково `notebooklm-connector` лише для джерел NotebookLM) | Мультимодальний архітектор (аудіо/відео/зображення/PDF), специфікація `ADL v1alpha1`, 2M контекст | **Лишити** (нова ніша) |
| 5 | `cln-agentpay-orchestrator` | 208 / 1 076 | Немає в `ai-lab` (економіка коду/вайб-коду) | Математична модель `AVM`, ентропія `H_AST`, DAG-розподіл роялті та state channels | **Лишити** (унікальна модель; після PR Б) |
| 6 | `preliminary-processing` | 174 / 1 206 | Мінімальний (окремого скіла первинного препроцесингу вхідних сирих логів/текстів немає) | Стандартизоване очищення, дедуплікація та нормалізація сирого входу *до* виклику профільних скілів | **Лишити** (або `Злити` в `rlm-harness` для економії ще 174 ток.) |
| 7 | `qpaie-unified-harness` | 151 / 4 683 | Сильний з `rlm-harness` v0.10.0 (`#166` вже переніс частину QPAIE/QPTE тез), `ai-core-runtime`, `continuation-memory` | Повна формальна специфікація QPAIE v1.1 (`M1–M8`, гейти `G1–G7`, валідація `B0–B3`, профілі A–D) | **Лишити** (як єдиний вхід QPAIE; альтернативно `Злити` в `rlm-harness`) |
| 8 | `hypermind-phd-brainstorming` | 148 / 1 528 | Частковий з `knowledge-synthesizer` (інсайти з нотаток) і `ai-dev-workflow` (фаза ідеї) | Структурована 5-фазна генерація ідей із TRIZ, SCAMPER, First Principles, 6 капелюхів Де Боно | **Лишити** (відсутній 1:1 аналог у `ai-lab`) |
| 9 | `pocket-nano-agent` | 199 / 1 666 | Мінімальний з `ai-core-runtime` / `gmi-audit` | Мобільний/голосовий адаптивний No-Code UI (`MicroShellAdaptiveUISchemaV1`), дитячий захист `CHILD_GUARDIAN` | **Лишити** (мобільний/дитячий профіль; якщо не потрібен — `Відкинути`) |
| 10 | `epistemic-curiosity-evolution` | 194 / 1 059 | Сильний з `source-research-harvest` + `skill-ecosystem-auditor` + `validation-mesh` | Компактний горизонтальний протокол аудиту невідомих SDK/стиків сервісів для безскриптових середовищ | **Лишити** (або `Злити` прийом «аудит стиків» у `source-research-harvest`) |
| 11 | `skills-master-catalog-and-router` | 159 / 5 124 | **Прямий конфлікт** із `semantic-router` (єдиний вхід) та `skills/README.md` + `MELANIA-BOOTSTRAP.md` | Таблиця `Capability & State Discovery` та шаблон System Instructions для Gemini Gem | **Злити** (шаблон для Gemini лишити в `docs/qpaie-skills-pack/`, без другого вхідного роутера в `.claude/skills/`) |
| 12 | `advanced-code-review` | 133 / 1 241 | Сильний з `validation-mesh`, `surgical-code-refactoring`, `pre-delivery-gate` (в `agent-skills-map.md` §16 вже ✅) | Сконцентрований чеклист рев'ю PR (OWASP, N+1, типова безпека) | **Злити** (чеклист у `validation-mesh` або `surgical-code-refactoring`) |
| 13 | `acv-memory-manager` | 134 / 689 | **Прямий перетин** із `continuation-memory` v1.16.0 (стиснення без втрат, `AUTO-STATE`, архівація) | Формальні оператори 4–7 рівнів ACV (`lock`, `compress`, `archive`, `promote`) та STENO-заголовок | **Злити** (оператори ACV у `continuation-memory` / `references/`) |
| 14 | `agent-tree-of-thoughts-acv` | 143 / 1 121 | Сильний з `rlm-harness` (Plan-Execute-Verify) і `workflow-orchestration` | Чіткий алгоритм розгалуження `Trunk → Branches → Leaves` з відсіюванням слабких гілок | **Злити** (рецепт Tree of Thoughts у `rlm-harness` або `hypermind-phd-brainstorming`) |
| 15 | `ai-lab-harness-orchestrator` | 216 / 1 095 | **Прямий дубль** `ai-core-runtime`, `rlm-harness`, `source-research-harvest`, `skill-ecosystem-auditor` (та локального конектора середовища `patriotai-harness`) | Концепція `Fallback Ladder / Clean-Room Adaptation` для закритих зовнішніх аналогів | **Злити** (`Fallback Ladder` додати в `source-research-harvest` або `rlm-harness`) |
| 16 | `universal-gemini-agent-master` | 252 / 3 864 | Сильний з `ai-core-runtime`, `rlm-harness`, `validation-mesh`, `continuation-memory` | Профіль `UKIE v4.0 + SOPHIE + KDU v2.0`, налаштований під Gemini Gem Knowledge | **Злити** (лишити в `docs/qpaie-skills-pack/` як довідник для Gemini Gem, не вмикати в `.claude/skills/`) |
| 17 | `master-orchestrator-qpaie` | 143 / 2 724 | Внутрішній дубль №7 (`qpaie-unified-harness`) + прямий перетин із `rlm-harness` і `workflow-orchestration` | Короткі шорткати `/eco`, `/deep`, `/swarm` | **Відкинути** (перекрито `qpaie-unified-harness` і `rlm-harness`) |
| 18 | `universal-master-orchestrator` | 153 / 4 738 | Внутрішній дубль №16 (`universal-gemini-agent-master`) + `ai-core-runtime` + `rlm-harness` | Концепт HTN-планування і гейтів G1–G8 (вже є в QPAIE і `rlm-harness`) | **Відкинути** (дубль + 4 738 ток. обсягу) |
| 19 | `universal-agent-excellence` | 176 / 1 305 | Спрощений внутрішній дубль №16 (`universal-gemini-agent-master` UAX v3.0) + `pre-delivery-gate` | Полегшений опис циклу Observe→Orient→Act під Gemini Chat | **Відкинути** (дубль) |
| 20 | `nano-agent-core` | 246 / 1 834 | Внутрішній дубль №16 (UKIE v3.5 vs v4.0) та №9 (`pocket-nano-agent`) | — (усе входить у №16 і №9) | **Відкинути** (дубль, 246 ток. always-on) |
| 21 | `universal-autonomous-agent-master` | 41 / 2 611 | Проміжна версія v4.2.0, що дублює №16, №18, `ai-core-runtime` | Невеликий always-on опис, але застарілий повний текст усередині | **Відкинути** (перекрито новішими версіями) |
| 22 | `universal-autonomous-agent-core` | 146 / 1 887 | Внутрішній архівний дубль (`АРХІВНА ВЕРСІЯ` у `description`); дублює `ai-core-runtime` | — (історична довідка UAAC-V1) | **Відкинути** (архів) |
| 23 | `universal-autonomous-agent-os` | 172 / 3 142 | Внутрішній архівний дубль (`АРХІВНА ВЕРСІЯ`); CUA перекрито `collaborative-browser` / `webapp-testing` | — (історична специфікація Agent OS) | **Відкинути** (архів) |
| 24 | `universal-autonomous-agent-ukie-v3-2` | 126 / 2 019 | Внутрішній архівний дубль (`АРХІВНА ВЕРСІЯ`); перекрито UKIE v4.0 (№16) | — (історичний протокол UKIE v3.2) | **Відкинути** (архів) |

## Результат
- Станом на 2026-12-04 пакет розміщено в `experiments/qpaie-skills-pack/` і `docs/qpaie-skills-pack/`, усі дублі зафіксовані, бюджет токенів виміряно, перевірки PR (А) пройдено без порушення поверхні канону.
- Подальший промоут вибраних навичок у `.claude/skills/` та реєстрація `skill-surface@<name>` у `security/consent.md` відбудуться **лише після рішення власника** з датою ухвалення рішення.

## Рішення
- [ ] Лишити (перенести відібрані власником навички в `.claude/skills/` + `skills/README.md` + `security/consent.md`)
- [ ] Прибрати (лишити лише довідники та корисні тези через PR-злиття в наявні навички)

## Висновок → docs/learnings.md
Буде зафіксовано після остаточного рішення власника щодо переліку відібраних навичок.
