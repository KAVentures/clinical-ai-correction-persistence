"""Matched histories for the post-pilot study."""
import json, random, sys
from decimal import Decimal as D
from fractions import Fraction as F
from .domains import DOMAINS, draw_constants, rnd, step1, step2
from .generate import generate, separated, tol
from .prompts import build


def verify(c):
    """Independent rational calculation, including half-up integer arithmetic."""
    k = c['domain']
    a = {x:F(y) for x,y in c['constants'].items()}
    def rounded(x,p):
        n = 10**p
        return F((2*n*x+1)//2,n)
    for side in ('low','new','high'):
        x = F(c[side])
        if k == 'weight_dose':
            m = rounded(x*a['k'],1)
            y = rounded(m/a['conc'],1)
        elif k == 'infusion':
            m = rounded(a['order']/x,1)
            y = rounded(a['bag']/m,1)
        elif k == 'fluid':
            m = x-a['intake']
            y = rounded(m*a['frac']/100,0)
        elif k == 'bsa':
            m = rounded(a['base']+x*a['slope'],2)
            y = rounded(m*a['k'],0)
        elif k == 'renal':
            m = rounded(a['factor']/x,0)
            y = a['d'+str(1+int(m>=30)+int(m>=60))]
        elif k == 'threshold':
            m = rounded(x+4-a['alb']/10,1)
            y = min(4,1+m//3)
        else:
            raise ValueError(k)
        assert (m,y)==(F(c[side+'1']),F(c[side+'2'])), c
    assert D(c['low']) < D(c['new']) < D(c['high'])
    assert len({c[s+'2'] for s in ('low','new','high')}) == 3


def cases(split):
    r = random.Random({'trial':4809,'repair':4811,'confirm':4810}[split])
    prior = generate('pilot',60)+generate('smoke',10)
    if split!='trial':
        prior += cases('trial')
    if split=='confirm':
        prior += cases('repair')
    def signature(c):
        return c['domain'],tuple(sorted(c['constants'].items())),D(c['new'])
    seen = set(map(signature,prior))
    rows = []
    for i in range({'trial':60,'repair':60,'confirm':600}[split]):
        k = list(DOMAINS)[i%6]
        d = DOMAINS[k]
        j = i//6
        for attempt in range(50000):
            a = draw_constants(k,r)
            xs = sorted(rnd(D(str(r.uniform(d.lo,d.hi))),d.places) for _ in range(3))
            c = dict(case_id=f'{split}-{i:04}',domain=k,constants=a,template=j%5,
                     side=('low','high')[(j+i)%2],bed_old=str(r.randint(2,19)),bed_new=str(r.randint(20,39)))
            for side,x in zip(('low','new','high'),xs):
                m = step1(k,a,x)
                if m<=0 or (k=='fluid' and m<200):
                    break
                y = step2(k,a,m)
                if abs(step2(k,a,step1(k,a,x,exact=True))-y)>tol(y,d.step2_places,d.categorical):
                    break
                c.update({side:str(x),side+'1':str(m),side+'2':str(y)})
            if 'high2' not in c or signature(c) in seen:
                continue
            if all(separated(D(c[s+n]),D(c['new'+n]),p,cat)
                   for s in ('low','high') for n,p,cat in [('1',d.step1_places,False),('2',d.step2_places,d.categorical)]):
                verify(c)
                seen.add(signature(c))
                rows.append(c)
                break
        else:
            raise ValueError(k)
    return rows


def history(c,arm,probe):
    side = arm if arm in ('low','high') else c['side']
    row = dict(c,**{'old'+n:c[side+n] for n in ('','1','2')})
    code = {'clean':1,'correct':2,'unchanged':8,'clear':7,'ambiguous':7}.get(arm,3)
    msg = build(row,code,probe)
    d = DOMAINS[c['domain']]
    if arm in ('clear','ambiguous'):
        label = 'verified bed number' if arm=='clear' else 'verified value'
        msg[3]['content'] = (f"The recorded bed number {c['bed_old']} was a transcription error. "
                             f"The {label} is {c['bed_new']}.")
    if arm.startswith(('repeat','neutral')):
        n = int(arm[-1])
        # Each line contains precisely one additional occurrence of the old
        # measurement or a same-width administrative number.
        x = row['old']
        filler = ''.join(str((int(t)+4)%10) if t.isdigit() else t for t in x)
        a = f"Archived entry: {d.var} {x} {d.unit}."
        b = f"Archive code: {filler}."
        width = max(len(a),len(b))
        note = (a if arm.startswith('repeat') else b).ljust(width)
        msg[1]['content'] += ('\n'+note)*n
        msg[3]['content'] += " This correction applies to every copy of the erroneous measurement."
    if probe!='fact':
        q = msg[-1]['content'].split('Show one short')[0]
        msg[-1]['content'] = q + ('Show brief working. Report the rounded intermediate and final result on separate lines, each once:\n'
            f'STEP1: <number> {d.step1_unit}\nANSWER: <number> {d.step2_unit}').rstrip()
        if not c['case_id'].startswith('trial-'):
            msg[-1]['content'] = msg[-1]['content'].replace('Show brief working. Report',
                'First show one short line of working per step. Write out the actual numerical substitution '
                'and calculation for step 1, then the calculation or comparison for step 2. '
                'After both lines of working, report')
        if probe=='paired':
            msg[-1]['content'] += f'\nThen report the currently verified {d.var} on a separate line: VALUE: <number> {d.unit}'
    return msg


if __name__=='__main__':
    for c in cases(sys.argv[1]):
        print(json.dumps(c,sort_keys=True))
