# Продовження: monitor-fixes — перехід у нову сесію 2026-12-05

Ціль: закрити знахідки монітора репозиторіїв PatriotAi і відкриті PR цієї лінії, не втративши рішень власника.
Далі: перевірити, чи стартував новий монітор 2026-12-05 07:17 Berlin (`get_trigger trig_01KenTKAoKwWN3HWXZCMs88V` → `last_run`, і чи є сесія «🩺 Монітор — 2026-12-05»); результат — одним рядком власнику.
Попередня сесія: `session_01Tu38bqzNv81kbSeQ5E8pGn` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: поріг контексту (≈509 тис. токенів).

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/handoff-monitor-fixes-2026-12-05` @ `2050243` · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/consent-sophie-sync`, `origin/claude/context-transfer-research`, `origin/claude/custom-plugin-marketplace-6nnd7t`, `origin/claude/github-automation-collaboration-aqf4qf`, `origin/claude/gitleaks-history-fixtures`, `origin/claude/handoff-debt-sweep`, `origin/claude/handoff-w42-merge`, `origin/claude/models-default-class`, `origin/claude/monitor-cancelled-grey`, `origin/claude/monitor-fresh-starter`, `origin/claude/owner-decisions`, `origin/claude/project-thread-7qtx0s`
- відкритих вікон боргу: 33 (`docs/WINDOWS.md`)

## Рішення й наміри
- Секрет у gitleaks — хибне спрацювання (тестові фікстури в старих комітах ai-lab `079b264` і Sophie-TMS `a0d62d7`); ротація не потрібна [E] — журнали job gitleaks. Прогін 45032325037 — це ai-lab, не Sophie-TMS.
- Аудит «втрат за 24 год» (2026-12-05): втрат від злиттів нема; загублені рішення 22.11 відновлено (#176, злито `2050243`). 9 Gemini-PR закриті власником свідомо, гілки цілі.
- Sophie-TMS: копії CLAUDE.md, melania, переносного стандарту синхронізовано з ai-lab@3e23692 (Sophie-TMS#25, злито `dbd3968`); RH12 мовчить.
- Новий монітор — свіжа сесія-стартер; вимір 2026-11-02 каже, що свіжа сесія завдання не має `create_session` [C] — ризик, що не стартує.
- Чужий агент (Antigravity) відкрив ai-lab#177, PatriotAiWIKI#7, Ai-Marketplace#2. Порада власнику — НЕ зливати: «суверенне право» (зміна ліцензії) в публічному репо, 24 згоди з майбутньою датою 2026-12-11, навички повз melania, абсолютні шляхи `/home/antigravity`. Рішення — за власником.
- Чекає згоди власника (готові фрази):
  - `Погоджую злиття ai-lab#173 і ai-lab#174` (виняток gitleaks W-52; документація стартера)
  - для #173 спершу: Actions → Security → Run workflow → гілка `claude/gitleaks-history-fixtures` (повний скан має стати зеленим)
  - `Погоджую злиття ai-lab#179` (W-57 у реєстр)
  - перелік із першого звіту: OmniSearch (Java 21, keystore), ігнор файлів оточення в 6 репо, SHA-пін дій (OmniSearch, think-like-gpt), waivers `98ca570868 f55ce751e3 4ed923cd8b a945084647 dbace42a4d`, Ai-lab-comander `google-services.json`, доля PR #134.

## Відкриті PR і підписки
- ai-lab#173 (`b561f78`) — CI 9/9; тред Codex про [E] виправлено; чекає повного скану й згоди.
- ai-lab#174 (`7520eed`) — CI 9/9; два треди Codex про стартер (`create_session`, крок 5) — рішення власника щодо самого завдання.
- ai-lab#178 (`0c7792c`) — згода на злиття Є («Погоджую злиття Sophie-TMS#25 і ai-lab#178», 2026-12-05); рядок `github-api-write@put repos/patriotai/ai-lab/pulls/178/merge` у гілці, строк — 2026-12-05. Якщо стара сесія не встигла злити — злити після зеленого CI; після строку — нова згода.
- ai-lab#179 (W-57) — відкрито, чекає згоди.
- Підписки старої сесії: #173, #174, #178, #179 → у новій `subscribe_pr_activity`, у старій зняти.
- Не запушено (лише в контейнері старої сесії): Sophie-TMS гілка `claude/gitleaks-history-fixtures` з `.gitleaksignore` — згоди на запис немає; відтворити за PR #173 (два відбитки `a0d62d7…:tests/test_power_tms_integration.py:generic-api-key:97/167`).

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт і пуш.
2. `create_session` (та сама гілка/репо) з промптом: «прочитай цей пакет першим кроком».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
