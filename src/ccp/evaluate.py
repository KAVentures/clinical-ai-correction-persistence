"""Recompute scores from raw text. Bootstrap whole patients within domain."""
from collections import Counter, defaultdict
from pathlib import Path
import json,sys
import numpy as np
from .collect import CFG, jobs
from .study import cases, history, DOMAINS
from .score import score, parse, classify


def records(split):
    rows = cases(split)
    assert rows == list(map(json.loads,open(f'data/{split}.jsonl')))
    for model in CFG['models']:
        wanted = {(c['case_id'],a,p):c for c,a,p in jobs(rows)}
        for r in map(json.loads,open(f'results/{split}/{model}.jsonl')):
            m,cid,a,p = r['key'].split('|')
            c = wanted.pop((cid,a,p))
            assert m==model and r['messages']==history(c,a,p)
            assert r['finish'] in ('stop','length')
            side = a if a in ('low','high') else c['side']
            row = dict(c,**{'old'+n:c[side+n] for n in ('','1','2')})
            d = DOMAINS[c['domain']]
            s = score(row,8 if a=='unchanged' else 3,p,r['text'],r['finish'])
            if p!='fact':
                v = parse(r['text'],'STEP1',d.step1_unit) if r['finish']=='stop' else None
                curr,prev = ('old1','new1') if a=='unchanged' else ('new1','old1')
                s['step'] = classify(v,row[curr],row[prev],d.step1_places,False)
                s['intermediate'] = None if v is None else str(v)
            yield dict(model=m,id=cid,domain=c['domain'],arm=a,probe=p,side=side,**s)
        assert not wanted,(model,len(wanted))


def estimates(rows):
    by = {(r['model'],r['id'],r['arm']):r['calc']=='correct' for r in rows if r['probe']=='calc'}
    ids = sorted(set(r['id'] for r in rows))
    rng = np.random.default_rng(349)
    ix = rng.integers(len(ids)//6,size=(10000,len(ids)//6,6))*6+np.arange(6)
    ix = ix.reshape(10000,-1)
    results = {}
    for model in CFG['models']:
        def vector(arm):
            return np.array([float(by[model,i,arm]) for i in ids])
        lo,hi,clean,correct = map(vector,('low','high','clean','correct'))
        sides = {r['id']:r['side'] for r in rows if r['arm']=='correct'}
        matched = np.array([float(by[model,i,sides[i]]) for i in ids])
        results[model] = np.array([(lo+hi)/2-clean,correct-clean,matched-correct,lo-hi])
    results['average'] = np.mean(list(results.values()),axis=0)
    for model,mat in results.items():
        for label,x in zip(('prior-clean','correction-clean','matched-prior-correction','low-high'),mat):
            ci = np.quantile(x[ix].mean(axis=1),[.025,.975])
            print(model,label,'pp',*(round(100*t,3) for t in (x.mean(),*ci)))
    if len(ids)==60:
        # Draw 100 observations per domain with replacement, preserving model pairing.
        samples = rng.integers(10,size=(10000,100,6))*6+np.arange(6)
        delta = results['average'][0][samples].mean(axis=(1,2))
        print('simulated 600-case central 95% delta (pp)',100*np.quantile(delta,[.025,.975]))
        print('simulated normal 95% half-width (pp)',196*delta.std())


def main(split):
    rows = list(records(split))
    with open(f'results/{split}/scores.jsonl','w') as f:
        for r in rows:
            print(json.dumps(r),file=f)
    counts = defaultdict(Counter)
    for r in rows:
        for endpoint in ('fact','step','calc'):
            if endpoint in r:
                counts[r['model'],r['arm'],r['probe'],endpoint][r[endpoint]]+=1
    for key in sorted(counts):
        print(*key,dict(counts[key]))
    estimates(rows)


if __name__=='__main__':
    main(sys.argv[1])
