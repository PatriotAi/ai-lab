# marathon-status — стан марафону навичок для пульта й монітора (лише читання)

**Відповідальність (одна):** дати пульту й монітору один JSON зі станом марафону злиття навичок
з редакцією Muza: прогрес N/19, стан PR (перевірки, рев'ю), черга рев'ю, кворум. **Нічого не
змінює** — ні в репо, ні на GitHub: жодних коментарів, злиття, запису; з мережею говорить лише
`pr-status.py`, і лише GET-ом у три ендпоїнти (доведено тестом, секція 35).

Рішення власника 2026-12-19/20, ключ claude-night-2026-12-20-0019: кроки 1–5 (реєстр, зріз, стан PR,
кворум, тести) — тут; підключення пульта `patriotai-dashboard` (крок 6) — **не робилось**.

## Частини

| Файл | Що робить | Вхід → вихід |
|---|---|---|
| `registry.json` | реєстр 19 навичок (`marathon-registry.v1`): статус `done`/`in_progress`/`queued`, PR, гілка, `evidence`, хвиля плану, розмір і SHA256 Muza, якщо відомі | — (ведеться руками) |
| `status.py` | **контракт для пульта** `marathon-status.v1`: зводить реєстр + стан PR + кворум, ловить дрейф | файли → один JSON; код 1, якщо є `errors` |
| `pr-status.py` | `gh api` GET: `pulls/{n}`, `commits/{sha}/check-runs`, `pulls/{n}/reviews` | `OWNER/REPO#N` або `--registry` → `marathon-pr-status.v1` |
| `quorum.py` | кворум із блоків `marathon-verdict` у `docs/reviews/*.md` | `.md` → `marathon-quorum.v1`; `--require N` для гейта |

## Запуск

```bash
D=automations/marathon-status
python3 $D/pr-status.py --registry $D/registry.json --json /tmp/prs.json
python3 $D/quorum.py --pr-status /tmp/prs.json --json /tmp/quorum.json
python3 $D/status.py --pr-status /tmp/prs.json --quorum /tmp/quorum.json --repo-root . --git-ref origin/main --out /tmp/marathon-status.json
```

## Контракт `marathon-status.v1` (для пульта)

`schema` · `generated_at` · `marathon` · `repo` · `sources` (звідки й коли дані) ·
`progress` {`done`, `in_progress`, `queued`, `total`, `label` «4/19», `percent`} ·
`skills[]` {`name`, `status`, `plan_wave`, `location`, `pr`, `branch`, `ci`, `quorum`} ·
`review_queue[]` (усе `in_progress`, згруповане за PR або гілкою) {`pr`, `branch`, `skills`, `title`, `ci`,
`reviews`, `quorum`, `waiting_for`} · `quorum[]` (останній вердикт на PR) · `warnings[]` · `errors[]`.
`null` означає «не прочитано», а не «добре».

## Кворум (формула власника, 2026-12-19)

Кворум є лише тоді, коли пройдено всі 8 критеріїв: C1 security ≥ 91 · C2 reviewer ≥ 91 · C3 verify ≥ 91 ·
C4 рецензент не автор · C5 CI зелений · C6 `maintain.py verify` без помилок · C7 guard: 0 втрачено ·
C8 треди Codex закрито. Бракує поля → `unknown` → кворуму немає.

Рецензент дописує в документ рев'ю (`docs/reviews/…md`) огороджений блок з міткою `marathon-verdict`:

~~~text
```marathon-verdict
{"pr": 231, "skills": ["workflow-orchestration", "validation-mesh"], "date": "2026-12-20",
 "author": "<сесія-автор>", "reviewer": "<сесія-рецензент>",
 "scores": {"security": 93, "reviewer": 92, "verify": 95},
 "ci": "green", "maintain_verify_errors": 0, "guard_lost": 0, "codex_threads_open": 0}
```
~~~

Новіший за `date` вердикт на той самий PR перекриває старіший. З `--pr-status` живий CI перекриває
задекларований.

## Межі (відомий борг — названо)

- **C6, C7, C8 — зі слів рецензента**, не з живих даних: стан тредів Codex не видно через три дозволені
  ендпоїнти, а `maintain.py verify` і guard проганяються в сесії автора. Живим перевіряється лише C5 (CI).
- C4 порівнює рядки «автор»/«рецензент» з вердикту; що це справді різні сесії, інструмент не доводить.
- `check-runs` не бачить старих commit statuses (`statuses` API); CI цього репо — GitHub Actions, тобто check-runs [C].
- `registry.json` ведеться руками; `status.py` ловить розходження з GitHub (`done`, а PR не злитий) і з
  `git log` (`--git-ref`: merge-коміт «Merge pull request #N » або squash із заголовком на «(#N)»), а
  застарілий `in_progress` при злитому PR — лише попередження.
- `in_progress` без гілки й PR дозволено лише з полем `evidence` (звідки відомо, що робота йде, — напр.
  слово власника); такий запис у черзі рев'ю — «PR ще не відкрито».
- `pr-status.py` бачить лише репо, підключені до сесії (`gh api` поза ними → `error`, названо).
- Пару `in_progress` без номера PR не видно на GitHub, доки номер не внесено в реєстр.

## Як змінювати

- Статус навички змінився → правка `registry.json` (+ `updated`) у тому ж коміті, що й злиття/відкриття PR.
- Нове правило перевірки → код + випадок у `tests/run-tests.sh` секція 35 (зламане ловить, чисте мовчить).
- Вимкнути — просто не запускати: розкладу, хуків і запису назовні немає.
