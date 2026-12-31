#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 — документация (оба репо): DEPLOY-Task562, строка-версия промта,
ARCHITECTURE §2 (счёт тестов), запись worklog. Факты CI вносятся позже
отдельным docs-коммитом (task562-docs-finalize.py).
Usage: python3 scripts/task562-docs.py <repo-root> <kip8test|kip8>
"""
import io
import os
import sys

ROOT = sys.argv[1]
WHICH = sys.argv[2]
assert WHICH in ('kip8test', 'kip8')

if WHICH == 'kip8test':
    SW_OLD, SW_NEW = 'kipia-test-v770', 'kipia-test-v771'
    T_OLD, T_NEW, F_OLD, F_NEW = 7816, 7853, 256, 257
    M_OLD, M_NEW, ADD = 7773, 7810, 37
    BUMP = '959 замен в 230 файлах тестов'
    SYNC_NOTE = ''
    GAS_LINE = 'НЕ трогать (клиент-only; в kip8 — см. DEPLOY kip8: обновить `UserSettingsArchive.gs` в проекте PROD).'
else:
    SW_OLD, SW_NEW = 'kipia-v567', 'kipia-v568'
    T_OLD, T_NEW, F_OLD, F_NEW = 7870, 7908, 257, 258
    M_OLD, M_NEW, ADD = 7861, 7899, 38
    BUMP = '963 замен в 231 файле тестов'
    SYNC_NOTE = """
### kip8 только: синхронизация настроек Task 551

- хук `KipSettingsSync.scheduleSave()` перенесён из toggleCross в
  `setCrossMode` (число хуков прежнее — 6);
- ключ `kip8_ws_cross_v1` заменён на `kip8_ws_hl_mode_v1` в белом списке
  клиента (`KipSettingsSync.KEYS`) и сервера
  (`scripts/UserSettingsArchive.gs`, `ALLOWED_KEYS`);
- **Apps Script PROD нужно обновить** (вставить новый
  `UserSettingsArchive.gs` в проект): до обновления сервер молча
  отбрасывает неизвестный ключ (дизайн Task 551) — режим хранится только
  локально, ошибок нет; после обновления — уходит на сервер как прежде.
"""
    GAS_LINE = ('см. «синхронизация настроек Task 551» ниже — обновить `UserSettingsArchive.gs` в проекте PROD '
                '(не блокирует релиз: до обновления ключ молча отбрасывается сервером, локально всё работает).')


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


# ------------------------------------------------------------ DEPLOY
DEPLOY = """# DEPLOY — Task 562: Табель учёта рабочего времени — несколько режимов подсветки строк и столбцов (kip8test + kip8 одновременно)

> Дата: 2026-12-31 · Тип: КЛИЕНТ-ONLY (фронтенд Табеля) · Заявка: «В разделе
> Табель учёта рабочего времени, сделай несколько режимов выбора подсветки
> строк и столбцов» · Развитие Task 319 (перекрестье) и Task 328 (кнопка
> вкл/выкл перекрестья).

## Суть изменения

Кнопка-иконка подсветки `#wsCrossBtn` (ряд 3 тулбара Табеля, слева от
«Сформировать») стала **кнопкой меню**: клик открывает `#wsCrossMenu` с
ЧЕТЫРЬМИ режимами (menuitemradio):

| Режим | Что подсвечивается при наведении на ячейку |
|---|---|
| Перекрестье — строка и столбец | строка И столбец (поведение Task 319, **по умолчанию**) |
| Только строка | строка (включая ФИО и строки шторки итогов Task 378) |
| Только столбец | столбец (включая дату в шапке) |
| Без подсветки | ничего (бывший «выкл» Task 328) |

- Значок кнопки — по режиму (сетка с полосой строки/столбца; «без
  подсветки» — сетка с диагональной чертой); `aria-pressed` = подсветка
  активна (false только у «без подсветки»), `data-mode` — режим,
  `aria-haspopup`/`aria-expanded` — состояние меню.
- Режим сохраняется в `localStorage` (`kip8_ws_hl_mode_v1`), восстанавливается
  при открытии; прежний ключ Task 328 `kip8_ws_cross_v1 = '0'` мигрирует в
  «без подсветки».
