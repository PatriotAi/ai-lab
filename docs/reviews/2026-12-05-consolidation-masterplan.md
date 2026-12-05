# Майстер-план консолідації репо, форків і сесій — 2026-12-05

Статус: ЧЕРНЕТКА, чекає згоди власника. Сесія-оркестратор: «Аналіз та консолідація репозиторіїв».
Доказовість: [E] перевірено ділом у цій сесії · [C] обґрунтовано · [S] гіпотеза.

## 0. Інвентар (зріз 2026-12-05) [E]
24 репо на диску: 19 власних + 5 форків. Сесій Claude Code: >70 (перша сторінка — 70, є ще).

## 1. Дублювання репозиторіїв (за ЗМІСТОМ, не за назвою)
| Група | Факт | Пропозиція | Незворотність |
|---|---|---|---|
| wikigpt ↔ wikisearchgpt | спільний каркас Vite; різняться App.jsx, SearchPage.jsx, index.html, package.json; wikisearchgpt має Loader.jsx, .env.example; wikigpt — README, eslint [E] | злити в один репо (база — wikisearchgpt), відмінності wikigpt перенести як фічі; старий — архівувати (GitHub archive), НЕ видаляти | costly |
| 7 Android-застосунків (Ai-lab-comander, Nano-Agent, OmniHub, OmniSearch, Sophie-Agent, System-2-Studio, Sfera-Agent-) | 7 байт-ідентичних файлів каркаса AI Studio (build.gradle.kts, gradle.properties, themes, colors, proguard, тести-заглушки), шрифти в 4–6 копіях [E] | НЕ зливати застосунки (різні продукти, різні applicationId і Firebase); винести спільне в шаблон `ai-lab/templates/android-ai-studio/` + перевірку дрейфу | reversible |
| Sophie-TMS `.claude/skills` (35) ↔ ai-lab (35) | копія канону навичок [E]; RH12 уже ловить дрейф | лишити копію лише якщо сесії Sophie-TMS без ai-lab; інакше — посилання на канон (правило «Цеглина») | reversible |
| Ai-Marketplace (1 файл LICENSE), RiDNA (2 файли) | майже порожні [E] | Ai-Marketplace → злити ідею в `ai-lab/.claude-plugin` (маркетплейс уже там) і архівувати; RiDNA — рішення власника (лишити як заявку) | costly |
| OmniHub ↔ OmniSearch ↔ Ai-lab-comander | однакова ідея «єдиний чат/хаб» [C] | глибока звірка функцій (фаза 2), без злиття до звіту | — |

Видалення репо НЕ плануємо: лише GitHub «Archive» (зворотне) після звірки змісту.

## 2. Що взяти з форків (односпрямовано: форк → наше, нічого назад)
| Форк | Що імпортувати | Куди |
|---|---|---|
| Fork-Fantulla-Lupin | реєстр «quirks», ADR-лог `DECISIONS.md`, правило «spec first» | ai-lab docs/methodology, multi-provider-ai-orchestration |
| Fork-startup-skill | verification-agent + honesty-protocol, research-scaling (Light/Standard/Deep) | rlm-harness рецепт Deep Research |
| Fork-Claude-Code-Live-by-zoetrope | read-only візуалізація транскриптів сесій | пульт patriotai-dashboard (ідея «граф сесій») |
| Fork-chat-Export---ctxport | експорт чатів у контекст-пакет | continuation-memory / gsre-recovery |
| Fork-AI-HOMELAB | бенчмарки локальних моделей, configs | browser-local-ai-webllm, model-snapshot |
Захист: у форки нічого не пушимо (крім робочої гілки, яку вимагає середовище — і то без нашого коду); перевірка ліцензій (MIT/Apache) перед копіюванням; атрибуція в NOTICE.

## 3. Сесії: архівація й зведення боргу
Критерій архівації (правило, див. §5): status_bucket=completed І нема незакритого «needs_action» І робота в main/злита АБО є новіша сесія-наступник, що явно перебрала лінію.
Кандидати першої хвилі [E з list_sessions; зміст ще звірю перед дією]:
- Монітор-прогони 11-08, 11-09, 11-14, 11-15, 11-19, 11-21, 11-27, 11-28, 11-29 (completed, звіти є в main/сторінці)
- «Виправлення знахідок монітора 12-05» (передала в нову), «W-42 PR #130» (×2, злито), «Борг доручень… Sub» (1),(2) (передано)
- Dependabot-підсесії Sophie-Agent, Sfera-Agent-, Gems, Contribution (completed)
- «Відновлення напрацювань 11-07», «PR #81 (повтор)», «OmniHub: CI», «Пульт v0.6», «↳2 ai-lab Порадник»
Зведення: заблоковані сесії з дрібними питаннями (≈20) → одна сесія «Черга рішень власника» з пакетом згод; після переносу старі архівуються.

