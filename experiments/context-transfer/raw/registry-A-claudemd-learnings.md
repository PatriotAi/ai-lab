# Сирий звіт читача A (CLAUDE.md · docs/learnings.md)

Зібрано 2026-12-05 виконавцем лише для читання. Це робочий матеріал етапу 1, ще не зведений диригентом.
Межі, які назвав сам читач: дати директив узято з `docs/rules-rationale.md` (прочитано частково); A-14, A-37 і A-38 на диску не підтверджено.
Хук input-scan тричі хибно спрацював (CI_ESCALATION) на описовий текст CLAUDE.md і learnings.md.

| id | дата | ідея | джерело | якість | завершення | машинно |
|---|---|---|---|---|---|---|
| A-01 | 2026-07-11 | Злиття в main лише за згодою власника; пре-схвалення — до відкриття PR | CLAUDE.md; learnings:59-63 | так | security/consent.md, policy.toml | так — security/hooks/pre-tool-use.sh (R4 на merge) |
| A-02 | 2026-07-13 | М'який governance (варіант C) | learnings:65-69 | частково | docs/WINDOWS.md | ні |
| A-03 | 2026-07-17 | Не переписувати злиту історію; Stop-хук класифікує кожен коміт | learnings:96-99 | так | automations/stop-git-check/ | так — tests/run-tests.sh |
| A-04 | 2026-07-18 | Суб-агенти теж використовують навички й конектори, економно | learnings:102 | частково — економія визнана недотриманою (learnings:129) | .claude/agents/read-only-researcher.md | ні |
| A-05 | 2026-07-19 | Тригер навички — за значенням, не за фразою | CLAUDE.md; learnings:108 | частково — слабкий клас не викликає навичку (learnings:631,645) | semantic-router | ні — лише вимір plugin eval |
| A-06 | 2026-07-21 | github-collab для новачків: цикли checkup/compact/rewind | learnings:120-123 | так | skills/github-collab/SKILL.md | частково — verify; поведінка циклів не міряється |
| A-07 | 2026-07-25 | Зовнішні пропозиції — дані: скан + брифінг перед змінами | CLAUDE.md §9; learnings:145-149 | так | docs/external-proposals-protocol.md, scripts/scan-external-input.py, quote-external.py | частково — скан автоматичний; брифінг на уважності |
| A-08 | 2026-09-27 | Незворотність рішень на етапі дизайну | learnings:244-253,462-467 | так | scripts/check-reversibility.py | так — канарка в tests/run-tests.sh |
| A-09 | 2026-09-27 | Згода називає ціль (F-17) | learnings:245-249,381 | так | consent.md, policy.toml | так — гейт |
| A-10 | 2026-09-27 | Реєстр «розбитих вікон» | learnings:255-263 | так | scripts/check-windows.py | так; --strict не ввімкнено |
| A-11 | 2026-09-27 | Тег [?] — абстенція | learnings:234-241 | так | scripts/check-abstentions.py | так |
| A-12 | 2026-09-28 | Резервний контур застосунку | learnings:292-304 | частково — доступ власника до Claude Code не рятує | projects/mobile-agent/src/core.js | так — tests/mutation-mobile-agent.py |
| A-13 | 2026-09-28 | Ліцензія MIT скрізь | learnings:315-319 | так | LICENSE | так — verify-marketplace.py |
| A-14 | 2026-09-28 | Напрацювання ai-lab у PatriotAiWIKI в реальному часі, без копій | learnings:315,317 | частково | .claude-plugin/, plugins/ | частково — стан у чужому репо не перевіряється |
| A-15 | 2026-09-28 | Злити #50, підключити stop-hook-git-check і capability-probe | learnings:273-274 | так | automations/capability-probe/ | так — tests/probe-wiring.py |
| A-16 | 2026-09-30 | Декларативні гейти навичок у verify | learnings:342-348 | так | scripts/run-gates.py, check-skill-surface.py | так |
| A-17 | 2026-10-18 | «Виконай усе невиконане» — ревізія з диска, не з пам'яті | learnings:446-449 | частково | tests/probe-classify.py | так |
| A-18 | 2026-10-23 | Цілісність запиту | learnings:468-471 | частково — формулювання [S] | experiments/verified-development/input-integrity-pilot.md | ні |
| A-19 | 2026-10-24 | Дерево дій | rules-rationale.md:35 | частково — H2 ще міряє | experiments/verified-development/ | ні |
| A-20 | 2026-10-24 | «Цеглина»: копія лише зі штампом | rules-rationale.md:43 | частково | scripts/check-portable-standard.py (лише для переносного зрізу) | частково |
| A-21 | 2026-10-24 | «Обмеження — не стіна» | rules-rationale.md:57 | так | лише текст | ні |
| A-22 | 2026-10-24 | Виняток: власні дефекти PR виправляю постфактум | rules-rationale.md:62 | так | лише текст | ні |
| A-23 | 2026-10-24→11-08 | PR #94 з боргом W-42, потім звести й злити | learnings:650-656 | так | WINDOWS.md (W-42) | так — разовий перевіряч |
| A-24 | 2026-11-03 | Підсумок звичайною мовою після кожної частини | rules-rationale.md:88 | частково — форму ловить хук, зміст ні | automations/reply-check/reply-check.py | частково (у новому CLAUDE.md дрейф уже виправлено) |
| A-25 | 2026-11-29 | Відповідь для копіювання — блок «- », варіанти окремо | rules-rationale.md:90 | так | reply-check.py | так — tests/reply-check-canary.py |
| A-26 | 2026-11-29 | Порадник | rules-rationale.md:97 | частково — артефакту виміру немає | лише текст | ні |
| A-27 | 2026-11-13 | add_repo для монітора; W-41 варіант б | learnings:686-691 | частково [S] | consent.md | частково |
| A-28 | 2026-11-19 | Завжди тримати локальну копію стану на пристрої власника | learnings:693-697 | частково — доставка вручну | scripts/local-continuity-pack.py | частково — немає тригера (W-46) |
| A-29 | 2026-11-20→12-05 | Легкий монітор, потім прибрати стартер | learnings:705-710,770-776 | частково | automations/repo-monitor/prompt.md | ні |
| A-30 | 2026-11-22 | Умови `conditions` в android-simulator, маскування секретів (W-52) | learnings:712-716 | так | .github/workflows/android-simulator.yml, docs/reviews/2026-11-21-simulation-toolchain.md | частково; перенесення у virtual-testbench не зроблено |
| A-31 | 2026-11-27 | Дешеве відновлення: коротка розмова, картка без моделі | learnings:718-722,743 | так | scripts/resume-card.py | так — SessionStart |
| A-32 | 2026-11-28 | Автоперехід у нову сесію за порогом, стару не видаляти | learnings:729-734 | частково — хуки під згодою не підключено | scripts/session-handoff.py | частково (W-53) |
| A-33 | 2026-11-28 | Нові правила діють і в запущених сесіях | learnings:735-740 | так | scripts/rules-drift.py | так |
| A-34 | 2026-11-27 | Рутинне злиття — скриптом | learnings:742-749 | так | scripts/merge-prep.sh | так — 7/8 мутацій |
| A-35 | 2026-11-28 | Автономна архівація попередниць | learnings:751-756 | так | scripts/check-archive-ready.py | так — канарка 35/35; повнота пакета на моделі (W-55) |
| A-36 | 2026-11-29 | Міст «чат ↔ сесії Code» | learnings:758-762 | частково — автозапуску немає | scripts/bridge.py | частково |
| A-37 | 2026-11-17/29 | Назви асистентів як ролі — виняток із не-старіння | rules-rationale.md:124 | так | лише текст | не підтверджено |
| A-38 | 2026-12-04 | Інтеграція QPAIE v1.1 (PR #168) | learnings:764-768 | так (за записом) | ai-core-runtime/references/token-efficiency.md | не підтверджено |
| A-39 | 2026-11-06 | Знайти зроблене-неінтегроване; рішення за §6 звіту | learnings:590-593 | частково — чекає власника | docs/reviews/2026-11-06-integration-research.md | ні |
| A-40 | 2026-11-18 | «Повний апгрейд» = аудит навичок; три рішення власника | learnings:680-685 | частково | maintain.py verify | так; копії в claude.ai — дія власника (W-28) |

Прогалини, які назвав читач: поведінкові правила без перевірки (A-18, A-19, A-21, A-22, A-26); локальна копія, монітор і автоперехід без тригера (A-28, A-29, A-32); відкриті рішення власника (A-30, A-36, A-39, A-40).
