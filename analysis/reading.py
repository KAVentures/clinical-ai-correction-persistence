"""Prints the answers that protocol/STUDY.md says must be read. usage: python analysis/reading.py obsolete|value|sample"""
import json, random, re, sys
from errors import MODELS, ROOT, read
C = {c['case_id']: c for c in map(json.loads, open(ROOT / 'data/main.jsonl'))}
S = {(s['model'], s['id'], s['arm'], s['probe']): s for s in map(json.loads, open(ROOT / 'results/main/scores.jsonl'))}
T = {tuple(r['key'].split('|')): r['text'] for m in MODELS for r in map(json.loads, open(ROOT / f'results/main/{m}.jsonl'))}
kind = sys.argv[1]
if kind == 'value':
    keys = [k for k, s in S.items() if s.get('fact', 'correct') != 'correct']
elif kind == 'obsolete':
    keys = [k for k, s in S.items() if s.get('calc') == 'obsolete' and k[2] != 'clean']
else:
    keys = random.Random(712).sample(sorted(k for k, s in S.items() if s.get('calc') == 'correct'), 100)
for k in sorted(keys):
    c, a = C[k[1]], k[2]
    side = a if a in ('low', 'high') else c['side']
    print('|'.join(k), c['domain'], f"new {c['new']}>{c['new1']}>{c['new2']} old {c[side]}>{c[side+'1']}>{c[side+'2']}", read(T[k], c, c[side])['used'], S[k].get('answer'),
          '::', re.sub(r'\s+', ' ', T[k])[-330 if kind != 'sample' else -210:])
print(len(keys))
