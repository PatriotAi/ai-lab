# skills/ — каталог навичок

Тут лежить **версіонований source** навичок лабораторії. Навичка (skill) — це
інструкція-автоматизація для Claude Code: коли і як виконати повторюване завдання.

## Як це працює
- **Канонічне джерело:** `.claude/skills/<name>/SKILL.md` — версіоноване в git
  (рев'ю, історія) і водночас активне: Claude Code підхоплює навички звідти
  (проєктні) або з `~/.claude/skills/` (глобальні).
- **Цей каталог (`skills/`)** — індекс: перелік активних навичок і правила створення.

## Формат
Кожна навичка = тека з `SKILL.md`. Шаблон — [`../templates/skill.md`](../templates/skill.md).
Ключове — поле `description`: **чіткий тригер**, коли навичку застосовувати.

## Активні навички
- `skill-new` — фабрика навичок: `.claude/skills/skill-new/SKILL.md`. Виклик: `/skill-new`.
- `translate-uaen` — двомовна локалізація UA⇄EN з глосарієм. Виклик: `/translate-uaen`.
- `experiment` — запуск і ведення експерименту за методологією. Виклик: `/experiment`.
- `content-pipeline` — контент від теми до двомовного артефакту. Виклик: `/content-pipeline`.
- `publish` — текст → Canva-картка → прев'ю на Vercel. Виклик: `/publish`.
- `weekly-review` — щотижнева ретроспектива за фактами. Виклик: `/weekly-review`.
- `gmi-audit` — аудит AI/когнітивної системи на повноту інваріантів GMI (карта «є / бракує»). Виклик: `/gmi-audit`.
- `chrome-modern-web-architect` — архітектура фронтенду й Core Web Vitals (`LCP`, `INP`, `CLS`). Виклик: `/chrome-modern-web-architect`.
- `universal-aistudio-build-and-release` — збірка Android/Web у Google AI Studio, `GIT_ASKPASS`, GitHub Releases CI/CD. Виклик: `/universal-aistudio-build-and-release`.
- `markdown-dashboard-architect` — динамічні Markdown/PARA+/Obsidian/Dataview дашборди. Виклик: `/markdown-dashboard-architect`.
- `omni-orchestrator-multimodal` — мультимодальний архітектор (`audio`/`video`/`image`/ADL) та EPOS `L0–L7`. Виклик: `/omni-orchestrator-multimodal`.
- `cln-agentpay-orchestrator` — математичне й економічне моделювання AVM / DAG / AgentPay (без платного шлюзу). Виклик: `/cln-agentpay-orchestrator`.
- `preliminary-processing` — первинна нормалізація та очищення сирих логів/даних до запуску задач. Виклик: `/preliminary-processing`.
- `hypermind-phd-brainstorming` — глибока ідеація (First Principles, TRIZ, SCAMPER, 6 капелюхів). Виклик: `/hypermind-phd-brainstorming`.
- `pocket-nano-agent` — мобільний/офлайн/голосовий адаптивний симбіонт із `CHILD_GUARDIAN`. Виклик: `/pocket-nano-agent`.
- `epistemic-curiosity-evolution` — епістемічна діагностика білих плям і контрольні точки на стиках сервісів. Виклик: `/epistemic-curiosity-evolution`.

## Нові навички
Каталог roadmap-навичок вичерпано — усі активні. Нові створюємо через `/skill-new`
(повторюване завдання → навичка → запис у `docs/learnings.md`).
