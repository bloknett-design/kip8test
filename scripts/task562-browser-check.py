#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Task 562: browser-check — ЧЕТЫРЕ РЕЖИМА ПОДСВЕТКИ СТРОК И СТОЛБЦОВ
# шахматки Табеля (заявка: «В разделе Табель учёта рабочего времени,
# сделай несколько режимов выбора подсветки строк и столбцов»).
# Универсален для kip8test (порт 8998, префикс kip8test, SW v771) и kip8
# (порт 8991, префикс kip8, SW v568). Мок GAS — как Task 558 (3 сотрудника,
# коды, записи), наведение — настоящим mouseover (page.hover).
# Usage: python3 scripts/task562-browser-check.py <repo> <port> <pfx> <sw-ver> <shot-dir-name>
import calendar
import datetime
import json
import os
import sys
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

REPO = sys.argv[1]
PORT = int(sys.argv[2])
PFX = sys.argv[3]
SW_VER = sys.argv[4]
SHOT_NAME = sys.argv[5]
SHOT_DIR = os.path.join('/home/z/my-project/download', SHOT_NAME)
os.makedirs(SHOT_DIR, exist_ok=True)

TODAY = datetime.date.today()
Y, M = TODAY.year, TODAY.month
DIM = calendar.monthrange(Y, M)[1]
D = lambda n: '%04d-%02d-%02d' % (Y, M, max(1, min(DIM, n)))

PASS = 0
FAIL = 0


def check(name, cond, extra=''):
    global PASS, FAIL
    ok = bool(cond)
    if ok:
        PASS += 1
    else:
        FAIL += 1
    print(('  OK ' if ok else '  FAIL ') + name +
          (('  [' + str(extra)[:240] + ']') if (extra and not ok) else ''))


def shot(page, name):
    try:
        page.screenshot(path=os.path.join(SHOT_DIR, name))
    except Exception as e:
        print('  (скриншот %s не сохранён: %s)' % (name, e))


CODES = [
    {'code': 'Д', 'name': 'День (12-час)', 'color': '#FFE082'},
    {'code': 'Н', 'name': 'Ночь (12-час)', 'color': '#B0BEC5'},
    {'code': '', 'name': 'Выходной', 'color': '#EEF0F2'},
]
EMPLOYEES = [
    {'таб_номер': '017', 'ФИО': 'Иванов Иван Иванович', 'тип': 'сменный',
     'смена': 1, 'шаблон_ротации': 1, 'старт_цикла': D(1),
     'дата_приёма': '2024-03-15', 'дата_увольнения': '', 'в_архиве': 0,
     'должность': 'Слесарь КИПиА', 'комментарий': ''},
    {'таб_номер': '023', 'ФИО': 'Петров Пётр Петрович', 'тип': 'сменный',
     'смена': 2, 'шаблон_ротации': 2, 'старт_цикла': D(1),
     'дата_приёма': '2024-03-15', 'дата_увольнения': '', 'в_архиве': 0,
     'должность': 'Слесарь КИПиА', 'комментарий': ''},
    {'таб_номер': '031', 'ФИО': 'Сидоров Сидор Сидорович', 'тип': 'сменный',
     'смена': 3, 'шаблон_ротации': 3, 'старт_цикла': D(1),
     'дата_приёма': '2025-01-20', 'дата_увольнения': '', 'в_архиве': 0,
     'должность': 'Слесарь КИПиА', 'комментарий': ''},
]
PATTERNS = [
    {'id': 1, 'name': 'День', 'cycle': 1, 'description': '', 'days': [{'day': 1, 'status': 'Д'}]},
    {'id': 2, 'name': 'Кандидат В В Д Д', 'cycle': 4, 'description': '',
     'days': [{'day': 1, 'status': ''}, {'day': 2, 'status': ''},
              {'day': 3, 'status': 'Д'}, {'day': 4, 'status': 'Д'}]},
    {'id': 3, 'name': 'Кандидат Д Д В В', 'cycle': 4, 'description': '',
     'days': [{'day': 1, 'status': 'Д'}, {'day': 2, 'status': 'Д'},
              {'day': 3, 'status': ''}, {'day': 4, 'status': ''}]},
]


