#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 — ЧЕТЫРЕ РЕЖИМА ПОДСВЕТКИ СТРОК И СТОЛБЦОВ ШАХМАТКИ ТАБЕЛЯ
(заявка: «В разделе Табель учёта рабочего времени, сделай несколько
режимов выбора подсветки строк и столбцов»). Применяется к index.html
ОБОИХ репо (kip8test и kip8) одним и тем же набором правок — каждый
якорь проверяется на «ровно 1 вхождение», иначе STOP без записи.

Правки:
  H1  кнопка #wsCrossBtn → menu-button (toggleCrossMenu, aria-haspopup,
      aria-expanded, data-mode, aria-label) + комментарий Task 562
  H2  info-окно #wsCrossTip — текст про режимы; ПОСЛЕ него — контейнер
      меню #wsCrossMenu (пункты рендерит JS)
  C1  CSS меню (.ws-cross-menu, .ws-cm-item, светлая тема) — после
      светлого правила .ws-cross-btn[aria-pressed="true"]
  C2  мобильный media ≤1023px: #wsCrossMenu скрыт вместе с кнопкой
  J1  состояние: _crossOn → _crossMode + _CROSS_MODES + _crossMenuOpen
  J2  init: восстановление kip8_ws_hl_mode_v1 (+ миграция kip8_ws_cross_v1
      = '0' → off), рендер меню, применение режима
  J3  mouseover сетки: гейт `self._crossMode === 'off'`
  J4  mouseover итогов (Task 378): гейт `!self._crossRowOn()`
  J5  _dayHover: режим без столбца → day = null
  J6  _rowHover: режим без строки → ri = null
  J7  toggleCross → toggleCrossMenu/_showCrossMenu/_hideCrossMenu/
      _renderCrossMenu/_syncCrossMenu/setCrossMode/_applyCrossMode/
      _crossModeDef/_crossModeName/_crossRowOn/_crossColOn/_crossIcon
  J8  _showCrossTip: живое состояние = название режима; при открытом
      меню окно не показывается
  J9  init: Esc / клик вне / прокрутка закрывают меню
