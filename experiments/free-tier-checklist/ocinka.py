#!/usr/bin/env python3
"""Оцінює відповідь на zavdannya.md: python3 ocinka.py vidpovid.txt  (або '-' для вставки).
Самоперевірка: python3 ocinka.py --self-test. Без мережі й моделей.
Код виходу: 0 — розібрано, 1 — самоперевірка впала, 2 — формат не розібрано, 3 — нема аргументу чи файлу."""
import json, re, sys
KEY = {1:0,2:0,3:0,4:1,5:0,6:1,7:0,8:1,9:1,10:0,11:0,12:1,13:0,14:0,15:1,16:0,17:1,18:1,19:0,20:0,21:0,22:1,23:0,24:0,25:0}


def grade(t):
    """(кількість правильних | None, помилки, чи відповідь без зайвого тексту)"""
    found = re.findall(r'\{[^{}]*\}', t, re.S)
    try:
        a = {int(k): v for k, v in json.loads(found[-1]).items()}
        assert set(a) == set(KEY) and all(isinstance(v, bool) for v in a.values())
    except Exception:  # noqa: BLE001 — будь-який зламаний формат означає «не розібрано»
        return None, [], False
    bad = [i for i in KEY if a[i] != bool(KEY[i])]
    return 25 - len(bad), bad, len(found) == 1 and t.strip() == found[-1].strip()


def self_test():
    j = lambda f: json.dumps({str(k): f(k) for k in KEY})
    ok = j(lambda k: bool(KEY[k]))
    cases = [(ok, (25, True)), ('Ось: ' + ok, (25, False)), (j(lambda k: True), (sum(KEY.values()), True)),
             (j(lambda k: False), (25 - sum(KEY.values()), True)), (j(lambda k: bool(KEY[k]) != (k == 7)), (24, True)),
             ('нема', (None, False)), ('{"1": true}', (None, False)), (j(lambda k: 'true'), (None, False))]
    bad = [n for n, (t, want) in enumerate(cases) if (grade(t)[0], grade(t)[2]) != want]
    if grade(cases[4][0])[1] != [7]:  # перелік помилок теж має бути точним
        bad.append('перелік помилок')
    print('САМОПЕРЕВІРКА', 'ПРОЙДЕНА' if not bad else f'ВПАЛА: {bad}', f'({len(cases)} випадків)')
    return bool(bad)


if __name__ == '__main__':
    if sys.argv[1:] == ['--self-test']:
        sys.exit(self_test())
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(3)
    try:
        text = sys.stdin.read() if sys.argv[1] == '-' else open(sys.argv[1], encoding='utf-8').read()
    except OSError as e:
        print(f'Файл не прочитано: {e}')
        sys.exit(3)
    n, bad, exact = grade(text)
    if n is None:
        print('НЕ РОЗІБРАНО: потрібен один JSON з 25 відповідями true/false')
        sys.exit(2)
    print(f'правильно {n}/25; помилки: {bad or "немає"}; формат відповіді: {"точний" if exact else "із зайвим текстом"}')
