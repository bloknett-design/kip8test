// tests/test-task562.js
// Task 562 — заявка пользователя:
//   «В разделе Табель учёта рабочего времени, сделай несколько режимов
//    выбора подсветки строк и столбцов».
//
// ЧТО ПРОВЕРЯЕТСЯ:
//   HTML: #wsCrossBtn — кнопка-иконка подсветки стала КНОПКОЙ МЕНЮ
//     (onclick toggleCrossMenu(event), aria-haspopup="true",
//     aria-expanded="false", aria-pressed="true" — подсветка активна,
//     data-mode="cross", aria-label «Подсветка строк и столбцов —
//     выбор режима», БЕЗ title), статический значок = перекрестье
//     (полосы строки и столбца); по-прежнему в ряду 3 СЛЕВА от
//     «Сформировать»; #wsCrossMenu — контейнер меню (role="menu",
//     aria-label, class ws-cross-menu, hidden) после #wsCrossTip;
//     #wsCrossTip — заголовок «Подсветка строк и столбцов», описание
//     перечисляет 4 режима и говорит про клик, живое состояние
//     #wsCrossTipState; в HTML не осталось onclick toggleCross().
//   CSS: .ws-cross-menu — fixed, z-index 9460 (выше info-окон 9450),
//     pointer-events auto, [hidden] → display:none; .ws-cm-item —
//     кнопка-строка (flex, 100%, 12px, border 0, cursor pointer),
//     hover, focus-visible; .ws-cm-on — синий тинт + галочка
//     (.ws-cm-check скрыта по умолчанию); светлая тема (меню, пункт,
//     hover, активный); мобильный ≤1023px — #wsCrossMenu display:none
//     рядом с #wsCrossBtn; прежние правила aria-pressed кнопки живы.
//   JS: состояние _crossMode 'cross' по умолчанию, _CROSS_MODES —
//     4 режима по порядку (cross/row/col/off) с name/toast,
//     _crossMenuOpen false, _crossOn УДАЛЁН; гейты _crossRowOn/
//     _crossColOn; _dayHover — режим без столбца → day=null;
//     _rowHover — режим без строки → ri=null; mouseover сетки —
//     гейт `self._crossMode === 'off'`, итогов — `!self._crossRowOn()`;
//     toggleCrossMenu — открыть/закрыть; _showCrossMenu — синхронизация
//     пунктов, перенос в <body>, aria-expanded, позиция под кнопкой
//     (left = кнопка, top = bottom + 4, у правой кромки — сдвиг влево);
//     _hideCrossMenu; _renderCrossMenu — 4 кнопки menuitemradio с
//     data-mode и onclick setCrossMode; _syncCrossMenu — aria-checked
//     и класс только у активного; setCrossMode — тот же режим → только
//     закрыть, неизвестный → no-op, сохранение kip8_ws_hl_mode_v1,
//     применение, закрытие, фокус, тост; _applyCrossMode — aria-pressed
//     по режиму, data-mode, aria-label с названием, значок, снятие
//     подсветки, синхронизация, текст подсказки; _crossIcon — полосы
//     по режиму (off — черта); init — восстановление kip8_ws_hl_mode_v1
//     (валидный id), миграция kip8_ws_cross_v1='0' → off, рендер меню
//     и применение; init — Esc/клик вне/прокрутка закрывают меню;
//     _showCrossTip — название режима и гейт открытого меню.
//   VM: гейты по 4 режимам; setCrossMode cross→row (localStorage, атрибуты,
//     значок, _cellHover(null), меню закрыто, тост); →off (aria-pressed
//     false, тост «выключена»); тот же режим — без тоста; _dayHover в
//     режиме row не подсвечивает столбец; _rowHover в режиме col не
//     подсвечивает строку; _cellHover в row — строка есть, столбца нет;
//     _showCrossMenu — позиция и сдвиг от правой кромки; _hideCrossMenu;
//     _syncCrossMenu на мок-пунктах; _renderCrossMenu — 4 пункта;
//     _applyCrossMode — текст подсказки.
//   SW: kip8test kipia-test-v771 / kip8 kipia-v568 (версия выводится
//     из репозитория — файл универсален для зеркал).
//
// Запуск: через tests/run-all.js (require './test-task562.js').

const fs = require('fs');
const path = require('path');
const { test, describe, assertTrue, assertFalse, assertEqual } = require('./test-helpers.js');

const ROOT = path.join(__dirname, '..');
const INDEX_SRC = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const SW_SRC = fs.readFileSync(path.join(ROOT, 'sw.js'), 'utf8');

// Префикс localStorage-ключей текущего репозитория (как test-task559)
const PFX_MATCH = INDEX_SRC.match(/const PB_FAV_KEY = '(\w+?)_phonebook_favorites'/);
const PFX = PFX_MATCH ? PFX_MATCH[1] : null;
// Task 562: kip8test v770→v771; kip8 v567→v568
const SW_EXPECTED = { kip8test: 'kipia-test-v771', kip8: 'kipia-v568' }[PFX] || null;
const SW_PREV = { kip8test: 'kipia-test-v770', kip8: 'kipia-v567' }[PFX] || null;
const SW_NEXT = { kip8test: 'kipia-test-v772', kip8: 'kipia-v569' }[PFX] || null;

// ============================================================
// Утилиты (как test-task328/319)
// ============================================================
function methodText(src, name) {
    const sig = '\n        ' + name + ': function';
    const i = src.indexOf(sig);
    if (i === -1) return '';
    const rest = src.slice(i + 1);
    const m = rest.match(/\n        [a-zA-Z_]+: function|\n    \};/);
    const end = m ? m.index : rest.length;
    return rest.slice(0, end);
}

function methodFn(src, name) {
    const txt = methodText(src, name);
    assertTrue(txt.length > 0, 'метод найден: ' + name);
    const obj = new Function('return ({' + txt + '\n});')();
    return obj[name];
}

function initText() {
    return INDEX_SRC.slice(INDEX_SRC.indexOf('init: function'),
                           INDEX_SRC.indexOf('_refreshFromUrlState: function'));
}

