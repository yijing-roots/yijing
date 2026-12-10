#!/usr/bin/env python3
"""Parse every content/**/*.md front matter; print the ones that fail or are empty."""
import glob, os, yaml
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
bad = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'content', '**', '*.md'), recursive=True)):
    s = open(f, encoding='utf-8').read()
    if not s.startswith('---'): continue
    try:
        d = yaml.safe_load(s.split('---')[1])
        if not isinstance(d, dict): print('NOT A MAPPING', f); bad += 1
    except yaml.YAMLError as e:
        print('ERR', f, str(e).splitlines()[0]); bad += 1
print('ok' if not bad else f'{bad} bad')
