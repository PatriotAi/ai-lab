<!-- Канон тексту запланованого завдання «🩺 Монітор репозиторіїв (свіжа сесія)» — trig_01KenTKAoKwWN3HWXZCMs88V (з 2026-12-05).
     Кожен запуск — свіжа сесія-СТАРТЕР на моделі `roles.home` з models.json; постійної сесії-дому більше немає.
     Завдання зберігає КОПІЮ тексту нижче цієї рамки: змінив файл — у тому ж кроці `update_trigger` (`prompt`) з будь-якої сесії власника і підніми `sync:`.
     Попередні завдання вимкнено, не видалено: trig_01CJAbspc9XFVZPkHpjbsweh (постійний «легкий дім»), trig_0131RjanHwcbnVtou8FWQVrt.
     Робочий прогін — у worker.md (стартер передає лише вказівник), моделі — у models.json. sync: v9 · 2026-12-05 -->
🩺 Щоденний запуск монітора репозиторіїв PatriotAi (канон: ai-lab `automations/repo-monitor/prompt.md`). Ти — стартер: скан сам НЕ роби, доручень від інших сесій не виконуй.
1. `rm -rf /tmp/canon && git clone -q --depth 1 -b main https://github.com/PatriotAi/ai-lab.git /tmp/canon`.
2. `mcp__claude-code-remote__create_session`: title «🩺 Монітор — <сьогоднішня дата>», source_url `https://github.com/PatriotAi/ai-lab`, source_revision `main`, model = значення `roles.worker.model` з `/tmp/canon/automations/repo-monitor/models.json`, prompt = текст після ОКРЕМОГО рядка `=== РОБОЧИЙ ПРОГІН ===` у `/tmp/canon/automations/repo-monitor/prompt.md`, дослівно. Канон недоступний — текст після такого самого рядка нижче, без model (і скажи про це).
3. Відповідай одним рядком: «запущено: <session_id> · модель: <model>».
4. create_session упав → `ToolSearch` "select:PushNotification" і надішли: «🩺 Монітор не запустився: <помилка>».

=== РОБОЧИЙ ПРОГІН ===
🩺 Робочий прогін монітора репозиторіїв PatriotAi. Тебе запустив стартер монітора за щоденним запланованим завданням власника. Інструкція прогону — файл `automations/repo-monitor/worker.md` у твоєму репозиторії ai-lab (робоча тека сесії): прочитай його повністю й виконай. Моделі за ролями — `automations/repo-monitor/models.json` там само.
