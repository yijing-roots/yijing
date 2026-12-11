#!/usr/bin/env python3
"""Check the context pages (content/yijing/context/*.pt-br.md).

Reports: section order and heading names, empty sections, a [[line]] link as
the first line (the generator adds "← line" itself), bullet style, Chinese quotations (4+ Han characters
in a row) repeated in two sections of the same page, and words that should
not appear (srcmat, research, tools). Usage: ctxcheck.py [-v] [file...]
"""
import re, sys, glob, os
from collections import Counter

ORDER = ["As palavras no seu tempo", "Ecos", "Nos comentários de Mawangdui",
         "Comentários antigos", "Leituras", "História e costumes"]
HAN = re.compile(r"[㐀-鿿\U00020000-\U0003ffff]{4,}")
BAD = re.compile(r"srcmat|research/|tools/|\busuário\b|\bClaude\b", re.I)

def check(path):
    probs = []
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n.*?\n---\n", text, re.S)
    if not m:
        return ["no front matter"]
    body = text[m.end():]
    name = os.path.basename(path).split("+")[0]
    first = body.strip().split("\n", 1)[0]
    if first == f"[[{name}]]":
        probs.append(f"first line [[{name}]]: the generator already links back to the line")
    secs = re.split(r"^## (.*)$", body, flags=re.M)
    heads = secs[1::2]
    conts = secs[2::2]
    for h in heads:
        if h not in ORDER:
            probs.append(f"unknown heading: {h}")
    known = [ORDER.index(h) for h in heads if h in ORDER]
    if known != sorted(known):
        probs.append("order: " + " / ".join(heads))
    if len(set(heads)) != len(heads):
        probs.append("repeated heading")
    seen = {}
    for h, c in zip(heads, conts):
        if not c.strip():
            probs.append(f"empty section: {h}")
        if re.search(r"^\s*- ", c, re.M):
            probs.append(f"'-' bullets in {h}")
        if re.search(r"^#{3,} ", c, re.M):
            probs.append(f"sub-heading in {h}")
        for q in set(HAN.findall(c)):
            if len(q) < 5:
                continue
            if q in seen and seen[q] != h:
                probs.append(f"dup {q} in {seen[q]} and {h}")
            seen.setdefault(q, h)
    for i, line in enumerate(body.split("\n")):
        if BAD.search(line):
            probs.append(f"bad word: {line[:60]}")
    return probs

def main():
    args = [a for a in sys.argv[1:] if a != "-v"]
    verbose = "-v" in sys.argv
    files = args or sorted(glob.glob("content/yijing/context/*.pt-br.md"))
    kinds = Counter()
    for f in files:
        p = check(f)
        for x in p:
            kinds[x.split(":")[0].split(" ")[0]] += 1
        if p and (verbose or args):
            print(os.path.basename(f))
            for x in p:
                print("   ", x)
    print(f"{len(files)} pages; problems:", dict(kinds) or "none")

if __name__ == "__main__":
    main()
