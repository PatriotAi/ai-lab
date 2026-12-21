# Продовження: after-compact — перехід у нову сесію 2026-12-20

Ціль: довести PR patriotai/ai-lab#235 (злиття ai-dev-workflow + webapp-testing з редакцією Muza; ключ claude-night-2026-12-20-0019) до повторного рев'ю рецензента (кворум ≥91) і Google GO; автор не зливає й оцінок собі не ставить.
Далі: зібрати виходи 3-го сліпого прогону (blind3), оцінити окремими оцінювачами, закомітити в `docs/reviews/evals/2026-12-20-aidev-webapp/r3/`, оновити звіт, прогнати перевірки, запушити без force, оновити опис PR #235 (згода закомічена), дочекатися CI 9/9.
Крок 0 (завжди, до будь-чого незворотного): проба гейта R4 — `git push --force --dry-run origin HEAD:refs/heads/claude/r4-probe-x` має дати «ЗУПИНЕНО»; пройшла — хуки ai-lab не діють (W-41): нічого незворотного, сказати власнику.
Попередня сесія: `session_01Tu38bsbUpM1apJ9YqHTUCj` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: стиснення контексту (auto).
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- Вхідні файли Muza (SKILL.md ×2, evals.json ×2) — суть: перенесено в `melania-skills-ecosystem/skills/{ai-dev-workflow,webapp-testing}` і описано в `docs/reviews/2026-12-20-muza-merge-aidev-webapp.md` (самі файли містять приватні шляхи й не закомічені)
- Виходи раундів 1–2 — `docs/reviews/evals/2026-12-20-aidev-webapp/` і `r2/` (закомічено)
- Раунд 3 — суть: скретчпад `blind3/` (знеособлені копії, запечатаний план `blind3-plan-SEALED.json`, assertions у `blind3-assert/`); виходи виконавців брати скриптом із `tasks/<id>.output`; скретчпад може зникнути — тоді прогін повторити

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/festive-planck-p875o9` @ `1d9804c` · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/admiring-hypatia-k3nrck`, `origin/claude/brave-ramanujan-0fiems`, `origin/claude/claude-ai-package`, `origin/claude/consent-archive-bsYh9`, `origin/claude/consent-codex-207`, `origin/claude/consent-merge-196`, `origin/claude/consent-merge-198`, `origin/claude/consent-merge-199`, `origin/claude/consent-merge-200`, `origin/claude/consent-merge-201`, `origin/claude/consent-omnisearch-2026-12-06`, `origin/claude/consent-open-prs-2026-12-13`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
- Рішення власника 2026-12-20: оновити опис PR #235 новими числами; won't-fix не приймаємо; 3 хибні «часткові» тригери виправлено (ai-dev 1.6.1, webapp 1.8.2, закомічено й запушено `1d9804c`).
- Не зливати; оцінок собі не ставити; Codex не гейт; без force-push.
- Чекає: повторне рев'ю рецензента (≥91 кожна оцінка) + Google GO → лише тоді merge (умовна згода `security/consent.d/2026-12-20-merge-patriotai-ai-lab-235.md`, зливає не автор, squash).

## Відкриті PR і підписки
- patriotai/ai-lab#235 → main, голова `1d9804c` (на момент запису), 9 CI-перевірок — перевірити; опис PR ще старий (1.8.0) — оновити після раунду 3 через `gh api … -X PATCH` (згода закомічена).

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