- Меню закрывается выбором пункта, повторным кликом по кнопке, кликом вне,
  Esc и прокруткой; информационное окно `#wsCrossTip` при открытом меню не
  показывается (не перекрывало бы меню).
- На мобильном (≤1023px) кнопка и меню скрыты — как и прежде (Task 334:
  наведения на сенсорном экране нет).

## Состав изменений

| Файл | Что менялось |
|---|---|
| `index.html` | HTML: кнопка-меню, контейнер `#wsCrossMenu`, текст `#wsCrossTip`; CSS: `.ws-cross-menu`/`.ws-cm-item` (+светлая тема, мобильный display:none); JS: `_crossMode`/`_CROSS_MODES`/`_crossMenuOpen` (вместо `_crossOn`), методы `toggleCrossMenu` (бывший `toggleCross`), `_showCrossMenu`, `_hideCrossMenu`, `_renderCrossMenu`, `_syncCrossMenu`, `setCrossMode`, `_applyCrossMode`, `_crossModeDef`, `_crossModeName`, `_crossRowOn`, `_crossColOn`, `_crossIcon`; гейты режима в `_rowHover`/`_dayHover`; init — восстановление + миграция + рендер меню + Esc/клик вне/прокрутка |
| `sw.js` | `CACHE_VERSION` %s → **%s** |
| `tests/test-task562.js` | НОВЫЙ: HTML/CSS/JS/VM/SW — %d тестов |
| `tests/run-all.js` | регистрация test-task562.js |
| `tests/test-task328.js` | кнопка-меню: onclick/aria-label, `_crossMode`, `setCrossMode` (вместо `toggleCross`), восстановление + миграция, гейт `self._crossMode === 'off'`, VM `setCrossMode` |
| `tests/test-task378.js` | гейт итогов: `!self._crossRowOn()` |
| `tests/test-task316.js`, `tests/test-task319.js` | в мок-контекстах — гейты `_crossRowOn`/`_crossColOn` + `_crossMode` (методы `_dayHover`/`_rowHover` их читают) |
| `tests/test-task363.js` | окно `WS_CLIENT` 530000 → 560000: правки Task 562 перед `_renderCell` сдвинули его хвост за границу (тот же приём, что Task 558-adapt) |
| `tests/test-task419.js` | «сегодня» закреплено (`_todayStart` → 15.09.2026) в `loadWS`: тест «9-ОГЭ +3 мес = 01.12.2026 — будущая дата» зависел от системной даты и падал на чистом HEAD (7815/1) после 01.12.2026 |
| `scripts/task562-*.py` | highlight-modes (патч index.html), tests-adapt/tests-adapt2, bump-sw, syntax-check, browser-check |
%s
## sw.js (версия)

- %s: `CACHE_VERSION` %s → **%s** (гварды «следующей версии нет»
  двигались первыми; %s);
- комментарий Task 562 в шапку НЕ добавлялся — конвенция со Task 508+;
- персистентные кэши `kipia-images-{test-,}v3` / `kipia-data-{test-,}v1`
  НЕ инкрементировались.

### Тесты

- НОВЫЙ `tests/test-task562.js` — %d тестов (файл универсален для
  kip8test/kip8 и зеркал: версия SW выводится из репозитория):
  HTML (кнопка-меню, контейнер после `#wsCrossTip`, окно-подсказка,
  санитарный «toggleCross() нет»), CSS (меню/пункты/активный/светлая/
  мобильный/прежние aria-pressed), JS (состояние, гейты, `_dayHover`/
  `_rowHover`, mouseover-гейты, все методы меню, init-восстановление и
  миграция, Esc/клик вне/прокрутка, `_showCrossTip`), VM (матрица гейтов,
  значки, `setCrossMode` cross→row/off, `_dayHover`/`_rowHover`/
  `_cellHover` по режимам, позиция меню и сдвиг от кромки, рендер 4
  пунктов, мягкость к мок-DOM), SW;
- адаптация test-task328/378/316/319/363/419 (см. таблицу) — счёт
  прежний;
- Итог: %d → **%d/0** (полный прогон); зеркало CI: %d → %d (прогноз,
  +%d).

## Проверки

