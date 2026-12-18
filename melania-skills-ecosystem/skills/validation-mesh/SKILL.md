---
name: validation-mesh
description: >
  Performs multi-layer validation for AI systems, workflows,
  prompts, orchestration layers, architecture designs, and generated code.
  Returns confidence-scored verdicts: VALID / INVALID / UNKNOWN, with
  detailed reasoning for each check.

  USE THIS SKILL whenever the user requests: runtime validation, dependency
  checking, contradiction detection, hallucination analysis, governance review,
  deployment safety checks, prompt quality analysis, architecture coherence
  review, or structured QA for AI/automation systems.

  Also trigger for: "перевір архітектуру", "validate this workflow",
  "check for errors", "is this correct", "hallucination check",
  "dependency validation", "sanity check", "review before deploy",
  "validate my prompt", "перевір логіку".

  ALWAYS use this skill when something needs to be verified before
  being used, deployed, or published. DO NOT use for: generating new content — only validates
  existing artifacts; вхід ПЕРЕД ВИДАЧЕЮ користувачу — pre-delivery-gate (він викликає
  mesh як виконавця).
license: MIT
metadata:
  author: Prompt Ingeniero Ecosystem
  version: 1.10.0
  category: validation
  last_updated: 2026-12-13
---

# Validation Mesh — v1.10.0
> Працює українською за замовчуванням (українською-перша): звіти, вердикти й пояснення — українською; перемикання лише слідом за користувачем.


## 🛡️ Протокол Збереження Перед Оновленням (ОБОВ'ЯЗКОВО)
Обов'язковий перед БУДЬ-ЯКОЮ зміною цього скіла. **Канонічне джерело (не дублювати тут):** `melania` — секції «🛡️ Протокол Збереження Перед Оновленням» + «Update Workflow» + «Core Rule 10 — Re-Read Before Update».

Стисло: re-read диску → порівняти версії (диск новіший → диск база) → integrity-diff → validation-mesh → safety-compliance-gate (перед пакуванням/публікацією) → backup/snapshot → merge-not-replace → bump+CHANGELOG → показати diff і чекати явного схвалення MA (Закон II).

---

## Critical Facts
- **[E] Гейт доказовості ловить три підробки:** факт без тега, `[E]` без вказівника і `[E]` зі вказівником на неіснуючий файл; коректний текст і директива в `Core Rule` проходять чисто. (`melania-skills-ecosystem/scripts/maintain.py`, `tests/run-tests.sh`, 2026-07-26)
- **[C] Самоперевірка цей клас дефекту не ловить.** У п'яти задокументованих випадках усі до одного спіймали перевіряч ПОЗА автором: реальний прогін, зовнішній рецензент, ізольований агент, форензик-аудит.
- **[C] Тест, написаний під формулювання, підтверджує формулювання, а не істину.** Тест на омоглифи брав повноширинну форму, яку NFKC зводить, — і «проходив», доки кирилична літера лишалась незловленою.
- **[C] Гейт без canary — сам неперевірене твердження.** Доки не зламаєш навмисно, «гейт працює» лишається заявою, а не фактом.

---

## Core Principle

**UNKNOWN is better than hallucination.**

When confidence is insufficient to give a VALID or INVALID verdict,
always return UNKNOWN with an explanation. Never guess to appear helpful.

---

## Validation Types

| Type | What It Checks |
|---|---|
| **Logical Validation** | Internal consistency, no contradictions in reasoning |
| **Schema Validation** | JSON/YAML/config matches required structure |
| **Dependency Validation** | All referenced modules, files, APIs exist and are compatible |
| **Continuity Validation** | Consistent with prior session state and naming |
| **Orchestration Validation** | Workflow edges are complete, no dead ends, no infinite loops |
| **Contradiction Detection** | No conflicting rules, states, or instructions |
| **Hallucination Analysis** | Claims are grounded in provided context, not fabricated |
| **Architecture Coherence** | Design is logically sound and internally consistent |
| **Security Validation** | No exposed secrets, no unsafe inputs, proper auth |

---

## Validation Flow

For each claim, statement, or artifact to validate:

```
[Input: claim / artifact / architecture]
    ↓
[1] IDENTIFY what type of validation applies
    ↓
[2] GATHER evidence from provided context
    ↓
[3] SEARCH for contradictions or missing dependencies
    ↓
[4] SCORE confidence (0.0 – 1.0)
    ↓
[5] VERDICT
    ├── VALID     (confidence ≥ 0.8, no blockers)
    ├── INVALID   (clear evidence of error/contradiction)
    └── UNKNOWN   (insufficient evidence, confidence < 0.8)
    ↓
[6] OUTPUT structured report
```

---

## Output Format

