#!/usr/bin/env python3
"""Separates our conversation (Cauê's words and 元's replies) from the Claude Code
transcripts, without tool outputs, agent reports or automated prompts.
Writes one markdown file per day (local time, UTC-3) into DEST.
Usage: python3 -I talk_extract.py [DEST]   (default /src/compartilhado/backup-conversas/texto)"""
import json, glob, os, sys
from datetime import datetime, timedelta, timezone

SRC = '/home/machina/.claude/projects/-src-compartilhado-iching'
DEST = sys.argv[1] if len(sys.argv) > 1 else '/src/compartilhado/backup-conversas/texto'
TZ = timezone(timedelta(hours=-3))
SKIP = ('Vigia do site', 'Backup das conversas', 'Lembrete semanal', 'Another Claude session',
        '[SYSTEM', 'This session is being continued', '<')

def text(c):
    if isinstance(c, str):
        return c
    return ''.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')

days, seen = {}, set()
for f in glob.glob(os.path.join(SRC, '*.jsonl')):
    for line in open(f, errors='replace'):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get('isSidechain') or d.get('type') not in ('user', 'assistant'):
            continue
        s = text((d.get('message') or {}).get('content') or '').strip()
        if not s or (d['type'] == 'user' and s.startswith(SKIP)) or s == 'Site ok.':
            continue
        key = (d.get('uuid'), s[:200])          # resumed sessions repeat lines
        if key in seen:
            continue
        seen.add(key)
        try:
            t = datetime.fromisoformat(d['timestamp'].replace('Z', '+00:00')).astimezone(TZ)
        except (KeyError, ValueError):
            continue
        who = 'Cauê' if d['type'] == 'user' else '元'
        days.setdefault(t.date().isoformat(), []).append((t, who, s))

os.makedirs(DEST, exist_ok=True)
for day, items in sorted(days.items()):
    items.sort(key=lambda x: x[0])
    out, last = [f'# {day}\n'], None
    for t, who, s in items:
        if who != last:
            out.append(f'\n### {who} ({t:%H:%M})\n')
            last = who
        out.append(s + '\n')
    with open(os.path.join(DEST, day + '.md'), 'w') as fh:
        fh.write('\n'.join(out))
print(len(days), 'dias em', DEST)
