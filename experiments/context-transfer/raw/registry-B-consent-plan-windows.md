# Сирий звіт читача B (consent.md · PLAN.md · WINDOWS.md · user-preferences.md)

Зібрано 2026-12-05 виконавцем лише для читання. Це робочий матеріал етапу 1, ще не зведений і не перевірений диригентом.
Межа покриття, яку назвав сам читач: PLAN.md рядки 1–224 і довгі рядки WINDOWS.md не прочитано повністю.

| id | дата | ідея | джерело | якість | завершення | машинно |
|---|---|---|---|---|---|---|
| B-01 | 2026-07-27 | Іменна датована записана згода, видима в діффі PR, замість гейта без шляху «так» | consent.md:3-15 | так | security/consent.md; security/hooks/pre-tool-use.sh | так — tests/probe-consent-scope.py, tests/mutation-classify.py |
| B-02 | 2026-10-07…16 | Згода називає ЦІЛЬ (правило@owner/repo#N) | consent.md:21-44; PLAN.md:318-328 | так | policy.toml (require_target) | так — probe-consent-scope.py |
| B-03 | 2026-11-28 | Автономна архівація попередниць за умовами A1–A9 | consent.md:52-70 | так | scripts/check-archive-ready.py | частково [C] |
| B-04 | 2026-11-16/21 | Монітор підключає репо лише на читання | consent.md:78-80,91 | так | policy.toml:316 | так — гейт R4 на add_repo з write |
| B-05 | 2026-12-04 | Дозвіл конекторів під завдання: тиждень попереджень, потім enforce окремою згодою | consent.md:214 | частково | policy.toml `[mcp.scope] mode="warn"` | частково — лише попередження |
| B-06 | 2026-12-04 | Постійне правило «коміт, пуш і PR» | consent.md:215 | ні — не в «Постійних правилах», не в CLAUDE.md | нема | ні |
| B-07 | різні | Разові згоди на злиття конкретних PR після зеленого CI | consent.md:78-216 | так | consent.md; scripts/merge-prep.sh | так — гейт ключує на ціль |
| B-08 | 2026-11-03/05 | Умовні згоди: перевіряти ділом навіть після згоди | consent.md:106,160,178 | так | CLAUDE.md §5 | ні |
| B-09 | 2026-11-20 | W-34: дозвіл на одну небезпечну команду не діє на інші | consent.md:88 | так | policy.toml | так — probe-consent-scope.py |
| B-10 | 2026-11-20 | W-37: gitleaks на весь діапазон зі злиттями | consent.md:89 | так | .github/workflows/security.yml | так — CI |
| B-11 | 2026-11-08 | Будь-який пуш у main = R4 (W-43) | consent.md:96 | так | policy.toml:211 | так — tests/probe-git-push.py |
| B-12 | 2026-10-16/18 | Делегування рішень після критичного аналізу; secrets on_read, github-api-write, ssh | consent.md:132 | так | policy.toml:225 | так — mutation-classify.py |
| B-13 | 2026-10-18/20 | F-25/F-26: запис у читальних командах і видалення гілки = R4 | consent.md:124,126 | так | policy.toml:57,190 | так — mutation-classify.py |
| B-14 | 2026-10-23 | Видалити 16 злитих гілок (разово) | consent.md:123 | так, виконано | — | разово |
| B-15 | 2026-11-05/16 | Постійні дозволи: add_repo, хуки UserPromptSubmit/PreCompact | consent.md:91,181,190,191 | так | .claude/settings.json | частково |
| B-16 | 2026-09-27/28 | Скан-тріаж зовнішнього входу, не блокує | consent.md:144; PLAN.md:276-282 | так | automations/input-scan/ | так — хук |
| B-17 | 2026-09-27 | Незворотність рішень: reversible/costly/one-way | PLAN.md:310-317 | так | scripts/check-reversibility.py | так |
| B-18 | 2026-09-27 | Тег доказовості [?] з «бракує: …» | PLAN.md:291-308 | так | scripts/check-abstentions.py | так |
| B-19 | 2026-09-27 | Реєстр боргу WINDOWS; --strict — рішення власника | PLAN.md:340-357 | так | scripts/check-windows.py | частково — --strict вимкнено свідомо |
| B-20 | 2026-09-30 | Декларативні гейти (W-9) | consent.md:141-142 | так | scripts/run-gates.py | так |
| B-21 | 2026-09-30 | Розширення прав навички — лише за згодою | consent.md:46-48 | так | scripts/check-skill-surface.py | так — tests/mutation-surface.py |
| B-22 | 2026-09-28 | Резервний контур (черга, повтори, другий провайдер, локальна модель) | PLAN.md:241-268 | так | projects/mobile-agent | так — tests/mutation-mobile-agent.py |
| B-23 | 2026-09-28 | Ліцензія MIT скрізь | PLAN.md:20,487 | так | LICENSE | так — verify-marketplace.py |
| B-24 | 2026-07-13 | М'який governance + CI замість branch protection | PLAN.md:70,501 | частково — W-4 open | CI | частково |
| B-25 | 2026-07-27 | W-5: не блокувати правки гейта | WINDOWS.md:62 | так — waived | — | свідомо ні |
| B-26 | 2026-10-18 | W-30: створення гілки лишається R0 | WINDOWS.md:66 | так — waived | — | свідомо ні |
| B-27 | 2026-10-09 | Дзеркальна лінза входу | PLAN.md:410-413 | так | CLAUDE.md §6 | ні |
| B-28 | 2026-10-09 | Union-злиття для learnings.md; consent.md — без union | PLAN.md:415-419 | так | .gitattributes; scripts/check-union-journal.py | так |
| B-29 | 2026-10-23 | «Вивірений розвиток» (абляція, пре-реєстрація) | PLAN.md:439-482 | частково — Ф0 триває | experiments/verified-development/ | частково |
| B-30 | 2026-10-23 | Цілісність запиту | PLAN.md:452-455 | частково | input-integrity-pilot.md | ні |
| B-31 | 2026-10-24 | «Цеглина», «обмеження — не стіна», дерево дій | PLAN.md:460-466 | так | CLAUDE.md | ні |
| B-32 | 2026-11-03/29 | Підсумок звичайною мовою + порадник | CLAUDE.md §12-13 | так | CLAUDE.md | ні — названий ризик |
| B-33 | 2026-11-05 | Звірка персональних уподобань claude.ai з репо | user-preferences.md | частково | docs/user-preferences.md | ні |
| B-34 | 2026-10-17 | Скіли акаунта старші за канон — оновлює власник | WINDOWS.md:54 | ні — дія власника | scripts/check-account-skills.py | частково — лише детектор |
| B-35 | 2026-11-28 | W-11, W-14, W-15, W-32 чекають рішення власника | WINDOWS.md:38,40,41,68 | ні — open | — | ні |
| B-36 | 2026-11-05 | W-46: пакет локальної копії збирається вручну | WINDOWS.md:74 | частково | scripts/local-continuity-pack.py | ні — без автотригера |
| B-37 | 2026-12-04 | Відкрити PR для А1 і А2+А3 | consent.md:213 | виконано (#165, #166) | — | так |

Прогалини, які назвав читач: B-06 (правило «коміт, пуш і PR» не закріплене), B-05 (лише warn), поведінкові директиви без перевірки (B-08, B-27, B-30–B-32), B-29 не доведено, відкриті рішення власника (B-24, B-34, B-35).
