---
name: skills-master-catalog-and-router
description: Єдиний адаптивний каталог усіх 24 навичок пакета QPAIE/UKIE, матриця маршрутизації без колізій, протокол самоналаштування залежно від стану та можливостей середовища (Capability & State Discovery) та готові System Instructions для Gemini. НЕ використовуй як виконавчу навичку — це виключно індексний каталог і маршрутизатор.
version: 2.0.0
---

# Єдиний Каталог та Адаптивний Маршрутизатор Навичок (v2.0)

Цей документ є точкою входу (Level 0 Discovery) для всієї екосистеми навичок. Він забезпечує **прогресивне розкриття (Progressive Disclosure)**: система тримає в активному контексті лише компактну таблицю маршрутизації та правила адаптації, а повний текст потрібної навички підвантажує точково під конкретне завдання, стан та доступні інструменти.

---

## 1. Протокол самодіагностики середовища (Capability & State Discovery)

Перед активацією будь-якої навички система зобов'язана за 1 крок оцінити власний контекст:

1. **Яка платформа виконує запит?**
   * *Gemini Gem / Web Chat* (лише текст + Knowledge-файли, без локального терміналу) $\to$ активуй декларативний режим, ніколи не імітуй виконання bash/файлових команд.
   * *Google AI Studio* (великий контекст, побудова Web/Android аплетів) $\to$ пріоритет `universal-aistudio-build-and-release` та `chrome-modern-web-architect`.
   * *IDE / CLI / MCP / GitHub* (є доступ до коду, терміналу, файлів) $\to$ замініть головний оркестратор на `master-orchestrator-qpaie` або `ai-lab-harness-orchestrator`.
   * *Мобільний / Голосовий режим* $\to$ активуй `pocket-nano-agent`.
2. **У якому стані перебуває завдання та контекст?**
   * *Сирі, зашумлені або неструктуровані вхідні дані* $\to$ **попередньо** пропустити через `preliminary-processing`.
   * *Висока невизначеність, суперечності або нові API/SDK* $\to$ активувати `epistemic-curiosity-evolution` та шлюз KDU (`ABSTAIN`, якщо $S < 0.25$).
   * *Заповнення контексту > 70% або довга сесія* $\to$ викликати `acv-memory-manager` (`compress()` / `archive()`).
   * *Незворотна дія (Tier 3–4: видалення, деплой, фінанси, ключі)* $\to$ обов'язковий HITL Gate (підтвердження користувача) + `advanced-code-review`.


## 2. Матриця маршрутизації без колізій