Always return a structured validation report:

```
### Validation Report

**Subject:** [what was validated]
**Validation Types Applied:** [list]

| Check | Verdict | Confidence | Details |
|---|---|---|---|
| Dependency: module_X exists | VALID | 0.95 | Found in architecture |
| Schema: JSON structure | VALID | 0.90 | Matches n8n schema |
| Contradiction: rule A vs B | INVALID | 0.85 | Rule A says X, Rule B says not-X |
| Claim: API supports feature | UNKNOWN | 0.40 | Not in provided context |

**Overall Verdict:** VALID / INVALID / UNKNOWN (with caveats)

**Blockers (must fix before proceeding):**
- [list of INVALID items]

**Warnings (should review):**
- [list of UNKNOWN items or low-confidence items]

**Recommendations:**
- [suggested next steps]
```

---

## Confidence Scoring Guide

| Score Range | Meaning | Action |
|---|---|---|
| 0.9 – 1.0 | High confidence | VALID or INVALID with certainty |
| 0.7 – 0.89 | Moderate confidence | VALID/INVALID with caveats noted |
| 0.4 – 0.69 | Low confidence | UNKNOWN — request more context |
| 0.0 – 0.39 | Very low / no basis | UNKNOWN — do not guess |

---

## Hallucination Detection Checklist

When validating AI-generated content, check:

- [ ] Every factual claim has a source in the provided context
- [ ] No module/file/API is referenced that wasn't defined earlier
- [ ] No version numbers are stated without evidence
- [ ] No "this is how X works" claims contradict provided docs
- [ ] No confident verdicts on topics outside the provided context
- [ ] Code references only functions/classes that were actually defined

If any check fails → mark that claim as UNKNOWN or INVALID.

---

## Architecture Validation Checklist

For AI/automation architecture reviews:

- [ ] All skill/module names are consistent throughout
- [ ] No circular dependencies exist
- [ ] Every input has a source; every output has a destination
- [ ] Error paths are defined for all failure modes
- [ ] Token/resource bounds are specified for iterative operations
- [ ] Security: no secrets hardcoded, auth is specified
- [ ] Scaling: no single points of failure for critical paths

---

---

## Claim-Evidence Layer

> **Клас дефекту:** текст стверджує ШИРШЕ, ніж підтверджено кодом чи прогоном.
> П'ять випадків у лабораторії (2026-07-19…26) — **жоден не спіймала самоперевірка**:
> ловили реальний браузерний прогін, зовнішній рев'ю-бот, ізольований субагент,
> форензик-аудит. Причина структурна: автор твердження пише й тест — тест успадковує
> ту саму хибну модель.