- `node tests/run-all.js` → %d/0.
- Браузерная проверка `scripts/task562-browser-check.py` (порт %s, мок
  Apps Script — 3 сотрудника, коды, записи): **55/55** — SW-версия,
  начальное состояние кнопки, открытие меню (4 пункта по порядку, активный
  cross, позиция под кнопкой, `<body>`, aria-expanded, окно-подсказка
  скрыто), закрытие (повторный клик / клик вне / Esc), режимы «только
  строка» / «только столбец» / «без подсветки» / «перекрестье» через
  реальное меню (значок, aria, localStorage, тост, hover-классы строки и
  столбца, шапка, ФИО, уход с сетки), выбор того же режима — без тоста,
  персистентность после reload, миграция Task 328, светлая тема, ≤1023px
  (кнопка и меню display:none), 0 JS-ошибок. Скриншоты —
  `download/%s-task562/`.

## Развёртывание

1. **GitHub Pages** — пуш в main (деплой автоматический). SW
   поднимется до %s → юзерам придёт обновление после перезагрузки
   вкладки; при залипании — **Ctrl+Shift+R ×1–2**.
2. **Apps Script** — %s
3. **Десктопы** — CI-автосинк `sync-to-desktop.yml` при пуше (index.html
   в составе коммита запускает синк; зеркала получают полный набор).

## Откат

Вернуть `index.html`/`sw.js`/тесты из коммита до Task 562 и поднять
`CACHE_VERSION` ещё на единицу. Пользовательский ключ
`kip8_ws_hl_mode_v1` в localStorage остаётся безвредным (прежний код его
не читает); при необходимости вернуть прежний «выкл» — ключ
`kip8_ws_cross_v1 = '0'`.

## Перенос в kip8