def E(day, tab, status):
    return {'дата': D(day), 'таб_номер': tab, 'статус': status,
            'переработка': 0, 'праздник': 0, 'источник': 'авто',
            'дата_обновления': '2026-12-01T08:00:00.000Z',
            'замещает': None, 'инструкция': None, 'комментарий': '',
            'часы': None, 'время_начала': None, 'время_окончания': None}


ENTRIES = []
for d in range(1, DIM + 1):
    if (d - 1) % 4 in (2, 3):
        ENTRIES.append(E(d, '023', 'Д'))
    if (d - 1) % 4 in (0, 1):
        ENTRIES.append(E(d, '031', 'Д'))


def mock_response(action):
    if action == 'getCurrentUser':
        return {'ok': True, 'data': {'userId': 1, 'email': 'user@test.local', 'role': 'Админ'}}
    if action == 'getMyAccess':
        return {'ok': True, 'data': {'role': 'Админ', 'found': True,
                'permissions': {'workschedule.view': True, 'workschedule.edit': True,
                                'admin.panel': True}}}
    if action == 'heartbeat':
        return {'ok': True, 'data': {'ok': True}}
    if action == 'workSchedule.getStatusCodes':
        return {'ok': True, 'data': {'codes': CODES}}
    if action == 'workSchedule.listEmployees':
        return {'ok': True, 'data': {'employees': EMPLOYEES}}
    if action == 'workSchedule.getPatterns':
        return {'ok': True, 'data': {'patterns': PATTERNS}}
    if action == 'workSchedule.listTrainings':
        return {'ok': True, 'data': {'trainings': []}}
    if action == 'workSchedule.listPpe':
        return {'ok': True, 'data': {'ppe': []}}
    if action == 'workSchedule.listVacations':
        return {'ok': True, 'data': {'vacations': []}}
    if action == 'workSchedule.listEntries':
        return {'ok': True, 'data': {'entries': ENTRIES}}
    return {'ok': True, 'data': {'ok': True}}


def serve():
    os.chdir(REPO)

    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

    httpd = HTTPServer(('127.0.0.1', PORT), QuietHandler)
    httpd.serve_forever()


def attach(page, ctx):
    js_errors = []
    page.on('pageerror', lambda e: js_errors.append(str(e)))
    page.on('dialog', lambda d: d.accept())

    def handle(route, request):
        url = request.url
        action = ''
        if 'action=' in url:
            action = unquote(url.split('action=')[1].split('&')[0])
        route.fulfill(status=200, content_type='application/json; charset=utf-8',
                      body=json.dumps(mock_response(action), ensure_ascii=False))

    ctx.route('**/exec?**', handle)
    ctx.route('**script.google.com/**', handle)
    ctx.route('**raw.githubusercontent.com/**', lambda r: r.fulfill(status=404, body='nf'))
    ctx.route('**calendar.legalic.ru/**', lambda r: r.fulfill(status=404, body='nf'))
    ctx.route('**wttr.in/**', lambda r: r.fulfill(status=404, body='nf'))
    ctx.route('**open-meteo.com/**', lambda r: r.fulfill(status=404, body='nf'))
    # kip8test изолирует localStorage префиксом «kip8test:» ОБОЛОЧКОЙ в
    # самом приложении (index.html, isolateLocalStorage); init-скрипт
    # выполняется ДО неё — пишем ключи с явным префиксом. В kip8 ключи
    # без префикса. Внутри страницы (после загрузки) используем голые
    # ключи — оболочка добавит префикс сама
    RAW = 'kip8test:' if PFX == 'kip8test' else ''
    # очистка настроек подсветки — ТОЛЬКО при первой загрузке контекста
    # (флаг в sessionStorage): проверка персистентности перезагружает
    # страницу и ждёт восстановления режима из localStorage
    ctx.add_init_script((
        "if (!sessionStorage.getItem('t562-init')) { sessionStorage.setItem('t562-init', '1');" +
        "try{localStorage.removeItem('%skip8_ws_hl_mode_v1')}catch(e){};" +
        "try{localStorage.removeItem('%skip8_ws_cross_v1')}catch(e){};" +
        "try{localStorage.setItem('%sapp-theme','dark')}catch(e){};}" +
        "try{localStorage.removeItem('%skip8_my_access')}catch(e){};" +
        "localStorage.setItem('%skip8_session_token','bc-t562');") % (RAW, RAW, RAW, RAW, RAW))
    return js_errors