function buttonTag(html, id) {
    const m = html.match(new RegExp('<button[^>]*id="' + id + '"[^>]*>'));
    return m ? m[0] : '';
}

// Секция Табеля: от страницы до контейнера сетки (тулбар + окна + меню)
const WS_HTML = INDEX_SRC.slice(INDEX_SRC.indexOf('id="page-work-schedule"'),
                                INDEX_SRC.indexOf('id="wsGridWrap"'));

// ============================================================
// 1. HTML
// ============================================================
describe('Task 562 — HTML: кнопка-меню, контейнер меню, окно-подсказка', () => {

    test('HTML: #wsCrossBtn — menu-button (onclick toggleCrossMenu, aria-haspopup/expanded/pressed, data-mode)', () => {
        const tag = buttonTag(WS_HTML, 'wsCrossBtn');
        assertTrue(tag.length > 0, 'кнопка есть');
        assertTrue(tag.indexOf('WorkSchedule.toggleCrossMenu(event)') !== -1,
            'onclick → WorkSchedule.toggleCrossMenu(event)');
        assertTrue(tag.indexOf('aria-haspopup="true"') !== -1,
            'aria-haspopup="true" (кнопка меню)');
        assertTrue(tag.indexOf('aria-expanded="false"') !== -1,
            'aria-expanded="false" (меню закрыто)');
        assertTrue(tag.indexOf('aria-pressed="true"') !== -1,
            'aria-pressed="true" — подсветка активна (режим по умолчанию)');
        assertTrue(tag.indexOf('data-mode="cross"') !== -1,
            'data-mode="cross" (режим по умолчанию)');
        assertTrue(tag.indexOf('aria-label="Подсветка строк и столбцов — выбор режима"') !== -1,
            'aria-label — выбор режима');
        assertFalse(/title="/.test(tag), 'нативного title нет (Task 328)');
    });

    test('HTML: #wsCrossBtn — статический значок = перекрестье (полосы строки И столбца)', () => {
        const i = WS_HTML.indexOf('id="wsCrossBtn"');
        const btnFull = WS_HTML.slice(i, WS_HTML.indexOf('</button>', i));
        assertTrue(btnFull.indexOf('viewBox="0 0 24 24"') !== -1, 'svg 24×24');
        assertTrue(btnFull.indexOf('M3 9h18v6H3z') !== -1 &&
                   btnFull.indexOf('M9 3h6v18H9z') !== -1,
            'заливки строки (M3 9h18v6H3z) и столбца (M9 3h6v18H9z)');
    });

    test('HTML: #wsCrossBtn — в ряду 3, СЛЕВА от «Сформировать» (порядок Task 328/325 сохранён)', () => {
        const iAct = WS_HTML.indexOf('id="wsActionsRow"');
        const chunk = WS_HTML.slice(iAct, WS_HTML.indexOf('id="wsCancelBtn"'));
        const iView = chunk.indexOf('id="wsViewBtn"');
        const iCross = chunk.indexOf('id="wsCrossBtn"');
        const iGen = chunk.indexOf('id="wsGenerateBtn"');
        assertTrue(iView !== -1 && iCross !== -1 && iGen !== -1, 'кнопки ряда есть');
        assertTrue(iView < iCross && iCross < iGen,
            'Вид → подсветка → Сформировать');
    });

    test('HTML: #wsCrossMenu — контейнер меню после #wsCrossTip (role=menu, hidden)', () => {
        const iMenu = WS_HTML.indexOf('<div id="wsCrossMenu"');
        assertTrue(iMenu !== -1, 'контейнер меню есть');
        const tag = WS_HTML.slice(iMenu, WS_HTML.indexOf('>', iMenu) + 1);
        assertTrue(tag.indexOf('class="ws-cross-menu"') !== -1, 'класс ws-cross-menu');
        assertTrue(tag.indexOf('role="menu"') !== -1, 'role="menu"');
        assertTrue(tag.indexOf('aria-label="Режим подсветки строк и столбцов"') !== -1,
            'aria-label меню');
        assertTrue(/\shidden\b/.test(tag), 'скрыто по умолчанию');
        const iTip = WS_HTML.indexOf('<div id="wsCrossTip"');
        assertTrue(iTip !== -1 && iTip < iMenu, 'меню размечено ПОСЛЕ окна #wsCrossTip');
        // пустой контейнер — пункты рендерит JS
        const end = WS_HTML.indexOf('</div>', iMenu);
        assertFalse(WS_HTML.slice(iMenu, end).indexOf('<button') !== -1,
            'пунктов в статике нет (рендерит _renderCrossMenu)');
    });

    test('HTML: #wsCrossTip — заголовок/описание про режимы, живое состояние', () => {
        const iTip = WS_HTML.indexOf('<div id="wsCrossTip"');
        const tip = WS_HTML.slice(iTip, WS_HTML.indexOf('</div>\n                </div>', iTip));
        assertTrue(tip.indexOf('<div class="ws-rt-date">Подсветка строк и столбцов</div>') !== -1,
            'заголовок «Подсветка строк и столбцов» (было «Перекрёстная подсветка…»)');
        assertTrue(tip.indexOf('Клик по кнопке открывает выбор режима') !== -1,
            'описание: клик открывает выбор режима');
        ['перекрестье', 'только строка', 'только столбец', 'без подсветки'].forEach(function(w) {
            assertTrue(tip.indexOf(w) !== -1, 'описание упоминает режим: ' + w);
        });
        assertTrue(tip.indexOf('<span id="wsCrossTipState">Перекрестье — строка и столбец</span>') !== -1,
            'живое состояние: название режима по умолчанию');
        assertFalse(tip.indexOf('Кнопка включает и выключает подсветку') !== -1,
            'прежний текст вкл/выкл удалён');
    });

    test('HTML: санитарный — onclick toggleCross() (Task 328) больше нет в разметке', () => {
        assertFalse(INDEX_SRC.indexOf('onclick="WorkSchedule.toggleCross()"') !== -1,
            'старый onclick удалён');
        assertTrue(INDEX_SRC.indexOf('onclick="WorkSchedule.toggleCrossMenu(event)"') !== -1,
            'новый onclick на месте');
    });
});

// ============================================================
// 2. CSS
// ============================================================
describe('Task 562 — CSS: меню режимов', () => {

    test('CSS: .ws-cross-menu — fixed, z-index 9460, интерактивное, [hidden] скрыто', () => {
        const re = /\.ws-cross-menu \{[^}]*position:\s*fixed[^}]*z-index:\s*9460[^}]*pointer-events:\s*auto/;
        assertTrue(re.test(INDEX_SRC), 'fixed + z-index 9460 + pointer-events auto');
        assertTrue(/\.ws-cross-menu \{[^}]*min-width:\s*236px/.test(INDEX_SRC), 'min-width 236px');
        assertTrue(/\.ws-cross-menu\[hidden\] \{ display: none; \}/.test(INDEX_SRC),
            '[hidden] → display:none');
        // выше info-окон .ws-refresh-tip (9450)
        const tipZ = INDEX_SRC.match(/\.ws-refresh-tip \{[^}]*z-index:\s*(\d+)/);
        assertTrue(tipZ && Number(tipZ[1]) < 9460, 'меню выше info-окон (9450)');
    });

    test('CSS: .ws-cm-item — кнопка-строка (flex, 100%, 12px, без рамки)', () => {
        const re = /\.ws-cm-item \{[^}]*display:\s*flex[^}]*width:\s*100%[^}]*border:\s*0[^}]*font-size:\s*12px[^}]*cursor:\s*pointer/;
        assertTrue(re.test(INDEX_SRC), 'flex / 100% / border 0 / 12px / pointer');
        assertTrue(/\.ws-cm-item:hover \{ background: rgba\(74, 143, 199, 0\.14\); \}/.test(INDEX_SRC),
            'hover — лёгкий синий тинт');
        assertTrue(/\.ws-cm-item:focus-visible \{ outline:/.test(INDEX_SRC),
            'фокус с клавиатуры видим');
        assertTrue(/\.ws-cm-item svg \{ width: 16px; height: 16px;/.test(INDEX_SRC),
            'значок пункта 16×16');
    });

    test('CSS: активный пункт — .ws-cm-on тинт + галочка (скрыта по умолчанию)', () => {
        assertTrue(/\.ws-cm-item \.ws-cm-check \{[^}]*visibility:\s*hidden/.test(INDEX_SRC),
            'галочка скрыта по умолчанию');
        assertTrue(/\.ws-cm-item\.ws-cm-on \{[^}]*background:\s*rgba\(74, 143, 199, 0\.22\)[^}]*font-weight:\s*600/.test(INDEX_SRC),
            '.ws-cm-on — синий тинт 0.22 + жирная подпись');
        assertTrue(/\.ws-cm-item\.ws-cm-on \.ws-cm-check \{ visibility: visible; \}/.test(INDEX_SRC),
            'у активного пункта галочка видна');
    });

    test('CSS: светлая тема — меню, пункт, hover, активный', () => {
        assertTrue(/\[data-theme="light"\] \.ws-cross-menu \{[^}]*background:\s*#fbf8f0/.test(INDEX_SRC),
            'светлая тема меню (как .ws-refresh-tip)');
        assertTrue(/\[data-theme="light"\] \.ws-cm-item \{ color: #333; \}/.test(INDEX_SRC),
            'пункт — тёмный текст');
        assertTrue(/\[data-theme="light"\] \.ws-cm-item:hover \{/.test(INDEX_SRC), 'hover светлой темы');
        assertTrue(/\[data-theme="light"\] \.ws-cm-item\.ws-cm-on \{/.test(INDEX_SRC), 'активный светлой темы');
    });

    test('CSS: мобильный ≤1023px — #wsCrossMenu display:none рядом с #wsCrossBtn', () => {
        const iMob = INDEX_SRC.indexOf('/* 1) кнопка подсветки — СКРЫТА на мобильном */');
        const chunk = INDEX_SRC.slice(iMob, iMob + 500);
        assertTrue(/#wsCrossBtn\s*\{\s*display:\s*none;?\s*\}/.test(chunk), 'кнопка скрыта (Task 334)');
        assertTrue(/#wsCrossMenu\s*\{\s*display:\s*none;?\s*\}/.test(chunk), 'меню скрыто (Task 562)');
    });

    test('CSS: прежние состояния кнопки aria-pressed (ВКЛ тинт / ВЫКЛ приглушение) живы', () => {
        assertTrue(/\.ws-cross-btn\[aria-pressed="true"\] \{[^}]*background:\s*rgba\(74, 143, 199, 0\.18\)/.test(INDEX_SRC),
            'ВКЛ — синий тинт');
        assertTrue(/\.ws-cross-btn\[aria-pressed="false"\] \{[^}]*color:\s*var\(--text-secondary/.test(INDEX_SRC),
            'ВЫКЛ — нейтральный цвет');
        assertTrue(/\.ws-cross-btn\[aria-pressed="false"\] svg \{ opacity: 0\.55; \}/.test(INDEX_SRC),
            'ВЫКЛ — значок приглушён');
    });
});

// ============================================================
// 3. JS — исходник
// ============================================================
describe('Task 562 — JS: состояние, гейты, методы меню', () => {

    test('JS: состояние — _crossMode "cross" по умолчанию, _CROSS_MODES ×4 по порядку, _crossMenuOpen', () => {
        assertTrue(/_crossMode:\s*'cross'/.test(INDEX_SRC), "_crossMode: 'cross'");
        assertTrue(/_crossMenuOpen:\s*false/.test(INDEX_SRC), '_crossMenuOpen: false');
        assertFalse(/_crossOn:\s*(true|false)/.test(INDEX_SRC), '_crossOn (Task 328) удалён');
        const i = INDEX_SRC.indexOf('_CROSS_MODES: [');
        assertTrue(i !== -1, '_CROSS_MODES есть');
        const arr = INDEX_SRC.slice(i, INDEX_SRC.indexOf('],', i));
        ['cross', 'row', 'col', 'off'].forEach(function(id, k) {
            const p = arr.indexOf("id: '" + id + "'");
            assertTrue(p !== -1, 'режим ' + id);
            if (k > 0) assertTrue(p > arr.indexOf("id: '" + ['cross','row','col','off'][k-1] + "'"),
                'порядок: ' + id + ' после предыдущего');
        });
        assertTrue(arr.indexOf("toast: 'Подсветка строк и столбцов выключена'") !== -1,
            'тост off — прежний текст Task 328');
    });

    test('JS: гейты _crossRowOn/_crossColOn — перекрестье даёт оба', () => {
        const row = methodText(INDEX_SRC, '_crossRowOn');
        const col = methodText(INDEX_SRC, '_crossColOn');
        assertTrue(row.indexOf("this._crossMode === 'cross' || this._crossMode === 'row'") !== -1,
            'строка: cross или row');
        assertTrue(col.indexOf("this._crossMode === 'cross' || this._crossMode === 'col'") !== -1,
            'столбец: cross или col');
    });

    test('JS: _dayHover/_rowHover — гейт режима в начале метода', () => {
        const dh = methodText(INDEX_SRC, '_dayHover');
        assertTrue(dh.indexOf("if (day !== null && day !== undefined && !this._crossColOn()) day = null;") !== -1,
            '_dayHover: без столбца → day = null');
        const rh = methodText(INDEX_SRC, '_rowHover');
        assertTrue(rh.indexOf("if (ri !== null && ri !== undefined && ri >= 0 && !this._crossRowOn()) ri = null;") !== -1,
            '_rowHover: без строки → ri = null');
        // прежние строки Task 319/316 не потеряны
        assertTrue(rh.indexOf('if (this._hoverRow === ri) return;') !== -1, 'no-op по «не менялся»');
        assertTrue(dh.indexOf('if (this._hoverDay === day) return;') !== -1, 'no-op по «не менялся» (день)');
    });

    test('JS: init — mouseover сетки гейтится по off, итогов — по _crossRowOn', () => {
        const init = initText();
        const iGrid = init.indexOf("getElementById('wsGridWrap')");
        const seg = init.slice(iGrid, iGrid + 1600);
        assertTrue(seg.indexOf("if (self._crossMode === 'off') return;") !== -1,
            'сетка: «без подсветки» — наведение не подсвечивает');
        assertTrue(seg.indexOf('self._cellHover(ri, day);') !== -1,
            'иные режимы — прежний вызов _cellHover');
        const iBody = init.indexOf("ttBody.addEventListener('mouseover'");
        const chunk = init.slice(iBody, iBody + 400);
        assertTrue(chunk.indexOf('if (!self._crossRowOn()) return;') !== -1,
            'итоги: режим без строки не подсвечивает');
        assertFalse(init.indexOf('self._crossOn') !== -1, 'ссылок на _crossOn в init нет');
    });

    test('JS: toggleCrossMenu — открыть/закрыть по флагу', () => {
        const m = methodText(INDEX_SRC, 'toggleCrossMenu');
        assertTrue(m.indexOf('if (this._crossMenuOpen) this._hideCrossMenu();') !== -1, 'открыто → скрыть');
        assertTrue(m.indexOf('else this._showCrossMenu();') !== -1, 'закрыто → показать');
    });

    test('JS: _showCrossMenu — синхронизация, <body>, aria-expanded, позиция под кнопкой, кромка', () => {
        const m = methodText(INDEX_SRC, '_showCrossMenu');
        assertTrue(m.indexOf('this._syncCrossMenu();') !== -1, 'пункты синхронизированы');
        assertTrue(m.indexOf('menu.parentNode !== document.body') !== -1 &&
                   m.indexOf('document.body.appendChild(menu);') !== -1,
            'перенос в <body> (приём Task 319)');
        assertTrue(m.indexOf('menu.hidden = false;') !== -1, 'показ');
        assertTrue(m.indexOf("btn.setAttribute('aria-expanded', 'true')") !== -1, 'aria-expanded=true');
        assertTrue(m.indexOf('menu.style.top = Math.round(r.bottom + 4)') !== -1,
            'top = низ кнопки + 4');
        assertTrue(m.indexOf('if (vw > 0 && left + mw > vw - 6) left = Math.max(6, vw - mw - 6);') !== -1,
            'у правой кромки — сдвиг влево');
    });

    test('JS: _hideCrossMenu — hidden, флаг, aria-expanded=false', () => {
        const m = methodText(INDEX_SRC, '_hideCrossMenu');
        assertTrue(m.indexOf('menu.hidden = true;') !== -1, 'скрытие');
        assertTrue(m.indexOf('this._crossMenuOpen = false;') !== -1, 'флаг сброшен');
        assertTrue(m.indexOf("btn.setAttribute('aria-expanded', 'false')") !== -1, 'aria-expanded=false');
    });

    test('JS: _renderCrossMenu — пункты из _CROSS_MODES (menuitemradio, data-mode, onclick)', () => {
        const m = methodText(INDEX_SRC, '_renderCrossMenu');
        assertTrue(m.indexOf('this._CROSS_MODES.length') !== -1, 'цикл по _CROSS_MODES');
        assertTrue(m.indexOf('role="menuitemradio"') !== -1, 'role=menuitemradio');
        assertTrue(m.indexOf('data-mode="\' + m.id + \'"') !== -1, 'data-mode');
        assertTrue(m.indexOf('aria-checked="false"') !== -1, 'начальный aria-checked=false');
        assertTrue(m.indexOf('onclick="WorkSchedule.setCrossMode(\\\'\' + m.id + \'\\\')"') !== -1,
            'onclick → setCrossMode(id)');
        assertTrue(m.indexOf('this._crossIcon(m.id)') !== -1, 'значок по режиму');
        assertTrue(m.indexOf('menu.innerHTML = html;') !== -1, 'рендер в контейнер');
    });

    test('JS: _syncCrossMenu — aria-checked и класс только у активного', () => {
        const m = methodText(INDEX_SRC, '_syncCrossMenu');
        assertTrue(m.indexOf("el.getAttribute('data-mode') === this._crossMode") !== -1, 'активный по data-mode');
        assertTrue(m.indexOf("el.setAttribute('aria-checked', on ? 'true' : 'false')") !== -1, 'aria-checked');
        assertTrue(m.indexOf("el.classList.toggle('ws-cm-on', on)") !== -1, 'класс ws-cm-on');
    });

    test('JS: setCrossMode — тот же режим/неизвестный/сохранение/применение/закрытие/фокус/тост', () => {
        const m = methodText(INDEX_SRC, 'setCrossMode');
        assertTrue(m.indexOf('var def = this._crossModeDef(mode);') !== -1 && m.indexOf('if (!def) return;') !== -1,
            'неизвестный id — no-op');
        assertTrue(m.indexOf('if (mode === this._crossMode) { this._hideCrossMenu(); return; }') !== -1,
            'тот же режим — только закрыть меню');
        assertTrue(m.indexOf("localStorage.setItem('kip8_ws_hl_mode_v1', mode)") !== -1,
            'сохранение kip8_ws_hl_mode_v1');
        assertTrue(m.indexOf('this._applyCrossMode();') !== -1, 'применение');
        assertTrue(m.indexOf('this._hideCrossMenu();') !== -1, 'закрытие меню');
        assertTrue(m.indexOf('btn.focus();') !== -1, 'фокус возвращается кнопке');
        assertTrue(m.indexOf('KipToast.show(def.toast);') !== -1, 'тост режима');
        assertFalse(m.indexOf('_crossOn') !== -1, 'без _crossOn');
    });

    test('JS: _applyCrossMode — aria-pressed по режиму, data-mode, aria-label, значок, снятие, подсказка', () => {
        const m = methodText(INDEX_SRC, '_applyCrossMode');
        assertTrue(m.indexOf("btn.setAttribute('aria-pressed', this._crossMode === 'off' ? 'false' : 'true');") !== -1,
            'aria-pressed false только у off');
        assertTrue(m.indexOf("btn.setAttribute('data-mode', this._crossMode);") !== -1, 'data-mode');
        assertTrue(m.indexOf("'Подсветка строк и столбцов — выбор режима. Сейчас: '") !== -1 &&
                   m.indexOf('this._crossModeName()') !== -1, 'aria-label с названием режима');
        assertTrue(m.indexOf('btn.innerHTML = this._crossIcon(this._crossMode);') !== -1, 'значок кнопки');
        assertTrue(m.indexOf('this._cellHover(null);') !== -1, 'снятие остатка подсветки');
        assertTrue(m.indexOf('this._syncCrossMenu();') !== -1, 'пункты меню');
        assertTrue(m.indexOf("getElementById('wsCrossTipState')") !== -1 &&
                   m.indexOf('st.textContent = this._crossModeName();') !== -1, 'живое состояние подсказки');
        assertFalse(m.indexOf('KipToast') !== -1, 'тоста нет (только setCrossMode)');
    });

    test('JS: _crossModeDef/_crossModeName — поиск по id', () => {
        const d = methodText(INDEX_SRC, '_crossModeDef');
        assertTrue(d.indexOf('this._CROSS_MODES[i].id === mode') !== -1 && d.indexOf('return null;') !== -1,
            'описание или null');
        const n = methodText(INDEX_SRC, '_crossModeName');
        assertTrue(n.indexOf('this._crossModeDef(this._crossMode)') !== -1 &&
                   n.indexOf('return def ? def.name : \'\';') !== -1, 'name текущего режима');
    });

    test('JS: _crossIcon — полосы строки/столбца по режиму, off — черта', () => {
        const m = methodText(INDEX_SRC, '_crossIcon');
        assertTrue(m.indexOf("if (mode === 'cross')") !== -1 && m.indexOf("else if (mode === 'row')") !== -1 &&
                   m.indexOf("else if (mode === 'col')") !== -1, 'ветки четырёх режимов');
        assertTrue(m.indexOf('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">') !== -1,
            'обёртка svg 24×24');
        assertTrue(m.indexOf('M5 5l14 14') !== -1, 'off — диагональная черта');
    });

    test('JS: init — восстановление kip8_ws_hl_mode_v1, миграция Task 328, рендер и применение', () => {
        const init = initText();
        assertTrue(init.indexOf("localStorage.getItem('kip8_ws_hl_mode_v1')") !== -1, 'чтение нового ключа');
        assertTrue(init.indexOf('if (savedHl && this._crossModeDef(savedHl))') !== -1,
            'только валидный id режима');
        assertTrue(init.indexOf("localStorage.getItem('kip8_ws_cross_v1') === '0'") !== -1 &&
                   init.indexOf("this._crossMode = 'off';") !== -1,
            'миграция: прежний «выкл» → off');
        assertTrue(init.indexOf('this._renderCrossMenu();') !== -1, 'пункты меню отрисованы');
        assertTrue(init.indexOf('this._applyCrossMode();') !== -1, 'режим применён к кнопке');
        assertFalse(init.indexOf("localStorage.getItem('kip8_ws_cross_v1') === '0') {\n                    this._crossOn") !== -1,
            'прежнее восстановление _crossOn удалено');
    });

    test('JS: init — Esc, клик вне и прокрутка закрывают меню', () => {
        const init = initText();
        const iEsc = init.indexOf("if (ev.key === 'Escape')");
        const escSeg = init.slice(iEsc, iEsc + 900);
        assertTrue(escSeg.indexOf('selfOnce._hideCrossMenu();') !== -1, 'Esc → _hideCrossMenu');
        const iOut = init.indexOf("if (!selfOnce._crossMenuOpen) return;");
        assertTrue(iOut !== -1, 'клик вне: слушатель только при открытом меню');
        const outSeg = init.slice(iOut, iOut + 400);
        assertTrue(outSeg.indexOf("t.closest('#wsCrossMenu, #wsCrossBtn')") !== -1,
            'клик по меню/кнопке не закрывает (разбирают их обработчики)');
        assertTrue(outSeg.indexOf('selfOnce._hideCrossMenu();') !== -1, 'иное — закрыть');
        const iScr = init.indexOf("document.addEventListener('scroll'");
        const scrSeg = init.slice(iScr, iScr + 300);
        assertTrue(scrSeg.indexOf('self._hideCrossMenu();') !== -1, 'прокрутка закрывает меню');
    });

    // kip8 (PROD): синхронизация настроек Task 551 — режим подсветки
    // уходит на сервер (хук scheduleSave в setCrossMode; ключ
    // kip8_ws_hl_mode_v1 в белых списках клиента KEYS и сервера
    // ALLOWED_KEYS — UserSettingsArchive.gs); в kip8test KipSettingsSync
    // нет — тест не регистрируется
    if (INDEX_SRC.indexOf('var KipSettingsSync = {') !== -1) {
        test('JS (kip8): Task 551 — хук scheduleSave в setCrossMode, ключ в KEYS и ALLOWED_KEYS', () => {
            const m = methodText(INDEX_SRC, 'setCrossMode');
            assertTrue(m.indexOf('KipSettingsSync.scheduleSave();') !== -1,
                'хук scheduleSave в setCrossMode (бывший toggleCross)');
            const keys = INDEX_SRC.slice(INDEX_SRC.indexOf('var KipSettingsSync = {'),
                                         INDEX_SRC.indexOf('KEY_PREFIXES', INDEX_SRC.indexOf('var KipSettingsSync = {')));
            assertTrue(keys.indexOf("'kip8_ws_hl_mode_v1'") !== -1, 'ключ в KEYS клиента');
            assertFalse(keys.indexOf("'kip8_ws_cross_v1'") !== -1, 'прежний ключ из KEYS удалён');
            const hooks = (INDEX_SRC.match(/KipSettingsSync\.scheduleSave\(\);/g) || []).length;
            assertEqual(hooks, 6, 'ровно 6 хуков (число Task 551 сохранено)');
            const gs = fs.readFileSync(path.join(ROOT, 'scripts', 'UserSettingsArchive.gs'), 'utf8');
            assertTrue(gs.indexOf("'kip8_ws_hl_mode_v1': true") !== -1, 'ключ в ALLOWED_KEYS сервера');
            assertFalse(gs.indexOf("'kip8_ws_cross_v1'") !== -1, 'прежний ключ с сервера удалён');
        });
    }

    test('JS: _showCrossTip — название режима; при открытом меню окно не показывается', () => {
        const m = methodText(INDEX_SRC, '_showCrossTip');
        assertTrue(m.indexOf('if (this._crossMenuOpen) return;') !== -1, 'гейт открытого меню');
        assertTrue(m.indexOf('st.textContent = this._crossModeName();') !== -1, 'живое состояние — режим');
        assertFalse(m.indexOf("this._crossOn ?") !== -1, 'без _crossOn');
    });
});

// ============================================================
// 4. VM — поведение на моках
// ============================================================
describe('Task 562 — VM: режимы на моках', () => {

    const METHODS = ['_crossRowOn', '_crossColOn', '_crossModeDef', '_crossModeName', '_crossIcon',
                     'toggleCrossMenu', '_showCrossMenu', '_hideCrossMenu', '_renderCrossMenu',
                     '_syncCrossMenu', 'setCrossMode', '_applyCrossMode'];

    function makeCtx(extra) {
        const texts = METHODS.map(n => methodText(INDEX_SRC, n)).filter(t => t.length > 0);
        assertEqual(texts.length, METHODS.length, 'все методы Task 562 найдены');
        // _CROSS_MODES из исходника (объектный литерал)
        const i = INDEX_SRC.indexOf('_CROSS_MODES: [');
        const j = INDEX_SRC.indexOf('],', i) + 1;
        const modesSrc = INDEX_SRC.slice(i, j);
        const modes = new Function('return ({' + modesSrc + '\n});')()._CROSS_MODES;
        return new Function('modes', 'return ({' + texts.join('\n') + '\n' +
            "_crossMode: 'cross', _CROSS_MODES: modes, _crossMenuOpen: false," +
            "_cellHover: function(d) { this._lastHover = d; }," +
            (extra || '') + '\n});')(modes);
    }

    // мок-кнопка: атрибуты + innerHTML
    function mockBtn() {
        return { attrs: {}, html: '',
                 setAttribute: function(k, v) { this.attrs[k] = v; } };
    }
    // мок-меню: пункты с data-mode/classList, как после _renderCrossMenu
    function mockMenu(withItems) {
        const items = [];
        const menu = { hidden: true, style: {}, offsetWidth: 240, parentNode: null,
                       set innerHTML(v) { this._html = v; this._items = null; },
                       get innerHTML() { return this._html || ''; } };
        if (withItems) {
            ['cross', 'row', 'col', 'off'].forEach(function(id) {
                const it = { attrs: { 'data-mode': id }, on: false,
                             getAttribute: function(k) { return this.attrs[k]; },
                             setAttribute: function(k, v) { this.attrs[k] = v; },
                             classList: { toggle: function(cls, on) { it.on = on; } } };
                items.push(it);
            });
        }
        menu.querySelectorAll = function() { return items; };
        return menu;
    }

    test('VM: гейты — матрица 4 режимов', () => {
        const ctx = makeCtx();
        const expect = { cross: [true, true], row: [true, false], col: [false, true], off: [false, false] };
        Object.keys(expect).forEach(function(mode) {
            ctx._crossMode = mode;
            assertEqual(ctx._crossRowOn(), expect[mode][0], mode + ': строка');
            assertEqual(ctx._crossColOn(), expect[mode][1], mode + ': столбец');
        });
    });

    test('VM: _crossIcon — полосы по режиму', () => {
        const ctx = makeCtx();
        const cross = ctx._crossIcon('cross');
        assertTrue(cross.indexOf('M3 9h18v6H3z') !== -1 && cross.indexOf('M9 3h6v18H9z') !== -1,
            'cross — строка И столбец');
        const row = ctx._crossIcon('row');
        assertTrue(row.indexOf('M3 9h18v6H3z') !== -1 && row.indexOf('M9 3h6v18H9z') === -1,
            'row — только строка');
        const col = ctx._crossIcon('col');
        assertTrue(col.indexOf('M3 9h18v6H3z') === -1 && col.indexOf('M9 3h6v18H9z') !== -1,
            'col — только столбец');
        const off = ctx._crossIcon('off');
        assertTrue(off.indexOf('M3 9h18v6H3z') === -1 && off.indexOf('M9 3h6v18H9z') === -1 &&
                   off.indexOf('M5 5l14 14') !== -1, 'off — без полос, с чертой');
        [cross, row, col, off].forEach(function(s) {
            assertTrue(s.indexOf('<svg viewBox="0 0 24 24"') === 0 && s.slice(-6) === '</svg>', 'svg-обёртка');
        });
    });

    test('VM: setCrossMode cross → row — localStorage, атрибуты, значок, снятие, меню, тост', () => {
        const saved = {};
        const btn = mockBtn();
        const menu = mockMenu(true);
        const toasts = [];
        let focused = 0;
        btn.focus = function() { focused++; };
        const st = { textContent: '' };
        const gBackup = { ls: global.localStorage, doc: global.document, toast: global.KipToast };
        global.localStorage = { setItem: function(k, v) { saved[k] = v; } };
        global.document = { getElementById: function(id) {
            return id === 'wsCrossBtn' ? btn : id === 'wsCrossMenu' ? menu :
                   id === 'wsCrossTipState' ? st : null;
        } };
        global.KipToast = { show: function(m) { toasts.push(m); } };
        try {
            const ctx = makeCtx();
            ctx.setCrossMode('row');
            assertEqual(ctx._crossMode, 'row', 'режим row');
            assertEqual(saved.kip8_ws_hl_mode_v1, 'row', 'сохранено kip8_ws_hl_mode_v1=row');
            assertEqual(btn.attrs['aria-pressed'], 'true', 'aria-pressed=true (подсветка активна)');
            assertEqual(btn.attrs['data-mode'], 'row', 'data-mode=row');
            assertEqual(btn.attrs['aria-label'], 'Подсветка строк и столбцов — выбор режима. Сейчас: Только строка',
                'aria-label с названием режима');
            assertTrue(btn.innerHTML.indexOf('M3 9h18v6H3z') !== -1 && btn.innerHTML.indexOf('M9 3h6v18H9z') === -1,
                'значок кнопки — только строка');
            assertEqual(ctx._lastHover, null, '_cellHover(null) — остаток снят');
            assertTrue(menu.hidden === true && ctx._crossMenuOpen === false, 'меню закрыто');
            assertEqual(btn.attrs['aria-expanded'], 'false', 'aria-expanded=false');
            assertEqual(focused, 1, 'фокус возвращён кнопке');
            assertEqual(toasts.length, 1, 'один тост');
            assertEqual(toasts[0], 'Подсветка: только строка', 'текст тоста row');
            // пункты меню: активен только row
            const items = menu.querySelectorAll();
            assertTrue(items[1].on === true && items[1].attrs['aria-checked'] === 'true', 'пункт row активен');
            assertTrue(items[0].on === false && items[0].attrs['aria-checked'] === 'false', 'пункт cross снят');
            assertEqual(st.textContent, 'Только строка', 'живое состояние подсказки');
        } finally {
            global.localStorage = gBackup.ls; global.document = gBackup.doc; global.KipToast = gBackup.toast;
        }
    });

    test('VM: setCrossMode → off — aria-pressed=false, тост «выключена»; тот же режим — без тоста', () => {
        const btn = mockBtn();
        const menu = mockMenu(true);
        const toasts = [];
        const gBackup = { ls: global.localStorage, doc: global.document, toast: global.KipToast };
        global.localStorage = { setItem: function() {} };
        global.document = { getElementById: function(id) {
            return id === 'wsCrossBtn' ? btn : id === 'wsCrossMenu' ? menu : null;
        } };
        global.KipToast = { show: function(m) { toasts.push(m); } };
        try {
            const ctx = makeCtx();
            ctx.setCrossMode('off');
            assertEqual(ctx._crossMode, 'off', 'режим off');
            assertEqual(btn.attrs['aria-pressed'], 'false', 'aria-pressed=false (ВЫКЛ)');
            assertTrue(btn.innerHTML.indexOf('M5 5l14 14') !== -1, 'значок — сетка с чертой');
            assertEqual(toasts[0], 'Подсветка строк и столбцов выключена', 'тост off (текст Task 328)');
            // тот же режим — только закрыть меню, без тоста/пересохранения
            const n = toasts.length;
            ctx._crossMenuOpen = true;
            ctx.setCrossMode('off');
            assertEqual(toasts.length, n, 'повторный выбор того же режима — без тоста');
            assertTrue(ctx._crossMenuOpen === false, 'меню закрыто');
            // неизвестный id — no-op
            ctx.setCrossMode('bogus');
            assertEqual(ctx._crossMode, 'off', 'неизвестный id не меняет режим');
        } finally {
            global.localStorage = gBackup.ls; global.document = gBackup.doc; global.KipToast = gBackup.toast;
        }
    });

    test('VM: _dayHover/_rowHover/_cellHover — режим решает, что подсвечивать', () => {
        // реальные методы + гейты на мок-DOM (как test-task319)
        const CROSS = ['_cellHover', '_rowHover', '_rowClass', '_dayHover', '_dayColClass',
                       '_crossRowOn', '_crossColOn'];
        const texts = CROSS.map(n => methodText(INDEX_SRC, n)).filter(t => t.length > 0);
        assertEqual(texts.length, CROSS.length, 'все методы найдены');
        const make = new Function('document', 'return ({' + texts.join('\n') + '\n' +
            "_hoverDay: null, _hoverRow: null, _crossMode: 'cross'" + '\n});');
        const ctx = make({ getElementById: function() { return null; } });

        ctx._crossMode = 'row';
        ctx._cellHover(1, 5);
        assertEqual(ctx._hoverRow, 1, 'row: строка подсвечена');
        assertEqual(ctx._hoverDay, null, 'row: столбец НЕ подсвечен');
        ctx._dayHover(7);
        assertEqual(ctx._hoverDay, null, 'row: шапка даты столбец не подсвечивает');
        ctx._cellHover(null);

        ctx._crossMode = 'col';
        ctx._cellHover(1, 5);
        assertEqual(ctx._hoverRow, null, 'col: строка НЕ подсвечена');
        assertEqual(ctx._hoverDay, 5, 'col: столбец подсвечен');
        ctx._rowHover(3);
        assertEqual(ctx._hoverRow, null, 'col: итоги строку не подсвечивают');
        ctx._cellHover(null);

        ctx._crossMode = 'off';
        ctx._cellHover(1, 5);
        assertEqual(ctx._hoverRow, null, 'off: строки нет');
        assertEqual(ctx._hoverDay, null, 'off: столбца нет');

        ctx._crossMode = 'cross';
        ctx._cellHover(2, 9);
        assertEqual(ctx._hoverRow, 2, 'cross: строка');
        assertEqual(ctx._hoverDay, 9, 'cross: столбец');
    });

    test('VM: toggleCrossMenu + _showCrossMenu — позиция под кнопкой, сдвиг от правой кромки, <body>', () => {
        const btn = mockBtn();
        btn.getBoundingClientRect = function() { return { left: 400, right: 434, bottom: 300 }; };
        let appended = 0;
        const menu = mockMenu(true);
        menu.parentNode = { tag: 'toolbar' };
        const body = { appendChild: function() { appended++; menu.parentNode = body; } };
        const gBackup = { doc: global.document, win: global.window };
        global.document = { getElementById: function(id) { return id === 'wsCrossBtn' ? btn : id === 'wsCrossMenu' ? menu : null; },
                            body: body };
        global.window = { innerWidth: 1024 };
        try {
            const ctx = makeCtx();
            ctx.toggleCrossMenu();                          // закрыто → открыть
            assertTrue(menu.hidden === false && ctx._crossMenuOpen === true, 'меню открыто');
            assertEqual(btn.attrs['aria-expanded'], 'true', 'aria-expanded=true');
            assertEqual(appended, 1, 'перенесено в <body>');
            assertEqual(menu.style.left, '400px', 'left = лево кнопки');
            assertEqual(menu.style.top, '304px', 'top = низ кнопки + 4');
            const items = menu.querySelectorAll();
            assertTrue(items[0].on === true, 'активный пункт синхронизирован (cross)');
            ctx.toggleCrossMenu();                          // открыто → закрыть
            assertTrue(menu.hidden === true && ctx._crossMenuOpen === false, 'меню закрыто повторным кликом');
            assertEqual(btn.attrs['aria-expanded'], 'false', 'aria-expanded=false');
            // у правой кромки: 900 + 240 > 1024 − 6 → left = 1024 − 240 − 6 = 778
            btn.getBoundingClientRect = function() { return { left: 900, right: 934, bottom: 300 }; };
            ctx._showCrossMenu();
            assertEqual(menu.style.left, '778px', 'сдвиг влево от правой кромки');
        } finally {
            global.document = gBackup.doc; global.window = gBackup.win;
        }
    });

    test('VM: _renderCrossMenu — 4 пункта menuitemradio с onclick setCrossMode', () => {
        const menu = mockMenu(false);
        const gBackup = global.document;
        global.document = { getElementById: function(id) { return id === 'wsCrossMenu' ? menu : null; } };
        try {
            makeCtx()._renderCrossMenu();
            const html = menu.innerHTML;
            assertEqual((html.match(/role="menuitemradio"/g) || []).length, 4, '4 пункта');
            ['cross', 'row', 'col', 'off'].forEach(function(id) {
                assertTrue(html.indexOf('data-mode="' + id + '"') !== -1, 'data-mode=' + id);
                assertTrue(html.indexOf("WorkSchedule.setCrossMode('" + id + "')") !== -1, 'onclick ' + id);
            });
            assertTrue(html.indexOf('Перекрестье — строка и столбец') !== -1 &&
                       html.indexOf('Без подсветки') !== -1, 'подписи из _CROSS_MODES');
            assertTrue((html.match(/<svg viewBox="0 0 24 24"/g) || []).length >= 4, 'значки у пунктов');
        } finally {
            global.document = gBackup;
        }
    });

    test('VM: _hideCrossMenu — без DOM не бросает; _syncCrossMenu — мок без querySelectorAll тихо', () => {
        const gBackup = global.document;
        global.document = { getElementById: function() { return null; } };
        try {
            const ctx = makeCtx();
            ctx._crossMenuOpen = true;
            ctx._hideCrossMenu();
            assertTrue(ctx._crossMenuOpen === false, 'флаг сброшен без DOM');
            const menu = {};
            global.document = { getElementById: function(id) { return id === 'wsCrossMenu' ? menu : null; } };
            ctx._syncCrossMenu();  // нет querySelectorAll — тихо
            assertTrue(true, 'не бросает');
        } finally {
            global.document = gBackup;
        }
    });
});

// ============================================================
// 5. Service Worker
// ============================================================
describe('Task 562 — Service Worker', () => {
    test('SW: версия кэша ' + SW_EXPECTED, () => {
        assertTrue(SW_EXPECTED !== null, 'префикс репозитория распознан');
        assertTrue(SW_SRC.indexOf("CACHE_VERSION = '" + SW_EXPECTED + "'") !== -1,
            'CACHE_VERSION = ' + SW_EXPECTED + ' (Task 562 — только фронтенд)');
        assertTrue(SW_SRC.indexOf("'" + SW_PREV + "'") === -1, 'прежняя версия ' + SW_PREV + ' отсутствует');
        assertFalse(SW_SRC.indexOf("'" + SW_NEXT + "'") !== -1, 'лишний инкремент не делался');
    });
});