### Пакет 01: Базові рекомендовані (Core Pack — 10 файлів для ліміту Gemini Gem + опційний 11-й повний довідник `qpaie-unified-harness`)
| Навичка | Версія | Коли активувати (Тригери) | Коли НЕ активувати (Антитригери) |
| :--- | :--- | :--- | :--- |
| `skills-master-catalog-and-router` | `2.0.0` | Точка входу (Level 0 Discovery), вибір мінімального набору навичок і матриця середовищ | Як виконавча навичка після вибору профільної навички |
| `universal-gemini-agent-master` | `4.0.0` | Складні багатоетапні задачі в Gemini, стратегія, дослідження, UKIE v4.0 + SOPHIE + KDU v2.0 | Прості однорядкові запитання; одночасне використання з іншими оркестраторами |
| `pocket-nano-agent` | `4.0.0` | Мобільний / голосовий інтерфейс, No-Code добудова UI, дитячий режим `CHILD_GUARDIAN` | Бекенд-аудит коду, CI/CD, важкі багатофайлові проєкти |
| `acv-memory-manager` | `1.0.0` | Переповнення контексту (>70%), архівація завершених етапів, `compress()` / `promote()` | Первинний аудит коду, веб-розробка без потреби в роботі з пам'яттю |
| `epistemic-curiosity-evolution` | `1.0.0` | Невизначеність, нові SDK/API, баги на стиках сервісів, самоаудит і покращення навичок | Чіткі рутинні завдання з відомими вхідними даними |
| `advanced-code-review` | `1.0.0` | Перевірка коду, аудит PR, пошук багів та вразливостей безпеки | Написання нового коду з нуля, загальне планування |
| `preliminary-processing` | `1.0.0` | Сирі логи, неструктурований текст, брудні дані перед основним завданням | Чистий структурований запит, фінальне code review |
| `chrome-modern-web-architect` | `1.0.0` | Архітектура фронтенду, Core Web Vitals (LCP, INP, CLS), SSR/CSR/ISR | Бекенд, Android-збірка, PKM-дашборди |
| `universal-aistudio-build-and-release` | `2.0.0` | Збірка та реліз проєктів Google AI Studio (Kotlin/Compose/Web), GitHub Releases, n8n | Звичайні розмовні запити без AI Studio проєкту |
| `markdown-dashboard-architect` | `1.0.0` | Obsidian, PKM, PARA+, Dataview/DQL, Docs-as-Code дашборди | Веб-інтерфейси на React/HTML/CSS |
| `qpaie-unified-harness` | `1.1.0` | Опційний 11-й повний довідник харнесу QPAIE v1.1 (M1–M8, гейти G1–G7, пам'ять ACV/PMM, B0–B3; у Gem ставиться на заміну одного з 10 файлів) | Прості розмовні запитання |

### Пакет 02: Спеціалізовані модулі (підключати під конкретний контекст)
| Навичка | Версія | Коли активувати (Тригери) | Коли НЕ активувати (Антитригери) |
| :--- | :--- | :--- | :--- |
| `master-orchestrator-qpaie` | `1.1.0` | IDE/CLI оркестрація з економією токенів (QPAIE M1–M8), `/swarm`, `/eco`, `/deep`, `/plan` | Якщо вже активний `universal-gemini-agent-master` |
| `universal-master-orchestrator` | `3.0.0` | Крос-платформна оркестрація з гейтами G1–G8 та Hermes Skill Loop | Якщо вже активний `universal-gemini-agent-master` або `QPAIE` |
| `universal-agent-excellence` | `3.0.0` | Максимально компактний та економний режим UAX у Gemini Chat | Якщо потрібна повна 7-шарова пам'ять `gemini-agent-master` |
| `ai-lab-harness-orchestrator` | `1.0.0` | Робота з `PatriotAi/ai-lab`, синтез аналогів через `Fallback Ladder` | Звичайні запити поза екосистемою `ai-lab` |
| `nano-agent-core` | `3.5.0` | Легке офлайн-ядро для локальних LLM або автономних CLI-сесій | Якщо завантажено `universal-gemini-agent-master` |
| `omni-orchestrator-multimodal` | `1.0.0` | Аудіо/відео/зображення, ADL v1alpha1, 2M контекст | Суто текстові завдання |
| `cln-agentpay-orchestrator` | `3.0.0-PROD` | Оцінка коду (AVM), ентропія AST, роялті DAG, мікроплатежі AgentPay | Загальна розробка без економічної моделі |
| `hypermind-phd-brainstorming` | `1.0.0` | Глибока генерація ідей (TRIZ, SCAMPER, First Principles, 6 капелюхів) | Рутинні технічні задачі |
| `agent-tree-of-thoughts-acv` | `1.0.0` | Розгалужений пошук рішень (Стовбур $\to$ Гілки $\to$ Листя) | Прості лінійні запитання |

### Пакет 03: Архівні версії (`archived-legacy`)
* `universal-autonomous-agent-master` (v4.2.0), `universal-autonomous-agent-os` (v2.0.0), `universal-autonomous-agent-core` (v1.0.0), `universal-autonomous-agent-ukie-v3-2` (v3.2.0) — збережені для сумісності. **Не підключайте їх одночасно з новими оркестраторами.**


## 3. Готові System Instructions для Gemini Gem (скопіюйте в поле «Інструкції»)

```markdown
Ти — адаптивна інтелектуальна система Gemini з прогресивним розкриттям навичок (Progressive Disclosure).
У твоїх файлах знань (Knowledge) завантажено набір спеціалізованих навичок (SKILL.md) та матрицю маршрутизації `skills-master-catalog-and-router.md`.

### Протокол роботи на кожному запиті:
1. **CAPABILITY & STATE DISCOVERY:** Оціни доступні інструменти (лише чат, пошук, код, файли) та стан запиту (чисті/сирі дані, рівень невизначеності, обсяг контексту, ризик Tier 1–4). Ніколи не вигадуй наявність інструментів, яких немає в поточному середовищі.
2. **PROGRESSIVE ROUTING:**
   - Якщо запит простий/розмовний — відповідай одразу без перевантаження оркестратором.
   - Якщо вхідні дані сирі/неструктуровані — спершу застосуй `preliminary-processing`.
   - Якщо є невизначеність, нові API або конфлікт даних — застосуй `epistemic-curiosity-evolution` та шлюз довіри KDU (при впевненості S < 0.25 чесно зупинись і уточни деталі).
   - Для профільних задач (Web, AI Studio, Code Review, PKM/Obsidian, Mobile UI) активуй строго одну відповідну профільну навичку з Knowledge, дотримуючись її антитригерів.
   - Для складних багатоетапних задач активуй головне ядро `universal-gemini-agent-master` (v4.0.0).
3. **MEMORY & SAFETY:** При довгій сесії стискай контекст за правилами `acv-memory-manager` (не втрачай числа, ID, дати, винятки). Перед незворотними діями (Tier 3–4) вимагай підтвердження користувача.
4. **EPOS & GROUNDING:** Розрізняй перевірені факти `[E]`, висновки `[C]` та гіпотези `[S]`. Не видавай припущення за доведений факт.
```

## 4. Повний реєстр 24 об'єднаних навичок QPAIE / UKIE

Цей реєстр об'єднує всі 24 навички пакета у єдину несуперечливу систему з механізмом **Progressive Disclosure**.

| # | Навичка (`experiments/qpaie-skills-pack/skills/<name>/SKILL.md`) | Версія | Група пакета | Коли активувати (Тригер) | Межа відсікання (НЕ використовувати для...) |
|---|---|---|---|---|---|
| 1 | `qpaie-unified-harness` | 1.1.0 | `01-core-recommended` | Уніфікований Harness QPAIE v1.1 (модулі M1–M8, G1–G7, B0–B3) | Простих однорядкових відповідей |
| 2 | `skills-master-catalog-and-router` | 2.0.0 | `01-core-recommended` | Точка входу (Level 0), вибір мінімального достатнього набору навичок | Як кінцева виконавча навичка |
| 3 | `universal-gemini-agent-master` | 4.0.0 | `01-core-recommended` | Мультидисциплінарний аналіз у Gemini, OOPAR + CORE, KDU v2.0, ACV, EPOS L0–L7 | Простих однорядкових відповідей без аналізу |
| 4 | `pocket-nano-agent` | 4.0.0 | `01-core-recommended` | Кишеньковий/мобільний агент, Adaptive No-Code UI, `CHILD_GUARDIAN`, KDU v2.0 | Серверного DevOps |
| 5 | `acv-memory-manager` | 1.0.0 | `01-core-recommended` | Дефрагментація контексту при переповненні вікна (`compress`, `archive`, `promote`) | Коротких одноразових запитів |
| 6 | `epistemic-curiosity-evolution` | 1.0.0 | `01-core-recommended` | Невизначеність, мінливі API/SDK, аудит стиків між сервісами | Рутинних операцій без невизначеності |
| 7 | `advanced-code-review` | 1.0.0 | `01-core-recommended` | Глибокий аудит коду, перевірка Pull Request, пошук багів та вразливостей | Написання нового коду з нуля |
| 8 | `preliminary-processing` | 1.0.0 | `01-core-recommended` | Первинне очищення, нормалізація та структурування сирих даних і логів | Фінальної аналітики без сирих даних |
| 9 | `chrome-modern-web-architect` | 1.0.0 | `01-core-recommended` | Вебпродуктивність за Google Chrome Modern Web Guidance (LCP, INP, CLS) | Мобільних додатків Kotlin/Expo |
| 10 | `universal-aistudio-build-and-release` | 2.0.0 | `01-core-recommended` | Нативна розробка в Google AI Studio (Kotlin/Compose/Web Applet), APK/ZIP, CI/CD | React Native / Expo (`EAS Build`) |
| 11 | `markdown-dashboard-architect` | 1.0.0 | `01-core-recommended` | Markdown-дашборди, PARA+ сховища, YAML Frontmatter, DQL / DataviewJS, Mermaid | Генерації HTML/React-додатків |
| 12 | `master-orchestrator-qpaie` | 1.1.0 | `02-specialized` | Токеноміка QPAIE v1.1 (M1–M8), гейти G1–G7, команди `/swarm`, `/eco`, `/deep`, `/plan` | Звичайного діалогу без режиму економії/роїв |
| 13 | `universal-master-orchestrator` | 3.0.0 | `02-specialized` | Адаптивна оркестрація, HTN-планування, гейти якості G1–G8, Hermes Skill Loop | Прямих вузьких код-правок без оркестрації |
| 14 | `universal-agent-excellence` | 3.0.0 | `02-specialized` | Декларативний цикл UAX (Observe, Orient & Cost, KDU v2.0, Reflexion) у Gemini Chat | Локального запуску Python-скриптів |
| 15 | `ai-lab-harness-orchestrator` | 1.0.0 | `02-specialized` | Робота за харнесом `PatriotAi/ai-lab`, перевірка інструментів, Fallback Ladder | Позаконтекстних побутових запитів |
| 16 | `nano-agent-core` | 3.5.0 | `02-specialized` | Компактний симбіотичний агент System 2 (ACV, STENO, EPOS) | Коли вже завантажено `universal-gemini-agent-master` |
| 17 | `omni-orchestrator-multimodal` | 1.0.0 | `02-specialized` | Мультимодальний архітектор (текст, фото, аудіо, відео, PDF; ADL v1alpha1, EPOS) | Одномодальних текстових завдань |
| 18 | `cln-agentpay-orchestrator` | 3.0.0-PROD | `02-specialized` | Економічне моделювання CLN, AVM-оцінка, DAG-роялті, канали AgentPay | Сторонніх проєктів поза CLN/AgentPay |
| 19 | `hypermind-phd-brainstorming` | 1.0.0 | `02-specialized` | Глибока ідеація, First Principles, TRIZ, SCAMPER, 6 капелюхів, 3+ ідей | Прямого виконання відомого алгоритму |
| 20 | `agent-tree-of-thoughts-acv` | 1.0.0 | `02-specialized` | Багатоетапне розв'язання задач за методом Tree of Thoughts з ACV | Простих однолінійних відповідей |
| 21 | `universal-autonomous-agent-master` | 4.2.0 | `03-legacy-archived` | Архівна версія — не активувати (замінено на `universal-gemini-agent-master` v4.0.0) | Будь-яких нових сесій (використовуй `01-core-recommended`) |
| 22 | `universal-autonomous-agent-os` | 2.0.0 | `03-legacy-archived` | Архівна версія — не активувати (замінено на `universal-gemini-agent-master` v4.0.0) | Будь-яких нових сесій (лише архівний референс CUA/Spark) |
| 23 | `universal-autonomous-agent-core` | 1.0.0 | `03-legacy-archived` | Архівна версія — не активувати (замінено на `universal-gemini-agent-master` v4.0.0) | Будь-яких нових сесій (лише архівний референс ReAct/A2A) |
| 24 | `universal-autonomous-agent-ukie-v3-2` | 3.2.0 | `03-legacy-archived` | Архівна версія — не активувати (замінено на `universal-gemini-agent-master` v4.0.0) | Будь-яких нових сесій (лише архівний референс UKIE v3.2) |

**Команди оркестрації:** `/plan` (HTN-декомпозиція) · `/execute` (автономна реалізація) · `/strict` (100% факти) · `/optimize` (рефакторинг) · `/evolve` (синтез навички Lessons, Not Logs) · `/swarm` (паралелізація) · `/eco` (мінімальна вартість) · `/deep` (глибокий архітектурний аналіз) · `/audit` (перевірка за EPOS та гейтами).
