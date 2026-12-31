#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Task 562 — ожидание CI обоих репозиториев (CI Tests + Deploy GitHub
Pages + Sync content to *-desktop) по полному SHA HEAD; затем —
зеркала (kip8test-desktop / kip8-desktop) по их HEAD после синка.
Токен — из ~/.kip_pat (в лог не печатается). Из лога CI Tests
достаётся строка «Результат: N passed, M failed»."""
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import zipfile

PAT = io.open(os.path.expanduser('~/.kip_pat'), encoding='utf-8').read().strip()
HDRS = {'Authorization': 'Bearer ' + PAT, 'Accept': 'application/vnd.github+json'}
REPOS = [('kip8test', '/home/z/my-project/kip8test', 'kip8test-desktop'),
         ('kip8', '/home/z/my-project/kip8', 'kip8-desktop')]
JOBS = ['CI Tests', 'Deploy GitHub Pages', 'Sync content to']


def api(url, raw=False):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read() if raw else json.load(r)


def runs(repo, sha):
    return api('https://api.github.com/repos/bloknett-design/%s/actions/runs?head_sha=%s&per_page=30'
               % (repo, sha))['workflow_runs']


def test_total(repo, run_id):
    """Строка «Результат: N passed, M failed» из лога CI Tests."""
    try:
        logs = api('https://api.github.com/repos/bloknett-design/%s/actions/runs/%s/logs'
                   % (repo, run_id), raw=True)
        if logs[:2] == b'PK':
            z = zipfile.ZipFile(io.BytesIO(logs))
            text = ''
            for n in z.namelist():
                if 'CI Tests' in n or 'tests' in n.lower():
                    text += z.read(n).decode('utf-8', 'replace')
        else:
            text = logs.decode('utf-8', 'replace')
        text = re.sub(r'\x1b\[[0-9;]*m', '', text)
        m = re.search(r'Результат: (\d+) passed, (\d+) failed, (\d+) total', text)
        return m.group(0) if m else '(строка результата не найдена)'
    except Exception as e:  # noqa
        return '(лог недоступен: %s)' % e


def wait(repo, sha, kw, timeout_s=900):
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        matched = [r for r in runs(repo, sha) if kw in r['name']]
        if matched and all(r['status'] == 'completed' for r in matched):
            ok_all = True
            for r in matched:
                total = test_total(repo, r['id']) if kw == 'CI Tests' and r['conclusion'] == 'success' else ''
                print('  %s [%s]: %s %s' % (repo, r['name'], r['conclusion'], total))
                ok_all = ok_all and r['conclusion'] == 'success'
            return ok_all
        time.sleep(20)
    print('  %s [%s]: TIMEOUT' % (repo, kw))
    return False


def sha_of(cwd):
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=cwd, text=True).strip()


def main():
    ok = True
    for repo, cwd, mirror in REPOS:
        sha = sha_of(cwd)
        print('== %s @ %s' % (repo, sha[:8]))
        for kw in JOBS:
            ok = wait(repo, sha, kw) and ok
        # зеркало: HEAD origin/main после синка
        time.sleep(30)
        try:
            subprocess.check_output(['git', 'ls-remote', 'https://github.com/bloknett-design/%s.git' % mirror,
                                     'refs/heads/main'], text=True)
            msha = subprocess.check_output(['git', 'ls-remote',
                                            'https://github.com/bloknett-design/%s.git' % mirror,
                                            'refs/heads/main'], text=True).split()[0]
            print('== %s @ %s' % (mirror, msha[:8]))
            ok = wait(mirror, msha, 'CI Tests', timeout_s=900) and ok
        except Exception as e:  # noqa
            print('  зеркало %s: %s' % (mirror, e))
    print('ИТОГ:', 'OK' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
