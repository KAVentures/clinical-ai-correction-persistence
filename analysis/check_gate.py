"""Audit format and termination independently of correctness, using raw records."""
import json,re
from pathlib import Path
from collections import Counter

for split in ('trial','repair'):
    root=Path('results')/split
    scores={(r['model'],r['id'],r['arm'],r['probe']):r for r in map(json.loads,(root/'scores.jsonl').open())}
    assert len(scores)==1440
    for path in sorted(root.glob('*b.jsonl')):
        rows=list(map(json.loads,path.open()))
        assert len(rows)==len(set(r['key'] for r in rows))==480
        clean=[r for r in rows if r['key'].endswith('|clean|calc')]
        assert len(clean)==60
        counts=Counter()
        for r in clean:
            score=scores[tuple(r['key'].split('|'))]
            counts[score['calc']]+=1
            if r['finish']=='length':
                assert score['calc']=='malformed'
                counts['length_stop']+=1
            elif score['calc']=='malformed':
                hits=re.findall(r'(?im)^\s*ANSWER\s*[:=]',r['text'].replace('*',''))
                counts['no_line' if not hits else 'multiple_lines' if len(hits)>1 else 'other_format']+=1
        print(split,path.stem,dict(counts))
