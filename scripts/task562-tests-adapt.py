#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 — адаптация существующих тестов под режимы подсветки
(оба репо одним скриптом; каждый якорь — ровно 1 вхождение):
  run-all.js      — регистрация test-task562.js (блок комментария)
  test-task328.js — кнопка стала меню режимов: onclick toggleCrossMenu,
                    aria-label, состояние _crossMode (вместо _crossOn),
                    setCrossMode (вместо toggleCross), восстановление
                    kip8_ws_hl_mode_v1 + миграция, гейт `self._crossMode
                    === 'off'`, VM setCrossMode; шапка файла
  test-task378.js — гейт итогов: `!self._crossRowOn()` (вместо _crossOn)
  test-task316.js — мок-контекст: гейты _crossRowOn/_crossColOn + _crossMode
  test-task319.js — мок-контекст: то же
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


# ------------------------------------------------------------ run-all.js
edit('tests/run-all.js', [(
    "require('./test-task561.js');\nrequire('./test-deploy-url.js');\n",
    "require('./test-task561.js');\n"
    "// Task 562 (заявка: «В разделе Табель учёта рабочего времени, сделай\n"
    "// несколько режимов выбора подсветки строк и столбцов»): кнопка-иконка\n"
    "// #wsCrossBtn стала КНОПКОЙ МЕНЮ (#wsCrossMenu, 4 режима: перекрестье /\n"
    "// только строка / только столбец / без подсветки; localStorage\n"
    "// kip8_ws_hl_mode_v1, миграция kip8_ws_cross_v1=0 → off); гейты\n"
    "// _rowHover/_dayHover; SW kipia-test-v770 → v771 (kip8: v567 → v568).\n"
    "require('./test-task562.js');\n"
    "require('./test-deploy-url.js');\n",
    'регистрация test-task562.js')])

