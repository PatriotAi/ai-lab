#!/bin/bash
# session-start.sh — SessionStart-хук лабораторії ai-lab.
# Єдина відповідальність: підвантажити робочий контекст на старті сесії
# (мова/безпека, активні навички, статус docs/PLAN.md, останній висновок
# docs/learnings.md). Бутстрап pre-commit — окремо: scripts/setup.sh.
# Активується через ../../.claude/settings.json. Ідемпотентний, неінтерактивний.
# Вимкнути: прибрати блок SessionStart у settings.json.
set -euo pipefail

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "$PROJECT_DIR" || exit 0

# Вхід хука (JSON у stdin: source, transcript_path…). Читаємо лише не з термінала й з лімітом,
# щоб ручний запуск чи тест без stdin не завис.
HOOK_INPUT=""
if [ ! -t 0 ]; then
  if command -v timeout >/dev/null 2>&1; then HOOK_INPUT="$(timeout 2 cat 2>/dev/null || true)"
  else HOOK_INPUT="$(cat 2>/dev/null || true)"; fi
fi

# --- Зібрати дайджест контексту ---
build_digest() {
  printf '## Контекст лабораторії ai-lab — SessionStart\n\n'
  printf '**Мова:** спілкування українською; UA — канон, EN — дзеркало для публікацій.\n'
  printf '**Безпека:** жодних секретів у репо (лише env); перед комітом — pre-commit.\n\n'
  printf '**Дій за Робочим стандартом щозапиту (CLAUDE.md § Робочий стандарт).**\n\n'

  if compgen -G ".claude/skills/*/SKILL.md" >/dev/null 2>&1; then
    printf '**Активні навички:**\n'
    for f in .claude/skills/*/SKILL.md; do
      d="${f%/SKILL.md}"
      printf -- '- /%s\n' "${d##*/}"
    done
    printf '\n'
  fi

  # Рівень пояснень. Один рядок, бо він потрапляє в кешований префікс і
  # перечитується щоходу — довша довідка з'їла б те, заради чого існує.
  # Живе тут, а не в окремому хуці: відповідальність та сама (контекст сесії),
  # а другий процес коштував би більше за сам рядок.
  if [ -f .claude/ai-lab.json ] && command -v python3 >/dev/null 2>&1; then
    lvl="$(python3 -c 'import json;print(json.load(open(".claude/ai-lab.json")).get("explain_level","brief"))' 2>/dev/null || true)"
    if [ -n "${lvl:-}" ]; then
      printf '**Рівень пояснень:** `%s` (`.claude/ai-lab.json`). Звіти про ризик, питання про згоду й чесність про межі не скорочуються за жодного рівня.\n\n' "$lvl"
    fi
  fi

  if [ -f docs/PLAN.md ]; then
    printf '**Статус плану (docs/PLAN.md):**\n'
    grep -E '^## Фаза' docs/PLAN.md 2>/dev/null | sed 's/^## /- /' || true
    printf '\n'
  fi

  if [ -f docs/learnings.md ]; then
    last="$(grep -E '^## [0-9]{4}-[0-9]{2}-[0-9]{2}' docs/learnings.md 2>/dev/null | tail -n 1 | sed 's/^## //' || true)"
    if [ -n "${last:-}" ]; then
      printf '**Останній висновок:** %s\n\n' "$last"
    fi
  fi

  # Радар розходження: main, що пішов уперед у моїх файлах; незлиті гілки, що
  # торкаються тих самих файлів; карта паралельної роботи. Друкує лише знахідки.
  # Навіщо — виміряний дубль F-17 (docs/reviews/2026-10-09-git-substrate-audit.md).
  # Мережа лише на fetch, з тайм-аутом; збій не ламає старт сесії.
  if command -v python3 >/dev/null 2>&1 && command -v timeout >/dev/null 2>&1 \
     && [ -f scripts/check-main-drift.py ]; then
    drift="$(timeout 25 python3 scripts/check-main-drift.py --fetch --quiet --branches --inflight --pr-aware \
             --max-files 3 --max-subjects 1 2>/dev/null || true)"
    if [ -n "${drift:-}" ]; then
      printf '%s\n\n' "$drift"
    fi
  fi

  # Свіжість знімка моделей: можливості ринку старіють так само, як можливості харнесу
  # (docs/reviews/2026-10-16-tools-harvest.md). Друкує лише попередження; збій мовчить.
  if command -v python3 >/dev/null 2>&1 && [ -f melania-skills-ecosystem/scripts/maintain.py ]; then
    snap="$(python3 melania-skills-ecosystem/scripts/maintain.py snapshot-age 2>/dev/null || true)"
    if [ -n "${snap:-}" ]; then
      printf '%s\n\n' "$snap"
    fi
  fi

  # Скіли акаунта, старші за канон: дрейф «28 із 28» (2026-10-17) жив лише в уважності
  # агента. Рядок — лише коли є що сказати (дрейф або «перевірку не виконано»);
  # монтування нема чи все рівне канону — тиша.
  if command -v python3 >/dev/null 2>&1 && [ -f scripts/check-account-skills.py ]; then
    acct="$(python3 scripts/check-account-skills.py 2>/dev/null || true)"
    if [ -n "${acct:-}" ]; then
      printf '%s\n\n' "$acct"
    fi
  fi

  # Штамп переносного стандарту для звірки з уподобаннями claude.ai (черга handoff-8, п. 4).
  # Хук уподобань не бачить — їх бачить лише модель у своєму контексті, тож звіряє вона:
  # перевірено 2026-12-13, сесія мала в контексті блок «РОБОЧИЙ СТАНДАРТ» зі старим штампом.
  # Один рядок (~50 токенів); скрипт рахує штамп так само, як гейт pre-commit. Збій мовчить.
  if command -v python3 >/dev/null 2>&1 && [ -f scripts/check-portable-standard.py ]; then
    pstamp="$(python3 scripts/check-portable-standard.py --stamp 2>/dev/null | sed -n 's/^sha256:\([0-9a-f]\{12\}\)$/\1/p' || true)"
    if [ -n "${pstamp:-}" ]; then
      printf '🔖 Штамп «РОБОЧОГО СТАНДАРТУ» в репо: sha256:%s. Якщо в твоєму контексті є персональні уподобання з цим блоком, а штамп там інший — скажи власнику одним рядком, що уподобання claude.ai застаріли (оновлення — `docs/portable-standard.md`).\n\n' "$pstamp"
    fi
  fi

  # Картка відновлення: «де ми зупинились» зібрано скриптом, без жодного токена моделі.
  # Замінює перечитування файлів на старті/resume/compact (continuation-memory § «Дешеве
  # відновлення»). Лише git і файли репо; збій мовчить.
  if command -v python3 >/dev/null 2>&1 && [ -f scripts/resume-card.py ]; then
    # Без GNU timeout (macOS без coreutils) — запуск без ліміту: скрипт локальний, ~0.1 с.
    tmo=""; command -v timeout >/dev/null 2>&1 && tmo="timeout 10"
    card="$($tmo python3 scripts/resume-card.py "$PROJECT_DIR" 2>/dev/null || true)"
    if [ -n "${card:-}" ]; then
      printf '%s\n\n' "$card"
    fi
  fi

  # Автоперехід у нову сесію (continuation-memory § «Автоперехід»): після стиснення контексту —
  # явна вказівка записати пакет; на resume — попередження, якщо розмова вже за порогом.
  # Розмір контексту — з журналу розмови (жоден хук не отримує його напряму). Збій мовчить.
  if command -v python3 >/dev/null 2>&1 && [ -f scripts/session-handoff.py ]; then
    src="$(printf '%s' "$HOOK_INPUT" | python3 -c 'import sys,json
