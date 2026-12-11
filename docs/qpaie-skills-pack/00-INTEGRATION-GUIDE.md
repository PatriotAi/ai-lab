---
name: integration-and-adaptive-routing-guide
version: 2.0.0
description: Покрокова інструкція інтеграції пакета навичок у Gemini Gems, Google AI Studio та локальні агентні середовища з адаптивною матрицею станів і можливостей.
---

# Інструкція інтеграції та адаптивного налаштування екосистеми навичок (v2.0)

Цей документ пояснює, як розгорнути виправлений пакет навичок без колізій тригерів та як налаштувати систему на **автономну, розумну й адаптивну роботу** залежно від середовища, його поточного стану та доступних інструментів.

> **Розміщення в `PatriotAi/ai-lab`:** 4 довідкові матеріали пакета лежать у `docs/qpaie-skills-pack/`, а всі 24 дедупліковані навички — в експерименті [`../../experiments/qpaie-skills-pack/`](../../experiments/qpaie-skills-pack/README.md) до ухвалення рішення власником щодо злиття / включення / відхилення.

---

## 1. Структура пакета (`gemini-skills-pack-v2-fixed.zip`)

Усі 22 базові файли (плюс 2 розширення QPAIE `qpaie-unified-harness` і `master-orchestrator-qpaie` у цьому експерименті, разом 24 навички) перевірені, доповнені номерами версій (`version`), чистим однорядковим/валідним YAML та явними **антитригерами** (`НЕ використовуй для...`), що усуває конфлікти активації:

* **`01-core-recommended/` (10 файлів — готова база для Gemini Gem):**
  Рівно 10 файлів (вкладається у стандартний ліміт Knowledge-файлів Gemini Gem) без перетину головних оркестраторів; **`qpaie-unified-harness`** — опційний 11-й повний довідник харнесу QPAIE v1.1 (у Gem завантажується на заміну одного з 10 файлів, наприклад `universal-gemini-agent-master` або `acv-memory-manager`).
  1. `skills-master-catalog-and-router.md` *(v2.0.0)* — адаптивний маршрутизатор та матриця станів.
  2. `universal-gemini-agent-master.md` *(v4.0.0)* — єдине головне ядро (UKIE v4.0 + SOPHIE + ACV + KDU v2.0).
  3. `pocket-nano-agent.md` *(v4.0.0)* — мобільний / No-Code UI / `CHILD_GUARDIAN`.
  4. `acv-memory-manager.md` *(v1.0.0)* — оптимізація, стиснення та архівація пам'яті.
  5. `epistemic-curiosity-evolution.md` *(v1.0.0)* — дослідження білих плям, нових API та стиків сервісів.
  6. `advanced-code-review.md` *(v1.0.0)* — глибокий аудит коду та безпеки.
  7. `preliminary-processing.md` *(v1.0.0)* — очищення та нормалізація сирих даних/логів.
  8. `chrome-modern-web-architect.md` *(v1.0.0)* — фронтенд, Core Web Vitals (LCP/INP/CLS).
  9. `universal-aistudio-build-and-release.md` *(v2.0.0)* — збірка та реліз AI Studio проєктів.
  10. `markdown-dashboard-architect.md` *(v1.0.0)* — PKM, PARA+, Obsidian/Dataview дашборди.

* **`02-specialized-modules/` (9 файлів — змінні модулі під конкретне середовище):**
  Підключайте замість `universal-gemini-agent-master.md` або точково:
  * `master-orchestrator-qpaie.md` *(v1.1.0)* — для кодингу в IDE/CLI з командами `/swarm`, `/eco`, `/deep`.
  * `universal-master-orchestrator.md` *(v3.0.0)* — для крос-платформної оркестрації (G1–G8).
  * `universal-agent-excellence.md` *(v3.0.0)* — для максимально економного режиму в Gemini Chat.
  * `ai-lab-harness-orchestrator.md` *(v1.0.0)* — для роботи з репозиторієм `PatriotAi/ai-lab`.
  * `nano-agent-core.md` *(v3.5.0)* — легке офлайн-ядро для локальних LLM / CLI.
  * `omni-orchestrator-multimodal.md` *(v1.0.0)* — для аудіо/відео/зображень та ADL.
  * `cln-agentpay-orchestrator.md` *(v3.0.0-PROD)* — для економіки коду (AVM/CLN/AgentPay).
  * `hypermind-phd-brainstorming.md` *(v1.0.0)* — для глибокої ідеації (TRIZ, First Principles).
  * `agent-tree-of-thoughts-acv.md` *(v1.0.0)* — для розгалуженого пошуку рішень (ToT).

