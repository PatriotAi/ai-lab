# docs/continuation/ — пакети продовження

Тут лежать пакети передачі роботи в нову сесію (`<дата>-<тема>.md`). Протокол —
`continuation-memory` §§ «Дешеве відновлення» і «Автоперехід у нову сесію».

- Скелет пакета пише скрипт: `python3 scripts/session-handoff.py pack --trigger context|compact|wave --topic <тема>`.
- Модель дописує лише позначене `<!-- ДОПИСУЄ МОДЕЛЬ … -->`.
- **Формат 2 (з 2026-12-05): розділ «## Вхідні матеріали» обов'язковий** — усе, чого нова сесія
  сама не побачить (завантажені файли, чернетки скретчпаду, артефакти, вставлені тексти). Кожен
  пункт каже, де матеріал тепер: шлях у репо в `` ` ` ``, посилання або «суть: …»; нічого — «- немає».
  Скрипт підказує незакомічені нові файли. Привід — інцидент QPTE (`docs/reviews/2026-12-04-handoff-threshold.md` §4).
- Перед комітом: `python3 scripts/session-handoff.py validate <файл>` (exit 0).
- Стара сесія не видаляється й не архівується; її id — у рядку `Попередня сесія:`.
- **Назви сесій** (рішення власника 2026-12-04): наступна сесія лінії зберігає назву й додає номер —
  `session-handoff.py title --next "<назва цієї>"` → «оновлення PatriotAi/Ai Lab (3)»; суб-сесія
  (частина роботи, яку відкрила інша сесія) — `title --sub "<назва батьківської>"` →
  «Sub від 'оновлення PatriotAi/Ai Lab'». Діє для будь-якого `create_session`, не лише переходу.

## Що працює зараз і що чекає згоди власника

| Тригер | Стан |
|---|---|
| поріг контексту на старті / resume / після стиснення | ✅ чинний SessionStart-хук (`automations/session-start/session-start.sh`) |
| вказівка після стиснення (`source=compact`) | ✅ той самий хук |
| дрейф правил: рівень 1–3 (`scripts/rules-drift.py`) на старті / resume / після стиснення | ✅ той самий хук |
| поріг **щоходу** (`UserPromptSubmit`) | ⏸ потребує зміни налаштувань агента — гейт R4, згода власника |
| до стиснення (`PreCompact`): скелет пакета з живого стану + інструкція підсумку зберегти рішення, наміри й шлях пакета (дописує модель уже після) | ⏸ те саме |

Готовий фрагмент для блоку `hooks` налаштувань агента (додати до наявних, нічого не прибираючи).
Чинна документація Claude Code (звірено 2026-11-28): вхід хука приходить JSON-ом у stdin (з
`transcript_path`); вивід `PreCompact` із кодом 0 стає інструкцією для підсумку стиснення.

```json
"UserPromptSubmit": [
  { "hooks": [ { "type": "command",
    "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/session-handoff.py\" check --hook-input -" },
    { "type": "command",
    "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/rules-drift.py\" check --fetch --hook-input -" } ] }
],
"PreCompact": [
  { "hooks": [ { "type": "command",
    "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/session-handoff.py\" pack --trigger compact --topic after-compact --hook-input -" } ] }
]
```

Увімкнено за згодою власника 2026-11-28 (рядок `agent-settings@.claude/settings.json` у `security/consent.md`): фрагмент внесено в налаштування агента в PR #154, діє після злиття.