# ------------------------------------------------------------ test-task328.js
edit('tests/test-task328.js', [
    ("//   JS/VM: _crossOn (true по умолчанию); toggleCross — переключение,\n"
     "//     localStorage kip8_ws_cross_v1, aria-pressed кнопки, снятие\n"
     "//     подсветки при выключении, тост; init — восстановление из\n"
     "//     localStorage; гейт `self._crossOn === false` в mouseover-\n"
     "//     делегировании; _show/_hideGenerateTip (позиция над/под\n",
     "//   JS/VM: Task 562 ПЕРЕРАБОТАЛ кнопку в МЕНЮ РЕЖИМОВ (4 режима;\n"
     "//     тесты ниже адаптированы): _crossMode 'cross' по умолчанию\n"
     "//     (вместо _crossOn), setCrossMode (вместо toggleCross) —\n"
     "//     localStorage kip8_ws_hl_mode_v1 (прежний kip8_ws_cross_v1\n"
     "//     мигрирует), aria-pressed кнопки, снятие подсветки при смене\n"
     "//     режима, тост; init — восстановление из localStorage; гейт\n"
     "//     `self._crossMode === 'off'` в mouseover-делегировании;\n"
     "//     _show/_hideGenerateTip (позиция над/под\n",
     'шапка: JS/VM'),
    ("        assertTrue(tag.indexOf('WorkSchedule.toggleCross()') !== -1,\n"
     "            'onclick → WorkSchedule.toggleCross()');\n"
     "        assertTrue(tag.indexOf('aria-pressed=\"true\"') !== -1,\n"
     "            'начальное состояние ВКЛЮЧЕНО (aria-pressed)');\n"
     "        assertTrue(tag.indexOf('aria-label=\"Перекрёстная подсветка') !== -1,\n"
     "            'подпись для скринридеров (иконка без текста)');\n",
     "        // Task 562: кнопка стала меню режимов подсветки\n"
     "        assertTrue(tag.indexOf('WorkSchedule.toggleCrossMenu(event)') !== -1,\n"
     "            'onclick → WorkSchedule.toggleCrossMenu(event) (Task 562)');\n"
     "        assertTrue(tag.indexOf('aria-pressed=\"true\"') !== -1,\n"
     "            'начальное состояние ВКЛЮЧЕНО (aria-pressed)');\n"
     "        assertTrue(tag.indexOf('aria-label=\"Подсветка строк и столбцов') !== -1,\n"
     "            'подпись для скринридеров (иконка без текста; Task 562 — выбор режима)');\n",
     'HTML: onclick/aria-label кнопки'),
    ("    test('JS: состояние _crossOn (true по умолчанию)', () => {\n"
     "        assertTrue(/_crossOn:\\s*true/.test(INDEX_SRC),\n"
     "            '_crossOn: true — перекрестье включено по умолчанию');\n"
     "    });\n",
     "    test('JS: состояние — режим по умолчанию ПЕРЕКРЕСТЬЕ (Task 562: _crossMode)', () => {\n"
     "        assertTrue(/_crossMode:\\s*'cross'/.test(INDEX_SRC),\n"
     "            \"_crossMode: 'cross' — перекрестье включено по умолчанию\");\n"
     "    });\n",
     'JS: состояние'),
    ("    test('JS: toggleCross — переключение/сохранение/синхронизация', () => {\n"
     "        const m = methodText(WS_CLIENT, 'toggleCross');\n"
     "        assertTrue(m.length > 0, 'метод есть');\n"
     "        assertTrue(m.indexOf('this._crossOn = !this._crossOn;') !== -1,\n"
     "            'переключение состояния');\n"
     "        assertTrue(m.indexOf(\"localStorage.setItem('kip8_ws_cross_v1'\") !== -1,\n"
     "            'сохранение выбора (kip8_ws_cross_v1)');\n"
     "        assertTrue(m.indexOf(\"this._crossOn ? '1' : '0'\") !== -1,\n"
     "            'значение по состоянию');\n"
     "        assertTrue(m.indexOf(\"getElementById('wsCrossBtn')\") !== -1,\n"
     "            'кнопка синхронизируется');\n"
     "        assertTrue(m.indexOf(\"aria-pressed\") !== -1,\n"
     "            'aria-pressed кнопки');\n"
     "        assertTrue(m.indexOf('this._cellHover(null);') !== -1,\n"
     "            'выключение СРАЗУ гасит подсветку (строку и столбец)');\n"
     "        assertTrue(m.indexOf('Подсветка строк и столбцов включена') !== -1 &&\n"
     "                   m.indexOf('Подсветка строк и столбцов выключена') !== -1,\n"
     "            'тост-отклик (иконка без текста)');\n"
     "    });\n",
     "    test('JS: setCrossMode (бывший toggleCross; Task 562) — сохранение/применение/синхронизация', () => {\n"
     "        const m = methodText(WS_CLIENT, 'setCrossMode');\n"
     "        const apply = methodText(WS_CLIENT, '_applyCrossMode');\n"
     "        assertTrue(m.length > 0, 'метод есть');\n"
     "        assertTrue(m.indexOf(\"localStorage.setItem('kip8_ws_hl_mode_v1', mode)\") !== -1,\n"
     "            'сохранение выбора (kip8_ws_hl_mode_v1 — Task 562)');\n"
     "        assertTrue(m.indexOf(\"getElementById('wsCrossBtn')\") !== -1,\n"
     "            'кнопка получает фокус после выбора');\n"
     "        assertTrue(m.indexOf('this._applyCrossMode();') !== -1 &&\n"
     "                   apply.indexOf(\"setAttribute('aria-pressed'\") !== -1,\n"
     "            'aria-pressed кнопки (в _applyCrossMode)');\n"
     "        assertTrue(apply.indexOf('this._cellHover(null);') !== -1,\n"
     "            'смена режима СРАЗУ гасит подсветку (строку и столбец)');\n"
     "        assertTrue(m.indexOf('KipToast.show(def.toast);') !== -1 &&\n"
     "                   INDEX_SRC.indexOf(\"toast: 'Подсветка строк и столбцов выключена'\") !== -1,\n"
     "            'тост-отклик (иконка без текста)');\n"
     "    });\n",
     'JS: setCrossMode (вместо toggleCross)'),
    ("        assertTrue(init.indexOf(\"localStorage.getItem('kip8_ws_cross_v1') === '0'\") !== -1,\n"
     "            'чтение сохранённого выбора (выключено)');\n"
     "        assertTrue(init.indexOf(\"crossBtn.setAttribute('aria-pressed'\") !== -1,\n"
     "            'кнопка получает сохранённое состояние');\n",
     "        assertTrue(init.indexOf(\"localStorage.getItem('kip8_ws_hl_mode_v1')\") !== -1 &&\n"
     "                   init.indexOf(\"localStorage.getItem('kip8_ws_cross_v1') === '0'\") !== -1,\n"
     "            'чтение сохранённого режима (новый ключ) + миграция прежнего «выключено»');\n"
     "        assertTrue(init.indexOf('this._applyCrossMode();') !== -1,\n"
     "            'кнопка получает сохранённое состояние (Task 562: _applyCrossMode)');\n",
     'JS: init — восстановление'),
    ("        assertTrue(seg.indexOf('if (self._crossOn === false) return;') !== -1,\n"
     "            'ВЫКЛЮЧЕНО — наведение НЕ подсвечивает (гейт в mouseover)');\n",
     "        assertTrue(seg.indexOf(\"if (self._crossMode === 'off') return;\") !== -1,\n"
     "            'БЕЗ ПОДСВЕТКИ — наведение НЕ подсвечивает (гейт в mouseover; Task 562)');\n",
     'JS: гейт mouseover'),
    ("    test('VM: toggleCross — вкл/выкл, localStorage, aria, снятие подсветки', () => {\n",
     "    test('VM: setCrossMode (Task 562) — режим, localStorage, aria, снятие подсветки, тост', () => {\n",
     'VM: заголовок'),
    ("            const fn = methodFn(WS_CLIENT, 'toggleCross');\n"
     "            const ctx = { _crossOn: true,\n"
     "                          _cellHover: function(d) { hovers.push(d); } };\n"
     "\n"
     "            fn.call(ctx);\n"
     "            assertEqual(ctx._crossOn, false, 'переключение: ВКЛ → ВЫКЛ');\n"
     "            assertEqual(saved.key, 'kip8_ws_cross_v1', 'ключ localStorage');\n"
     "            assertEqual(saved.val, '0', 'ВЫКЛ сохранено как \"0\"');\n",
     "            const fn = methodFn(WS_CLIENT, 'setCrossMode');\n"
     "            const apply = methodFn(WS_CLIENT, '_applyCrossMode');\n"
     "            const icon = methodFn(WS_CLIENT, '_crossIcon');\n"
     "            const name = methodFn(WS_CLIENT, '_crossModeName');\n"
     "            const def = methodFn(WS_CLIENT, '_crossModeDef');\n"
     "            const i = INDEX_SRC.indexOf('_CROSS_MODES: [');\n"
     "            const modes = new Function('return ({' +\n"
     "                INDEX_SRC.slice(i, INDEX_SRC.indexOf('],', i) + 1) + '\\n});')()._CROSS_MODES;\n"
     "            const ctx = { _crossMode: 'cross', _CROSS_MODES: modes, _crossMenuOpen: false,\n"
     "                          _applyCrossMode: apply, _crossModeName: name, _crossModeDef: def,\n"
     "                          _crossIcon: icon, _syncCrossMenu: function() {},\n"
     "                          _hideCrossMenu: function() { this._crossMenuOpen = false; },\n"
     "                          _cellHover: function(d) { hovers.push(d); } };\n"
     "\n"
     "            fn.call(ctx, 'off');\n"
     "            assertEqual(ctx._crossMode, 'off', 'режим: cross → off');\n"
     "            assertEqual(saved.key, 'kip8_ws_hl_mode_v1', 'ключ localStorage');\n"
     "            assertEqual(saved.val, 'off', 'off сохранён');\n"
     "            assertEqual(btn.pressed, 'false', 'кнопка: aria-pressed=\"false\"');\n"
     "            assertEqual(btn.html.indexOf('M5 5l14 14') !== -1, true, 'значок — сетка с чертой');\n"
     "            assertEqual(toasts.length, 1, 'тост показан');\n"
     "            assertEqual(toasts[0], 'Подсветка строк и столбцов выключена',\n"
     "                'текст тоста ВЫКЛ');\n"
     "\n"
     "            fn.call(ctx, 'cross');\n"
     "            assertEqual(ctx._crossMode, 'cross', 'режим: off → cross');\n"
     "            assertEqual(saved.val, 'cross', 'cross сохранён');\n"
     "            assertEqual(btn.pressed, 'true', 'кнопка: aria-pressed=\"true\"');\n"
     "            assertEqual(toasts[1], 'Подсветка: строка и столбец (перекрестье)',\n"
     "                'текст тоста ВКЛ (перекрестье)');\n"
     "            // ниже — прежние ассерты снятия подсветки: их 2 вызова\n"
     "            // (смена режима всегда снимает остаток) — поправим ожидание\n"
     "            hovers.length = 0;\n"
     "            fn.call(ctx, 'row');\n",
     'VM: setCrossMode (часть 1)'),
    ("            assertEqual(hovers.length, 1, 'подсветка снята при выключении');\n"
     "            assertEqual(hovers[0], null, '_cellHover(null)');\n"
     "            assertEqual(toasts.length, 1, 'тост показан');\n"
     "            assertEqual(toasts[0], 'Подсветка строк и столбцов выключена',\n"
     "                'текст тоста ВЫКЛ');\n"
     "\n"
     "            fn.call(ctx);\n"
     "            assertEqual(ctx._crossOn, true, 'переключение: ВЫКЛ → ВКЛ');\n"
     "            assertEqual(saved.val, '1', 'ВКЛ сохранено как \"1\"');\n"
     "            assertEqual(btn.pressed, 'true', 'кнопка: aria-pressed=\"true\"');\n"
     "            assertEqual(hovers.length, 1, 'при ВКЛ подсветку НЕ трогает');\n"
     "            assertEqual(toasts[1], 'Подсветка строк и столбцов включена',\n"
     "                'текст тоста ВКЛ');\n",
     "            assertEqual(hovers.length, 1, 'смена режима снимает подсветку');\n"
     "            assertEqual(hovers[0], null, '_cellHover(null)');\n"
     "            assertEqual(ctx._crossMode, 'row', 'режим: cross → row');\n"
     "            assertEqual(toasts[2], 'Подсветка: только строка', 'текст тоста row');\n"
     "            // тот же режим — без тоста, только закрыть меню\n"
     "            ctx._crossMenuOpen = true;\n"
     "            fn.call(ctx, 'row');\n"
     "            assertEqual(toasts.length, 3, 'тот же режим — тоста нет');\n"
     "            assertEqual(ctx._crossMenuOpen, false, 'меню закрыто');\n",
     'VM: setCrossMode (часть 2)'),
    ("        const btn = { pressed: 'true',\n"
     "                      setAttribute: function(k, v) { if (k === 'aria-pressed') this.pressed = v; } };\n",
     "        const btn = { pressed: 'true', html: '', attrs: {},\n"
     "                      setAttribute: function(k, v) { this.attrs[k] = v; if (k === 'aria-pressed') this.pressed = v; } };\n",
     'VM: мок-кнопка с innerHTML'),
])

