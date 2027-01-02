"""Recreate the masked sample, then compare the recorded AI readings with the study scorer."""
import hashlib
import json
import sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

ROOT = Path(__file__).resolve().parents[1]


def rank(key):
    return hashlib.sha256(('audit-v1|' + key).encode()).digest()


def sample():
    rows = []
    for path in sorted((ROOT / 'results/steps/main').glob('*.jsonl')):
        data = [json.loads(line) for line in path.read_text().splitlines()]
        for reason in ('correction', 'update'):
            for line in ('compact', 'none'):
                suffix = f'|two|{reason}-{line}-short'
                group = [r for r in data if r['key'].endswith(suffix)]
                assert len(group) == 120
                rows.extend(sorted(group, key=lambda r: rank(r['key']))[:9])
    assert len(rows) == 216
    return sorted(rows, key=lambda r: rank('order|' + r['key']))


if __name__ == '__main__':
    rows = sample()
    if '--masked' in sys.argv:
        for i, r in enumerate(rows):
            print(i, r['text'])
        sys.exit()
    from ccp.steps import cases, read
    cases_by_id = {c['case_id']: c for c in cases('main')}
    values = Path(__file__).with_name('audit_values.txt').read_text().split()
    assert len(values) == len(rows)
    agree = correct = 0
    for i, (r, value) in enumerate(zip(rows, values)):
        c = cases_by_id[r['key'].split('|')[1]]
        target = Decimal(c['two']['new']['step1'])
        ok = value != '?' and Decimal(value).quantize(Decimal('.1'), rounding=ROUND_HALF_UP) == target
        scored = read(r['text'], c, 'two')['step1'] == 'right'
        correct += ok
        agree += ok == scored
        if ok != scored:
            print(i, r['key'], value, target, scored)
    print('Agreement:', agree, 'of', len(rows), 'AI correct:', correct)
