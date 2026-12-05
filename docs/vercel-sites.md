# Реєстр сайтів на Vercel

Шар **лише про Vercel**: які проєкти там живуть, з якою версією Node збираються, який
прод-деплой зараз віддається і що блокує наступний. Сесії не мають прямого зв'язку між
собою, тому стан тримаємо в GitHub, а не в повідомленнях.

**Знімок від 2026-12-05**, звірений конектором Vercel (`get_project`, `list_deployments`,
`list_deployment_events`, `list_deployment_aliases`) і `git ls-remote` + `package.json` у `main`
публічних репо. **Ризик застарівання:** таблицю ніщо не оновлює й не перевіряє автоматично —
перед роботою над сайтом звір свій рядок конектором наново, а після зміни онови дату.

Теги — за `CLAUDE.md` §10: **[E]** перевірено, є вказівник; **[C]** обґрунтовано, машинно не
перевірено; **[S]** гіпотеза.
Стан у самому Vercel (деплої, налаштування, логи) — **[C]** з ID деплою: його видно лише конектором,
а не командою з репозиторію (`AGENTS.md`, правило 1). `[E]` — для того, що відтворює git.

## Що вже робить `main` — тут не дублюємо

| Потреба | Де живе | Що там є |
|---|---|---|
| Стан репозиторіїв, CI, відкриті PR | `automations/repo-monitor/` (щоденний прогін, приватна сторінка) | правила RH01–RH14, CI на гілці за замовчуванням, простій PR |
| Перевірка на кожне заливання | `templates/ci/repo-check.yml` → `.github/workflows/repo-check.yml` у репо сайтів | gitleaks, встановлення, lint/build/test |
| Паралельна незлита робота інших сесій | SessionStart-радар `scripts/check-main-drift.py --inflight` | карта гілок, що чіпають ті самі файли |
| Правила сесії (незворотне, merge-not-replace, зовнішній вхід) | `CLAUDE.md`, «Робочий стандарт щозапиту» | чинні для будь-якої сесії, що підключила ai-lab |

**Чого жоден із них не бачить:** налаштувань і деплоїв самого Vercel. До 2026-11-18 `repo-check`
збирав на `lts/*`, а Vercel — на версії з налаштувань проєкту (20.x), тож зелений CI не довів, що
збереться прод: прод-збірки обох сайтів падали з 2026-11-03 до злиття PR #3 [C: конектор Vercel, `dpl_Ce3JhLAdq3iL4k144a8JCAWs76Cc`,
`dpl_4yyB62JuYqMT4ABEaEdR7KCu2fZg`]. Корінь закрито: шаблон v7 бере Node з `engines.node`, як і Vercel
[E: `templates/ci/repo-check.yml`, крок `node-version-file`]. Стан прод-деплою все одно читає лише конектор.

## Реєстр (знімок 2026-12-05)

| Проєкт Vercel | Репозиторій | Прод-адреса | Node у налаштуваннях | Що віддає прод | Що блокує |
|---|---|---|---|---|---|
| wikisearchgpt | [`PatriotAi/wikisearchgpt`](https://github.com/PatriotAi/wikisearchgpt) (публічний) | https://wikisearchgpt.vercel.app [C: конектор Vercel, `get_project` → домени] | `24.x` [C: конектор Vercel, `get_project`] | збірку `main` = `c7574d9` від **2026-12-05**, READY [C: конектор Vercel, `dpl_3TPUWJeApyBH4ZPWNw2QWmkAJpKn`] | нічого: `engines.node: "24.x"` у `main` [E: `package.json` @ `c7574d9`]; PR #3 злито, перша READY-збірка після нього — `dpl_343NaQtSyyuWVy46FAdkRKHLeZb9` |
| wikigpt | [`PatriotAi/wikigpt`](https://github.com/PatriotAi/wikigpt) (публічний) | https://wikigpt-ebon.vercel.app [C: конектор Vercel, `get_project` → домени] | `24.x` [C: конектор Vercel, `get_project`] | збірку `main` = `391ad9e` від **2026-12-05**, READY [C: конектор Vercel, `dpl_6Kj2AHCbRojMarshT2d5NWrYGcwB`] | нічого: `engines.node: "24.x"` у `main` [E: `package.json` @ `391ad9e`]; PR #3 злито, перша READY-збірка після нього — `dpl_93az1me2EQYf6t6AjwYKRZqetDmT` |
| think-like-gpt | приватний репозиторій | — | — | — | Подробиці приватного проєкту в публічному ai-lab не публікуємо. Сесія цього сайту звіряє його з базовою лінією конектором сама |

Рядок логу упалих збірок 2026-11-03 дослівно: `Node.js Version "20.x" is discontinued and must be
upgraded. Please set Node.js Version to 26.x in your Project Settings to use Node.js 26.`
Як змінювались сайти — `docs/history/apps/` (історія з git кожного репо).

## Спільна базова лінія (мінімум для кожного сайту)

1. `package.json` → `engines.node` задано явно: тоді версію задає репо, а не налаштування
   Vercel. Node 20.x Vercel не збирає [C: лог Vercel вище]; `24.x` збирається [C: прод-збірки обох сайтів вище, конектор Vercel];
   Vercel радить уже `26.x` [C: лог Vercel вище]. Перехід на 26 — окреме рішення [S].
2. Залежності без вразливостей рівня high (`npm audit`). На вразливостях ніщо автоматичне не
   падає: у `templates/ci/repo-check.yml` окремого кроку `npm audit` немає, серед правил
   RH01–RH14 у `scripts/repo-health.py` такого теж немає [E: обидва файли] — перевіряє сесія сайту.
3. `npm run build` проходить; маршрути SPA після `vite preview` віддають 200.
4. SPA з `BrowserRouter` має `vercel.json` з rewrite на `/` (у `main` обох публічних репо файл є
   [E: `c7574d9`, `391ad9e`]).
5. `.gitignore`, `package-lock.json`, `.env.example`; секрети — лише через env.

## Черга дій

| # | Проєкт | Дія | Хто | Стан |
|---|---|---|---|---|
| 1 | wikisearchgpt, wikigpt | Злиття PR #3 і перевірка прод-деплою | — | **виконано** (прод READY, див. реєстр) |
| 2 | think-like-gpt | Звірити з базовою лінією (`engines.node` проти налаштувань проєкту) | сесія think-like-gpt | не підтверджено цим знімком |
| 3 | шаблон CI | CI на версії з `engines.node`, як у Vercel | — | **виконано**: `repo-check` v7, злито в обох репо (PR #6 / #5) |
| 4 | wikisearchgpt, wikigpt | Перехід на Node 26 — коли Vercel оголосить 24.x застарілим [S] | рішення власника | не почато |

## Як сесії працювати із сайтом

1. Підключи `patriotai/ai-lab` додатковим джерелом: тоді діють `CLAUDE.md` і SessionStart-радар.
2. Звір свій рядок реєстру конектором Vercel (`get_project`, `list_deployments`) — це знімок.
3. Після зміни, що стосується Vercel (версія Node, домени, налаштування проєкту, прод-деплой), —
   онови рядок і дату знімка малим docs-PR в ai-lab. Нова знахідка → `docs/learnings.md`.

Стартовий промпт для сесії сайту:

```
Підключи patriotai/ai-lab додатковим джерелом. Прочитай docs/vercel-sites.md і звір
мій рядок конектором Vercel. Виконай мої пункти черги. Нічого не видаляй і не
переписуй; merge не виконуй. Наприкінці онови рядок реєстру й дату знімка.
```
