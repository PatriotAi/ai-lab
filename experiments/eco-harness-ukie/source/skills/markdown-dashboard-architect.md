---
name: markdown-dashboard-architect
description: Expert system guidelines, architectural patterns, DQL/DataviewJS recipes, Callout UI components, and Docs-as-Code standards for building dynamic Markdown dashboards and PARA-based PKM systems.
---
# Markdown Dashboard Architecture & PKM Engineering Skill

## 1. System Overview & Skill Objectives

Стандарт знань та інструкція для проєктування, розгортання та підтримки динамічних інформаційних панелей (Dashboards) у форматі Markdown для локальних систем управління знаннями (PKM) та середовищ парадигми *Docs-as-Code*.

Ключові компетенції:

  - Архітектурне проєктування сховищ (Vaults) на основі методології **PARA+**.
  - Схеми метаданих у **YAML Frontmatter** для перетворення файлової системи на реляційну базу даних.
  - Візуальне макетування інтерфейсів через **Callouts**, нативні HTML5-акордеони (`<details>`) та модульні CSS Grid/Flexbox контейнери.
  - Динамічні запити у реальному часі через **Dataview Query Language (DQL)** та скрипти **DataviewJS**.
  - Візуалізація систем та процесів через **Mermaid.js** та **Shields.io**.
  - Кросплатформна переносимість (Obsidian, GFM, VS Code).

## 2. Архітектура сховища: Методологія PARA+

1.  **Виключення архівів**: Усі запити DQL/DataviewJS за замовчуванням виключають теку `05-Archives` або тег `#archive`.
2.  **Життєвий цикл проєкту**: `00-Inbox` -> `02-Incubator` -> `01-Projects` -> `05-Archives`.

## 3. Стандартизація метаданих: YAML Frontmatter

Універсальна схема: `title`, `description`, `type`, `status`, `priority`, `tags`, `created`, `due_date`, `completed_date`, `assignee`, `progress`, `draft`, `layout`, `cssclasses`.

  - Дати: виключно ISO 8601 (`YYYY-MM-DD`).
  - Ключі: `snake_case` або `kebab-case`.

## 4. UI-компоненти та візуальне зонування

  - **Callouts**: `> [!note]`, `> [!todo]`, `> [!warning]` із модифікаторами згортання.
  - **Акордеони `<details>`**: Завжди додавайте порожній рядок між `</summary>` та вмістом блоку (GFM Parsing Rule).
  - **Модульна сітка**: `.dashboard-grid`.

## 5. Динамічний рушій: DQL та DataviewJS

  - **Правило DQL**: DQL працює лінійно зверху вниз — завжди ставте `SORT` перед `LIMIT`.
  - **DataviewJS**: Використовується для прогрес-барів виконання та динамічних таблиць KPI.

## 6. Чекліст валідації дашборду перед розгортанням

  - [ ] Папки структуровано за схемою PARA+.
  - [ ] Документи мають валідний блок YAML Frontmatter із датами у форматі `YYYY-MM-DD`.
  - [ ] Тека `05-Archives` виключена з регулярних DQL-запитів.
  - [ ] У блоках `<details>` присутній порожній рядок після `</summary>`.
  - [ ] Великі діаграми Mermaid декомпоновані.
  - [ ] У запитах Dataview `SORT` стоїть перед `LIMIT`.
