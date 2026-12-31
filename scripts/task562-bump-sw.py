#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Task 562 — бамп SW-версии (оба репо), по образцу task560-bump-sw.py
(урок Task 529: гварды «следующей версии нет» двигаются ПЕРВЫМИ, до
ассертов):
  kip8test: kipia-test-v770 → v771 (гварды → v772)
  kip8:     kipia-v567      → v568 (гварды → v569)
Шаги:
  1) ГВАРДЫ NEW → NXT во всех тестах, КРОМЕ нового test-task562.js
     (его позитивный ассерт NEW — целевая версия);
  2) АССЕРТЫ CUR → NEW во всех тестах, кроме нового;
  3) sw.js: CACHE_VERSION CUR → NEW.
Usage: python3 scripts/task562-bump-sw.py <repo-root> <cur> <new> <nxt>
"""
import io
import os
import sys

ROOT = sys.argv[1]
CUR = sys.argv[2]
NEW = sys.argv[3]
NXT = sys.argv[4]
OWN = ['test-task562.js']

changed = {}

sw_path = os.path.join(ROOT, 'sw.js')
sw_src = io.open(sw_path, encoding='utf-8').read()
if sw_src.count("const CACHE_VERSION = '" + NEW + "'") != 0:
    print('  FAIL: %s уже в sw.js — скрипт уже применялся' % NEW)
    raise SystemExit(1)
if sw_src.count("const CACHE_VERSION = '" + CUR + "'") != 1:
    print('  FAIL: CACHE_VERSION %s найден %d раз' %
          (CUR, sw_src.count("const CACHE_VERSION = '" + CUR + "'")))
    raise SystemExit(1)


def bump(path, old, new, label):
    src = io.open(path, encoding='utf-8').read()
    n = src.count(old)
    if n == 0:
        return
    src = src.replace(old, new)
    io.open(path, 'w', encoding='utf-8').write(src)
    changed[os.path.basename(path)] = changed.get(os.path.basename(path), 0) + n
    print('  %s: %s ×%d' % (os.path.basename(path), label, n))


tests_dir = os.path.join(ROOT, 'tests')
files = sorted(f for f in os.listdir(tests_dir) if f.endswith('.js'))

print('Шаг 1 — ГВАРДЫ %s → %s (кроме %s):' % (NEW, NXT, OWN))
for f in files:
    if f in OWN:
        continue
    bump(os.path.join(tests_dir, f), NEW, NXT, 'гард')

print('Шаг 2 — АССЕРТЫ %s → %s (кроме нового):' % (CUR, NEW))
for f in files:
    if f in OWN:
        continue
    bump(os.path.join(tests_dir, f), CUR, NEW, 'ассерт')

print('Шаг 3 — sw.js CACHE_VERSION:')
n = sw_src.count(CUR)
sw_src = sw_src.replace(CUR, NEW)
io.open(sw_path, 'w', encoding='utf-8').write(sw_src)
changed['sw.js'] = changed.get('sw.js', 0) + n
print('  sw.js: %s → %s ×%d' % (CUR, NEW, n))

print('\nИтого замен: %d в %d файлах' % (sum(changed.values()), len(changed)))
