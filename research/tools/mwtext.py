#!/usr/bin/env python3
"""mwtext.py HexNN [key]: print a source's text (default mw) for the judgement and lines of a hexagram, links stripped."""
import sys, re, yaml, os
H = sys.argv[1]; key = sys.argv[2] if len(sys.argv) > 2 else "mw"
base = os.path.join(os.path.dirname(__file__), "..", "..", "content", "yijing", "hex")
for suf in ["", "L1", "L2", "L3", "L4", "L5", "L6", "L7"]:
    f = os.path.join(base, f"{H}{suf}.md")
    if not os.path.exists(f): continue
    t = open(f).read().split("---")[1]
    y = yaml.safe_load(t)
    v = (y.get("zhouyi") or {}).get("sources", {}).get(key)
    if v is None: continue
    v = re.sub(r"\[\[([^\]|]+?)(-mw|-sh)?(\|[^\]]*)?\]\]", lambda m: m.group(1), str(v)).strip()
    print(f"{suf or 'J'}: {v}")