* **`03-legacy-archived/` (3 файли — архів):**
  `universal-autonomous-agent-os.md`, `universal-autonomous-agent-core.md`, `universal-autonomous-agent-ukie-v3-2.md`. Позначені статусом `archived-legacy` — не завантажуйте їх у робочий Gem, щоб уникнути дублювання.

---

## 2. Адаптивна маршрутизація за середовищем, станом і можливостями

Щоб система працювала автономно, вона на старті сесії виконує **Capability & State Discovery** і динамічно обирає режим роботи:

| Середовище / Стан системи | Доступні можливості | Які навички активуються автоматично | Поведінка та обмеження |
| :--- | :--- | :--- | :--- |
| **Gemini Gems (Web/Mobile)** | Чат + Knowledge (≤10 файлів), без Bash/FS | `skills-master-catalog-and-router` + `universal-gemini-agent-master` + профільні з `01-core-recommended` | Декларативний режим: без вигадування виконання команд; для зовнішніх дій формує готові команди/артефакти |
| **Google AI Studio** | Контекст до 2M, System Instructions, Live/App build | `universal-aistudio-build-and-release` + `chrome-modern-web-architect` + `omni-orchestrator-multimodal` | Фокус на інтерактивній збірці, мультимодальності та `Credential Firewall` |
| **IDE / CLI / Claude / Cursor** | Bash, Python, Git, локальна ФС, MCP | `master-orchestrator-qpaie` (або `ai-lab-harness-orchestrator`) + `advanced-code-review` | Прогресивне розкриття, patch-first редагування, запуск тестів у subprocess |
| **Мобільний / Голосовий / No-Code** | Короткий екран, голос, швидкі дії | `pocket-nano-agent` | Мінімальний текст, адаптивний UI, активація `CHILD_GUARDIAN` за потреби |
| **Стан: Сирі/брудні дані на вході** | Логи, неструктурований текст, дамп | **Спочатку** `preliminary-processing` $\to$ потім цільова навичка | Очищення, нормалізація та структурування перед основним аналізом |
| **Стан: Контекст > 70% або довгий чат** | Загроза втрати фактів (Context Rot) | **Фоново** `acv-memory-manager` | Стиснення `compress()`, збереження чисел/ID/заперечень, фіксація фактів EPOS $\ge$ L5 |
| **Стан: Висока невизначеність ($S < 0.25$)** | Нові API, суперечливі дані, баг на стику | `epistemic-curiosity-evolution` + KDU `ABSTAIN` | Заборона вгадування; цільовий пошук доказів або запит до користувача |
| **Стан: Ризик Tier 3–4 (незворотна дія)** | Видалення, продакшн-деплой, фінанси | `advanced-code-review` + **HITL Gate** | Обов'язковий прев'ю-план і явне підтвердження користувача перед дією |

---

## 3. Швидкий старт: як завантажити в Gemini

1. Розпакуйте `gemini-skills-pack-v2-fixed.zip`.
2. Відкрийте **Gemini $\to$ Менеджер Gem $\to$ Новий Gem**.
3. У поле **«Інструкції» (Instructions)** скопіюйте розділ *«Готові System Instructions для Gemini Gem»* з файлу `01-core-recommended/skills-master-catalog-and-router.md`.
4. У розділ **«Знання» (Knowledge)** завантажте всі **10 файлів із папки `01-core-recommended/`** (або замініть один з них на `qpaie-unified-harness` чи потрібний модуль із `02-specialized-modules/`, не перевищуючи ліміт у 10 файлів).
5. Натисніть **«Зберегти»**.
