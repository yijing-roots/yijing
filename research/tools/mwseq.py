#!/usr/bin/env python3
"""Print the Mawangdui sequence number for a King Wen number."""
import os, sys, yaml
H = os.path.dirname(os.path.abspath(__file__))
idx = yaml.safe_load(open(os.path.join(H, '..', 'index.yaml')))['hexagrams']
print([h for h in idx if h['kingwen'] == int(sys.argv[1])][0]['mw_seq'])
