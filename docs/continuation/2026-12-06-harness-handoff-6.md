# Продовження: harness-handoff-6 — перехід у нову сесію 2026-12-06

Ціль: покращення harness ai-lab за запитами власника (міст чат↔сесії, процеси згоди, порядок у репо) — кожна зміна окремим PR, злиття лише словом власника.
Далі: перевірити, що в новій сесії діють хуки ai-lab (гейт R4 і `reply-check`) — пробний виклик класифікатора, що блокує; потім чекати власника (відкритих доручень цієї лінії нема).
Попередня сесія: `session_01Tu38bpdUYo9ooqUnYTgJoD` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: завершена хвиля робіт.
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- бриф дослідження RTK + Eco-Harness для окремої сесії — `docs/research/2026-12-06-rtk-eco-harness-brief.md`
- суть: вставлений власником текст «No-Code Eco-Harness» і опис RTK переказано в брифі — `docs/research/2026-12-06-rtk-eco-harness-brief.md`

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/handoff-6` @ `ac2816f` (стан ДО коміту пакета; поточну вершину бери з `git log -1 origin/claude/handoff-6`) · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/context-transfer-research`, `origin/claude/custom-plugin-marketplace-6nnd7t`, `origin/claude/gmi-research-series-70k60b`, `origin/claude/handoff-debt-sweep`, `origin/claude/handoff-monitor-fixes-2026-12-05`, `origin/claude/handoff-w42-merge`, `origin/claude/monitor-cancelled-grey`, `origin/claude/product-vs-history`, `origin/claude/research-collaboration-lasegq`, `origin/claude/sim-conditions`, `origin/claude/w42-parallel-variant`, `origin/claude/w59-gate-bypasses`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
Зроблено в сесії (6) 2026-11-28…12-06 (вказівники — merge-коміти; перевіряти `gh api repos/PatriotAi/<repo>/commits/<sha>`):
- Міст чат↔сесії: PR #156 [E: ai-lab `f767cbd`], #157 [E: `e786dae`] (протокол, `scripts/bridge.py`, повний цикл — коміти `0fe3a08`→`04c4aca` у гілці `bridge` Ai-lab-comander); правило «- » (#158 [E: `88f59d5`]); картка згоди, пакет згод, Stop-хук `automations/reply-check/` (#159 [E: `3f7858a`]).
- Підключено 9 репо лише для читання (запис — окремою згодою на репо); огляд стану зроблено [C: підключення сесійне, у репо слідів не лишає].
- contribution-of-ai-#5 злито [E: contribution-of-ai- `85122f2`], #2/#6 закрито як дублікати [E: `gh api repos/PatriotAi/contribution-of-ai-/pulls/2` → state closed]; Ai-lab-comander#3 — фікс `build-apk` [E: `c6920be`, check-run build-apk success]; ai-lab #137 [E: `040d9d7`] і #134 [E: `f95fde3`] — зведено з main і злито.
- **Знахідка:** після перезапуску контейнера сесія відкрилась у `/home/user`, не в `ai-lab` → хуки ai-lab (гейт R4, `reply-check`) НЕ діяли; злиття #159, contribution#5, #137, #134 пройшли без механічного гейта (згоди власника були, рядки згоди — частково через merge-prep). Кандидат у `docs/WINDOWS.md` + `docs/learnings.md`.
- Конфлікти `security/consent.md` при паралельних злиттях (усі дописують в одне місце) — кандидат на окремий PR (файл на день або дописування в кінець).

Рішення власника 2026-12-05: завдання монітора не змінювати (модель лишити, хоча `models.json` roles.worker тепер сильний клас — розбіжність свідома).
Чекає: нічого обов'язкового. Пропозиції (лише за словом власника): WINDOWS-рядок про неактивні хуки; consent.md без конфліктів; синхронізація копії CLAUDE.md у Sophie-TMS (RH12).

## Відкриті PR і підписки
- Відкритих PR цієї лінії нема (#156–#159, #134, #137, comander#3, contribution#5 злито). Підписок нема. Окрема сесія дослідження RTK веде власну гілку `claude/rtk-eco-research`.

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
