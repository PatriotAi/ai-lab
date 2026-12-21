---
name: webapp-testing
description: "Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI behavior, capturing browser screenshots, and viewing browser logs. Use this skill when testing web applications, running browser automation, debugging frontend UI, or capturing screenshots of local apps. Також використовуй, коли користувач хоче: протестувати веб-застосунок, налаштувати Playwright-автоматизацію браузера, перевірити UI / доступність / мобільні вьюпорти, зробити visual regression чи скриншоти локального застосунку. Також: перевірка перед здачею на смартфоні й комп'ютері, приватний і робочий простори не змішуються, підтвердження дій, що змінюють дані, публічна версія без приватних даних. НЕ використовувати для не-браузерних юніт-тестів чи бекенд-логіки без UI, ані для спільного інтерактивного веб-серфінгу з агентом (collaborative-browser), рев'ю коду без запуску, правки коду (surgical-code-refactoring), вердикту здачі (pre-delivery-gate)."
license: MIT
metadata:
  version: 1.8.2
  author: Melania (Master Administrator)
  category: testing
  created: 2026-06-02
  last_updated: 2026-12-20
---

# Web Application Testing — v1.8.2
> Пояснення — українською за замовчуванням (українською-перша); код, селектори та команди лишаються англійською. Перемикання мови лише слідом за користувачем.


## 🛡️ Протокол Збереження Перед Оновленням (ОБОВ'ЯЗКОВО)
Обов'язковий перед БУДЬ-ЯКОЮ зміною цього скіла. **Канонічне джерело (не дублювати тут):** `melania` — секції «🛡️ Протокол Збереження Перед Оновленням» + «Update Workflow» + «Core Rule 10 — Re-Read Before Update».

Стисло: re-read диску → порівняти версії (диск новіший → диск база) → integrity-diff → validation-mesh → safety-compliance-gate (перед пакуванням/публікацією) → backup/snapshot → merge-not-replace → bump+CHANGELOG → показати diff і чекати явного схвалення MA (Закон II).

## Critical Facts
- **[C] Інспекція DOM до готовності сторінки дає неповний/помилковий результат.** На динамічних застосунках JS ще не встиг відпрацювати — селектори, зняті одразу після `goto`, не відповідають фінальному стану. Готовність визначай **очікуванням цільового елемента** (`expect(locator).to_be_visible()` / `locator.wait_for()`) або цільової мережевої відповіді, а не «тишею мережі».
- **[C] `networkidle` офіційно позначено DISCOURAGED.** Документація Playwright (`page.goto` → `wait_until`, `page.wait_for_load_state` → `state`, звірено 2026-12-06): «Don't use this method for testing, rely on web assertions to assess readiness instead». Сайти з long-polling, EventSource чи постійним опитуванням/телеметрією стану «0 запитів 500 мс» можуть не досягти ніколи → таймаут (перевірено прогоном 2026-12-06 на сторінці з опитуванням кожні 200 мс). Відкритий WebSocket сам по собі до `networkidle` не зараховується.
- **[C] `scripts/with_server.py` і `examples/` не лежать у цьому скілі локально.** Вони живуть у повному репозиторії `anthropics/skills` — без `web_fetch` цих файлів на диску немає.
- **[C] Playwright має вбудований API-клієнт.** `page.request` дозволяє робити HTTP-запити (GET/POST з auth) без підключення окремої HTTP-бібліотеки.
- **[C] Більшість багів походить від взаємодії двох факторів.** Це емпіричне обґрунтування pairwise-тестування: покриття всіх ПАР значень параметрів ловить переважну частину дефектів дешевше, ніж повний перебір комбінацій.

---

## Обов'язкові перевірки застосунку перед здачею

Застосовуй, коли зміна вебзастосунку готова до здачі власнику. Неперевірене не здається.

