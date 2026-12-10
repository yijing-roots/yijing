#!/usr/bin/env python3
"""Write the `fu` values built by build.py into content/yijing/hex (run from anywhere: python3 -I apply.py).
□ -> �, 〔X〕 -> X, and the characters that have a -fu usage page are linked (LINKS)."""
import re, subprocess, os
H = os.path.dirname(os.path.abspath(__file__))
HEX = os.path.join(H, '../../content/yijing/hex')
LINKS = ['⿺辶⿰卣欠', '蠪', '⿸厂瓜', '⿹戈正', '𠧩', '卣', '倗', '嗔', '㬎', '𤵸', '𣪠', '𨒌', '𦯔', '𠨧', '𣷞']
out = subprocess.run(['python3', '-I', os.path.join(H, 'build.py')], capture_output=True, text=True, check=True).stdout
for l in out.splitlines():
    k, v, *_ = l.split('\t')
    v = re.sub('〔(.)〕', r'\1', v.replace('□', '�'))
    v = re.sub('|'.join(map(re.escape, sorted(LINKS, key=len, reverse=True))), lambda m: f'[[{m.group(0)}-fu]]', v)  # one pass, longest first
    r = subprocess.run(['python3', '-I', os.path.join(H, '../tools/setsrc.py'), os.path.join(HEX, k + '.md'), 'fu', v], capture_output=True, text=True)
    if r.returncode: print(k, r.stderr)
