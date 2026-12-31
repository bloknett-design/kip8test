#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 —第二批 адаптации после первого прогона (оба репо):
  test-task328.js — VM-мок кнопки: значок проверяется по innerHTML
  test-task363.js — окно WS_CLIENT 530000 → 560000 (правки Task 562
                    перед _renderCell сдвинули его хвост за границу —
                    тот же приём, что Task 558-adapt)
  test-task419.js — «сегодня» закреплено в loadWS (WS._todayStart →
                    15.09.2026): тест «9-ОГЭ +3 мес = 01.12.2026 —
                    будущая дата» зависел от системной даты и с
                    01.12.2026 падал (на чистом HEAD 7815/1)
  test-task562.js — мок-контекст: _CROSS_MODES в литерале; мобильный
                    CSS-тест привязан к комментарию Task 334
"""
import io
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/z/my-project/kip8test'


def edit(rel, pairs):
    path = os.path.join(ROOT, rel)
    src = io.open(path, encoding='utf-8').read()
    for old, new, label in pairs:
        n = src.count(old)
        if n != 1:
            print('  FAIL %s / %s: якорь ×%d' % (rel, label, n))
            raise SystemExit(1)
        src = src.replace(old, new)
        print('  ok  %s / %s' % (rel, label))
    io.open(path, 'w', encoding='utf-8').write(src)


edit('tests/test-task328.js', [(
    "            assertEqual(btn.html.indexOf('M5 5l14 14') !== -1, true, 'значок — сетка с чертой');\n",
    "            assertEqual(btn.innerHTML.indexOf('M5 5l14 14') !== -1, true, 'значок — сетка с чертой');\n",
    'VM: значок по innerHTML')])

edit('tests/test-task363.js', [(
    "// (~4,3 КБ в начале модуля: _isDnEventCode + три гварда\n"
    "// мероприятий в _autoDnPlan/_autoDnMaterialize) сдвинули хвост\n"
    "// _renderCell за старую границу (конец ~521,3 КБ)\n"
    "const WS_CLIENT = INDEX_SRC.slice(WS_START, WS_START + 530000);\n",
    "// (~4,3 КБ в начале модуля: _isDnEventCode + три гварда\n"
    "// мероприятий в _autoDnPlan/_autoDnMaterialize) сдвинули хвост\n"
    "// _renderCell за старую границу (конец ~521,3 КБ)\n"
    "// Task 562-adapt: окно 530000 → 560000 — режимы подсветки (меню\n"
    "// #wsCrossMenu, ~16 КБ до _renderCell: состояние, init, методы\n"
    "// Task 562) снова сдвинули хвост _renderCell за границу\n"
    "const WS_CLIENT = INDEX_SRC.slice(WS_START, WS_START + 560000);\n",
    'окно WS_CLIENT 560000')])

edit('tests/test-task419.js', [(
    "        const factory = new Function('SpreadsheetApp', 'Utils', 'Logger',\n"
    "            WS_SRC + '\\nreturn WorkSchedule;');\n"
    "        return factory(SpreadsheetApp, MOCK_UTILS, { log: () => {} });\n",
    "        const factory = new Function('SpreadsheetApp', 'Utils', 'Logger',\n"
    "            WS_SRC + '\\nreturn WorkSchedule;');\n"
    "        const host = factory(SpreadsheetApp, MOCK_UTILS, { log: () => {} });\n"
    "        // Task 562-adapt: «сегодня» закреплено (15.09.2026) — тесты\n"
    "        // считают сроки от 01.09.2026 («+3 мес = 01.12.2026 — будущая\n"
    "        // дата, не просрочена»); на системной дате после 01.12.2026\n"
    "        // проверка падала (чистый HEAD: 7815/1). Границу просрочки\n"
    "        // считает _todayStart — подменяем ТОЛЬКО её\n"
    "        host._todayStart = function() { return new Date(2026, 8, 15); };\n"
    "        return host;\n",
    '«сегодня» закреплено в loadWS')])

edit('tests/test-task562.js', [
    ("            \"_crossMode: 'cross', _crossMenuOpen: false, _cellHover: function(d) { this._lastHover = d; },\" +\n",
     "            \"_crossMode: 'cross', _CROSS_MODES: modes, _crossMenuOpen: false,\" +\n"
     "            \"_cellHover: function(d) { this._lastHover = d; },\" +\n",
     'мок-контекст: _CROSS_MODES'),
    ("        const iMob = INDEX_SRC.indexOf('@media (max-width: 1023px) {');\n"
     "        const chunk = INDEX_SRC.slice(iMob, iMob + 900);\n",
     "        const iMob = INDEX_SRC.indexOf('/* 1) кнопка подсветки — СКРЫТА на мобильном */');\n"
     "        const chunk = INDEX_SRC.slice(iMob, iMob + 500);\n",
     'мобильный CSS-тест: якорь Task 334'),
])

print('\nГотово: %s' % ROOT)
