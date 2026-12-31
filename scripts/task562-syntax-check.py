#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Синтаксическая проверка всех <script>-блоков HTML-файла (node --check).
Usage: python3 scripts/task562-syntax-check.py <index.html>"""
import io
import os
import re
import subprocess
import sys
import tempfile

path = sys.argv[1]
src = io.open(path, encoding='utf-8').read()
blocks = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', src, re.S)
print('script-блоков:', len(blocks))
bad = 0
for n, body in enumerate(blocks):
    if not body.strip():
        continue
    fd, tmp = tempfile.mkstemp(suffix='.js')
    os.close(fd)
    io.open(tmp, 'w', encoding='utf-8').write(body)
    r = subprocess.run(['node', '--check', tmp], capture_output=True, text=True)
    os.unlink(tmp)
    if r.returncode != 0:
        bad += 1
        print('  FAIL блок #%d (%d символов):' % (n, len(body)))
        print('  ' + r.stderr.strip().replace('\n', '\n  ')[:1500])
    else:
        print('  ok   блок #%d (%d символов)' % (n, len(body)))
print('ИТОГ:', 'OK' if bad == 0 else 'FAIL ×%d' % bad)
sys.exit(1 if bad else 0)
