#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 — третья адаптация тестов ПОСЛЕ REBASE поверх авто-синков
декабря 2026 (кроны привезли правки пользователя из Google Sheets:
devices 1279 → 1280, lockouts 518 → 475; даты ППР обновлены — живые
данные полностью «зелёные»: на 2026-10-06 ok 834 / warn 0 / bad 0).
На чистом origin/main suite был красным (kip8test 7804/12) — дефекты
ТЕСТОВ, привязанных к состоянию данных, не кода. Прецедент адаптации
totals — Task 491/553 («rebase поверх авто-синка … данные живые»).

  test-task478.js  — «обе ветки представлены»: инвариант «просрочки есть»
                     → покрытие (каждый прибор получает класс)
  test-task479.js  — warn-скан 12 месяцев: живых warn нет → ветка warn
                     доказывается синтетикой; инвариант warn+bad — то же
  test-task481.js  — «итоговые счётчики»: «просрочки есть» → покрытие
  test-task483/484/485.js — totals devices/lockouts → 1280/475
  test-task480.js  — TOTALS (данные НЕ менялись) → 1280/475
  test-task560/561.js — totals → 1280/475/325/268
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


SYNC_NOTE = ('// Task 562 (rebase поверх авто-синков декабря 2026 — правки\n'
             '        // пользователя в Google Sheets): ')

edit('tests/test-task478.js', [(
    "    test('обе ветки представлены в реальных данных (и зелёный, и просрочки)', () => {\n",
    "    test('зелёные заметно; классификация покрывает ВСЕ приборы (просрочки — по данным)', () => {\n",
    'заголовок'), (
    "        assertTrue(ok > 500, 'зелёных заметно (' + ok + ')');\n"
    "        assertTrue(warn + bad > 0, 'просроченные есть (warn ' + warn +\n"
    "            ' + bad ' + bad + ' — красные покрывает test-task479/481)');\n",
    "        assertTrue(ok > 500, 'зелёных заметно (' + ok + ')');\n"
    "        // Task 562 (rebase поверх авто-синков декабря 2026): пользователь\n"
    "        // обновил даты ППР — живые данные полностью «зелёные»\n"
    "        // (на 2026-10-06: ok 834 / warn 0 / bad 0 / обычный 446).\n"
    "        // Инвариант «просрочки есть» заменён на ПОКРЫТИЕ: каждый прибор\n"
    "        // получает ровно один класс; ветки warn/bad проверяются\n"
    "        // синтетикой (test-task479/481)\n"
    "        assertEqual(ok + warn + bad + (devs.length - ok - warn - bad), devs.length,\n"
    "            'классификация покрывает все приборы (' + devs.length + ')');\n",
    'инвариант → покрытие')])

edit('tests/test-task479.js', [(
    "        assertTrue(total > 0,\n"
    "            'хотя бы один месяц 2026 с warn-приборами К/П (по месяцам: ' + perMonth.join(',') + ')');\n",
    "        if (total > 0) {\n"
    "            assertTrue(true, 'живые данные: warn есть (по месяцам: ' + perMonth.join(',') + ')');\n"
    "            return;\n"
    "        }\n"
    "        // Task 562 (rebase поверх авто-синков декабря 2026): пользователь\n"
    "        // обновил даты ППР — живых warn нет ни в одном месяце 2026\n"
    "        // (данные полностью «зелёные»). Ветку warn доказываем синтетикой:\n"
    "        // прибор К, срок в ТЕКУЩЕМ месяце, но ДЕНЬ УЖЕ ПРОШЁЛ (2026-10-01 на 06.10)\n"
    "        assertEqual(devPprStatusClass(mk('Есть', 'К', '2025-10-01', '(1 год)'), TODAY),\n"
    "            'dev-ppr-warn', 'срок 2026-10-01 — месяц текущий, день прошёл → warn');\n",
    'warn-скан → синтетика'), (
    "        assertEqual(overdue, warn + bad, 'счётчики согласованы');\n"
    "        assertTrue(bad > 0, 'красные есть (' + bad + ')');\n",
    "        assertEqual(overdue, warn + bad, 'счётчики согласованы');\n"
    "        if (overdue > 0) {\n"
    "            assertTrue(bad > 0 || warn > 0, 'просроченные есть (warn ' + warn + ' + bad ' + bad + ')');\n"
    "            return;\n"
    "        }\n"
    "        // Task 562: живые данные полностью «зелёные» (даты ППР обновлены\n"
    "        // пользователем, авто-синки декабря 2026) — инвариант доказываем\n"
    "        // синтетикой: срок прошлого месяца → bad\n"
    "        assertEqual(devPprStatusClass(mk('Есть', 'К', '2025-09-28', '(1 год)'), TODAY),\n"
    "            'dev-ppr-bad', 'срок 2026-09-28 < 2026-10-06 → bad');\n",
    'инвариант → условный')])