def goto_timesheet(page):
    page.goto('http://localhost:%d/index.html' % PORT)
    page.wait_for_timeout(2500)
    page.evaluate("navigateTo('work-schedule')")
    page.wait_for_timeout(3000)


BTN = "#wsCrossBtn"
MENU = "#wsCrossMenu"


def btn_state(page):
    return page.evaluate("""(() => { const b = document.querySelector('#wsCrossBtn'); if (!b) return null;
        return { haspopup: b.getAttribute('aria-haspopup'), expanded: b.getAttribute('aria-expanded'),
                 pressed: b.getAttribute('aria-pressed'), mode: b.getAttribute('data-mode'),
                 label: b.getAttribute('aria-label'), svg: b.innerHTML,
                 row: b.innerHTML.indexOf('M3 9h18v6H3z') !== -1, col: b.innerHTML.indexOf('M9 3h6v18H9z') !== -1,
                 slash: b.innerHTML.indexOf('M5 5l14 14') !== -1 }; })()""")


def menu_state(page):
    return page.evaluate("""(() => { const m = document.querySelector('#wsCrossMenu'); if (!m) return null;
        const b = document.querySelector('#wsCrossBtn'); const r = m.getBoundingClientRect(); const br = b.getBoundingClientRect();
        const items = Array.from(m.querySelectorAll('.ws-cm-item')).map(function(it) {
            return { mode: it.getAttribute('data-mode'), checked: it.getAttribute('aria-checked'),
                     on: it.classList.contains('ws-on') || it.classList.contains('ws-cm-on'),
                     text: it.textContent.trim() }; });
        return { hidden: m.hidden, display: getComputedStyle(m).display, inBody: m.parentNode === document.body,
                 role: m.getAttribute('role'), top: r.top, left: r.left, width: r.width, height: r.height,
                 btnBottom: br.bottom, btnLeft: br.left, items: items,
                 onCount: items.filter(function(i){ return i.on; }).length,
                 bg: getComputedStyle(m).backgroundColor }; })()""")


def hover_state(page):
    return page.evaluate("""(() => ({
        row: document.querySelectorAll('#wsGridWrap tbody tr.ws-hover-row').length,
        col: document.querySelectorAll('#wsGridWrap th.ws-hover-col').length,
        cell: document.querySelectorAll('#wsGridWrap td.ws-cell.ws-hover').length,
        mode: WorkSchedule._crossMode, hoverRow: WorkSchedule._hoverRow, hoverDay: WorkSchedule._hoverDay }))()""")


def choose(page, mode):
    page.click(BTN)
    page.wait_for_timeout(250)
    page.click('.ws-cm-item[data-mode="%s"]' % mode)
    page.wait_for_timeout(400)


def hover_cell(page, day=10):
    page.hover('#wsGridWrap td.ws-cell[data-day="%d"]' % day)
    page.wait_for_timeout(200)


def hover_head(page, day=12):
    page.hover('#wsGridWrap th.ws-day-col[data-day="%d"]' % day)
    page.wait_for_timeout(200)


def hover_emp(page):
    page.hover('#wsGridWrap td.ws-emp-col')
    page.wait_for_timeout(200)


def leave_grid(page):
    page.mouse.move(5, 5)
    page.wait_for_timeout(200)


