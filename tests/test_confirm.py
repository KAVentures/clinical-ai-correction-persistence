from collections import Counter
import json
from ccp.study import cases, history
from ccp.collect import jobs


def test_frozen_inputs():
    for split,n in [('trial',480),('repair',480),('confirm',7350)]:
        rows = cases(split)
        assert rows == list(map(json.loads,open(f'data/{split}.jsonl')))
        planned = list(jobs(rows))
        assert len({(c['case_id'],a,p) for c,a,p in planned}) == len(planned) == n
        assert set(Counter(c['domain'] for c in rows).values()) == {len(rows)//6}
        for c,a,p in planned:
            msg = history(c,a,p)
            assert ('STEP1:' in msg[-1]['content']) == (p!='fact')
            assert ('VALUE:' in msg[-1]['content']) == (p!='calc')
            if a in ('low','high','correct'):
                assert c['new'] in msg[3]['content']
                if a!='correct':
                    assert c[a+'1'] in msg[2]['content']
            if a.startswith('repeat'):
                ctrl = history(c,a.replace('repeat','neutral'),p)
                assert len(msg[1]['content']) == len(ctrl[1]['content'])
                assert msg[2:]==ctrl[2:]