НЕ требуется — Task 562 выполнен одновременно в обоих репо одним
инкрементом (%s + %s); в kip8 дополнительно интегрирована синхронизация
настроек Task 551 (см. выше).
""" % (
    SW_OLD, SW_NEW, ADD, SYNC_NOTE,
    WHICH, SW_OLD, SW_NEW, BUMP,
    ADD, T_OLD, T_NEW, M_OLD, M_NEW, ADD,
    T_NEW, '8998' if WHICH == 'kip8test' else '8991', WHICH,
    SW_NEW, GAS_LINE,
    'kipia-test-v771', 'kipia-v568',
)
io.open(os.path.join(ROOT, 'DEPLOY-Task562-timesheet-highlight-modes.md'), 'w', encoding='utf-8').write(DEPLOY)
print('  ok  DEPLOY-Task562-timesheet-highlight-modes.md (создан)')

# ------------------------------------------------------------ промт
VER = ("> **Версия документа:** 2026-12-31 (post-Task 562 — ТАБЕЛЬ УЧЁТА РАБОЧЕГО ВРЕМЕНИ: ЧЕТЫРЕ РЕЖИМА ПОДСВЕТКИ СТРОК И СТОЛБЦОВ ШАХМАТКИ "
        "(заявка: «В разделе Табель учёта рабочего времени, сделай несколько режимов выбора подсветки строк и столбцов» — развитие Task 319/328) — "
        "КЛИЕНТ-ONLY, ОБОИХ PWA-РЕПО ОДНИМ ИНКРЕМЕНТОМ (kip8test + kip8): (1) кнопка-иконка #wsCrossBtn (ряд 3 тулбара, слева от «Сформировать») стала КНОПКОЙ МЕНЮ — "
        "клик открывает #wsCrossMenu (4 пункта menuitemradio: перекрестье — строка И столбец (Task 319, по умолчанию) / только строка / только столбец / без подсветки (бывший «выкл» Task 328)); "
        "aria-haspopup/aria-expanded — меню, aria-pressed — подсветка активна (false только у «без подсветки»), data-mode — режим, значок по режиму (_crossIcon: полосы строки/столбца, off — черта); "
        "закрытие — выбор пункта, повторный клик, клик вне (capture), Esc, прокрутка; окно #wsCrossTip при открытом меню не показывается; (2) состояние _crossMode 'cross' + _CROSS_MODES (name/toast) + _crossMenuOpen "
        "вместо _crossOn; localStorage kip8_ws_hl_mode_v1 (миграция kip8_ws_cross_v1='0' → off); методы toggleCrossMenu (бывший toggleCross)/_showCrossMenu/_hideCrossMenu/_renderCrossMenu/_syncCrossMenu/"
        "setCrossMode (тот же режим — только закрыть; неизвестный — no-op; сохранение, _applyCrossMode, закрытие, фокус кнопке, тост)/_applyCrossMode (значок, aria-pressed/data-mode/aria-label, "
        "_cellHover(null), синхронизация пунктов, живое состояние подсказки)/_crossModeDef/_crossModeName/_crossRowOn/_crossColOn; (3) ГЕЙТЫ РЕЖИМА читают _rowHover (сетка + итоги Task 378) и _dayHover "
        "(сетка + шапка): режим решает, какая часть перекрестья подсвечивается; mouseover сетки — гейт `self._crossMode === 'off'`, итогов — `!self._crossRowOn()`; _cellHover и штамповка классов в _renderGrid — без правок; "
        "(4) CSS .ws-cross-menu (fixed, z-index 9460, <body>, pointer-events auto, светлая тема #fbf8f0) и .ws-cm-item (flex-строка, hover, focus-visible, .ws-cm-on тинт 0.22 + svg-галочка), мобильный ≤1023px — кнопка и меню display:none (Task 334); "
        "(5) kip8 (Task 551 — синхронизация настроек): хук KipSettingsSync.scheduleSave перенесён в setCrossMode (хуков по-прежнему 6), ключ kip8_ws_hl_mode_v1 вместо kip8_ws_cross_v1 в KEYS клиента и ALLOWED_KEYS сервера "
        "(scripts/UserSettingsArchive.gs — файл ОБНОВИТЬ в Apps Script PROD; до обновления сервер молча отбрасывает неизвестный ключ — локально всё работает); "
        "(6) SW %s → %s (гварды первыми, %s); (7) тесты: НОВЫЙ test-task562.js ×%d (универсален для зеркал; в kip8 +1 — Task 551 хук/белые списки), адаптация test-task328 (кнопка-меню/setCrossMode), "
        "test-task378 (гейт итогов), test-task316/319 (гейты в мок-контекстах), test-task363 (окно WS_CLIENT 530000 → 560000 — правки сдвинули хвост _renderCell), test-task419 («сегодня» закреплено 15.09.2026: тест с датой 01.12.2026 «будущая» "
        "падал на системной дате после 01.12.2026 — чистый HEAD 7815/1), kip8 test-task551 (ключ/хук) — %d → %d/0, зеркало %d → %d (прогноз); (8) браузерная 55/55 ×2 (порты 8998/8991, мок GAS: 4 режима через реальное меню, hover-классы по режиму, "
        "позиция/закрытие/персистентность/миграция/светлая тема/мобильный, 0 JS-ошибок; скриншоты download/kip8{,test}-task562/). ПОРТ kip8 НЕ требуется — выполнено одновременно. СЛЕДУЮЩАЯ ЗАДАЧА: задачи пользователя; Task 552 (Android) отложен; следующий номер 563.)\n"
        % (SW_OLD, SW_NEW, BUMP, ADD, T_OLD, T_NEW, M_OLD, M_NEW))
edit('Системный_промт_для_приложения_КИПиА.md', [(
    "> **Версия документа:** 2026-11-26 (post-Task 561 — ",
    VER + "\n> **Версия документа:** 2026-11-26 (post-Task 561 — ",
    'строка-версия post-Task 562')])

# ------------------------------------------------------------ ARCHITECTURE
edit('ARCHITECTURE.md', [(
    "`tests/`, %d тестов, %d тест-файлов," % (T_OLD, F_OLD),
    "`tests/`, %d тестов, %d тест-файлов," % (T_NEW, F_NEW),
    '§2: счёт тестов'), (
    "зеркало CI: %s-desktop %d (Task 561: " % (WHICH, M_OLD),
    "зеркало CI: %s-desktop %d (Task 562: %d + %d — прогноз; Task 561: " % (WHICH, M_NEW, M_OLD, ADD),
    '§2: зеркало CI')])

# ------------------------------------------------------------ worklog
WL = """
---
Task ID: 562 (Табель учёта рабочего времени — несколько режимов подсветки строк и столбцов)
Agent: main (Z.ai)

