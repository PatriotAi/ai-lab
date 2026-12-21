# QPAIE Unified Skills Pack — Експериментальний пакет

> **Статус:** `PR #177` (`aff614f`) та `PR #183` (`ac2816f`) злито в `main`; виконується промоут 9 затверджених скілів у `.claude/skills/` та 3 дифи тез
> **Крос-агентний посібник перевірки й протокол промоуту:** [`AGENT_VERIFICATION_GUIDE.md`](AGENT_VERIFICATION_GUIDE.md)
> **Довідники для Gemini Gems:** [`../../docs/qpaie-skills-pack/00-INTEGRATION-GUIDE.md`](../../docs/qpaie-skills-pack/00-INTEGRATION-GUIDE.md)

Цей каталог містить повну 24-модульну колекцію навичок QPAIE/Gemini (`skills/*/SKILL.md`, разом **`184 214` байтів / `~51 171` повних токенів** при розрахунку `байти / 3.6`, без `scripts/`, `hooks` та `license: MIT` у YAML експерименту) для аудиту й вибіркового перенесення в `.claude/skills/`.

---

## 1. Підсумок рішення власника (`2026-12-05`) з урахуванням стану `main` (`ac2816f`)

| Категорія рішення | К-сть | Always-on бюджет (`name + description`) | Повний обсяг тіл (`SKILL.md`) | Подальша дія |
|---|---:|---:|---:|---|
| **Лишити (відібрані до `.claude/skills/`)** | **9** | **`+1 544` ток.** | `46 440 B` (`~12 900` ток.) | Хірургічно додані Блок A (`safety-compliance-gate`), B2-дисклеймери, B4 (`cln-agentpay-orchestrator`) і посилання на `templates/android-ai-studio/`; перенесено до `.claude/skills/` із `license: MIT` за [`AGENT_VERIFICATION_GUIDE.md`](AGENT_VERIFICATION_GUIDE.md) |
| **Вже в каноні (`PR #168`, `#170`, `#166`)** | 2 | — (не додавати) | `19 337 B` (`~5 371` ток.) | `M2`, `M7`, `B0–B3`, `compress()/promote()`, `STENO`/`QSS` та QPTE вже злиті в `main` (`19af396`: `ai-core-runtime` v3.14.0, `continuation-memory` v1.16.1, `rlm-harness` v0.11.0) |
| **Злити тези в наявні скіли** | 3 | — (0 нових скілів) | `12 447 B` (`~3 458` ток.) | `PR #170` (`8ee2596`) і `PR #166` (`19af396`) уже злиті; унікальні тези перенесено до 4 скілів Melania за картою в [`AGENT_VERIFICATION_GUIDE.md`](AGENT_VERIFICATION_GUIDE.md) §5 |
| **Довідники Gemini Gem (`experiments/` + `docs/`)** | 2 | — (не ставити always-on) | `33 052 B` (`~9 181` ток.) | Файли `SKILL.md` у `experiments/qpaie-skills-pack/skills/`, загальні гайди в `docs/qpaie-skills-pack/` |
| **Відкинути (дублі / архів експерименту)** | 8 | економія `1 203` ток. | `72 938 B` (`~20 261` ток.) | Залишити виключно в архіві експерименту; в канон не переносити |
| **Разом у пакеті експерименту** | **24** | — | **`184 214 B` (`~51 171` ток.)** | `[E]` Перераховано по всіх 24 файлах `SKILL.md` |

> **Примітка щодо комплаєнсу (`PR #183` `ac2816f`, `[E]`):** 2026-12-05 власник також погодив пропозицію `NOTICE.md` (MIT лише для власних напрацювань `PatriotAi` + атрибуція 12 зовнішніх джерел + 2-рядковий дисклеймер B2 у `SKILL.md` без перейменування каталогів `chrome-modern-web-architect`, `universal-aistudio-build-and-release`, `universal-gemini-agent-master`). У `main` також злито `PR #184` (`593aad1`: `docs/agent-teams.md` і канонічний шаблон `templates/android-ai-studio/`).

---

## 2. Матриця 24 навичок: перетин із каноном, обсяг токенів та вердикт

