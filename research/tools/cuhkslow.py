#!/usr/bin/env python3
"""Fetch the CUHK Lexis pages slowly, one html page per character, no images.

usage: cuhkslow.py LIST_FILE [--gap SECONDS] [--max N]

LIST_FILE holds characters (any whitespace or none between them), in the order to fetch.
For each character without srcmat/.tmp/chars/C.cuhk, it runs `cuhk.py --text C` and saves
the output there (what charpage.py reads). A character whose html page is already cached
costs no request. Between two network requests it waits --gap seconds (default 30).
On a failed request it waits one hour and tries once more; if that fails too, it stops.

Why so slow: on 2026-12-09 several agents sent ~1,500 requests in three hours (pages and
all their images) and the site blocked our IP for two days. Be gentle with it.
"""
import os, subprocess, sys, time

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CH = os.path.join(R, 'srcmat/.tmp/chars')
WEB = os.path.join(R, 'srcmat/web')

def cached(c):
    p = os.path.join(WEB, c + '-cuhk.html')
    return os.path.exists(p) and os.path.getsize(p) >= 50

def one(c):
    r = subprocess.run([sys.executable, os.path.join(R, 'research/tools/cuhk.py'), '--text', c],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not r.stdout.startswith('=='):
        return False
    open(os.path.join(CH, c + '.cuhk'), 'w').write(r.stdout)
    return True

def main():
    a = sys.argv[1:]
    gap = float(a[a.index('--gap') + 1]) if '--gap' in a else 30
    mx = int(a[a.index('--max') + 1]) if '--max' in a else 10**9
    chars = [c for c in open(a[0]).read() if not c.isspace()]
    os.makedirs(CH, exist_ok=True)
    done = net = 0
    for c in chars:
        if os.path.exists(os.path.join(CH, c + '.cuhk')): continue
        if net >= mx: break
        need = not cached(c)
        ok = one(c)
        if not ok and need:
            print(time.strftime('%H:%M'), c, 'failed; waiting one hour', flush=True)
            time.sleep(3600)
            ok = one(c)
            if not ok:
                print(time.strftime('%H:%M'), c, 'failed again; stopping', flush=True)
                break
        if ok: done += 1
        if need:
            net += 1
            print(time.strftime('%H:%M'), c, 'ok' if ok else 'no page', f'({done} done, {net} requests)', flush=True)
            time.sleep(gap)
    print('finished:', done, 'saved,', net, 'requests', flush=True)

if __name__ == '__main__':
    main()