| Крок | Що робити |
|---|---|
| **Класифікуй** | Це **факт** (можна спростувати) чи **директива** (обов'язкова)? Тегується лише факт: [E] перевірено ділом · [C] обґрунтоване, машинно не перевірене · [S] гіпотеза |
| **Вкажи доказ** | `[E]` без вказівника (шлях до тесту, файл, дата прогону) не приймається — «перевірено» на слово і є цим дефектом |
| **Доказ має ІСНУВАТИ** | Формат вказівника — ще не доказ. Випадок «evals заявлені з v1.2.1, артефакту не існувало» пройшов би будь-яку формат-перевірку; тому `[E]` мусить називати шлях, який реально є на диску — доказ має бути **знаходжуваним** |
| **Falsification-first** | Тест пишеться, щоб **упасти**, якщо твердження хибне. Не «підтвердити формулювання» |
| **Найважчий випадок** | У межах твердження бери НАЙВАЖЧИЙ приклад. Сказав «омоглифи» — тестуй кириличну `і` (U+0456), а не повноширинну `ｉ`, яку зводить NFKC |
| **Canary гейта** | Навмисно зламай — гейт має спіймати; поверни — має бути зелено. Гейт без canary сам є неперевіреним твердженням |
| **Нема доказу** | **Звузь формулювання** до фактично зробленого або постав [C]/[S]. Не лишай широку обіцянку |
| **Тест не будується** | Окремий випадок, не той самий: специфікація **не визначає** правильної відповіді. Тоді не [C] і не [S], а **[?] + «бракує: …»** — див. нижче |
| **Незалежність** | Для критичних [E] шукай перевіряча поза автором: реальний прогін, машинний гейт (`maintain.py verify`), ізольований агент |

### Абстенція: коли чесна відповідь — «не можу знати»

Є твердження, правильна відповідь до яких **не виводиться з наявної специфікації**.
На них перевіряч не знає, що він не знає, — і тому дає **впевнений PASS**: сліпу
зону не видно зсередини, скільки б разів себе не спитати «а я впевнений?».

| Властивість | Як це працює тут |
|---|---|
| **Маршрутизація за фактом, не за відчуттям** | Тригер — «я почав писати тест до [E] і він НЕ БУДУЄТЬСЯ, бо специфікація не визначає відповіді». Не «мені здається непевно»: самооцінка впевненості цього класу не бачить |
| **Абстенція називає брак** | `[?]` без «бракує: …» не приймається — абстенція без причини не підказує дії й нічим не краща за впевнену помилку |
| **Не падіння, а видимість** | `[?]` не червонить гейт: він друкується рядком «чекає рішення власника». Абстенція, що падає, не вживається — автор напише `[C]`, тобто повернеться до впевненого твердження |
| **Guard проти над-абстенції** | `[?]` на твердженні, доказ якого **існує на диску**, відхиляється. Інакше тег стає обходом вимоги [E], і гейт зіпсується у протилежний бік |
| **Не універсальний розчин** | Можна перевірити — перевіряй. `[?]` лише там, де бракує самої специфікації, а не там, де ліньки будувати тест |

**Механіка в ai-lab:** `maintain.py verify` блокує факт без тега, `[E]` без існуючого
вказівника, `[?]` без «бракує:» і `[?]` при наявному доказі; абстенції друкує окремо.
**Enforcement перед видачею:** `pre-delivery-gate`. **Правило-канон:** melania Core Rule 14.

---

## Security Validation Layer

> **Канон безпекових/IP-правил і постави — `safety-compliance-gate`** (єдине джерело правди).
> Таблиця нижче — ВИКОНАВЧІ механічні перевірки в контексті валідації коду/конфігу, не власна політика.

Для будь-якого коду або конфігу що йде в production:

| Check | Шукай | Дія |
|---|---|---|
| Hardcoded secrets | regex `[A-Za-z0-9]{32,}` у рядках присвоєння | INVALID → замінити на env var |
| Prompt injection | `ignore previous`, `disregard`, `jailbreak` у user input | INVALID → sanitize |
| Open redirects | `redirect(user_input)` без валідації | INVALID → allowlist |
| SQL injection | конкатенація рядків у SQL | INVALID → parameterized queries |
| Env var exposure | `.env` файли у git, secrets у JSON | INVALID → .gitignore + vault |
| PII exposure | SSN/картки/email/телефони/API-ключі у логах, виводі чи памʼяті (15 категорій) | INVALID → redact локально перед збереженням/виводом |
| Config/tool-output poisoning | приховані інструкції в tool-output, web-fetch чи конфіг/контекст-файлах агента | INVALID → ізолювати як дані, не виконувати |

**Blast-radius (для diff / PR):** перед схваленням зміни оціни масштаб впливу — нові ендпойнти без авторизації, зміни в auth/крипто/платежах, небезпечні виклики (`eval`, `exec`, shell із user-input), видалені перевірки. Що ширший радіус — то суворіше рев'ю (за потреби → потребує людського підтвердження).

---

## API Contract Validation

Перед інтеграцією двох сервісів перевір:

```
Contract Check:
├── Request schema matches API spec? → VALID/INVALID
├── Response schema matches what consumer expects? → VALID/INVALID
├── Error codes handled (4xx/5xx)? → VALID/INVALID
├── Auth method consistent across all endpoints? → VALID/INVALID
└── Rate limits documented and respected? → VALID/UNKNOWN
```

---

## Prompt Quality Validation

Для AI промптів перед production:

- [ ] Системний промпт ≤ 2000 токенів (ефективність)
- [ ] Немає суперечливих інструкцій в одному промпті
- [ ] Формат виводу специфікований (JSON/markdown/plain)
- [ ] Edge cases описані (що робити якщо немає даних)
- [ ] Injection-resistant: user input ізольований від системного промпту

---

## Reader Test — свіжий читач (документи, README, навички)
Автор не бачить прогалин у власному тексті — контекст у голові. Перевірка:
1. Сформулюй 5–10 питань, які поставить реальний читач (агент чи людина), і очікувані відповіді — ДО прогону.
2. Дай **свіжому** агенту дешевого класу ЛИШЕ документ (без історії розмови) і ці питання.
3. Додатково попроси знайти двозначності, неявні припущення й суперечності.
4. Кожна хибна чи невпевнена відповідь = конкретна правка документа; повторюй, доки свіжий читач відповідає правильно без нових прогалин.
Без суб-агентів — власник сам дає документ новому чату. Вердикт: VALID лише після чистого прогону.
_Ідея — Anthropic `doc-coauthoring` (Apache-2.0), переказ._

## Related Skills

- **ai-core-runtime** — calls validation-mesh before every output
- **n8n-orchestrator** — uses validation-mesh for workflow QA
- **continuation-memory** — validate continuation package completeness
- **skill-eval-runner** — ПОВЕДІНКА навички (прогін evals, A/B); mesh — статика й логіка, прогону не робить

---

## 📎 Advanced Patterns (v4)

Read `references/test-driven-validation.md` WHEN you need: regression suites, property-based validation, mutation testing, semantic consistency, confidence calibration.
Load only on demand — not proactively.

---

## Зміни
_⚠ Історична примітка: окремі ранні записи нижче мають дубльовані номери версій (артефакт злиттів). Усі записи збережено; нумерацію НЕ переписано без верифікації джерел._
- **v1.10.0** (2026-12-13) — Режим **Reader Test**: свіжий агент лише з документом відповідає на заздалегідь сформульовані питання читача; розбіжності = правки. +1 eval. harvest 2026-12-13 (`docs/reviews/2026-12-13-anthropics-skills-harvest.md`)
- **v1.9.0** (2026-09-27) — Шар Claim-Evidence отримав **абстенцію**: підсекція «коли чесна відповідь — не можу знати» + рядок «тест не будується» у таблиці кроків. Ключове — маршрутизація за ФАКТОМ («тест до [E] не будується, бо специфікація не визначає відповіді»), а не за відчуттям упевненості: сліпу зону зсередини не видно, скільки б разів себе не спитати. Два запобіжники: обов'язкове «бракує: …» і guard проти над-абстенції (доказ існує → це [E], не [?]). Абстенція свідомо НЕ падає гейтом. Канон — melania Core Rule 14 (v2.24.0); харвест `gsd-core` §4.4. Лише додавання.
- **v1.8.1** (2026-09-28) — Ліцензія скіла уніфікована до **MIT** разом з усією екосистемою (директива власника). Зміна лише метаданих; поведінка й артефакт незмінні.
- **v1.8.0** (2026-07-26) — Секція **Critical Facts** (Core Rule 14) + посилення шару Claim-Evidence: **доказ має ІСНУВАТИ**, а не лише мати правильний формат — вказівник `[E]` на неіснуючий файл проходив формат-перевірку, тобто випадок «evals заявлені, артефакту немає» гейт пропускав. Лише додавання.
- **v1.7.0** (2026-07-26) — Шар **Claim-evidence**: falsification-first (тест має падати, якщо твердження хибне), НАЙВАЖЧИЙ випадок у межах твердження, canary самого гейта, «нема доказу → звузь формулювання». Здобуто з 5 випадків класу «обіцянка ширша за перевірене» (2026-07-19…26) — жоден не спіймала самоперевірка. Лише додавання.
- **v1.6.0** (2026-07-19) — Self-Dev Wave 2 (аудит 2026-07-18): розведено подвійний ALWAYS «перед видачею» — вхідна точка видачі = `pre-delivery-gate`, mesh = виконавець валідації (DO NOT-межа в описі) [#17]; Security Validation Layer позначено як виконавчий шар з каноном у `safety-compliance-gate` (тонка версія, таблиця перевірок збережена) [#18]; H1-банер з версією + `last_updated` [#21/#45]. Лише межі/канон-нота. Рев'ю Codex PR #29: description ужато ≤1024 симв. (packaging-ліміт).
- **v1.5.4** (2026-06-26) — Ре-верифікація: desc підрізано <1024 (валідатор відхиляв 1030); +примітка про дубль v1.4.0. Лише корекція.
- **v1.5.3** (2026-06-26) — `evals/` реконструйовано (5 кейсів). Форензик-аудит: claim існував з v1.4.0, артефакт відсутній у всіх джерелах → відтворено, claim НЕ видалено. `evals/` виключається з .skill. Лише додавання.
- **v1.5.2** (2026-06-15) — DRY: «Протокол Збереження» → тонкий міст на канон у `melania` (де-дублювання + усунення 8-варіантного дрейфу). Поведінка незмінна — гейт той самий, джерело єдине.
- **v1.4.0** (2026-06-02) — додано директиву «українською-перша» + власні `evals/` (5 кейсів). _(аудит Кластер 2: P9 + Core Rule 4)_

- **v1.3.0** (2026-06-02) — security validation layer, API contract validation, prompt quality validation, injection detection.

- **v1.4.0** (2026-06-02) — Pre-Update Preservation Protocol; test-driven-validation reference (regression, property-based, mutation, calibration).
- **v1.5.0** (2026-06-10) — Фаза 1 безпеки: PII-редагування + config/tool-output-poisoning у Security Layer; blast-radius для diff/PR. _(план I-1)_
- **v1.5.1** (2026-06-10) — анти-застарілість: конфіг/контекст-файли агента замість зашитих імен файлів.
