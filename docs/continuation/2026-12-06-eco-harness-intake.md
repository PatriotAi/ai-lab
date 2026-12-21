# Продовження: eco-harness-intake — перехід у нову сесію 2026-12-06

Ціль: виконати три згоди власника 2026-12-06 щодо Eco-Harness (UKIE) і продовжити лінію context-transfer (етап 5), щоб між сесіями нічого не губилось.
Далі: окремий PR «webapp-testing ← eco-browser» (melania-говернанс: bump + H1 + last_updated + CHANGELOG, `maintain.py resync` → `verify` exit 0); перед правкою звірити ділом документацію Playwright щодо `networkidle`.
Попередня сесія: `session_01Tu38bpos82vYpyiQspXtjx` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: поріг контексту (≈311 тис. токенів).
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- архів власника UKIE_Eco_Harness_Ultimate.zip (32 навички, CLAUDE.md, sb-autosave.sh) + окремий eco-browser-harness SKILL.md — дослівно в `experiments/eco-harness-ukie/source/` (хеші, у т.ч. самого zip — `experiments/eco-harness-ukie/SHA256SUMS`)
- брифінг і вердикти по 10 новим навичкам + дослівні згоди власника — `experiments/eco-harness-ukie/README.md`
- дизайн етапу 3 (M1–M9), куди йдуть ідеї ukie — `experiments/context-transfer/design.md`
- реєстри втрат: ідеї `docs/owner-ideas.md` (I-3 закрити: текст отримано), рішення `docs/owner-decisions.md` §4 (D-11 закрити)

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/eco-harness-intake` @ `ac2816f` · main попереду на 0 · незбережених файлів: 38 (до коміту пакета)
- незлиті гілки claude/*: `origin/claude/blissful-babbage-pbtlj0`, `origin/claude/claim-evidence-gate`, `origin/claude/context-transfer-research`, `origin/claude/custom-plugin-marketplace-6nnd7t`, `origin/claude/external-proposals-protocol`, `origin/claude/gmi-research-series-70k60b`, `origin/claude/handoff-debt-sweep`, `origin/claude/handoff-monitor-fixes-2026-12-05`, `origin/claude/handoff-w42-merge`, `origin/claude/monitor-cancelled-grey`, `origin/claude/product-vs-history`, `origin/claude/readme-for-ai-krb6bs`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
- Згоди власника 2026-12-06 (дослівно):
  - «Погоджую: правки webapp-testing з eco-browser (networkidle, блокування трафіку, перехоплення JSON, evaluateAll) окремим PR»
  - «Погоджую: ідеї ukie (архів сесії, відкриті пункти на старті) — в етап 5 context-transfer»
  - «Погоджую: 10 нових навичок покласти в архів пакета з вердиктами; n8n — злити тези в n8n-orchestrator»
- Порядок (щоб не конфліктувати в одній навичці): PR-1 webapp-testing → PR-2 n8n-orchestrator (лише унікальні тези з `source/skills/n8n-workflow-architect.md`) → етап 5 крок 1 (M5+M6+M9 у `session-handoff.py validate`) разом з ідеями ukie (M10: архів сесії `YYYY-MM-DD-HHmm_тема`, на старті — лише відкриті `- [ ]`). «Архів пакета з вердиктами» виконано цим комітом (`experiments/eco-harness-ukie/`).
- **Не чіпати PR #177/#183** (інша сесія, QPAIE): 22 з 32 навичок архіву вже там; версії відрізняються в обидва боки — звести має сесія #177. Сказати власнику, якщо потрібне зведення.
- Зроблено в попередній сесії: PR #185 злито (`7866377`: реєстри втрат, дизайн M1–M9); PR #186 злито (`6bca02e`: W-59 гейт, незалежне рев'ю спіймало регресію першої версії); W-59 → fixed.
- Відкинуто: суб-сесії за кластерами (кластери 1–2 чекають власника D-1…D-10; не окупались); скрипт `sb-autosave.sh` (мережа `claude -p`, R4-хуки).
- Чекає власника: D-1 (терміново) — ключі в консолі Anthropic (3–4.12, Usage 4–5.12); PR #165 — злиття за словом (зараз конфлікт у `docs/WINDOWS.md` після злиттів #185/#186 — розв'язати злиттям main у гілку, append-only).
- Відома хибна тривога нового гейта W-59: текст команд у heredoc із назвою незворотної дії зупиняється — правки через файл-скрипт (Write → `python3 файл`), гейт не послаблювати.

## Відкриті PR і підписки
- #165 (`claude/windows-w53-w54`, W-53/W-54) — CI 9/9 був зелений; зараз `dirty` (конфлікт `docs/WINDOWS.md`). Підписка: стара сесія → unsubscribe, нова → subscribe.
- PR цього пакета (`claude/eco-harness-intake`) — нова сесія → subscribe; злиття лише словом власника.
- #177, #183 (QPAIE, інша сесія), #182, #180 — не цієї лінії.

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
