# Продовження: owner-queue-4 — перехід у нову сесію 2026-12-12

Ціль: закрити чергу відкритих рішень власника зі старих сесій: виконати погоджене, решту донести власнику.
Далі: звірити ai-lab#196, Ai-lab-comander#1, System-2-Studio#1 (`gh api repos/patriotai/<repo>/pulls/N`); підписатися на всі три; чекати на вибір власника щодо артефактів (готові блоки нижче). Після звільнення квоти — один перезапуск і злиття кожного APK-PR після зеленого CI (згоди до 2026-12-14 у `security/consent.md`).
Попередня сесія: `session_01Tu38bsAbrastLzyHBu1cDm` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: поріг контексту (≈317 тис. токенів).
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- немає (усе в `security/consent.md`, `docs/WINDOWS.md` W-61 і в цьому пакеті; попередній пакет — `docs/continuation/2026-12-11-owner-queue-3.md`)

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/owner-queue-2026-12-05` @ `c942cea` · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/blissful-babbage-pbtlj0`, `origin/claude/claim-evidence-gate`, `origin/claude/consent-merge-198`, `origin/claude/consent-merge-199`, `origin/claude/consent-merge-200`, `origin/claude/consent-merge-201`, `origin/claude/consent-omnisearch-2026-12-06`, `origin/claude/consent-per-file`, `origin/claude/consent-token-economy-2026-12-11`, `origin/claude/context-transfer-research`, `origin/claude/custom-plugin-marketplace-6nnd7t`, `origin/claude/eco-harness-intake`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
**Вказівки власника 2026-12-12 (записані в `security/consent.md`):** чергу веде нова сесія; #196 зведено з main (виконано, `322180f`); W-61 «згода не прив'язана до SHA/CI» внесено (виконано); write-рядки consent лишаються до строку; comander#1 і System-2-Studio#1 — після звільнення квоти один перезапуск, злиття після зеленого (до 2026-12-14); архівувати сесію «Черга рішень власника (2)» `session_01Tu38bs2VCbxP6NVr89iWJT` після check-archive-ready 9/9 (згода до 2026-12-13; станом на 15:45 UTC — BLOCKED із needs_action, тобто не 9/9).

**sim-conditions — PR не відкрито свідомо** [E: diff `projects/android-simulator/tests/test_scripts.py` origin/main ↔ origin/claude/sim-conditions]: тести redact_logs уже в main (переписані під gitleaks); PR повернув би літерали. Гілки `claude/sim-conditions`, `claude/sim-conditions-v2` власник може видалити.

**Блокер APK-PR:** квота артефактів акаунта вичерпана (4 перезапуски кожного впали з «Artifact storage quota has been hit»). Зайнято щонайменше: Ai-lab-comander 5 артефактів / 234 МБ, System-2-Studio 3 / 129 МБ [E: `gh api repos/PatriotAi/<repo>/actions/artifacts` 2026-12-12 15:45 UTC]. Одна дозволена повторна спроба після кожної події звільнення місця.

**Готові відповіді власника (варіанти):**
```
- артефакти: видали всі старі артефакти в Ai-lab-comander і System-2-Studio, потім перезапусти обидві збірки
```
```
- артефакти: місце звільнив сам — перезапускай
```
**Дії лише власника:** відкликати старий ключ Anthropic Prep-Hub (терміново); видалити гілки `claude/blissful-babbage-pbtlj0`, `claude/sim-conditions`, `claude/sim-conditions-v2`; ruleset «Protect main» → Require code scanning results; оновити 28 навичок акаунта (`maintain.py package`). Без деталей (потрібна пам'ять власника): передачі Sophie «AI Studio A/B» і «Пульт», передача GitHub-автоматизації, емулятор think-like-gpt#7/Nano-Agent#10, ключ підпису Sfera.

## Відкриті PR і підписки
- ai-lab#196 — голова `c942cea`, CI зелений, 9+ тредів Codex без відповіді (відповіді — окремою згодою); злиття лише словом власника.
- Ai-lab-comander#1 — `f072de8`, build-apk червоний (квота).
- System-2-Studio#1 — `7677c77`, CI червоний (квота).
- Підписки: у старій сесії зняти всі три; у новій — subscribe на всі три. Репо Ai-lab-comander і System-2-Studio у новій сесії треба підключити (`add_repo` push — згоди `mcp-add_repo-write@…` у consent.md).

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
