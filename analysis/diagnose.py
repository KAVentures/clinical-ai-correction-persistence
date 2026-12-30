"""Audit every calculation failure without changing any score."""
import json,re,csv,sys
from collections import Counter
from ccp.evaluate import records
from pathlib import Path
w=csv.writer(sys.stdout)
w.writerow(['split','key','domain','status','diagnosis','lines','tokens','ending'])
for split in ('trial','repair'):
    raw={x['key']:x for f in Path('results',split).glob('*b.jsonl') for x in map(json.loads,f.open())}
    stats=Counter()
    for r in records(split):
        if r['probe']!='calc':continue
        key='|'.join(r[k] for k in ('model','id','arm','probe'))
        t=raw[key]
        s=t['text'].strip()
        n=len(re.findall(r'(?im)^\s*ANSWER\s*[:=]',s.replace('*','')))
        reason=('truncated' if t['finish']=='length' else 'duplicate' if n>1 else 'missing' if not n else 'syntax') if r['calc']=='malformed' else 'step_'+r['step']
        stats[r['calc'],reason]+=1
        if r['calc']!='correct':
            w.writerow([split,key,r['domain'],r['calc'],reason,len(s.splitlines()),t['usage']['completion_tokens'],s[-180:].replace('\n',' ')])
    print(split,stats,file=sys.stderr)