1. **Жива перевірка, не читання коду.** Динамічний застосунок — розвідка → дія (дерево нижче). Статична сторінка без динаміки — читай HTML і селектори напряму, без важкого сценарію розвідки; але адаптивність самим HTML не доводиться — легкий рендер `file://` у мобільному й десктопному viewport: скриншот + перевірка горизонтального переповнення (`document.documentElement.scrollWidth > document.documentElement.clientWidth`).
2. **Смартфон і комп'ютер** — окремими сценаріями: без переповнення, ключові дії доступні в обох.
3. **Простори не змішуються.** Є приватний і робочий простори (private/business) — перевіряй обидва наживо, включно з пошуком, списками й файлами; підписам вкладок не вір. Змішування — блокер здачі.
4. **Дії, що змінюють чи видаляють дані, — лише з підтвердженням.** Проходь саме їх, не лише читання; дія без підтвердження — знахідка з місцем і наслідком.
5. **Тестові дані ізольовані.** Лише позначені тестові записи, ніколи реальні: до прогону зафіксуй, що реальне не чіпається; після — прибери все тестове й перевір, що сміття не лишилося; у звіті — що прибрано.
6. **Жодних зовнішніх підключень** (акаунти, сторонні сервіси) без дозволу власника.
7. **Публічна версія:** пошук сенситивних рядків (імена, пошта, приватні шляхи, ключі) **плюс** візуальна перевірка кожного екрана чи слайда — сам пошук рядків чистоти не доводить (текст у зображеннях, підставлене під час рендеру). Приватне в публічному — блокер. Готувати санітизовану версію — не ця навичка: це окрема задача, публікація — через `safety-compliance-gate`.
8. **Тиха помилка — провал.** Збирай console logs і `pageerror` упродовж сценарію; помилка JS при «зеленому» екрані — тест провалено.
9. **Браузер закривається завжди** — у `finally`, навіть після провалу сценарію.
10. **Звіт:** pass/fail по сценаріях + скриншоти-докази; що перевірено, що знайдено, що виправлено; що не перевірено — назване.

**Межі із сусідами — за назвою результату.** Запит, що називає об'єкт веб-інтерфейсу й те, яким він є або що з ним робити («сторінка статична, без динаміки», «перевір на смартфоні й комп'ютері»), — тригер цієї навички: бери її без уточнення. Те саме для запитання про поведінку застосунку («чи всі дії, що міняють дані, питають підтвердження?», «тестові дані можуть потрапити в реальні», «чи не змішуються private і business») — це запит на живу перевірку: тригер «так», не «частково»; уточнюй лише середовище й тестові дані, а не чи брати навичку. Одне уточнення — лише для голого «перевір застосунок/код перед здачею» без названого результату: знахідки по коду, живе тестування чи прийняття роботи?
- рев'ю коду, PR чи дифу без запуску застосунку — не ця навичка (знахідки по коду, не клікання інтерфейсу);
- правка бага мінімальним патчем — `surgical-code-refactoring`; тестування — після неї окремим кроком;
- фінальний вердикт pass/fix/block для не-веб артефакта (презентація, PDF) — `pre-delivery-gate`;
- незалежне прийняття роботи GO/NO-GO — окрема сесія-рецензент (автор не дорівнює рецензенту), не звіт тестування;
- побудова нового шару застосунку й меж просторів — розробка (`ai-dev-workflow`), не тестування готового;
- чиста логіка без UI (напр. функція сортування) — звичайний unit-тест, без браузера й скриншотів.

Послідовні запити («протестуй, а потім дай вердикт / прийми роботу») — спершу ця навичка, потім сусід.

---

## Дерево рішень: вибір підходу

```text
Завдання користувача → Це статичний HTML?
    ├─ Так → Прочитай HTML-файл напряму, щоб визначити селектори
    │         ├─ Успіх → Напиши Playwright-скрипт за селекторами
    │         └─ Не вийшло/неповно → Трактуй як динамічний (нижче)
    │
    └─ Ні (динамічний webapp) → Сервер уже запущений?
        ├─ Ні → Отримай helper (нема локально — web_fetch, див. Нотатку нижче),
        │        тоді виконай: python scripts/with_server.py --help
        │        Далі використай helper + напиши спрощений Playwright-скрипт
        │
        └─ Так → Reconnaissance-then-action (розвідка → дія):
            1. Navigate (`domcontentloaded`) і чекай цільовий елемент
            2. Зроби screenshot або інспектуй DOM
            3. Визнач селектори з відрендереного стану
            4. Виконай дії знайденими селекторами
```

## Приклад: використання with_server.py

Щоб запустити сервер, спершу `--help`, потім helper:

**Один сервер:**
```bash
python scripts/with_server.py --server "npm run dev" --port 5173 -- python your_automation.py
```