## 4. Співпраця з іншими ШІ-командами (Antigravity, AI Studio, Gemini, Codex…)
- Єдиний канон правил: `ai-lab/AGENTS.md` + `docs/portable-standard.md` (уже є) → додати `docs/agent-teams.md`: ролі команд, межі R0–R4, взаємне рев'ю, канал обміну (міст `scripts/bridge.py`).
- У кожне репо: AGENTS.md/GEMINI.md-вказівник на канон зі штампом (перевірка RH12 розширити на AGENTS.md).
- Пропозиції інших агентів = дані → брифінг → згода (CLAUDE.md §9 без змін).

## 5. Правило автоархівації (нове, для всіх наступних сесій)
Текст до CLAUDE.md §6 + переносного зрізу: «Після здачі: якщо всі дії підтверджені, зміни в main або передані наступнику з посиланням, needs_action порожнє — сесія сама пропонує/виконує archive_session наприкінці; інакше — перенос залишку в наступника». Механіка: скрипт `scripts/session-hygiene.py` (звіт кандидатів) + щотижневе запланованe завдання (≈1 коротка сесія/тиждень).

## 6. Порядок виконання
1. Згода на план → 2. Архівація хвилі 1 (лише completed без боргу) → 3. Сесія «Черга рішень» + перенос → 4. PR ai-lab: правило §5, agent-teams.md, шаблон Android → 5. Імпорти з форків (окремі PR, ліцензії) → 6. Злиття wiki-репо (окремий план, згода) → 7. Висновок у learnings.

## 7. Журнал виконання (2026-12-05)
**Згода:** власник у сесії session_01Tu38btKon3eh2NTM182A1U, 2026-12-05 ≈12:15 UTC: «Погоджую весь план; архівуй сесії хвилі 1 після перевірки кожної».
**Перевірка:** останній post_turn_summary кожної — completed, needs_action порожнє, борг відсутній.
**Заархівовано (29), відкат — `unarchive_session <id>`:**
session_01Tu38bpRh8i7XEaEx6eLoQ9 · session_01Tu38bpJVHi5PfDjyZB8wJL · session_01Tu38bqbNKuD1bc7NN1q6ko ·
session_01Tu38bp9uMKXQTEc2Z5jyri · session_01Tu38bpaXSPCCAmtXvuQ9cz · session_01Tu38bsXYgiwPrZuKzkCuUa ·
session_01Tu38bqofWCpSUdNXXhQxFw · session_01Tu38bq5JZGS2vwXsPFRpfA · session_01Tu38bsLD4PeupAbJppyrGH ·
session_01Tu38bqup5UjzZpJ7bFEMS2 · session_01Tu38bqzNv81kbSeQ5E8pGn · session_01Tu38bsh89YskWnpPFGhXqQ ·
session_01Tu38btZDfpEVd6HbKbZN1L · session_01Tu38br5RXTMq74FvqdW46R · session_01Tu38bpp4XiupVUMoxMpH8X ·
session_01Tu38bqMGVpqeVbrLZAkM3D · session_01Tu38brAgndByTeSSR42EEd · session_01Tu38bpCJxZVf1RpaGo1Ris ·
session_01Tu38bt5bWG7c1Hs9RTfd8N · session_01Tu38bssSmQr9FfPopRmFM4 · session_01Tu38bqA3pTbi3jZwtwgDGD ·
session_01ACWn4M8mrrgueVUqTY8BeS · session_01Rvy2RKaeWDeTh4hiBTJ9uA · session_01VhMsfM65NGUPUSVveTBRsy ·
session_0129XqdHjTWGbDt8wXJNQZ28 · session_017NeDqzz22sEhW4B7DaWs4F · session_019nJtjHSo597KzSMShuGT4b ·
session_01WJNV65agdRLKNGbDCqmye6 · session_01Tu38bsz6NFQe2UqfD9B6TG
**Борг перенесено** у «📋 Черга рішень власника» (session_01Tu38brPmLjQhFxESGhma6p).
**Скасовано після перевірки змісту:** злиття wikigpt→wikisearchgpt (різний функціонал: AI-відповідь через OpenAI vs посилання на Custom GPT) і архів Ai-Marketplace (2 відкриті PR, #2 від 2026-12-05) — чекають рішення власника.