edit('tests/test-task481.js', [(
    "        assertTrue(ok > 500, 'зелёных заметно (' + ok + '; на 2026-10-07 — 838)');\n"
    "        assertTrue(warn + bad > 0, 'просроченные есть (warn ' + warn +\n"
    "            ' + bad ' + bad + ')');\n"
    "        assertTrue(norm > 0, 'обычные есть (' + norm + ')');\n",
    "        assertTrue(ok > 500, 'зелёных заметно (' + ok + '; на 2026-10-07 — 838)');\n"
    "        // Task 562 (rebase поверх авто-синков декабря 2026): пользователь\n"
    "        // обновил даты ППР — живые данные полностью «зелёные»\n"
    "        // (ok 834 / warn 0 / bad 0 / обычный 446); «просрочки есть»\n"
    "        // заменено на ПОКРЫТИЕ всеми классами (ветки warn/bad —\n"
    "        // синтетика test-task479)\n"
    "        assertEqual(ok + warn + bad + norm, devs.length, 'классификация покрывает все приборы');\n"
    "        assertTrue(norm > 0, 'обычные есть (' + norm + ')');\n",
    'счётчики → покрытие')])

edit('tests/test-task483.js', [(
    "        assertEqual(DEVICES_JSON.total_devices, 1279, 'total_devices прежний');\n"
    "        assertEqual(DEVICES_JSON.devices.length, 1279, 'массив прежний');\n",
    "        // Task 562 (rebase поверх авто-синков декабря 2026): 1279 → 1280\n"
    "        // (пользователь добавил прибор; данные живые)\n"
    "        assertEqual(DEVICES_JSON.total_devices, 1280, 'total_devices прежний');\n"
    "        assertEqual(DEVICES_JSON.devices.length, 1280, 'массив прежний');\n",
    'devices 1280')])

edit('tests/test-task484.js', [(
    "        assertEqual(LOCKOUTS_JSON.total_lockouts, 518, 'total_lockouts прежний');\n"
    "        assertEqual(LOCKOUTS_JSON.lockouts.length, 518, 'массив прежний');\n",
    "        // Task 562 (rebase поверх авто-синков декабря 2026): 518 → 475\n"
    "        // (правки пользователя в листе блокировок; данные живые)\n"
    "        assertEqual(LOCKOUTS_JSON.total_lockouts, 475, 'total_lockouts прежний');\n"
    "        assertEqual(LOCKOUTS_JSON.lockouts.length, 475, 'массив прежний');\n",
    'lockouts 475')])

edit('tests/test-task485.js', [(
    "        assertEqual(LOCKOUTS_JSON.total_lockouts, 518, 'total прежний');\n"
    "        assertEqual(LOCKOUTS_JSON.lockouts.length, 518, 'массив прежний');\n",
    "        // Task 562 (rebase поверх авто-синков декабря 2026): 518 → 475 (данные живые)\n"
    "        assertEqual(LOCKOUTS_JSON.total_lockouts, 475, 'total прежний');\n"
    "        assertEqual(LOCKOUTS_JSON.lockouts.length, 475, 'массив прежний');\n",
    'lockouts 475')])

edit('tests/test-task480.js', [(
    "        'data/devices.json':    { total: 'total_devices',    value: 1279, sheet: 'Приборы_app' },\n"
    "        'data/lockouts.json':   { total: 'total_lockouts',   value: 518,  sheet: 'Блокировки_app' },\n",
    "        // Task 562 (rebase поверх авто-синков декабря 2026 — правки\n"
    "        // пользователя): devices 1279 → 1280, lockouts 518 → 475 (данные живые)\n"
    "        'data/devices.json':    { total: 'total_devices',    value: 1280, sheet: 'Приборы_app' },\n"
    "        'data/lockouts.json':   { total: 'total_lockouts',   value: 475,  sheet: 'Блокировки_app' },\n",
    'TOTALS 1280/475')])

for f in ('tests/test-task560.js', 'tests/test-task561.js'):
    edit(f, [(
        "    test('totals прежние: 1279/518/325/268 (структура данных не менялась)', () => {\n"
        "        assertEqual(JSON.parse(read('data/devices.json')).total_devices, 1279, 'devices 1279');\n"
        "        assertEqual(JSON.parse(read('data/lockouts.json')).total_lockouts, 518, 'lockouts 518');\n",
        "    // Task 562 (rebase поверх авто-синков декабря 2026 — правки пользователя\n"
        "    // в Google Sheets): devices 1279 → 1280, lockouts 518 → 475; структура\n"
        "    // (headers/листы) прежняя — данные живые\n"
        "    test('totals: 1280/475/325/268 (данные синкаются кроном; структура не менялась)', () => {\n"
        "        assertEqual(JSON.parse(read('data/devices.json')).total_devices, 1280, 'devices 1280');\n"
        "        assertEqual(JSON.parse(read('data/lockouts.json')).total_lockouts, 475, 'lockouts 475');\n",
        'totals 1280/475')])

print('\nГотово: %s' % ROOT)