| № | Навичка (`experiments/qpaie-skills-pack/skills/*`) | Always-on (ток.) | Повний файл (B / ток.) | Перетин із наявними скілами `ai-lab` | Рішення (`2026-12-05`) | Куди / примітка |
|---:|---|---:|---:|---|---|---|
| 1 | `chrome-modern-web-architect` | 188 | `6 913 B` / 1 920 | Вузька ніша Core Web Vitals / PWA (посилається на `pwa-to-android-app`, `webapp-testing`) | **Лишити** | Додано Блок A (`safety-compliance-gate`) і дисклеймер B2; без прямого дубля в каноні |
| 2 | `universal-aistudio-build-and-release` | 179 | `4 491 B` / 1 248 | Вузька ніша Kotlin/Compose, APK CI/CD, `GIT_ASKPASS`, n8n; пов'язано з [`templates/android-ai-studio/`](../../templates/android-ai-studio/README.md) | **Лишити** | Додано Блок A, дисклеймер B2 і посилання на канонічний каркас Android (`PR #184`) |
| 3 | `markdown-dashboard-architect` | 96 | `5 288 B` / 1 469 | Вузька ніша Obsidian / PARA+ / Dataview (DQL) | **Лишити** | Окремий PKM-профіль; додано Блок A і дисклеймер B2 (Obsidian/GitHub/VS Code/Notion) |
| 4 | `omni-orchestrator-multimodal` | 158 | `4 117 B` / 1 144 | Вузька ніша аудіо/відео/зображень та ADL | **Лишити** | Окрема мультимодальна ніша; додано Блок A і дисклеймер B2 (Google Vertex AI / Gemini Pro) |
| 5 | `cln-agentpay-orchestrator` | 208 | `4 474 B` / 1 243 | Вузька ніша економічного моделювання (AVM, DAG-роялті) | **Лишити** | Додано Блок A та примітку B4 (модуль моделювання без платного шлюзу; MIT за `NOTICE.md`) |
| 6 | `preliminary-processing` | 174 | `4 668 B` / 1 297 | Препроцесинг сирих логів та брудних входів до старту задач | **Лишити** | Додано Блок A (`<untrusted_external_content>`); доповнює канон до фази маршрутизації |
| 7 | `hypermind-phd-brainstorming` | 148 | `5 829 B` / 1 619 | Методології TRIZ / SCAMPER / First Principles / 6 капелюхів | **Лишити** | Додано Блок A; не дублює `ai-core-runtime` чи `rlm-harness` (інші евристичні фреймворки) |
| 8 | `pocket-nano-agent` | 199 | `6 471 B` / 1 798 | Мобільний / Termux / голосовий профіль + `CHILD_GUARDIAN` | **Лишити** | Унікальний мобільно-голосовий контур; додано Блок A + дисклеймер B2 (Android/Termux) |
| 9 | `epistemic-curiosity-evolution` | 194 | `4 189 B` / 1 164 | Епістемічна діагностика білих плям `L0–L7` та аудит на стиках API | **Лишити** | Додано Блок A; заповнює пробіл активного пошуку причин невідомих збоїв |
| 10 | `qpaie-unified-harness` | 151 | `16 858 B` / 4 683 | Перетинається з `ai-core-runtime` v3.14.0, `continuation-memory` v1.16.1, `rlm-harness` v0.11.0 | **Вже в каноні (#168/#166)** | Модулі `M2`, `M7`, `B0–B3` злиті в `main` (`19af396`); тут як повний довідник + опційний 11-й файл у Gem |
| 11 | `acv-memory-manager` | 134 | `2 479 B` / 689 | Покрито в `continuation-memory` v1.16.1 (`#168`, `#170`, `#166`) | **Вже в каноні (#168/#170)** | Функції `compress()`/`promote()`/STENO/QSS уже в каноні й винесені в `references/advanced-state.md` |
| 12 | `advanced-code-review` | 133 | `4 469 B` / 1 241 | Перетинається з `surgical-code-refactoring`, `validation-mesh` та `pre-delivery-gate` | **Злити тези** | Перенести 4-етапний аудит і формат `Blockers / Nitpicks / Praise` у `surgical-code-refactoring` та `validation-mesh` |
| 13 | `agent-tree-of-thoughts-acv` | 143 | `4 035 B` / 1 121 | Перетинається з `ai-core-runtime`, `rlm-harness` та `workflow-orchestration` | **Злити тези** | Перенести тези ToT (Стовбур/Гілки/Листя) та Pre-Check ACV у `ai-core-runtime` |
| 14 | `ai-lab-harness-orchestrator` | 216 | `3 943 B` / 1 095 | Перетинається з `source-research-harvest`, `ai-core-runtime`, `skill-ecosystem-auditor`, `validation-mesh` | **Злити тези** | Перенести Clean-Room Fallback Ladder і Actuality & Drift Check у `source-research-harvest` |
| 15 | `skills-master-catalog-and-router` | 159 | `18 851 B` / 5 236 | Покрито в [`skills/README.md`](../../skills/README.md) та `semantic-router` | **Довідник Gem** | Індекс маршрутизації для Gemini Gems (ліміт 10 Knowledge + опційний 11-й) |
| 16 | `universal-gemini-agent-master` | 252 | `14 201 B` / 3 945 | Покрито в `ai-core-runtime` / канонічному харнесі для CLI | **Довідник Gem** | Головний Gem-шаблон (додано дисклеймер B2) |
| 17 | `master-orchestrator-qpaie` | 143 | `9 808 B` / 2 724 | Покрито `qpaie-unified-harness` та `ai-core-runtime` (`#168`) | **Відкинути** | Дубль (економія 143 always-on ток.) |
| 18 | `universal-master-orchestrator` | 153 | `17 056 B` / 4 738 | Старіша версія оркестратора (покрита v4 / `#168`) | **Відкинути** | Дубль (економія 153 always-on ток.) |
| 19 | `universal-agent-excellence` | 176 | `4 698 B` / 1 305 | Стиснений дубль `universal-gemini-agent-master` | **Відкинути** | Дубль (економія 176 always-on ток.) |
| 20 | `nano-agent-core` | 246 | `6 603 B` / 1 834 | Попередник `pocket-nano-agent` | **Відкинути** | Застарів відносно `pocket-nano-agent` (економія 246 ток.) |
| 21 | `universal-autonomous-agent-master` | 41 | `9 398 B` / 2 611 | Замінено на `universal-gemini-agent-master` v4.0.0 | **Відкинути** | Позначено `03-legacy-archived` (економія 41 ток.) |
| 22 | `universal-autonomous-agent-os` | 172 | `11 312 B` / 3 142 | Архів CUA / Spark | **Відкинути** | Позначено `03-legacy-archived` (економія 172 ток.) |
| 23 | `universal-autonomous-agent-core` | 146 | `6 793 B` / 1 887 | Архів ReAct / A2A | **Відкинути** | Позначено `03-legacy-archived` (економія 146 ток.) |
| 24 | `universal-autonomous-agent-ukie-v3-2` | 126 | `7 270 B` / 2 019 | Архів UKIE v3.2 | **Відкинути** | Позначено `03-legacy-archived` (економія 126 ток.) |