**Кілька серверів (напр. backend + frontend):**
```bash
python scripts/with_server.py \
  --server "cd backend && python server.py" --port 3000 \
  --server "cd frontend && npm run dev" --port 5173 \
  -- python your_automation.py
```

Щоб створити скрипт автоматизації, включай лише Playwright-логіку (сервери керуються автоматично):

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)  # Always launch chromium in headless mode
    page = browser.new_page()
    page.goto('http://localhost:5173', wait_until='domcontentloaded')  # Server already running
    page.locator('[data-testid=item]').first.wait_for()  # CRITICAL: wait for the target CONTENT, not the root container or 'networkidle'
    # ... your automation logic
    browser.close()
```

## Патерн Reconnaissance-Then-Action

1. **Інспектуй відрендерений DOM**:
   ```python
   page.screenshot(path='/tmp/inspect.png', full_page=True)
   content = page.content()
   page.locator('button').all()
   ```
2. **Визнач селектори** з результатів інспекції
3. **Виконай дії** знайденими селекторами

## Часта пастка

❌ **Не** інспектуй DOM одразу після `goto` на динамічних застосунках
❌ **Не** спирайся на `networkidle` (DISCOURAGED у Playwright; зависає на сайтах із long-polling/постійним опитуванням) і на сліпі `wait_for_timeout(5000)`
✅ **Чекай** цільовий вміст, а не корінь-контейнер (він видимий ще з loader-ом) (`locator.wait_for()`, `expect(locator).to_be_visible()`) або цільову відповідь (`page.expect_response(...)`)
ℹ️ `networkidle` прийнятний лише як тимчасовий інструмент розвідки на простій локальній сторінці без постійних з'єднань — не в тестах.

## Еко-патерни: трафік, перехоплення, пакетне читання
Перенесено з пакета власника eco-browser (UKIE, вердикт 2026-12-06): лише тези, сумісні з офіційним API Playwright.

1. **Блокуй важкий і сторонній трафік**, якщо тест не перевіряє вигляд (не для visual regression і скриншотів):
   ```python
   from urllib.parse import urlparse
   BLOCK = {"image", "media", "font"}
   TRACKERS = {"www.google-analytics.com", "www.googletagmanager.com"}  # домени, не підрядок URL
   def eco(route):
       host = urlparse(route.request.url).hostname or ""
       if route.request.resource_type in BLOCK or host in TRACKERS:
           return route.abort()
       return route.continue_()
   context.route("**/*", eco)
   ```
2. **Перехоплюй JSON замість парсингу верстки**: якщо SPA тягне дані через REST/GraphQL, бери тіло відповіді:
   ```python
   with page.expect_response(lambda r: "/api/items" in r.url and r.ok) as resp:
       page.goto(url, wait_until="domcontentloaded")
   items = resp.value.json()
   ```
3. **Читай списки одним викликом** `locator.evaluate_all(...)` — один RPC замість десятків на кожне поле картки:
   ```python
   rows = page.locator("[data-testid=row]").evaluate_all(
       "els => els.map(e => ({id: e.dataset.id, title: e.querySelector('h3')?.textContent?.trim()}))")
   ```
4. **Один `Browser` на воркер, окремий `BrowserContext` на задачу**, закриття контексту — у `finally`.

## Найкращі практики

* **Використовуй вбудовані скрипти як чорні скриньки** — `--help` щоб побачити usage, далі виклик напряму
* Використовуй `sync_playwright()` для синхронних скриптів
* Завжди закривай браузер по завершенні
* Описові селектори: `text=`, `role=`, CSS-селектори чи ID
* Додавай доречні очікування: `locator.wait_for()` / `expect(...)`; `page.wait_for_timeout()` — лише для налагодження, не в тестах

## Reference-файли

> ℹ️ **Нотатка:** `scripts/with_server.py` та `examples/` живуть у повному репо [`anthropics/skills/skills/webapp-testing/`](https://github.com/anthropics/skills/tree/main/skills/webapp-testing). Тягни через `web_fetch` за потреби. Скрипти — чорні скриньки: спершу `--help`, код у контекст не читай (економія токенів). `with_server.py` має `--timeout` (секунди на сервер, типово 30) і зупиняє сервери у `finally`.

* **examples/** — приклади частих патернів:
  + `element_discovery.py` — пошук кнопок, лінків та інпутів на сторінці
  + `static_html_automation.py` — використання file:// URL для локального HTML
  + `console_logging.py` — захоплення console-логів під час автоматизації

---

## Visual Regression Testing

```python
# Скриншот базовий (зберегти еталон)
page.screenshot(path="baseline/homepage.png")