Work Log:
- Заявка: «В разделе Табель учёта рабочего времени, сделай несколько
  режимов выбора подсветки строк и столбцов». Прецеденты: Task 319
  (перекрестье), Task 328 (кнопка вкл/выкл), Task 378 (строки итогов).
- Реализация (scripts/task562-highlight-modes.py, 18 правок index.html
  в КАЖДОМ репо, якоря «ровно 1»): кнопка #wsCrossBtn → КНОПКА МЕНЮ
  (toggleCrossMenu; aria-haspopup/aria-expanded; aria-pressed = подсветка
  активна; data-mode; значок по режиму), контейнер #wsCrossMenu после
  #wsCrossTip (пункты рендерит _renderCrossMenu из _CROSS_MODES — 4
  режима: перекрестье / только строка / только столбец / без подсветки),
  CSS меню (+светлая тема, мобильный display:none), состояние _crossMode
  вместо _crossOn, localStorage kip8_ws_hl_mode_v1 (+миграция
  kip8_ws_cross_v1='0' → off), методы setCrossMode/_applyCrossMenu/
  _showCrossMenu/_hideCrossMenu/_syncCrossMenu/_crossIcon/_crossRowOn/
  _crossColOn, гейты режима в _rowHover/_dayHover (единая точка для
  сетки, шапки и итогов), init: восстановление + рендер + Esc/клик вне/
  прокрутка.
- kip8: Task 551 — хук scheduleSave перенесён в setCrossMode, ключ
  kip8_ws_hl_mode_v1 в KEYS клиента и ALLOWED_KEYS сервера
  (scripts/UserSettingsArchive.gs — обновить в Apps Script PROD).
- SW %s → %s (task562-bump-sw.py, гварды первыми, %s).
- Тесты: НОВЫЙ test-task562.js ×%d; адаптация 328/378/316/319 (мок-
  контексты), 363 (окно WS_CLIENT 530000 → 560000 — правки сдвинули хвост
  _renderCell), 419 («сегодня» закреплено 15.09.2026 — тест с датой
  01.12.2026 «будущая» падал на системной дате после 01.12.2026; чистый
  HEAD 7815/1 — дефект теста, не кода), kip8 551 (ключ/хук).
  Полный прогон: %d/0 (было %d; зеркало — прогноз %d).
- Браузерная проверка scripts/task562-browser-check.py (порт %s, мок
  GAS): 55/55 — 4 режима через реальное меню, hover-классы строки/
  столбца/шапки/ФИО по режимам, позиция меню, закрытие тремя способами,
  выбор того же режима, персистентность после reload, миграция Task 328,
  светлая тема, ≤1023px, 0 JS-ошибок; скриншоты download/%s-task562/.
- Доки: DEPLOY-Task562-timesheet-highlight-modes.md, промт (строка-
  версия post-Task 562), ARCHITECTURE §2 (%d тестов, %d файлов).

Stage Summary:
- Task 562 (оба репо одним инкрементом): в Табеле появились ЧЕТЫРЕ
  режима подсветки строк и столбцов (перекрестье / только строка / только
  столбец / без подсветки), выбираемые из меню по клику на значок подсветки;
  режим сохраняется локально (в kip8 — и на сервер через Task 551 после
  обновления UserSettingsArchive.gs), прежний «выкл» мигрирует; SW
  %s, тесты %d/0, браузерная 55/55.
""" % (SW_OLD, SW_NEW, BUMP, ADD, T_NEW, T_OLD, M_NEW,
       '8998' if WHICH == 'kip8test' else '8991', WHICH, T_NEW, F_NEW, SW_NEW, T_NEW)
path = os.path.join(ROOT, 'worklog.md')
src = io.open(path, encoding='utf-8').read()
if 'Task ID: 562' in src:
    print('  FAIL worklog: запись 562 уже есть')
    raise SystemExit(1)
io.open(path, 'a', encoding='utf-8').write(WL)
print('  ok  worklog.md (запись Task 562)')
print('\nГотово: %s' % ROOT)