"""
import io
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/z/my-project/kip8test'
PATH = os.path.join(ROOT, 'index.html')

src = io.open(PATH, encoding='utf-8').read()
orig_len = len(src)
n_edits = 0


def once(hay, needle, label):
    n = hay.count(needle)
    if n != 1:
        print('  FAIL %s: якорь найден %d раз (нужно 1): %r' % (label, n, needle[:90]))
        raise SystemExit(1)


def rep(old, new, label):
    global src, n_edits
    once(src, old, label)
    src = src.replace(old, new)
    n_edits += 1
    print('  ok  %s' % label)


# ---------------------------------------------------------------- H1
iBtn = src.index('<button type="button" id="wsCrossBtn" class="ws-cross-btn"')
iCmt = src.rfind('<!-- Task 328 (заявка): кнопка-иконка ПЕРЕКРЁСТНОЙ', 0, iBtn)
if iCmt == -1 or iCmt > iBtn:
    print('  FAIL H1: комментарий над кнопкой не найден')
    raise SystemExit(1)
iCmtEnd = src.index('-->', iCmt) + 3
gap = src[iCmtEnd:iBtn]
if gap.strip() != '':
    print('  FAIL H1: между комментарием и кнопкой посторонний текст: %r' % gap[:80])
    raise SystemExit(1)
new_cmt = (
    '<!-- Task 328 → 562 (заявка: «В разделе Табель учёта рабочего\n'
    '                             времени, сделай несколько режимов выбора\n'
    '                             подсветки строк и столбцов»): кнопка-иконка\n'
    '                             ПОДСВЕТКИ строк и столбцов шахматки — СЛЕВА\n'
    '                             от «Сформировать», теперь КНОПКА МЕНЮ (клик\n'
    '                             открывает/закрывает #wsCrossMenu — 4 режима:\n'
    '                             перекрестье / только строка / только столбец /\n'
    '                             без подсветки; Task 328 была вкл/выкл).\n'
    '                             aria-haspopup + aria-expanded — состояние\n'
    '                             меню; aria-pressed — подсветка активна (false\n'
    '                             только у «без подсветки»); data-mode — режим;\n'
    '                             значок — по режиму (JS _applyCrossMode,\n'
    '                             статический = перекрестье). Режим сохраняется\n'
    '                             в localStorage (kip8_ws_hl_mode_v1; прежний\n'
    '                             kip8_ws_cross_v1 = 0 мигрирует в «без\n'
    '                             подсветки»). Подпись для скринридеров —\n'
    '                             aria-label (иконка без текста). Task 332:\n'
    '                             подсказка при наведении — ИНФОРМАЦИОННОЕ ОКНО\n'
    '                             #wsCrossTip (не нативный title; при открытом\n'
    '                             меню не показывается) -->\n'
    '                        '
)
src = src[:iCmt] + new_cmt + src[iBtn:]
n_edits += 1
print('  ok  H1a комментарий над кнопкой')

old_btn_tag = ('<button type="button" id="wsCrossBtn" class="ws-cross-btn" '
               'onclick="WorkSchedule.toggleCross()" aria-pressed="true" '
               'aria-label="Перекрёстная подсветка строк и столбцов">')
new_btn_tag = ('<button type="button" id="wsCrossBtn" class="ws-cross-btn" '
               'onclick="WorkSchedule.toggleCrossMenu(event)" '
               'aria-haspopup="true" aria-expanded="false" aria-pressed="true" '
               'data-mode="cross" '
               'aria-label="Подсветка строк и столбцов — выбор режима">')
rep(old_btn_tag, new_btn_tag, 'H1b тег кнопки #wsCrossBtn (menu-button)')

# ---------------------------------------------------------------- H2
old_tip = ('                <!-- Task 332 (заявка): информационное окно ЗНАЧКА\n'
           '                     ПЕРЕКРЁСТНОЙ ПОДСВЕТКИ — тот же формат, что у\n'
           '                     «Обновить»/«Сформировать» (#wsRefreshTip, Task 317):\n'
           '                     заголовок + описание + ЖИВОЕ состояние (включена/\n'
           '                     выключена — #wsCrossTipState обновляется перед каждым\n'
           '                     показом и сразу после переключения). Показ при\n'
           '                     НАВЕДЕНИИ/фокусе, позицию считает JS (над кнопкой;\n'
           '                     не хватает места — под ней), клики сквозные\n'
           '                     (pointer-events: none) -->\n'
           '                <div id="wsCrossTip" class="ws-refresh-tip" hidden>\n'
           '                    <div class="ws-rt-date">Перекрёстная подсветка строк и столбцов</div>\n'
           '                    <div class="ws-rt-desc">Наведение на ячейку шахматки выделяет её строку и столбец. Кнопка включает и выключает подсветку. Сейчас подсветка <span id="wsCrossTipState">включена</span>.</div>\n'
           '                </div>\n')
new_tip = ('                <!-- Task 332 → 562 (заявка: «сделай несколько режимов\n'
           '                     выбора подсветки строк и столбцов»): информационное\n'
           '                     окно ЗНАЧКА ПОДСВЕТКИ — тот же формат, что у\n'
           '                     «Обновить»/«Сформировать» (#wsRefreshTip, Task 317):\n'
           '                     заголовок + описание + ЖИВОЕ состояние (название\n'
           '                     режима — #wsCrossTipState обновляется перед каждым\n'
           '                     показом и после смены режима). Показ при\n'
           '                     НАВЕДЕНИИ/фокусе (при открытом меню — нет), позицию\n'
           '                     считает JS (над кнопкой; не хватает места — под ней),\n'
           '                     клики сквозные (pointer-events: none) -->\n'
           '                <div id="wsCrossTip" class="ws-refresh-tip" hidden>\n'
           '                    <div class="ws-rt-date">Подсветка строк и столбцов</div>\n'
           '                    <div class="ws-rt-desc">Наведение на ячейку шахматки подсвечивает строку и/или столбец. Клик по кнопке открывает выбор режима: перекрестье, только строка, только столбец или без подсветки. Сейчас: <span id="wsCrossTipState">Перекрестье — строка и столбец</span>.</div>\n'
           '                </div>\n'
           '                <!-- Task 562 (заявка: «В разделе Табель учёта рабочего\n'
           '                     времени, сделай несколько режимов выбора подсветки\n'
           '                     строк и столбцов»): МЕНЮ ВЫБОРА РЕЖИМА — открывается\n'
           '                     кликом по #wsCrossBtn (кнопка стала menu-button:\n'
           '                     aria-haspopup/aria-expanded). Пункты (4,\n'
           '                     role=menuitemradio: перекрестье / только строка /\n'
           '                     только столбец / без подсветки) рендерит JS\n'
           '                     (_renderCrossMenu из _CROSS_MODES — иконки и подписи\n'
           '                     в одном месте); позицию под кнопкой считает\n'
           '                     _showCrossMenu (fixed, переносится в <body> — приём\n'
           '                     Task 319); закрывается выбором пункта, кликом вне,\n'
           '                     Esc и прокруткой (слушатели в init) -->\n'
           '                <div id="wsCrossMenu" class="ws-cross-menu" role="menu"\n'
           '                     aria-label="Режим подсветки строк и столбцов" hidden></div>\n')
rep(old_tip, new_tip, 'H2 окно #wsCrossTip (текст про режимы) + контейнер #wsCrossMenu')

# ---------------------------------------------------------------- C1
old_css_end = ('    [data-theme="light"] .ws-cross-btn[aria-pressed="true"] {\n'
               '        background: rgba(74, 143, 199, 0.22);\n'
               '        border-color: rgba(74, 143, 199, 0.5);\n'
               '    }\n')
new_css = old_css_end + '''    /* Task 562 (заявка: «В разделе Табель учёта рабочего времени,
       сделай несколько режимов выбора подсветки строк и столбцов»):
       МЕНЮ ВЫБОРА РЕЖИМА #wsCrossMenu — открывается кликом по
       #wsCrossBtn (кнопка стала menu-button: aria-haspopup +
       aria-expanded; aria-pressed = «подсветка активна» — false
       только в режиме «без подсветки», поэтому прежние правила
       ВКЛ/ВЫКЛ кнопки выше живут без правок). Fixed, переносится в
       <body> (приём Task 319 — stacking-контекст), z-index 9460 —
       выше info-окон (9450). Стиль — семейство .ws-refresh-tip (фон
       вторичного уровня, рамка, тень), но ИНТЕРАКТИВНЫЙ:
       pointer-events: auto. Пункты — кнопки-строки (значок 16px +
       подпись + галочка справа у активного); активный — синий тинт
       (как «нажатый» переключатель), hover — светлее. Светлая тема —
       те же приёмы, что у .ws-refresh-tip */
    .ws-cross-menu {
        position: fixed;
        z-index: 9460;
        min-width: 236px;
        padding: 4px;
        background: var(--bg-tertiary, #0e1621);
        border: 1px solid var(--card-border, rgba(74, 143, 199, 0.25));
        border-radius: 6px;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.45);
        box-sizing: border-box;
        pointer-events: auto;
    }
    .ws-cross-menu[hidden] { display: none; }
    .ws-cm-item {
        display: flex;
        align-items: center;
        gap: 8px;
        width: 100%;
        padding: 6px 10px;
        background: transparent;
        border: 0;
        border-radius: 4px;
        color: var(--text-primary, #e0e0e0);
        font-family: inherit;
        font-size: 12px;
        line-height: 1.3;
        text-align: left;
        cursor: pointer;
    }
    .ws-cm-item:hover { background: rgba(74, 143, 199, 0.14); }
    .ws-cm-item:active { opacity: 0.85; }
    .ws-cm-item:focus-visible { outline: 2px solid rgba(74, 143, 199, 0.8); outline-offset: -2px; }
    .ws-cm-item svg { width: 16px; height: 16px; flex: none; display: block; }
    .ws-cm-item .ws-cm-text { flex: 1 1 auto; white-space: nowrap; }
    /* галочка активного пункта — svg (не символ шрифта), видна только у .ws-cm-on */
    .ws-cm-item .ws-cm-check { flex: none; width: 14px; height: 14px; visibility: hidden; color: var(--accent-blue, #4a8fc7); }
    .ws-cm-item .ws-cm-check svg { width: 14px; height: 14px; }
    .ws-cm-item.ws-cm-on {
        background: rgba(74, 143, 199, 0.22);
        font-weight: 600;
    }
    .ws-cm-item.ws-cm-on .ws-cm-check { visibility: visible; }
    [data-theme="light"] .ws-cross-menu {
        background: #fbf8f0;
        border-color: rgba(0, 0, 0, 0.15);
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.18);
    }
    [data-theme="light"] .ws-cm-item { color: #333; }
    [data-theme="light"] .ws-cm-item:hover { background: rgba(74, 143, 199, 0.12); }
    [data-theme="light"] .ws-cm-item.ws-cm-on { background: rgba(74, 143, 199, 0.22); }
'''
rep(old_css_end, new_css, 'C1 CSS меню .ws-cross-menu/.ws-cm-item (+светлая тема)')

# ---------------------------------------------------------------- C2
old_mob = ('        /* 1) кнопка подсветки — СКРЫТА на мобильном */\n'
           '        #wsCrossBtn { display: none; }\n')
new_mob = ('        /* 1) кнопка подсветки — СКРЫТА на мобильном; Task 562:\n'
           '           меню режимов #wsCrossMenu — тоже (открывается только\n'
           '           от кнопки, но страхуемся от «зависшего» состояния) */\n'
           '        #wsCrossBtn { display: none; }\n'
           '        #wsCrossMenu { display: none; }\n')
rep(old_mob, new_mob, 'C2 мобильный: #wsCrossMenu скрыт')

# ---------------------------------------------------------------- J1
old_state = '''        // Task 328 (заявка): перекрёстная подсветка строк и столбцов
        // ВКЛ/ВЫКЛ — кнопка-иконка #wsCrossBtn в ряду 3 тулбара (СЛЕВА
        // от «Сформировать»). true — наведение на ячейку выделяет
        // перекрестье (Task 319, поведение по умолчанию); false —
        // подсветки нет. Выбор сохраняется в localStorage
        // (kip8_ws_cross_v1) и восстанавливается при открытии;
        // переключает toggleCross.
        _crossOn: true,
'''
new_state = '''        // Task 562 (заявка: «В разделе Табель учёта рабочего времени,
        // сделай несколько режимов выбора подсветки строк и столбцов»):
        // РЕЖИМ подсветки при наведении на ячейку шахматки — 'cross'
        // (ПЕРЕКРЕСТЬЕ: строка И столбец — поведение Task 319, по
        // умолчанию) / 'row' (только строка) / 'col' (только столбец) /
        // 'off' (без подсветки — бывший «выкл» Task 328). Выбирается в
        // меню #wsCrossMenu (клик по кнопке-иконке #wsCrossBtn в ряду 3
        // тулбара, слева от «Сформировать»), сохраняется в localStorage
        // (kip8_ws_hl_mode_v1; миграция kip8_ws_cross_v1 = '0' → off) и
        // восстанавливается при открытии. Режим читают гейты _rowHover/
        // _dayHover (какая часть перекрестья подсвечивается — единая
        // точка для сетки, шапки и итогов Task 378) и mouseover-
        // делегирование (off — наведение не подсвечивает).
        _crossMode: 'cross',
        // Описания режимов (порядок = порядок пунктов меню): id, подпись
        // пункта/подсказки (name), текст тоста (toast)
        _CROSS_MODES: [
            { id: 'cross', name: 'Перекрестье — строка и столбец',
              toast: 'Подсветка: строка и столбец (перекрестье)' },
            { id: 'row',   name: 'Только строка',
              toast: 'Подсветка: только строка' },
            { id: 'col',   name: 'Только столбец',
              toast: 'Подсветка: только столбец' },
            { id: 'off',   name: 'Без подсветки',
              toast: 'Подсветка строк и столбцов выключена' }
        ],
        // Task 562: меню #wsCrossMenu открыто (кнопка — menu-button,
        // aria-expanded); закрытие — выбор пункта, клик вне, Esc,
        // прокрутка (слушатели в init)
        _crossMenuOpen: false,
'''
rep(old_state, new_state, 'J1 состояние _crossMode/_CROSS_MODES/_crossMenuOpen')

# ---------------------------------------------------------------- J2
old_init = '''            // Task 328 (заявка): сохранённое состояние ПЕРЕКРЁСТНОЙ
            // подсветки (kip8_ws_cross_v1) — кнопка-иконка #wsCrossBtn
            // в ряду 3 тулбара; по умолчанию ВКЛЮЧЕНА. Роль не важна —
            // подсветка доступна всем (фича просмотра)
            try {
                if (localStorage.getItem('kip8_ws_cross_v1') === '0') {
                    this._crossOn = false;
                }
            } catch (e) { /* приватный режим — состояние по умолчанию */ }
            var crossBtn = document.getElementById('wsCrossBtn');
            if (crossBtn) {
                crossBtn.setAttribute('aria-pressed',
                    this._crossOn ? 'true' : 'false');
            }
'''
new_init = '''            // Task 328 → 562: сохранённый РЕЖИМ ПОДСВЕТКИ (kip8_ws_hl_mode_v1:
            // cross/row/col/off) — кнопка-иконка #wsCrossBtn в ряду 3
            // тулбара; по умолчанию ПЕРЕКРЕСТЬЕ (cross). Миграция Task 328:
            // прежний ключ kip8_ws_cross_v1 = '0' (выкл) → off. Роль не
            // важна — подсветка доступна всем (фича просмотра). Затем —
            // рендер пунктов меню и применение режима (значок/aria кнопки,
            // живое состояние подсказки)
            try {
                var savedHl = localStorage.getItem('kip8_ws_hl_mode_v1');
                if (savedHl && this._crossModeDef(savedHl)) {
                    this._crossMode = savedHl;
                } else if (localStorage.getItem('kip8_ws_cross_v1') === '0') {
                    this._crossMode = 'off';
                }
            } catch (e) { /* приватный режим — режим по умолчанию */ }
            this._renderCrossMenu();
            this._applyCrossMode();
'''
rep(old_init, new_init, 'J2 init: восстановление режима + миграция + рендер меню')

# ---------------------------------------------------------------- J3
old_g1 = ('            // Task 328 (заявка): перекрестье можно ВЫКЛЮЧИТЬ кнопкой-\n'
          '            // иконкой #wsCrossBtn — гейт _crossOn здесь (не в\n'
          '            // _cellHover): выключено — наведение НЕ подсвечивает;\n')
new_g1 = ('            // Task 328 → 562 (заявка: несколько режимов подсветки):\n'
          '            // кнопка-иконка #wsCrossBtn выбирает РЕЖИМ — гейт здесь\n'
          '            // (не в _cellHover): «без подсветки» (off) — наведение НЕ\n'
          '            // подсвечивает; иные режимы разбирают _rowHover/_dayHover;\n')
rep(old_g1, new_g1, 'J3a комментарий гейта сетки')

rep('                    if (self._crossOn === false) return;   // Task 328\n',
    "                    if (self._crossMode === 'off') return;   // Task 328 → 562\n",
    'J3b гейт mouseover сетки: _crossMode === off')

# ---------------------------------------------------------------- J4
old_g2 = ('            // Гейт перекрестья тот же (_crossOn); уход с ячеек —\n'
          '            // _rowHover(null)\n')
new_g2 = ('            // Task 562: гейт — режим подсвечивает СТРОКУ (перекрестье\n'
          '            // или только строка; «только столбец»/«без подсветки» —\n'
          '            // итоги строку не подсвечивают); уход с ячеек —\n'
          '            // _rowHover(null)\n')
rep(old_g2, new_g2, 'J4a комментарий гейта итогов')

old_g2b = ("                    ttBody.addEventListener('mouseover', function(e) {\n"
           "                        if (self._crossOn === false) return;\n")
new_g2b = ("                    ttBody.addEventListener('mouseover', function(e) {\n"
           "                        if (!self._crossRowOn()) return;   // Task 378 → 562\n")
rep(old_g2b, new_g2b, 'J4b гейт mouseover итогов: !_crossRowOn()')

# ---------------------------------------------------------------- J5
old_dh = ('        _dayHover: function(day) {\n'
          '            if (this._hoverDay === day) return;\n')
new_dh = ('        _dayHover: function(day) {\n'
          '            // Task 562: режим «только строка»/«без подсветки» — столбец\n'
          '            // НЕ подсвечивается (шапка и ячейки); null проходит — снятие\n'
          "            if (day !== null && day !== undefined && !this._crossColOn()) day = null;\n"
          '            if (this._hoverDay === day) return;\n')
rep(old_dh, new_dh, 'J5 _dayHover: гейт режима столбца')

# ---------------------------------------------------------------- J6
old_rh = ('        _rowHover: function(ri) {\n'
          '            if (this._hoverRow === ri) return;\n')
new_rh = ('        _rowHover: function(ri) {\n'
          '            // Task 562: режим «только столбец»/«без подсветки» — строка\n'
          '            // НЕ подсвечивается (сетка и итоги Task 378); null проходит\n'
          '            if (ri !== null && ri !== undefined && ri >= 0 && !this._crossRowOn()) ri = null;\n'
          '            if (this._hoverRow === ri) return;\n')
rep(old_rh, new_rh, 'J6 _rowHover: гейт режима строки')

# ---------------------------------------------------------------- J7
iStart = src.index('        // Task 328 (заявка): перекрёстная подсветка строк и столбцов —\n'
                   '        // ВКЛ/ВЫКЛ кнопкой-иконкой #wsCrossBtn (ряд 3 тулбара, слева\n')
iEnd = src.index('        // ============================================================\n'
                 '        // Task 332 (заявка): ВИД ТАБЕЛЯ', iStart)
block = src[iStart:iEnd]
if 'toggleCross: function() {' not in block or 'KipToast.show(this._crossOn' not in block:
    print('  FAIL J7: блок toggleCross не совпал')
    raise SystemExit(1)
new_block = '''        // ============================================================
        // Task 562 (заявка: «В разделе Табель учёта рабочего времени,
        // сделай несколько режимов выбора подсветки строк и столбцов»):
        // ЧЕТЫРЕ РЕЖИМА подсветки при наведении на ячейку шахматки —
        // cross (ПЕРЕКРЕСТЬЕ: строка И столбец — поведение Task 319, по
        // умолчанию), row (только строка), col (только столбец), off
        // (без подсветки — бывший «выкл» Task 328). Кнопка-иконка
        // #wsCrossBtn стала КНОПКОЙ МЕНЮ (ряду 3 тулбара, слева от
        // «Сформировать»): клик открывает/закрывает меню #wsCrossMenu
        // (4 пункта menuitemradio), выбор пункта — setCrossMode
        // (сохраняет kip8_ws_hl_mode_v1, применяет _applyCrossMode,
        // закрывает меню, возвращает фокус кнопке, тост). Значок кнопки —
        // по режиму (_crossIcon: сетка с полосой строки/столбца или с
        // диагональной чертой), aria-pressed = подсветка активна (false
        // только у off). Режим читают гейты _rowHover/_dayHover — все
        // прежние вызовы (_cellHover, шапка, итоги Task 378) без правок.
        // ============================================================
        toggleCrossMenu: function() {
            if (this._crossMenuOpen) this._hideCrossMenu();
            else this._showCrossMenu();
        },

        // Показ меню: пункты синхронизируются с режимом, меню
        // переносится в <body> (вне stacking-контекста тулбара — приём
        // Task 319), открывается ПОД кнопкой (fixed; зазор 4px), у
        // правой кромки окна — сдвигается влево. Кнопка — aria-expanded
        _showCrossMenu: function() {
            var btn = document.getElementById('wsCrossBtn');
            var menu = document.getElementById('wsCrossMenu');
            if (!btn || !menu) return;
            this._syncCrossMenu();
            if (menu.parentNode && menu.parentNode !== document.body) {
                document.body.appendChild(menu);
            }
            menu.hidden = false;
            this._crossMenuOpen = true;
            if (btn.setAttribute) btn.setAttribute('aria-expanded', 'true');
            var r = btn.getBoundingClientRect();
            var left = Math.round(r.left);
            var vw = window.innerWidth || 0;
            var mw = menu.offsetWidth || 0;
            if (vw > 0 && left + mw > vw - 6) left = Math.max(6, vw - mw - 6);
            menu.style.left = left + 'px';
            menu.style.top = Math.round(r.bottom + 4) + 'px';
        },

        // Скрытие меню (флаг + aria-expanded кнопки); вызывается
        // также при открытом=false (no-op по DOM)
        _hideCrossMenu: function() {
            var menu = document.getElementById('wsCrossMenu');
            if (menu) menu.hidden = true;
            this._crossMenuOpen = false;
            var btn = document.getElementById('wsCrossBtn');
            if (btn && btn.setAttribute) btn.setAttribute('aria-expanded', 'false');
        },

        // Пункты меню — из _CROSS_MODES (значки/подписи в одном месте);
        // рендерится один раз в init. Каждый пункт — кнопка
        // (role=menuitemradio, data-mode, aria-checked) с onclick →
        // setCrossMode(id); активность (aria-checked + класс ws-cm-on)
        // ставит _syncCrossMenu
        _renderCrossMenu: function() {
            var menu = document.getElementById('wsCrossMenu');
            if (!menu) return;
            var html = '';
            for (var i = 0; i < this._CROSS_MODES.length; i++) {
                var m = this._CROSS_MODES[i];
                html += '<button type="button" role="menuitemradio" class="ws-cm-item"' +
                        ' data-mode="' + m.id + '" aria-checked="false"' +
                        ' onclick="WorkSchedule.setCrossMode(\\'' + m.id + '\\')">' +
                        this._crossIcon(m.id) +
                        '<span class="ws-cm-text">' + m.name + '</span>' +
                        '<span class="ws-cm-check" aria-hidden="true">' +
                        '<svg viewBox="0 0 24 24" focusable="false">' +
                        '<path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.2"/>' +
                        '</svg></span></button>';
            }
            menu.innerHTML = html;
        },

        // Активный пункт — aria-checked="true" + класс ws-cm-on (галочка);
        // остальные — сняты. Толерантно к мок-DOM (нет querySelectorAll)
        _syncCrossMenu: function() {
            var menu = document.getElementById('wsCrossMenu');
            if (!menu || !menu.querySelectorAll) return;
            var items = menu.querySelectorAll('.ws-cm-item');
            for (var i = 0; i < items.length; i++) {
                var el = items[i];
                var on = !!(el.getAttribute && el.getAttribute('data-mode') === this._crossMode);
                if (el.setAttribute) el.setAttribute('aria-checked', on ? 'true' : 'false');
                if (el.classList && el.classList.toggle) el.classList.toggle('ws-cm-on', on);
            }
        },

        // ВЫБОР РЕЖИМА (пункт меню): тот же режим — только закрыть меню;
        // иначе — состояние, localStorage, применение (значок/aria/
        // снятие остатка подсветки), закрытие меню, фокус на кнопку,
        // тост-отклик (иконка без текста — нужен понятный отклик)
        setCrossMode: function(mode) {
            var def = this._crossModeDef(mode);
            if (!def) return;
            if (mode === this._crossMode) { this._hideCrossMenu(); return; }
            this._crossMode = mode;
            try {
                localStorage.setItem('kip8_ws_hl_mode_v1', mode);
            } catch (e) { /* приватный режим — не сохраняем */ }
            this._applyCrossMode();
            this._hideCrossMenu();
            var btn = document.getElementById('wsCrossBtn');
            if (btn && btn.focus) { try { btn.focus(); } catch (e) {} }
            if (typeof KipToast !== 'undefined' && KipToast.show) {
                KipToast.show(def.toast);
            }
        },

        // Применение текущего режима: значок кнопки по режиму, aria-pressed
        // (подсветка активна — не off), data-mode, aria-label с названием
        // режима; снятие подсветки прежнего режима под курсором
        // (_cellHover(null) — строка и столбец; новый режим применится
        // следующим mouseover); пункты меню и живое состояние info-окна
        // #wsCrossTip (Task 332). Тоста НЕТ — только setCrossMode
        _applyCrossMode: function() {
            var btn = document.getElementById('wsCrossBtn');
            if (btn) {
                if (btn.setAttribute) {
                    btn.setAttribute('aria-pressed', this._crossMode === 'off' ? 'false' : 'true');
                    btn.setAttribute('data-mode', this._crossMode);
                    btn.setAttribute('aria-label', 'Подсветка строк и столбцов — выбор режима. Сейчас: ' +
                        this._crossModeName());
                }
                btn.innerHTML = this._crossIcon(this._crossMode);
            }
            this._cellHover(null);
            this._syncCrossMenu();
            var st = document.getElementById('wsCrossTipState');
            if (st) st.textContent = this._crossModeName();
        },

        // Описание режима по id (null — неизвестный id)
        _crossModeDef: function(mode) {
            for (var i = 0; i < this._CROSS_MODES.length; i++) {
                if (this._CROSS_MODES[i].id === mode) return this._CROSS_MODES[i];
            }
            return null;
        },

        // Название текущего режима (подсказка/aria-label)
        _crossModeName: function() {
            var def = this._crossModeDef(this._crossMode);
            return def ? def.name : '';
        },

        // Гейты режима: подсвечивается ли СТРОКА / СТОЛБЕЦ. Единственная
        // точка решения — её читают _rowHover (сетка + итоги) и _dayHover
        // (сетка + шапка)
        _crossRowOn: function() {
            return this._crossMode === 'cross' || this._crossMode === 'row';
        },
        _crossColOn: function() {
            return this._crossMode === 'cross' || this._crossMode === 'col';
        },

        // Значок кнопки/пункта по режиму: сетка 24×24 (тонкие линии) +
        // заливка СТРОКИ (M3 9h18v6H3z) и/или СТОЛБЦА (M9 3h6v18H9z);
        // off — сетка с диагональной чертой. Статический значок в HTML
        // кнопки = cross (начальный вид без JS; _applyCrossMode ставит
        // актуальный)
        _crossIcon: function(mode) {
            var svg = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
                '<path d="M3 3h18v18H3z" fill="none" stroke="currentColor" stroke-width="1.5"/>' +
                '<path d="M3 9h18M3 15h18M9 3v18M15 3v18" fill="none" stroke="currentColor" stroke-width="1" opacity="0.45"/>';
            if (mode === 'cross') {
                svg += '<path d="M3 9h18v6H3z" fill="currentColor" opacity="0.34"/>' +
                       '<path d="M9 3h6v18H9z" fill="currentColor" opacity="0.34"/>';
            } else if (mode === 'row') {
                svg += '<path d="M3 9h18v6H3z" fill="currentColor" opacity="0.34"/>';
            } else if (mode === 'col') {
                svg += '<path d="M9 3h6v18H9z" fill="currentColor" opacity="0.34"/>';
            } else {
                svg += '<path d="M5 5l14 14" fill="none" stroke="currentColor" stroke-width="1.6" opacity="0.8"/>';
            }
            return svg + '</svg>';
        },

'''
src = src[:iStart] + new_block + src[iEnd:]
n_edits += 1
print('  ok  J7 блок методов Task 562 (toggleCross заменён)')

# ---------------------------------------------------------------- J8
old_tip_js = ("            var tip = document.getElementById('wsCrossTip');\n"
              "            if (!btn || !tip) return;\n"
              "            var st = document.getElementById('wsCrossTipState');\n"
              "            if (st) st.textContent = this._crossOn ? 'включена' : 'выключена';\n")
new_tip_js = ("            var tip = document.getElementById('wsCrossTip');\n"
              "            if (!btn || !tip) return;\n"
              "            // Task 562: при открытом меню режимов окно не показывается\n"
              "            // (не перекрывало бы меню под кнопкой)\n"
              "            if (this._crossMenuOpen) return;\n"
              "            var st = document.getElementById('wsCrossTipState');\n"
              "            if (st) st.textContent = this._crossModeName();\n")
rep(old_tip_js, new_tip_js, 'J8 _showCrossTip: название режима + гейт открытого меню')

# ---------------------------------------------------------------- J9
old_esc = ('                    // Task 316: Esc снимает и выбор дня (столбца)\n'
           '                    selfOnce._daySelect(null);\n')
new_esc = ('                    // Task 316: Esc снимает и выбор дня (столбца)\n'
           '                    selfOnce._daySelect(null);\n'
           '                    // Task 562: Esc закрывает и меню режимов подсветки\n'
           '                    selfOnce._hideCrossMenu();\n')
rep(old_esc, new_esc, 'J9a init: Esc закрывает меню')

old_out = ("                if (t && t.closest && t.closest('th.ws-day-col')) return;\n"
           "                selfOnce._daySelect(null);\n"
           "            }, true);\n")
new_out = old_out + ('            // Task 562: клик ВНЕ меню режимов подсветки и его кнопки\n'
                     '            // закрывает меню (capture — раньше inline-обработчиков;\n'
                     '            // клик по пункту разбирает его onclick → setCrossMode)\n'
                     "            document.addEventListener('click', function(ev) {\n"
                     "                if (!selfOnce._crossMenuOpen) return;\n"
                     '                var t = ev.target;\n'
                     "                if (t && t.closest && t.closest('#wsCrossMenu, #wsCrossBtn')) return;\n"
                     '                selfOnce._hideCrossMenu();\n'
                     '            }, true);\n')
rep(old_out, new_out, 'J9b init: клик вне закрывает меню')

old_scr = ('                self._hideCrossTip();\n'
           '                self._hideViewTip();\n'
           '            }, true);\n')
new_scr = ('                self._hideCrossTip();\n'
           '                self._hideViewTip();\n'
           '                self._hideCrossMenu();   // Task 562\n'
           '            }, true);\n')
rep(old_scr, new_scr, 'J9c init: прокрутка закрывает меню')

# ---------------------------------------------------------------- итог
io.open(PATH, 'w', encoding='utf-8').write(src)
print('\nГотово: %d правок, %d → %d символов (%s)' % (n_edits, orig_len, len(src), ROOT))