# Порівняння (поточний vs еталон)
from PIL import Image, ImageChops
import numpy as np

def compare_screenshots(baseline_path, current_path, threshold=0.01):
    base = Image.open(baseline_path).convert("RGB")
    curr = Image.open(current_path).convert("RGB")
    diff = ImageChops.difference(base, curr)
    pct_diff = np.array(diff).mean() / 255
    return pct_diff < threshold, pct_diff

page.screenshot(path="current/homepage.png")
ok, diff = compare_screenshots("baseline/homepage.png", "current/homepage.png")
print(f"Visual diff: {diff:.2%} — {'PASS' if ok else 'FAIL'}")
```

Еталон зберігається окремо від поточних скриншотів; поріг — явний. **Оновлення еталона — свідоме рішення власника**, не автоматичний перезапис новим виглядом після «червоного» порівняння. Мобільні viewport — окремими еталонами. Еко-блокування трафіку тут не вмикати.

---

## API Testing (через Playwright)

```python
# Playwright має вбудований API client
response = page.request.get("https://api.example.com/users")
assert response.status == 200
data = response.json()
assert len(data) > 0

# POST з auth
response = page.request.post("/api/login",
    data={"email": "test@test.com", "password": "pass"},
    headers={"Content-Type": "application/json"}
)
token = response.json()["token"]
```

---

## Accessibility Testing

```python
# Базова перевірка a11y через axe-playwright
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("http://localhost:3000")
    
    # Перевірка ARIA labels
    buttons = page.locator("button:not([aria-label]):not([aria-labelledby])")
    unlabeled = buttons.count()
    assert unlabeled == 0, f"{unlabeled} кнопок без aria-label"
    
    # Tab order
    page.keyboard.press("Tab")
    focused = page.locator(":focus").get_attribute("data-testid")
    print(f"Перший фокус: {focused}")
```

Автоматична перевірка axe-подібним інструментом не замінює **ручного проходу клавіатурою** (Tab-порядок, видимий фокус, Enter/Escape на модалках) — робиш обидва.

---

## Mobile Viewport Testing

```python
# Тестуй на різних розмірах екрану
VIEWPORTS = [
    {"name": "mobile", "width": 375, "height": 812},    # iPhone 14
    {"name": "tablet", "width": 768, "height": 1024},   # iPad
    {"name": "desktop","width": 1440,"height": 900},    # Full HD
]
for vp in VIEWPORTS:
    page.set_viewport_size({"width": vp["width"], "height": vp["height"]})
    page.goto("http://localhost:3000")
    page.screenshot(path=f"screenshots/{vp['name']}.png")
    # Перевірка що hamburger-меню видно на мобільному
    if vp["width"] < 768:
        assert page.locator("[data-testid=mobile-menu]").is_visible()
