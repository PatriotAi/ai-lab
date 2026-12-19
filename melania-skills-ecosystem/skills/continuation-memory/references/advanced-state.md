# Advanced State Management

## Diff-Based State Updates

Замість повного перезапису пакету — зберігай лише дельту:

```
## STATE_DELTA (від попереднього пакету)
+ ADDED:    auth.py (новий файл, OAuth flow)
~ CHANGED:  router.py (додано endpoint /api/v2)
- REMOVED:  legacy_handler.py (видалено)
→ PHASE:    BUILD → TESTING
✓ RESOLVED: TODO #3 (rate limiting) — done
```

Дельта на порядок менша за повний пакет → економія токенів при частих оновленнях.

---

## Versioned Snapshots

```json
{
  "snapshots": [
    {"v": 1, "ts": "2026-06-02T10:00", "phase": "BUILD", "files": 3, "hash": "a1b2"},
    {"v": 2, "ts": "2026-06-02T11:30", "phase": "TESTING", "files": 5, "hash": "c3d4"},
    {"v": 3, "ts": "2026-06-02T12:00", "phase": "DONE", "files": 5, "hash": "e5f6"}
  ],
  "current": 3
}
```

Дозволяє rollback до будь-якої версії стану: "повернись до snapshot v2".

---

## Automatic Checkpoint Triggers

Генеруй continuation package автоматично при:

| Тригер | Чому |
|---|---|
| Кожні N завершених кроків (N=5) | регулярний backup |
| Перед ризикованою операцією | відновлення якщо щось піде не так |
| Зміна фази (BUILD→TEST) | природна точка збереження |
| Context window > 70% | до того як впремося в ліміт |
| Користувач сказав "зберегти" | явний запит |
| Перед перемиканням задачі | щоб не загубити контекст |

---

## State Merge Strategies

Коли є два стани (паралельні сесії):

```
1. NEWER WINS    — за timestamp (default для незалежних полів)
2. UNION         — обʼєднати списки (TODO з обох сесій)
3. MANUAL        — конфлікт у тому самому файлі → спитати MA
4. THREE-WAY     — base + ours + theirs → як git merge
```

Правило: автоматичний merge лише для незалежних полів; конфлікт у тому самому артефакті завжди ескалюється до користувача.

---

## Compression Levels

| Рівень | Що зберігає | Розмір |
|---|---|---|
| **L0 Full** | Все: код, рішення, історія | ~5000 ток |
| **L1 Standard** | Архітектура + active work + TODO | ~1500 ток |
| **L2 Compact** | Лише phase + current file + next step | ~300 ток |
| **L3 STENO** | Однорядковий маркер позиції | ~30 ток |

Вибирай рівень за частотою оновлень: часті → L3, рідкі → L1.

---

## Приклади шаблонів сесійного стану (`STENO`, `memory_user_edits`, `QSS`, `Typed-Handoff`, `Idempotent Tracker`)

### `STENO` (однорядковий маркер позиції)
```text
STENO:[phase]:[current_file]:[last_completed_step]:[next_step]:[blockers]

Приклад:
STENO:BUILD:ai-core-runtime/SKILL.md:STEP3_VALIDATION:STEP4_OUTPUT:none
```

### `memory_user_edits` (міжсесійна пам'ять)
```text
# У чаті:
"Запам'ятай: проект X, фаза BUILD, останній файл auth.py, крок 3/5"
# → Claude викликає memory_user_edits tool → зберігається між сесіями

# Для відновлення в новій сесії:
"Що ти памʼятаєш про проект X?"
```

### `QSS` (`Quick State Snapshot`)
```text
⚡ QSS | proj:[назва] | phase:[фаза] | file:[поточний файл]
       | done:[крок N/M] | next:[що далі] | block:[блокери або none]

Приклад:
⚡ QSS | proj:skill_ecosystem | phase:BUILD | file:n8n-orchestrator/SKILL.md
       | done:4/17 | next:validation-mesh | block:none
```

### `Typed-Context Handoff Object` (для `P-28`)
```json
{ "domain": "youtube-production", "stage": "video-draft",
  "entities": ["topic-id", "block-refs"],
  "decisions": ["затверджений outline", "формат 9:16"],
  "artifacts_refs": ["pipeline-state.json#item-42"] }
```

### `Idempotent Sync Tracker` (механіка `P-27`)
```json
{ "id": "<skill-id>", "version": "<версія>", "md5": "<хеш>",
  "last_validated": "<дата>", "last_synced": "<дата>", "status": "valid" }
```

---

## Операції над пам'яттю
_Перенесено з редакції Muza 2026-12-19 (v1.18.0); короткий покажчик — у `SKILL.md` § hot/warm/cold._

- **replace** — новий стан замінює старий у робочій пам'яті; суперечливі стани не накопичуються поруч.
- **compress** — семантична дефрагментація, не переказ: прибрати невдалі спроби й транзитний шум,
  зберегти підсумок, робочий код і знайдені факти щільним результатом; причина відкинутої гілки —
  один рядок.
- **archive / restore** — завершений блок виноситься (cold), лишається компактний маркер-вказівник:
  що всередині, де лежить, коли розгортати; restore розгортає його лише за потреби задачі (L1→L3).
- **promote** — епізод стає сталим фактом лише після перевірки (тест, звірка з оригіналом);
  неперевірене не просувається.
- **lock** — правила власника не переписуються стисненням чи підсумовуванням; зміна — лише його рішенням.
- **delete** — транзитний шум прибирається; видалення значущого — лише за гейтом підтвердження власника.

---

## Скафолд памʼяті проєкту
_Перенесено з `SKILL.md` 2026-12-19 (v1.18.1) дослівно; у `SKILL.md` — покажчик._

Довговічний дисковий «двійник» continuation-пакета — набір канонічних .md, що його має нести будь-який Claude-керований проєкт/репо:

| Файл | Роль |
|---|---|
| `ROADMAP.md` | активний план/фази |
| `ROADMAP-archive.md` | завершені пункти (щоб ROADMAP лишався стислим) |
| `CONTEXT.md` | поточний стан: що де лежить, останні рішення |
| `index.md` | навігація по репо |
| `log.md` | хронологія рішень |

Парується з `AGENTS.md` (canonical) + тонким `CLAUDE.md` — правило єдиного джерела в `skill-creation-guide`. Continuation-пакет у чаті = L1; цей скафолд на диску = L3-довговічність.

## Memory Persistence Strategies

Перенесено з `SKILL.md` (v1.18.2) дослівно. In Claude.ai, use these in combination:

| Strategy | How | Durability |
|---|---|---|
| Continuation package in chat | Paste package at session start | Until tab closes |
| Memory edits (memory_user_edits) | Ask Claude to add to memory | Across sessions |
| Progress file on disk | Save to /home/claude/PROGRESS.json | Until VM resets |
| Paste into new conversation | Copy package, start new chat | Manual but reliable |

**Best practice:** Use all four simultaneously for critical projects.
