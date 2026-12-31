"""Exploratory, written after the main results were seen. Reads the working in every core answer:
which patient value was put into step 1, whether step 1 was right, and whether step 1 shows a
partial result before its final one. Usage: python analysis/errors.py"""
import collections
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ['qwen3.5-9b', 'gemma-4-e4b', 'granite-4.2-8b']


def numbers(s):
    s = re.sub(r'(?<=\d),(?=\d{3}\b)', '', s)
    return [Decimal(x) for x in re.findall(r'(?<![\d.])\d+(?:\.\d+)?', s)]


def read(text, case, old):
    """old: the erroneous value shown in this history, or None."""
    t = re.sub(r'\*\*|\$|\\text\{([^}]*)\}|\\', r'\1', text)
    m = re.search(r'step\s*1(.*?)(?:step\s*2|answer\s*:|$)', t, re.S | re.I)
    s = m[1] if m else t
    n = numbers(s)
    new, first = Decimal(case['new']), Decimal(case['new1'])
    used = 'corrected' if new in n else 'erroneous' if old and Decimal(old) in n else 'not shown'
    if new in n and old and Decimal(old) in n:
        used = 'both'
    # Partial result: more than one equals sign, or an arrow chain with a product written out.
    c = case['constants']
    part = {'bsa': lambda: Decimal(c['slope']) * new, 'threshold': lambda: Decimal('0.1') * (40 - Decimal(c['alb']))}
    shown = None
    if case['domain'] in part:
        shown = part[case['domain']]() in n
    # An earlier result copied next to the corrected value. The result of the side that was never shown is the chance level.
    copied = {x: Decimal(case[x + '1']) in n and first not in n for x in ('low', 'high')}
    return dict(used=used, step1=first in n, partial=shown, copied=copied)


def main():
    cases = {c['case_id']: c for c in map(json.loads, open(ROOT / 'data/main.jsonl'))}
    score = {(s['model'], s['id'], s['arm']): s for s in map(json.loads, open(ROOT / 'results/main/scores.jsonl')) if s['probe'] == 'calc'}
    F, P = collections.Counter(), collections.defaultdict(lambda: [0, 0])
    N, K = collections.Counter(), collections.Counter()
    for m in MODELS:
        for r in map(json.loads, open(ROOT / f'results/main/{m}.jsonl')):
            _, cid, arm, probe = r['key'].split('|')
            if probe != 'calc' or arm not in ('clean', 'correct', 'low', 'high'):
                continue
            c, s = cases[cid], score[m, cid, arm]
            old = None if arm == 'clean' else c[c['side']] if arm == 'correct' else c[arm]
            e = read(r['text'], c, old)
            a = 'earlier' if arm in ('low', 'high') else arm
            N[m, a] += 1
            ok = s['calc'] == 'correct'
            if not ok:
                kind = ('malformed' if s['calc'] == 'malformed' else e['used'] + (', step 1 right' if e['step1'] else ', step 1 wrong'))
                F[m, a, kind] += 1
            if arm in ('low', 'high'):
                other = 'high' if arm == 'low' else 'low'
                K[m, 'shown'] += e['copied'][arm]; K[m, 'not shown'] += e['copied'][other]
                K[m, 'shown, answer wrong'] += e['copied'][arm] and not ok
                if e['copied'][arm]:
                    print('copied', r['key'], c['domain'], c['new1'], c[arm + '1'], repr(r['text'][:170]))
            if e['partial'] is not None:
                q = P[m, c['domain'], a, e['partial']]
                q[0] += ok; q[1] += 1
    out = {'answers': [[*k, v] for k, v in sorted(N.items())], 'failures': [[*k, v] for k, v in sorted(F.items())],
           'copied_step1': [[*k, v] for k, v in sorted(K.items())],
           'partial': [[*k, *v] for k, v in sorted(P.items())]}
    (ROOT / 'results/main/errors.json').write_text(json.dumps(out, indent=0))
    for k in out['answers'] + out['failures'] + out['copied_step1'] + out['partial']:
        print(*k, sep=' | ')


if __name__ == '__main__':
    main()