```

---

## Pairwise-тести + статичний аналіз
**Pairwise (комбінаторне покриття пар) — мінімум кейсів, максимум покриття:** замість усіх комбінацій
параметрів генеруй мінімальний набір, що покриває всі **пари** значень (більшість багів — від взаємодії двох факторів).
Корисно для форм, фільтрів, матриць конфігів — десятки кейсів замість сотень.

**Статичний аналіз (rule-based) перед/поряд із UI-тестами:** цикл правила —
застосовність → тест-перш (вразливий + безпечний приклади) → правило → валідація.
Лови небезпечні патерни (інʼєкційні sink-и, небезпечне вставляння HTML, відкриті редіректи) до рантайму.

## 📎 Advanced Patterns (v4)

Читай `references/e2e-patterns.md`, КОЛИ потрібні: повні user flows, network mocking, test factories, паралельне виконання, anti-flaky waits, performance.
Вантаж лише на вимогу — не проактивно.

---

## Зміни
- **v1.8.2** (2026-12-20) — Друга хвиля правок за рев'ю PR #235: правило тригера з v1.8.1 поширено на запитання про поведінку застосунку (кейси 8 і 10 давали «частково»): запитання на кшталт «чи всі дії, що міняють дані, питають підтвердження?» — тригер без уточнення, уточнюється лише середовище й тестові дані. Лише уточнення.
- **v1.8.1** (2026-12-20) — Правки за рев'ю PR #235: у перевірці переповнення порівняння з `document.documentElement.clientWidth` (було голе `clientWidth`); правило уточнення голого запиту звужено — запит, що називає об'єкт веб-інтерфейсу й його стан (напр. «сторінка статична»), є тригером без уточнення (регрес сліпого прогону, кейс 9). Лише уточнення, поведінка інакше без змін.
- **v1.8.0** (2026-12-20) — Злиття з редакцією Muza (лише додавання): «Обов'язкові перевірки застосунку перед здачею» (жива перевірка; статична сторінка — без важкої розвідки, але з легкою перевіркою адаптивності; смартфон і комп'ютер; простори private/business; підтвердження дій зі зміною даних; ізоляція й прибирання тестових даних; без зовнішніх підключень; публічна версія — пошук рядків плюс візуальна перевірка; console logs; закриття браузера; звіт) і межі із сусідами за назвою результату; visual regression — оновлення еталона як свідоме рішення; a11y — ручний прохід клавіатурою; опис +тригери й не-тригери (1 001 симв.); +16 evals (кейси 6–21). Звіт — `docs/reviews/2026-12-20-muza-merge-aidev-webapp.md`.
- **v1.7.1** (2026-12-13) — Нотатка: `--help` замість читання коду скриптів; задокументовано `--timeout` (типово 30 с) у `with_server.py` (звірено з `anthropics/skills@c82f95b`). harvest 2026-12-13 (`docs/reviews/2026-12-13-anthropics-skills-harvest.md`)
- **v1.7.0** (2026-12-06) — Тези eco-browser з пакета власника UKIE (згода 2026-12-06, PR #190): `networkidle` більше не рекомендується — офіційно DISCOURAGED (звірено з документацією Playwright), очікування цільового елемента/відповіді замість нього; нова секція «Еко-патерни» (блокування трафіку, перехоплення JSON, `evaluate_all`, контекст на задачу). Lightpanda/SQLite-кеш селекторів не взято ([S], без коду).
- **v1.6.1** (2026-09-28) — Ліцензія скіла уніфікована до **MIT** разом з усією екосистемою (директива власника). Зміна лише метаданих; поведінка й артефакт незмінні.
- **v1.6.0** (2026-07-26) — Секція **Critical Facts**: фактичні твердження скіла винесено окремо й протеговано [C] за Core Rule 14 (claim-evidence). Лише додавання.
- **v1.5.0** (2026-07-19) — Self-Dev Wave 2 (аудит 2026-07-18): Decision Tree більше не вдає локальний `with_server.py` — явний крок web_fetch перед викликом (файл живе в anthropics/skills; Нотатка була, дерево їй суперечило) [#43]; сирітських/мертвих references не виявлено — `e2e-patterns.md` підключений [#15 перевірено]; межа з `collaborative-browser` у описі [#41]; ліцензійний покажчик на корінь екосистеми [#25/#44]; H1 з версією. Лише документація/межі.
- **v1.4.0** (2026-06-26) — Повна UA-локалізація (Task 1): ранню прозу (Decision Tree, with_server, Reconnaissance, Common Pitfall, Best Practices, Reference-файли) перекладено українською; код / селектори / команди лишаються англійською. +власні `evals/` (5, канон-схема). **S-2:** дубль v1.2.0 у changelog консолідовано + впорядковано (вміст збережено). Переклад + додавання; функціонал не змінено.
- **v1.3.1** (2026-06-15) — DRY: «Протокол Збереження» → тонкий міст на канон у `melania` (де-дублювання + усунення 8-варіантного дрейфу). Поведінка незмінна.
- **v1.3.0** (2026-06-10) — Фаза 5: I-11: pairwise (комбінаторне покриття пар) + rule-based статичний аналіз.
- **v1.2.0** (2026-06-02) — `metadata`-блок, директива «українською-перша», власні `evals/` (5); Pre-Update Preservation Protocol; `e2e-patterns` reference (full flows, mocking, factories, performance). _(аудит Кластер 3: P9 + Core Rule 4)_
- **v1.1.0** (2026-06-02) — visual regression, API testing, accessibility checks, mobile viewport testing.
