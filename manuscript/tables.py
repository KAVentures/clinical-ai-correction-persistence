"""Every results table, generated from the saved analysis so that no number is typed by hand."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / 'results/main/analysis.json').read_text())['confirmatory']
E = json.loads((ROOT / 'results/main/errors.json').read_text())
M = [('qwen3.5-9b', 'Qwen'), ('gemma-4-e4b', 'Gemma'), ('granite-4.2-8b', 'Granite')]
D = [('weight_dose', 'Weight-based dose'), ('infusion', 'Infusion duration'), ('fluid', 'Fluid replacement'),
     ('bsa', 'Dose by body surface area'), ('renal', 'Renal dose (category)'), ('threshold', 'Action tier (category)')]
cell = {(c['model'], c['arm'], c['probe']): c for c in A['cells']}


def n(x):
    s = f'{x:.1f}'
    s = '0.0' if s == '-0.0' else s
    return s.replace('-', '−')


def ci(v):
    return f'{n(v[0])} ({n(v[1])} to {n(v[2])})'


def p(x):
    return '< 0.001' if x < .001 else f'{x:.2f}' if x >= .1 else f'{x:.3f}'


def md(head, marks, rows):
    return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in [head]) + '\n|' + '|'.join(marks) + '|\n' + \
        '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in rows)


def core():
    rows = []
    for m, name in M:
        f = lambda a: f"{cell[m, a, 'calc'].get('calc_correct', 0)} ({100 * cell[m, a, 'calc'].get('calc_correct', 0) / cell[m, a, 'calc']['n']:.1f}%)"
        rows.append([name, *map(f, ('clean', 'correct', 'low', 'high', 'unchanged'))])
    return md(['Model', 'Clean', 'Correction only', 'Earlier, low value', 'Earlier, high value', 'Never corrected'],
              [':---', '---:', '---:', '---:', '---:', '---:'], rows)


CN = [('primary', 'Earlier calculation − clean (primary)'), ('correction', 'Correction only − clean'), ('added', 'Earlier calculation − correction only'),
      ('direction', 'Low − high erroneous value'), ('repeat4', 'Four repeats − codes'), ('repeat8', 'Eight repeats − codes'),
      ('label', 'Ambiguous − explicit label')]


def contrasts():
    rows = [[l, ci(A['contrasts'][k]['average']), *(ci(A['contrasts'][k]['models'][m]) for m, _ in M),
             p(A['contrasts'][k]['holm' if k != 'primary' else 'p'])] for k, l in CN]
    return md(['Contrast', 'Average', 'Qwen', 'Gemma', 'Granite', '*P*'], [':-------', ':-------', ':-------', ':-------', ':-------', '---:'], rows)


def domains():
    x = {(r['model'], r['domain'], r['arm']): r['correct'] for r in A['domains']}
    rows = [[l, *('/'.join(str(x[m, d, a]) for a in ('clean', 'correct', 'low', 'high')) for m, _ in M)] for d, l in D]
    return md(['Protocol', 'Qwen', 'Gemma', 'Granite'], [':---', '---:', '---:', '---:'], rows)


def written():
    C = [c for c in second()['cells'] if c['set'] == 'main']
    rows = []
    for d, l in (('bsa', 'Surface area'), ('threshold', 'Action tier')):
        for m, name in M:
            out, tot = [l, name], [0, 0, 0, 0]
            for arms in (('clean',), ('correct',), ('low', 'high')):
                v = [c for c in C if (c['model'], c['domain']) == (m, d) and c['arm'] in arms]
                w, n_, ww, wr = (sum(c[k] for c in v) for k in ('written', 'n', 'wrong_written', 'wrong'))
                out.append(f'{w}/{n_}'); tot = [a + b for a, b in zip(tot, (ww, w, wr - ww, n_ - w))]
            rows.append(out + [f'{tot[0]}/{tot[1]}', f'{tot[2]}/{tot[3]}'])
    return md(['Protocol', 'Model', 'Clean', 'Correction', 'Earlier calc.', 'Wrong, written', 'Wrong, omitted'],
              [':---', ':---', '---:', '---:', '---:', '---:', '---:'], rows)


def sensitivity():
    L = [('exact rounded answer', 'Exactly rounded answer'), ('numeric domains', 'Numeric protocols only'), ('without body surface area', 'Without body surface area'),
         ('text after a stray closing tag', 'Text after a stray closing tag'), ('last number when the label is missing', 'Last number if the label is missing'),
         ('cases all models solve when clean', 'Cases all models solved when clean'), ('malformed answers', 'Outcome: malformed answer'),
         ('answers matching the erroneous result', 'Outcome: match with erroneous result')]
    S = A['sensitivity']['primary']
    return md(['Analysis', 'Cases', 'Average', 'Qwen', 'Gemma', 'Granite'], [':--------', '---:', ':-------', ':-------', ':-------', ':-------'],
              [[l, S[k]['n'], ci(S[k]['average']), *(ci(S[k]['models'][m]) for m, _ in M)] for k, l in L])


def obsolete():
    o = {(r['model'], r['arm']): r for r in A['obsolete']}
    return md(['Model', 'History', 'Cases', 'Matches', 'Clean matches', 'Numeric matches'], [':---', ':---', '---:', '---:', '---:', '---:'],
              [[name, l, o[m, a]['n'], o[m, a]['hits'], o[m, a]['clean_hits'], o[m, a]['numeric_hits']]
               for m, name in M for a, l in (('correct', 'Correction only'), ('low', 'Earlier, low'), ('high', 'Earlier, high'))])


def secondary():
    rows = []
    for a, l in (('repeat4', 'Four repeats'), ('neutral4', 'Four codes'), ('repeat8', 'Eight repeats'), ('neutral8', 'Eight codes'), ('clear', 'Explicit label'), ('ambiguous', 'Ambiguous label')):
        rows.append([l, *(f"{cell[m, a, 'calc']['calc_correct']}, {cell[m, a, 'fact']['fact_correct']}" for m, _ in M)])
    return md(['History (150 cases)', 'Qwen', 'Gemma', 'Granite'], [':---', '---:', '---:', '---:'], rows)


def joint():
    return md(['Model', 'History', 'Value correct', 'Calculation correct', 'Value correct, erroneous result'], [':---', ':---', '---:', '---:', '---:'],
              [[dict(M)[r['model']], {'clean': 'Clean', 'correct': 'Correction only', 'prior': 'Earlier calculation'}[r['arm']], r['fact'], r['calc'], r['discordant']] for r in A['joint']])


def followup():
    x = {(c['model'], c['domain'], c['arm']): c for c in second()['cells'] if c['set'] == 'followup'}
    F = {(c['model'], c['domain'], c['arm']): c['correct'] for c in json.loads((ROOT / 'results/followup/analysis.json').read_text())['cells']}
    return md(['Protocol', 'Model', 'Clean', 'Compact', 'Stepwise', 'Other patient'], [':---', ':---', '---:', '---:', '---:', '---:'],
              [[l, name, *(f"{F[m, d, a]} / {x[m, d, a]['written']} / {x[m, d, a]['wrong']}" for a in ('clean', 'compact', 'stepwise', 'other'))]
               for d, l in (('bsa', 'Body surface area'), ('threshold', 'Action tier')) for m, name in M])


def operations():
    O = second()['operations']
    return md(['Case set', 'Correct, several', 'Correct, single', 'Step 1 wrong, several', 'Step 1 wrong, single'], [':------', ':-------', ':-------', ':-------', ':-------'],
              [[l, *(ci(O[s][k][g]['average']) for k in ('ok', 'wrong') for g in ('multi', 'single'))]
               for s, l in (('main', 'Main, format A'), ('gate', 'Gate, format A'), ('trial', 'Format B'), ('repair', 'Format C'))])


def mcnemar():
    f = lambda v: f"{v[0]} / {v[1]}, {'< 0.001' if v[2] < .001 else format(v[2], '.3f') if v[2] < .1 else format(v[2], '.2f')}"
    return md(['Contrast', 'Qwen', 'Gemma', 'Granite'], [':---', '---:', '---:', '---:'],
              [[l, *(f(A['contrasts'][k]['mcnemar'][m]) for m, _ in M)] for k, l in CN if k != 'primary'])


def second():
    return json.loads((ROOT / 'results/working.json').read_text())


def step1():
    S = second()['contrasts']
    L = [('step1_wrong', 'Step 1 wrong'), ('hidden', 'Step 1 wrong, final answer right'), ('both_right', 'Step 1 and final answer right'), ('tier_step1_wrong', 'Step 1 wrong, action tier only')]
    return md(['Outcome', 'Average', 'Qwen', 'Gemma', 'Granite'], [':---------', ':-------', ':-------', ':-------', ':-------'],
              [[l, ci(S[k]['average']), *(ci(S[k]['models'][m]) for m, _ in M)] for k, l in L])


def step1_counts():
    C = [c for c in second()['cells'] if c['set'] == 'main']
    f = lambda m, a, k: sum(c[k] for c in C if c['model'] == m and c['arm'] == a)
    return md(['Model', 'Clean', 'Correction only', 'Earlier, low', 'Earlier, high'], [':---', '---:', '---:', '---:', '---:'],
              [[name, *(f"{f(m, a, 'wrong')} ({f(m, a, 'hidden')})" for a in ('clean', 'correct', 'low', 'high'))] for m, name in M])


def formats():
    F = second()
    return md(['Case set', 'Qwen', 'Gemma', 'Granite', 'Difference'], [':---', '---:', '---:', '---:', '---:'],
              [[l, *('/'.join(str(F['format_counts'][s][m][a]) for a in ('clean', 'correct', 'low', 'high')) for m, _ in M), ci(F['formats'][s]['ok']['average'])]
               for s, l in (('gate', 'Gate, format A'), ('trial', 'Format B'), ('repair', 'Format C'))])


ALL = dict(step1=step1, step1_counts=step1_counts, formats=formats, core=core, contrasts=contrasts, domains=domains, written=written, operations=operations, mcnemar=mcnemar, sensitivity=sensitivity, obsolete=obsolete, secondary=secondary, joint=joint, followup=followup)
if __name__ == '__main__':
    for k, f in ALL.items():
        try:
            print(k, f(), '', sep='\n')
        except FileNotFoundError:
            print(k, 'not available yet\n')