def run(theme_tag):
    global PASS, FAIL
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': 1400, 'height': 900})
        page = ctx.new_page()
        js_errors = attach(page, ctx)
        goto_timesheet(page)

        # перехват тостов
        page.evaluate("window.__toasts = []; (function(){ var o = KipToast.show; KipToast.show = function(m){ window.__toasts.push(m); return o.apply(this, arguments); }; })();")

        print('\n[1] SW и начальное состояние кнопки')
        sw = page.evaluate("fetch('sw.js', {cache:'no-store'}).then(function(r){return r.text();})")
        check('sw.js: CACHE_VERSION = %s' % SW_VER, ("CACHE_VERSION = '%s'" % SW_VER) in sw)
        st = btn_state(page)
        check('кнопка: aria-haspopup=true, aria-expanded=false, aria-pressed=true, data-mode=cross',
              st and st['haspopup'] == 'true' and st['expanded'] == 'false' and st['pressed'] == 'true' and st['mode'] == 'cross', st)
        check('aria-label: «Подсветка строк и столбцов — выбор режима. Сейчас: Перекрестье — строка и столбец»',
              st and st['label'] == 'Подсветка строк и столбцов — выбор режима. Сейчас: Перекрестье — строка и столбец', st and st['label'])
        check('значок по умолчанию: полосы строки И столбца', st and st['row'] and st['col'] and not st['slash'])
        check('сетка отрисована (3 строки сотрудников)', page.evaluate("document.querySelectorAll('#wsGridWrap tbody tr').length") >= 3)
        check('localStorage пуст (чистый старт)', page.evaluate("localStorage.getItem('kip8_ws_hl_mode_v1')") is None)

        print('\n[2] Открытие меню (клик по кнопке)')
        page.click(BTN)
        page.wait_for_timeout(300)
        ms = menu_state(page)
        check('меню открыто (hidden=false, display != none)', ms and not ms['hidden'] and ms['display'] != 'none', ms)
        check('меню перенесено в <body>', ms and ms['inBody'])
        check('role=menu', ms and ms['role'] == 'menu')
        check('4 пункта menuitemradio по порядку', ms and [i['mode'] for i in ms['items']] == ['cross', 'row', 'col', 'off'], ms and [i['mode'] for i in ms['items']])
        check('активен только cross (aria-checked=true, класс ws-cm-on)', ms and ms['onCount'] == 1 and
              [i['mode'] for i in ms['items'] if i['on']] == ['cross'] and
              [i['mode'] for i in ms['items'] if i['checked'] == 'true'] == ['cross'], ms)
        check('подписи пунктов', ms and ms['items'][0]['text'].startswith('Перекрестье') and ms['items'][3]['text'].startswith('Без подсветки'), ms and [i['text'] for i in ms['items']])
        check('позиция: ПОД кнопкой (top = bottom + 4), left = кнопки', ms and abs(ms['top'] - (ms['btnBottom'] + 4)) <= 1.5 and abs(ms['left'] - ms['btnLeft']) <= 1.5, ms)
        check('aria-expanded=true у кнопки', btn_state(page)['expanded'] == 'true')
        check('info-окно #wsCrossTip при открытом меню не показывается',
              page.evaluate("document.getElementById('wsCrossTip').hidden === true"))
        shot(page, 'menu-open-%s.png' % theme_tag)

        print('\n[3] Закрытие: повторный клик, клик вне, Esc')
        page.click(BTN)
        page.wait_for_timeout(200)
        check('повторный клик по кнопке закрывает меню', menu_state(page)['hidden'] is True)
        page.click(BTN)
        page.wait_for_timeout(200)
        page.click('#wsGridWrap tbody tr:last-child td.ws-emp-col')   # нейтрально: ФИО последней строки (меню раскрыто над верхом сетки)
        page.wait_for_timeout(200)
        check('клик вне меню закрывает его', menu_state(page)['hidden'] is True)
        page.click(BTN)
        page.wait_for_timeout(200)
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        check('Esc закрывает меню', menu_state(page)['hidden'] is True)
        check('aria-expanded=false после закрытия', btn_state(page)['expanded'] == 'false')

        print('\n[4] Режим «только строка»')
        choose(page, 'row')
        st = btn_state(page)
        hs = hover_state(page)
        check('режим row применён (WorkSchedule._crossMode)', hs['mode'] == 'row', hs)
        check('localStorage kip8_ws_hl_mode_v1 = row', page.evaluate("localStorage.getItem('kip8_ws_hl_mode_v1')") == 'row')
        check('кнопка: data-mode=row, aria-pressed=true (подсветка активна)', st['mode'] == 'row' and st['pressed'] == 'true', st)
        check('значок: только полоса СТРОКИ', st['row'] and not st['col'] and not st['slash'], st)
        check('aria-label называет режим', st['label'].endswith('Сейчас: Только строка'), st['label'])
        check('меню закрыто после выбора', menu_state(page)['hidden'] is True)
        check('тост: «Подсветка: только строка»', page.evaluate("window.__toasts[window.__toasts.length - 1]") == 'Подсветка: только строка',
              page.evaluate("window.__toasts"))
        hover_cell(page, 10)
        hs = hover_state(page)
        check('наведение на ячейку: строка подсвечена, столбец НЕТ', hs['row'] == 1 and hs['col'] == 0 and hs['cell'] == 0, hs)
        check('состояние: _hoverRow задан, _hoverDay = null', hs['hoverRow'] is not None and hs['hoverDay'] is None, hs)
        shot(page, 'mode-row-hover-%s.png' % theme_tag)
        hover_head(page, 12)
        hs = hover_state(page)
        check('наведение на дату шапки: столбец НЕ подсвечивается', hs['col'] == 0, hs)
        hover_emp(page)
        hs = hover_state(page)
        check('наведение на ФИО: строка подсвечена', hs['row'] == 1, hs)
        leave_grid(page)
        check('уход с сетки: строка снята', hover_state(page)['row'] == 0)

        print('\n[5] Режим «только столбец»')
        choose(page, 'col')
        st = btn_state(page)
        check('значок: только полоса СТОЛБЦА', st['col'] and not st['row'] and not st['slash'], st)
        check('кнопка: data-mode=col', st['mode'] == 'col')
        hover_cell(page, 10)
        hs = hover_state(page)
        check('наведение на ячейку: столбец подсвечен (th + td), строка НЕТ', hs['col'] == 1 and hs['cell'] >= 1 and hs['row'] == 0, hs)
        shot(page, 'mode-col-hover-%s.png' % theme_tag)
        hover_head(page, 12)
        hs = hover_state(page)
        check('наведение на дату шапки: столбец подсвечен', hs['col'] == 1, hs)
        hover_emp(page)
        hs = hover_state(page)
        check('наведение на ФИО: строка НЕ подсвечивается', hs['row'] == 0, hs)
        leave_grid(page)
        check('уход с сетки: столбец снят', hover_state(page)['col'] == 0)

        print('\n[6] Режим «без подсветки»')
        choose(page, 'off')
        st = btn_state(page)
        check('кнопка: aria-pressed=false (ВЫКЛ), data-mode=off', st['pressed'] == 'false' and st['mode'] == 'off', st)
        check('значок: сетка с чертой, без полос', st['slash'] and not st['row'] and not st['col'], st)
        check('тост: «Подсветка строк и столбцов выключена»', page.evaluate("window.__toasts[window.__toasts.length - 1]") == 'Подсветка строк и столбцов выключена')
        hover_cell(page, 10)
        hs = hover_state(page)
        check('наведение на ячейку: НИ строки, НИ столбца', hs['row'] == 0 and hs['col'] == 0 and hs['cell'] == 0, hs)
        check('состояние: _hoverRow/_hoverDay = null', hs['hoverRow'] is None and hs['hoverDay'] is None, hs)
        shot(page, 'mode-off-hover-%s.png' % theme_tag)
        # открытое меню: активен off
        page.click(BTN)
        page.wait_for_timeout(250)
        ms = menu_state(page)
        check('в меню активен пункт off', ms and [i['mode'] for i in ms['items'] if i['on']] == ['off'], ms)
        shot(page, 'menu-off-%s.png' % theme_tag)
        # выбор ТОГО ЖЕ режима — только закрыть, без тоста
        n = page.evaluate("window.__toasts.length")
        page.click('.ws-cm-item[data-mode="off"]')
        page.wait_for_timeout(300)
        check('тот же режим: меню закрыто, тоста нет', menu_state(page)['hidden'] is True and page.evaluate("window.__toasts.length") == n)

        print('\n[7] Возврат в «перекрестье»')
        choose(page, 'cross')
        st = btn_state(page)
        hs = hover_state(page)
        check('режим cross, aria-pressed=true, значок с обеими полосами', hs['mode'] == 'cross' and st['pressed'] == 'true' and st['row'] and st['col'], st)
        hover_cell(page, 10)
        hs = hover_state(page)
        check('наведение: строка И столбец (перекрестье Task 319)', hs['row'] == 1 and hs['col'] == 1 and hs['cell'] >= 1, hs)
        shot(page, 'mode-cross-hover-%s.png' % theme_tag)
        leave_grid(page)

        print('\n[8] Персистентность: перезагрузка страницы')
        choose(page, 'col')
        page.evaluate("navigateTo('home')")
        page.wait_for_timeout(300)
        page.reload()
        page.wait_for_timeout(2500)
        page.evaluate("navigateTo('work-schedule')")
        page.wait_for_timeout(2500)
        st = btn_state(page)
        hs = hover_state(page)
        check('после reload: режим col восстановлен (кнопка + состояние)', st['mode'] == 'col' and hs['mode'] == 'col', (st, hs))
        hover_cell(page, 10)
        hs = hover_state(page)
        check('после reload: наведение подсвечивает только столбец', hs['col'] == 1 and hs['row'] == 0, hs)
        leave_grid(page)

        print('\n[9] Миграция Task 328: kip8_ws_cross_v1 = 0 → off')
        page.evaluate("localStorage.removeItem('kip8_ws_hl_mode_v1'); localStorage.setItem('kip8_ws_cross_v1', '0');")
        page.reload()
        page.wait_for_timeout(2500)
        page.evaluate("navigateTo('work-schedule')")
        page.wait_for_timeout(2500)
        st = btn_state(page)
        check('прежний «выкл» → режим off (aria-pressed=false, значок с чертой)', st['mode'] == 'off' and st['pressed'] == 'false' and st['slash'], st)
        choose(page, 'cross')

        print('\n[10] Светлая тема: меню и активный пункт')
        page.evaluate("localStorage.setItem('app-theme', 'light')")
        page.reload()
        page.wait_for_timeout(2500)
        page.evaluate("navigateTo('work-schedule')")
        page.wait_for_timeout(2500)
        check('тема light применена', page.evaluate("document.documentElement.getAttribute('data-theme') === 'light' || document.body.getAttribute('data-theme') === 'light'"))
        page.click(BTN)
        page.wait_for_timeout(300)
        ms = menu_state(page)
        check('светлая тема: меню открыто, фон светлый #fbf8f0', ms and not ms['hidden'] and ms['bg'] in ('rgb(251, 248, 240)', 'rgb(251,248,240)'), ms and ms['bg'])
        item_col = page.evaluate("getComputedStyle(document.querySelector('.ws-cm-item')).color")
        check('светлая тема: текст пункта тёмный #333', item_col == 'rgb(51, 51, 51)', item_col)
        shot(page, 'menu-open-light-%s.png' % theme_tag)
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
        page.evaluate("localStorage.setItem('app-theme', 'dark')")

        print('\n[11] JS-ошибки и мобильная ширина')
        check('JS-ошибок нет (%d)' % len(js_errors), len(js_errors) == 0, js_errors)
        page.set_viewport_size({'width': 800, 'height': 900})
        page.wait_for_timeout(500)
        mob = page.evaluate("({ btn: getComputedStyle(document.getElementById('wsCrossBtn')).display, menu: getComputedStyle(document.getElementById('wsCrossMenu')).display })")
        check('≤1023px: кнопка и меню скрыты (display:none)', mob['btn'] == 'none' and mob['menu'] == 'none', mob)
        page.set_viewport_size({'width': 1400, 'height': 900})
        page.wait_for_timeout(300)
        check('JS-ошибок нет после mobile-проверки (%d)' % len(js_errors), len(js_errors) == 0, js_errors)

        browser.close()
    return js_errors


def main():
    t = threading.Thread(target=serve, daemon=True)
    t.start()
    print('== Task 562 browser-check: %s (порт %d, SW %s) ==' % (PFX, PORT, SW_VER))
    run('dark')
    print('\nИТОГ: %d OK, %d FAIL' % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