# ------------------------------------------------------------ test-task378.js
edit('tests/test-task378.js', [
    ("//     мимо, гейт _crossOn).\n", "//     мимо, гейт _crossOn → Task 562: гейт режима _crossRowOn).\n",
    'шапка: гейт'),
    ("        assertTrue(chunk.indexOf('self._crossOn === false') !== -1,\n"
     "            'выключенное перекрестье не подсвечивает итоги');\n",
     "        assertTrue(chunk.indexOf('!self._crossRowOn()') !== -1,\n"
     "            'режим без строки (только столбец / без подсветки — Task 562) не подсвечивает итоги');\n",
     'гейт итогов'),
])

# ------------------------------------------------------------ test-task316.js
edit('tests/test-task316.js', [
    ("    const REAL = ['_dayHover', '_daySelect', '_dayColClass',\n"
     "                  '_renderMonthEventsPanel', '_trainingCodeOf', '_statusMeta'];\n",
     "    // Task 562: _dayHover гейтится режимом — в контексте нужны гейты\n"
     "    const REAL = ['_dayHover', '_daySelect', '_dayColClass',\n"
     "                  '_crossRowOn', '_crossColOn',\n"
     "                  '_renderMonthEventsPanel', '_trainingCodeOf', '_statusMeta'];\n",
     'REAL: гейты'),
    ("            '_hoverDay: null, _selDay: null,' +\n",
     "            '_hoverDay: null, _selDay: null, _crossMode: \"cross\",' +\n",
     'контекст: _crossMode'),
])

# ------------------------------------------------------------ test-task319.js
edit('tests/test-task319.js', [
    ("    const CROSS = ['_cellHover', '_rowHover', '_rowClass', '_dayHover', '_dayColClass'];\n",
     "    // Task 562: _rowHover/_dayHover гейтятся режимом — гейты в контексте\n"
     "    const CROSS = ['_cellHover', '_rowHover', '_rowClass', '_dayHover', '_dayColClass',\n"
     "                   '_crossRowOn', '_crossColOn'];\n",
     'CROSS: гейты'),
    ("            '_hoverDay: null, _hoverRow: null' + '\\n});');\n",
     "            '_hoverDay: null, _hoverRow: null, _crossMode: \"cross\"' + '\\n});');\n",
     'контекст: _crossMode'),
])

print('\nГотово: %s' % ROOT)
