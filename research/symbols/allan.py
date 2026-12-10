import re, sys
def pages(f, mode):
    t = open(f).read(); out = []
    if mode == 't':
        for m in re.finditer(r'@@PAGE (\d+)\n(.*?)(?=@@PAGE|\Z)', t, re.S): out.append((int(m[1]) - 14, re.sub(r'\s+', ' ', m[2])))
    else:
        for m in re.finditer(r'\nPage (\d+)\n(.*?)(?=\nPage |\Z)', t, re.S): out.append((int(m[1]), re.sub(r'\s+', ' ', m[2])))
    return out
import os; _S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'srcmat', 'symbols')
B = {'T': pages(os.path.join(_S, 'allan_turtle.txt'), 't'), 'W': pages(os.path.join(_S, 'allan_water.txt'), 'w')}
if __name__ == '__main__':
    b, pat = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    for p, s in B[b]:
        if n and p != n: continue
        for m in re.finditer(pat, s):
            print(f'[{p}]', s[max(0, m.start() - 350):m.end() + 350]); print()
            if not n: break
