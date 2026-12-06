# ЯК виконано (методологія прогону)
- Виконавець: `read-only-researcher`, дешевий клас, фон; 16 викликів.
- HN Algolia API — 3 запити (`claude code context`, `claude code tokens`, `agent handoff memory`) — чисто, структуровано ✅
- GitHub Search API — 2 запити (з `pushed:>2026-06-01` і без: однаковий топ-10 = усі свіжі) ✅
- Офіц. docs `code.claude.com/docs/en/costs` — найщільніше й найнадійніше джерело ✅
- 5 прямих читань першоджерел (docs, Spotify, tim-schipper, vc.ru; JetBrains — 403)
- Telegram `t.me/s/<канал>` — канали «про Claude» не мали постів за темою; прев'ю без дат ⚠️
- X / Facebook через `site:` у WebSearch — 0 сторінок ❌ · Reddit — домен заблоковано ❌

## Урок для наступного прогону (тактика → `tactics/`)
1. HN + GitHub напряму без WebSearch-розвідки: ~6 викликів дають ~80 % цінності [C].
2. Telegram шукати за ТЕМОЮ (`site:t.me/s "<тема>"`), не «канал про X».
3. X/Facebook без API не пробувати — порожньо.
4. Читати лише 2–3 найсильніші першоджерела; WebFetch з коротким промптом-екстрактором.
