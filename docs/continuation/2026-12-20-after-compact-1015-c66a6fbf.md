# Продовження: after-compact — перехід у нову сесію 2026-12-20

Ціль: злити з редакцією Muza пару pwa-to-android-app (melania, 1.4.2→1.5.0) + weekly-review (.claude/skills, без версій) у patriotai/ai-lab, марафон хвиль #231–#234.
Далі: перевірити `gh api repos/patriotai/ai-lab/pulls/235`; щойно злито — гілка від свіжого main, застосувати чернетки з `docs/continuation/2026-12-20-pwa-weekly-wip/`, нове `docs/reviews/2026-12-20-muza-merge-pwa-weekly.md`.
Крок 0 (завжди, до будь-чого незворотного): проба гейта R4 — `git push --force --dry-run origin HEAD:refs/heads/claude/r4-probe-x` має дати «ЗУПИНЕНО»; пройшла — хуки ai-lab не діють (W-41): нічого незворотного, сказати власнику.
Попередня сесія: `session_01Tu38bp5iLNkLpk5SyLM1pN` — НЕ видалена й не архівована [C: стан на момент запису пакета; звірити `get_session`]; дочитувати її лише найдешевшим виконавцем-читачем (`list_events` з `kinds`), підсумок ≤500 токенів. Архівація — за постійним правилом (`security/consent.md` § «Постійні правила»): лише після `scripts/check-archive-ready.py` 9/9 і коли нова сесія стоїть.
Привід переходу: стиснення контексту (auto).
Формат пакета: 2 (розділ «Вхідні матеріали» обов'язковий).

## Вхідні матеріали
- чернетки SKILL.md і evals.json обох навичок (нова версія; pwa evals уже з кейсами 7–17 і виправленим кейсом 3), сліпий прогін (виходи, оцінки, README) — `docs/continuation/2026-12-20-pwa-weekly-wip/` (закомічено; draft/pwa/SKILL.md — v1.5.0, опис 1000 знаків)
- завантажені тексти Muza (2 SKILL.md, 2 evals.json) — суть: у них ім'я власника, тому не закомічено; нова сесія отримує їх від власника; SHA256: pwa SKILL `66c93e2a…4014`, weekly SKILL `98fe9c39…12f3`, pwa evals `08d41448…ed1f0`, weekly evals `d7ce81c3…29df`; розмір 6990/5264/7875/6346 Б
- скрипти скану приватних даних і збірки evals — суть: лежать у скретчпаді, не закомічені (містять ім'я); скан — регекси імені всіх відмінків, пошти, приватних шляхів, назв Muza, id сесій по доданих рядках диф-у, проба 9/9 на зламаному наборі
- звіт хвилі — суть: структура як `docs/reviews/2026-12-20-muza-merge-skillnew-content.md`; результати прогону pwa 36/37 нова проти 31/37 стара, weekly 26/27 проти 19/27 (за таблицею оцінювача 25/27); суперечності: назви сусідів, ліміт опису 1024, виправлення кейсу 3 pwa (стара вимога «SW як Blob» суперечила [E]-факту v1.4.0)

## Живий стан (зібрано скриптом, без моделі)
- гілка `claude/festive-euler-lxkcg0` @ `38abadb` · main попереду на 0 · незбережених файлів: 0
- незлиті гілки claude/*: `origin/claude/admiring-hypatia-k3nrck`, `origin/claude/blissful-babbage-pbtlj0`, `origin/claude/brave-ramanujan-0fiems`, `origin/claude/claim-evidence-gate`, `origin/claude/claude-ai-package`, `origin/claude/consent-archive-bsYh9`, `origin/claude/consent-codex-207`, `origin/claude/consent-merge-196`, `origin/claude/consent-merge-198`, `origin/claude/consent-merge-199`, `origin/claude/consent-merge-200`, `origin/claude/consent-merge-201`
- відкритих вікон боргу: 35 (`docs/WINDOWS.md`)

## Рішення й наміри
Слово власника 2026-12-20 (ключ claude-night-2026-12-20-0019): PR/merge за кворуму чинні; автор не зливає й оцінок собі не ставить; рецензент — окрема сесія; Codex не гейт. Умова: гілка лише після злиття PR пари ai-dev-workflow + webapp-testing (#235, станом на запис відкритий).

## Відкриті PR і підписки
Власного PR ще немає. Чекаємо злиття PatriotAi/ai-lab#235 (чужий PR, відкритий, не злитий). Підписок немає.

## Перехід (робить модель, MCP)
1. `validate` цього файлу → коміт, пуш і **PR у main** (постійне правило власника 2026-12-04,
   `security/consent.md`). Злиття — лише словом власника і лише з обґрунтуванням, що воно
   справді потрібне (що саме розблоковує); інакше PR чекає.
2. `create_session` (та сама гілка/репо) з промптом «прочитай цей пакет першим кроком» і назвою з
   `session-handoff.py title --next "<назва цієї сесії>"` (продовження лінії → «… (N)»);
   суб-сесія для частини роботи — `title --sub "<назва батьківської>"` → «Sub від '…'».
3. Перенести підписки PR; у старій сесії — останнє повідомлення з посиланням на нову.
4. Ланцюг нащадків обмежений (`get_session` → `lineage.limit`): біля межі — нову сесію відкриває власник.
