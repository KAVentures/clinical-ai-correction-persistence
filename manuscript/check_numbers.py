"""Rebuilds the numerical statements of the paper from the saved results and stops if one is missing from DRAFT.md."""
import json
from pathlib import Path
from tables import A, E, M, cell, n

R = Path(__file__).resolve().parents[1]
F = json.loads((R / 'results/followup/analysis.json').read_text())
G = json.loads((R / 'results/gate/gate.json').read_text())
T = (R / 'manuscript/DRAFT.md').read_text().replace('**', '')
Q, Ge, Gr = (m for m, _ in M)
C, S, FC = A['contrasts'], A['sensitivity']['primary'], F['contrasts']
loss = lambda v: f'{n(-v[0])}', lambda v: f'{n(-v[2])} to {n(-v[1])}'
L, I = loss
G_ = lambda v: f'{n(v[1])} to {n(v[2])}'
f = {(c['model'], c['domain'], c['arm']): c for c in F['cells']}
P = {tuple(r[:4]): r[4:] for r in E['partial']}
fail = [(k, v) for *k, v in E['failures']]
wrong = sum(v for k, v in fail if k[2] != 'malformed')
used = sum(v for k, v in fail if k[2].startswith('corrected'))
after = sum(v for k, v in fail if k[1] == 'earlier' and k[2] != 'malformed')
step1 = sum(v for k, v in fail if k[1] == 'earlier' and k[2].endswith('step 1 wrong'))
facts = [c for c in A['cells'] if c['probe'] == 'fact']
right, asked = sum(c['fact_correct'] for c in facts), sum(c['n'] for c in facts)
core = [c for c in facts if c['arm'] in ('correct', 'low', 'high')]
assert wrong == used and sum(c['fact_correct'] for c in core) == sum(c['n'] for c in core)
K = {(k[0], k[1]): v for *k, v in E['copied_step1']}
dom = {(r['model'], r['domain'], r['arm']): r['correct'] for r in A['domains']}
ob = {(r['model'], r['arm']): r for r in A['obsolete']}
at = {m: v['mean'] for m, v in A['attraction'].items()}
a3 = lambda x: f'{x:.3f}'.replace('-0.000', '0.000').replace('-', '−')
prim, layout, rep, other, rest = C['primary'], FC['layout'], FC['replication'], FC['no_correction'], FC['remaining']
gr_shown = [sum(P[Gr, 'bsa', a, True][i] for a in ('clean', 'correct', 'earlier')) for i in (0, 1)]
gr_not = [sum(P[Gr, 'bsa', a, False][i] for a in ('clean', 'correct', 'earlier')) for i in (0, 1)]
get = lambda d, m, a: (P.get((m, d, a, True), [0, 0])[1], sum(P.get((m, d, a, t), [0, 0])[1] for t in (True, False)))
joint = A['joint']
X = json.loads((R / 'results/second_look.json').read_text())
XC = X['contrasts']
x = lambda s, m, a, k, d='threshold': sum(c[k] for c in X['cells'] if c['set'] == s and c['domain'] == d and c['arm'] in a and c['model'] in m)
ALLM, ER = [m for m, _ in M], ('low', 'high')
one = lambda m, k: x('main', [m], ER, k)
w, hid, sh, wsh = (x('main', ALLM, ER, k) for k in ('wrong', 'hidden', 'shown', 'wrong_shown'))
fu = {a: x('followup', ALLM, [a], 'wrong') for a in ('clean', 'compact', 'stepwise', 'other')}
assert x('main', ALLM, ['clean', 'correct'], 'wrong') == 0 == fu['stepwise'] and x('main', [Q], ER, 'hidden') == one(Q, 'wrong')
pb = X['pull'][f'bsa|{Gr}']
FO = X['formats']
pil = {(m, a): v for m, a, v, _ in X['pilot']}
CLAIMS = [
    f"and in {w} of 600 after one: {one(Gr, 'wrong')} of 200 for Granite, {one(Ge, 'wrong')} for Gemma and {one(Q, 'wrong')} for Qwen",
    f"In {hid} of the {w}, the final tier was still right", f"In {hid} of the {w} the final category was still right", f"missed {hid} of {w} wrong indices",
    f"wrong in {fu['clean']} of 300 clean answers, {fu['compact']} after a compact earlier calculation and none after a stepwise one", f"it was wrong in {fu['other']}.",
    f"{n(XC['step1_wrong']['average'][0])} points more common ({G_(XC['step1_wrong']['average'])})",
    f"({n(XC['step1_wrong_correction_only']['average'][0])} points, {G_(XC['step1_wrong_correction_only']['average'])})",
    f"it was {n(XC['step1_wrong_other_protocols']['average'][0])} points ({G_(XC['step1_wrong_other_protocols']['average'])})",
    f"wrong in {w - wsh} of {600 - sh} answers that omitted it and in {wsh} of {sh} that stated it",
    f"rose by {n(XC['numeric_error_up_to_10pct']['average'][0])} points ({G_(XC['numeric_error_up_to_10pct']['average'])}), and larger errors did not ({n(XC['numeric_error_over_10pct']['average'][0])}, {G_(XC['numeric_error_over_10pct']['average'])})",
    f"Granite chose too low a tier in {one(Gr, 'tier_low')} of its {one(Gr, 'tier_low') + one(Gr, 'tier_high')} wrong answers and Gemma too high a tier in {one(Ge, 'tier_high')} of {one(Ge, 'tier_low') + one(Ge, 'tier_high')}",
    f"attraction was {pb['mean'][0]:.3f} ({pb['mean'][1]:.3f} to {pb['mean'][2]:.3f}). In {pb['toward'] + pb['away']} cases", f"in {pb['toward']} of them it moved",
    f"by {n(FO['trial']['ok']['average'][0])} points in the first trial ({G_(FO['trial']['ok']['average'])}) and by {n(FO['repair']['ok']['average'][0])} in the repair ({G_(FO['repair']['ok']['average'])})",
    f"by {n(FO['trial']['correction_only']['average'][0])} and {n(FO['repair']['correction_only']['average'][0])} points",
    f"{L(FO['repair']['bad']['average'])} points fewer malformed answers ({I(FO['repair']['bad']['average'])})", f"lowered accuracy by {L(FO['gate']['ok']['average'])} points ({I(FO['gate']['ok']['average'])})",
    f"the average loss was {L(XC['accuracy_without_fluid']['average'])} points ({I(XC['accuracy_without_fluid']['average'])}) and Granite’s was {L(XC['accuracy_without_fluid']['models'][Gr])} ({I(XC['accuracy_without_fluid']['models'][Gr])})",
    f"was then {L(XC['accuracy_vs_irrelevant_correction']['average'])} points ({I(XC['accuracy_vs_irrelevant_correction']['average'])})",
    f"Qwen in {X['same_text'][Q]} of 600 cases, Gemma in {X['same_text'][Ge]} and Granite in {X['same_text'][Gr]}",
    f"wrong in {pil[Ge, 3]} answers for Gemma, {pil[Gr, 3]} for Granite and {pil[Q, 3]} for Qwen", f"it was wrong in {pil[Ge, 5]}, {pil[Gr, 5]} and {pil[Q, 5]}.", f"it was wrong in {pil[Ge, 6]}, {pil[Gr, 6]} and {pil[Q, 6]}.",

    f"accuracy fell by {L(prim['average'])} percentage points on average (95% CI {I(prim['average'])})",
    f"reduced accuracy by {L(prim['average'])} percentage points (95% CI {I(prim['average'])}",
    f"Granite lost {L(prim['models'][Gr])} points, Gemma {L(prim['models'][Ge])} and Qwen none",
    f"{right:,} of {asked:,}", f"all {sum(c['n'] for c in core):,} in the three core histories",
    f"all {wrong} readable wrong calculations", f"All {wrong} put the corrected value into step 1",
    f"In the {after} that followed an earlier calculation, step 1 was miscalculated in {step1}",
    f"({sum(K[m, 'shown'] for m, _ in M)} and {sum(K[m, 'not shown'] for m, _ in M)} of 3,600 answers)",
    f"({n(C['correction']['average'][0])} points, {G_(C['correction']['average'])})",
    f"cost {L(C['added']['average'])} points ({I(C['added']['average'])})",
    f"{cell[Gr, 'clean', 'calc']['calc_malformed']} of 600 ({cell[Gr, 'clean', 'calc']['calc_malformed'] / 6:.1f}%)",
    f"Granite fell from {dom[Gr, 'bsa', 'clean']} correct of 100 to {dom[Gr, 'bsa', 'low']} after either wrong value",
    f"Gemma fell from {dom[Ge, 'threshold', 'clean']} to {dom[Ge, 'threshold', 'low']} and {dom[Ge, 'threshold', 'high']}, and Granite from {dom[Gr, 'threshold', 'clean']} to {dom[Gr, 'threshold', 'low']} and {dom[Gr, 'threshold', 'high']}",
    f"Without body surface area the average loss was {L(S['without body surface area']['average'])} points ({I(S['without body surface area']['average'])})",
    f"Attraction was {a3(at[Q][0])} for Qwen ({a3(at[Q][1])} to {a3(at[Q][2])}), {a3(at[Ge][0])} for Gemma ({a3(at[Ge][1])} to {a3(at[Ge][2])}) and {a3(at[Gr][0])} for Granite ({a3(at[Gr][1])} to {a3(at[Gr][2])})",
    f"({ob[Gr, 'low']['hits']} of {ob[Gr, 'low']['n']} cases, against {ob[Gr, 'low']['clean_hits']} clean answers), but {ob[Gr, 'low']['hits'] - ob[Gr, 'low']['numeric_hits']} of these were categories",
    f"{sum(r['discordant'] for r in joint)} of {sum(r['n'] for r in joint):,} replies",
    "in all %d clean answers for the action tier and in %d of %d after" % (get('threshold', Ge, 'clean')[0], *get('threshold', Ge, 'earlier')),
    "in %d of %d clean answers for body surface area and in %d of %d afterwards" % (*get('bsa', Gr, 'clean'), *get('bsa', Gr, 'earlier')),
    f"correct in {gr_shown[0]} of {gr_shown[1]} body-surface-area answers that showed it and {gr_not[0]} of {gr_not[1]} that did not",
    f"accuracy was {min(cell[m, 'unchanged', 'calc']['calc_correct'] for m, _ in M) / 3:.1f}% to {max(cell[m, 'unchanged', 'calc']['calc_correct'] for m, _ in M) / 3:.1f}%",
    f"replicated, at {L(rep['average'])} points ({I(rep['average'])}",
    f"raised accuracy by {n(layout['average'][0])} points ({G_(layout['average'])}", f"raised later accuracy by {n(layout['average'][0])} points ({G_(layout['average'])})",
    f"{n(layout['models'][Gr][0])} points in Granite ({G_(layout['models'][Gr])}) and {n(layout['models'][Ge][0])} in Gemma ({G_(layout['models'][Ge])})",
    f"({n(layout['models'][Q][0])}, {G_(layout['models'][Q])})", f"rose by {FC['layout_partial']['average'][0]:.0f} points",
    f"still {L(rest['models'][Gr])} points below its clean accuracy ({I(rest['models'][Gr])})",
    f"only {f[Gr, 'bsa', 'stepwise']['correct']} of 100, against {f[Gr, 'bsa', 'clean']['correct']} when clean, and wrote the intermediate result in {f[Gr, 'bsa', 'stepwise']['partial']} answers instead of {f[Gr, 'bsa', 'clean']['partial']}",
    f"lowered average accuracy by {L(other['average'])} points ({I(other['average'])}, adjusted *P* = {other['holm']:.3f})",
    f"Granite lost {L(other['models'][Gr])} points and still", f"Qwen gave {f[Q, 'threshold', 'other']['wrong']} wrong answers of 100",
    f"of {L(S['text after a stray closing tag']['average'])} and {L(S['last number when the label is missing']['average'])} points",
]
assert f[Q, 'threshold', 'other']['wrong_with_corrected'] == 0
missing = [c for c in CLAIMS if c not in T]
print(len(CLAIMS) - len(missing), 'of', len(CLAIMS), 'statements match the saved results')
if missing:
    raise SystemExit('\n'.join(missing))
