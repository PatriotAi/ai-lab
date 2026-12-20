# Markdown-дашборд і PARA+ PKM (Obsidian / GFM / VS Code)

Застосовується, коли задача — дашборд або PKM-сховище, а не синтез інсайтів. Перенесено з редакції Muza
(`knowledge_synthesizer`, розділ «Batch B 2026-12-14», 2026-12-20), зміст повний.

## PARA+ структура
`00-Meta` (scripts / snippets / templates) · `00-Inbox` · `00-Tasks` · `01-Projects` (активні, з дедлайном) ·
`02-Incubator` (проби, ставки на цікавість) · `02-Scratchpad` · `03-Areas` (+ `Daily` для аналітики звичок) ·
`04-Resources` · `05-Archives` (холодне сховище).
Життєвий цикл: Inbox → Incubator → Projects → Archives.

## Frontmatter як схема бази
Поля: `title`, `description`, `type` (task / project / area / resource / daily / dashboard), `status` (backlog / ready /
in-progress / blocked / completed / archived), `priority`, `tags`, `created`, `due_date`, `completed_date`, `assignee`,
`progress`, `draft`, `layout`, `cssclasses`.
- Дати — лише ISO `YYYY-MM-DD`.
- Ключі — `snake_case` або `kebab-case`, одна конвенція на сховище.

## Правила DQL / DataviewJS
- Архіви завжди виключені з регулярних запитів: `FROM -"05-Archives" AND -#archive`.
- `SORT` завжди перед `LIMIT` (DQL виконується лінійно).
- DataviewJS — для прогрес-барів, агрегатів звичок за 30 днів, KPI-таблиць; не для того, що вміє DQL.
- Чужий DataviewJS із недовірених нотаток не запускати без аудиту (це виконуваний код; канон — `safety-compliance-gate`).

## UI-компоненти
- Callouts `> [!note]`, `[!todo]`, `[!warning]`, `[!danger]`, `[!success]` зі згортанням (`-` / `+`).
- Акордеони `<details>` / `<summary>`: **обов'язковий порожній рядок після `</summary>`**, інакше GFM не парсить вміст.
- Сітка `.dashboard-grid { grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }`.
- Великі Mermaid-діаграми — декомпозувати на модульні.

## Обхід графа (CuriousLLM)
Синтезуючи між `01-Projects` і `04-Resources`, виявляти відсутні доказові зв'язки між сутностями й робити цільові
підзапити, що мостять граф, замість переказу нотаток по черзі.

## Чекліст перед розгортанням
- [ ] PARA+ теки на місці
- [ ] валідний frontmatter з ISO-датами
- [ ] архіви виключені із запитів
- [ ] порожній рядок після `</summary>` у кожному `<details>`
- [ ] Mermaid — модульні діаграми
- [ ] `SORT` перед `LIMIT`