try: print(json.load(sys.stdin).get("source",""))
except Exception: print("")' 2>/dev/null || true)"
    if [ "$src" = "compact" ]; then
      printf '⚠️ **Щойно стиснуто контекст** — подробиці розмови частково втрачено. Перш ніж продовжувати: `python3 scripts/session-handoff.py pack --trigger compact --topic <тема>` → дописати рішення/наміри → `validate` → коміт і пуш → нова сесія з пакетом (стару не видаляти).\n\n'
    fi
    warn="$(printf '%s' "$HOOK_INPUT" | python3 scripts/session-handoff.py check --hook-input - 2>/dev/null || true)"
    if [ -n "${warn:-}" ]; then printf '%s\n\n' "$warn"; fi
  fi

  # Дрейф правил (рішення власника 2026-11-28): чи діють тут правила, що вже змінились у main.
  # Спершу знімок того, що сесія щойно завантажила (startup — усе, compact — CLAUDE.md, resume —
  # без змін), потім звірка з origin/main і рівень дії 1–3. Збій чи відсутність мережі — тиша.
  if command -v python3 >/dev/null 2>&1 && [ -f scripts/rules-drift.py ]; then
    tmo=""; command -v timeout >/dev/null 2>&1 && tmo="timeout 15"
    printf '%s' "$HOOK_INPUT" | python3 scripts/rules-drift.py snapshot --hook-input - >/dev/null 2>&1 || true
    drift="$(printf '%s' "$HOOK_INPUT" | $tmo python3 scripts/rules-drift.py check --fetch --hook-input - 2>/dev/null || true)"
    if [ -n "${drift:-}" ]; then printf '%s\n\n' "$drift"; fi
  fi

  if ! command -v pre-commit >/dev/null 2>&1; then
    printf '⚠️ pre-commit не встановлено — для git-хуків запусти `scripts/setup.sh`.\n\n'
  fi

  printf '_Цикл: гіпотеза → дизайн → запуск → вимір → лиши/прибери → висновок (docs/methodology.md)._\n'
}

digest="$(build_digest)"

# --- Віддати контекст у сесію (JSON additionalContext; fallback — plain stdout) ---
if command -v jq >/dev/null 2>&1; then
  jq -nc --arg ctx "$digest" \
    '{hookSpecificOutput:{hookEventName:"SessionStart", additionalContext:$ctx}}'
else
  printf '%s\n' "$digest"
fi
