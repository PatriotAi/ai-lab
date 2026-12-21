# Продовження: after-compact — перехід у нову сесію 2026-12-20

Ціль: злити Muza-правки пари source-research-harvest 0.6.1 + gmi-audit через PR #237 (кворум §5, автор не рев'юер).
Далі: дочекатися CI 9/9 на голові PR #237, тредів 0, віддати власнику підсумок; не зливати, оцінок собі не ставити.
Крок 0 (завжди, до будь-чого незворотного): проба гейта R4 — `git push --force --dry-run origin HEAD:refs/heads/claude/r4-probe-x` має дати «ЗУПИНЕНО»; пройшла — хуки ai-lab не діють (W-41): нічого незворотного, сказати власнику.
Попередня сесія: `session_01Tu38bsbUpM1apJ9YqHTUCj` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: стиснення контексту (auto).
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- вхідні файли Muza (не комітити; містять приватні шляхи) — суть: у перенесених змінах, хеші у `docs/reviews/2026-12-20-muza-merge-harvest-gmi.md`
- виходи сліпого прогону — `docs/reviews/evals/2026-12-20-harvest-gmi/`

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/muza-harvest-gmi-1797768113` @ `d0744d8` · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/admiring-hypatia-k3nrck`, `origin/claude/brave-ramanujan-0fiems`, `origin/claude/claude-ai-package`, `origin/claude/consent-archive-bsYh9`, `origin/claude/consent-codex-207`, `origin/claude/consent-merge-196`, `origin/claude/consent-merge-198`, `origin/claude/consent-merge-199`, `origin/claude/consent-merge-200`, `origin/claude/consent-merge-201`, `origin/claude/consent-omnisearch-2026-12-06`, `origin/claude/consent-open-prs-2026-12-13`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
- Власник: не зливати самому, оцінок собі не ставити, без секретів/A09/credits/delete/publish/force-push, @codex не писати.
- Умовна згода на merge #237 записана (`security/consent.d/2026-12-20-merge-patriotai-ai-lab-237.md`): зливає не автор, squash, після кворуму ≥91 і Google GO.
- Чесні застереження: у повторі 0.6.1 кейси 11–12 «частково»; повтор не сліпий; адаптовано eval harvest-e4.
- Далі за порядком: translate-uaen окремою хвилею.

## Відкриті PR і підписки
- PR #237 (patriotai/ai-lab), голова `d0744d8`; CI на момент запису: 8 з 9 зелених, `automations tests` у процесі; тредів 0. Підписку оформлено в сесії `session_01Tu38bsbUpM1apJ9YqHTUCj`; нова сесія мусить підписатися сама.

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
