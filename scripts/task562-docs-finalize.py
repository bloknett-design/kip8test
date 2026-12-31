#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Task 562 — финальные факты CI в DEPLOY-Task562 (раздел «Проверки»)
и worklog (запись «финализация — факты CI»). Usage:
python3 scripts/task562-docs-finalize.py <repo-root> <kip8test|kip8>"""
import io
import os
import sys

ROOT, WHICH = sys.argv[1], sys.argv[2]

if WHICH == 'kip8test':
    FACTS = """- CI (финальные факты): kip8test e18e0c2 (feat) + b11040f (test: адаптация
  данных-тестов после rebase) — CI Tests **SUCCESS 7853/0** (прогноз
  7816 + 37 ТОЧЕН), Deploy GitHub Pages SUCCESS, Sync content to
  kip8test-desktop SUCCESS; зеркало kip8test-desktop f160a630 — CI Tests
  SUCCESS **7810/0** (прогноз 7773 + 37 ТОЧЕН); live sw.js на Pages =
  **kipia-test-v771** (проверено curl'ом). Парная kip8-половина
  9f3afe46 + 4e51d005 — CI Tests SUCCESS 7908/0, pages build SUCCESS,
  Sync SUCCESS, Build Desktop App SUCCESS; live kipia-v568; зеркало
  kip8-desktop c0adffaa — CI Tests SUCCESS 7899/0 (прогноз 7861 + 38),
  Build Desktop App SUCCESS."""
else:
    FACTS = """- CI (финальные факты): kip8 9f3afe46 (feat) + 4e51d005 (test: адаптация
  данных-тестов после rebase) — CI Tests **SUCCESS 7908/0** (прогноз
  7870 + 38 ТОЧЕН), pages build and deployment SUCCESS, Sync content to
  kip8-desktop SUCCESS, Build Desktop App SUCCESS; live sw.js на Pages =
  **kipia-v568** (проверено curl'ом); зеркало kip8-desktop c0adffaa — CI
  Tests SUCCESS **7899/0** (прогноз 7861 + 38 ТОЧЕН), Build Desktop App
  SUCCESS. Парная kip8test-половина e18e0c2 + b11040f — CI Tests SUCCESS
  7853/0, Deploy GitHub Pages SUCCESS, Sync SUCCESS; live kipia-test-v771;
  зеркало kip8test-desktop f160a630 — CI 7810/0.
- Apps Script PROD: `scripts/UserSettingsArchive.gs` (ALLOWED_KEYS с
  ключом kip8_ws_hl_mode_v1) в деплой НЕ входил — обновить файл в проекте
  вручную; до обновления сервер молча отбрасывает ключ (локально режим
  работает), ошибок в CI/приложении нет."""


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


edit('DEPLOY-Task562-timesheet-highlight-modes.md', [(
    "- `node tests/run-all.js` → ",
    FACTS + "\n- `node tests/run-all.js` → ",
    'Проверки: факты CI')])

WL = """
---
Task ID: 562 (финализация — факты CI)
Agent: main (Z.ai)

Work Log:
""" + "\n".join(("  " + ln) if ln.strip() else "" for ln in FACTS.split("\n")) + """
- Реализация: кнопка-иконка подсветки Табеля стала кнопкой МЕНЮ с четырьмя
  режимами (перекрестье / только строка / только столбец / без подсветки),
  режим сохраняется локально (в kip8 — и через Task 551 на сервер после
  обновления UserSettingsArchive.gs в Apps Script PROD), прежний «выкл»
  мигрирует; SW поднят (kipia-test-v771 / kipia-v568), доки обновлены.

Stage Summary:
- Task 562 ЗАКРЫТ в обоих репо одним инкрементом: kip8test CI 7853/0 +
  зеркало 7810/0 (live kipia-test-v771); kip8 CI 7908/0 + зеркало 7899/0
  (live kipia-v568), Build Desktop App SUCCESS. Rebase поверх авто-синков
  декабря 2026 сопровождён адаптацией данных-зависимых тестов (чистый
  origin/main был 7804/12 в kip8test — дефекты тестов, не кода).
  Досмотреть: обновить UserSettingsArchive.gs в Apps Script PROD (kip8).
"""
path = os.path.join(ROOT, 'worklog.md')
src = io.open(path, encoding='utf-8').read()
if 'Task ID: 562 (финализация' in src:
    print('  FAIL worklog: финализация 562 уже есть')
    raise SystemExit(1)
io.open(path, 'a', encoding='utf-8').write(WL)
print('  ok  worklog.md (финализация Task 562)')
