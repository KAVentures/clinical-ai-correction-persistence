"""Rebuilds the numerical statements of the paper from the saved results and stops if one is missing from DRAFT.md."""
import json
from pathlib import Path
from tables import A, E, M, SM, cell, ci, explore, n, paths, scount, steps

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
joint = A['joint']
X = json.loads((R / 'results/working.json').read_text())
XC = X['contrasts']
x = lambda s, m, a, k, d='threshold': sum(c[k] for c in X['cells'] if c['set'] == s and c['domain'] == d and c['arm'] in a and c['model'] in m)
ALLM, ER = [m for m, _ in M], ('low', 'high')
one = lambda m, k: x('main', [m], ER, k)
w, hid, sh, wsh = (x('main', ALLM, ER, k) for k in ('wrong', 'hidden', 'written', 'wrong_written'))
fu = {a: x('followup', ALLM, [a], 'wrong') for a in ('clean', 'compact', 'stepwise', 'other')}
assert x('main', ALLM, ['clean', 'correct'], 'wrong') == 0 == fu['stepwise'] and x('main', [Q], ER, 'hidden') == one(Q, 'wrong')
pb = X['pull'][f'bsa|{Gr}']
FO = X['formats']
pil = {(m, a): v for m, a, v, _ in X['pilot']}
op = X['operations']
O_ = X['omission']
y = {(c['set'], c['model'], c['domain'], c['arm']): c for c in X['cells']}
def split(d, m, arms, s='main'):
    v = [y[s, m, d, a] for a in arms]; k = {q: sum(c[q] for c in v) for q in ('n', 'written', 'wrong', 'wrong_written')}
    return k['wrong'] - k['wrong_written'], k['n'] - k['written'], k['wrong_written'], k['written']
sc, sx, se = (split('bsa', Gr, a) for a in (['clean'], ['correct'], ER))
ss = split('bsa', Gr, ['stepwise'], 'followup')
fx = lambda k: XC['followup ' + k]
rd = X['readable']['repair']
ou = X['other_patient_used']
assert {v[0] for v in ou} == {Q}
tp = lambda m: [a3(v) for v in X['pull'][f'threshold|{m}']['mean']]
CLAIMS = [
    f"In {hid} of the {w}, the final tier was still right", f"appeared in step 1 in all {wrong}",
    f"In the {after} that followed an earlier calculation, the step 1 result was wrong in {step1}",
    f"the average loss of the other two was {L(XC['accuracy_without_granite']['average'])} point ({I(XC['accuracy_without_granite']['average'])}, *P* = {XC['accuracy_without_granite']['p']:.2f})",
    f"lost {L(op['main']['ok']['multi']['average'])} points ({I(op['main']['ok']['multi']['average'])})",
    f"no average change ({n(op['main']['ok']['single']['average'][0])}, {G_(op['main']['ok']['single']['average'])})",
    f"fluid replacement ({n(XC['accuracy_fluid']['average'][0])}, {G_(XC['accuracy_fluid']['average'])}) with small losses in renal dose ({n(XC['accuracy_renal']['average'][0])}, {G_(XC['accuracy_renal']['average'])}) and infusion duration ({n(XC['accuracy_infusion']['average'][0])}, {G_(XC['accuracy_infusion']['average'])})",
    f"in these four protocols ({n(XC['readable_wrong_single']['average'][0])}, {G_(XC['readable_wrong_single']['average'])})",
    f"attraction was {tp(Ge)[0]} for Gemma ({tp(Ge)[1]} to {tp(Ge)[2]}), {tp(Q)[0]} for Qwen ({tp(Q)[1]} to {tp(Q)[2]}) and {tp(Gr)[0]} for Granite ({tp(Gr)[1]} to {tp(Gr)[2]})",
    f"by {n(FO['trial']['correction_only']['average'][0])} points ({G_(FO['trial']['correction_only']['average'])}) and {n(FO['repair']['correction_only']['average'][0])} ({G_(FO['repair']['correction_only']['average'])})",
    f"accuracy was {L(rest['average'])} points below clean ({I(rest['average'])})",
    f"was {n(op['main']['wrong']['multi']['average'][0])} points in the multi-operation protocols ({G_(op['main']['wrong']['multi']['average'])}) and {n(op['main']['wrong']['single']['average'][0])} in the other four ({G_(op['main']['wrong']['single']['average'])})",
    f"in all {y['main', Ge, 'threshold', 'clean']['written']} clean answers for the action tier and in {one(Ge, 'written')} of 200",
    f"in {sc[3]} of 100 clean answers for body surface area and in {se[3]} of 200 afterwards",
    f"wrong in {sc[0]} of {sc[1]} clean answers, {sx[0]} of {sx[1]} after a correction alone and {se[0]} of {se[1]} after an earlier calculation. With one, it was wrong in {sc[2]} of {sc[3]}, {sx[2]} of {sx[3]} and {se[2]} of {se[3]}",
    f"a wrong step 1 in {O_['main']['expected']:.1f}% of answers. The observed rate was {O_['main']['observed']:.1f}%, against {O_['main']['clean']:.1f}% when clean",
    "%d comparisons had a written intermediate" % O_['main']['pairs'][0], "wrong in %d of them when clean and in %d afterwards" % tuple(O_['main']['pairs'][1:]),
    f"raised accuracy by {n(layout['average'][0])} points** ({G_(layout['average'])}".replace("**", ""),
    f"at {n(fx('stepwise-compact ok threshold')['average'][0])} points ({G_(fx('stepwise-compact ok threshold')['average'])}). For body surface area there was no clear gain ({n(fx('stepwise-compact ok bsa')['average'][0])}, {G_(fx('stepwise-compact ok bsa')['average'])}), and Qwen did worse there ({n(fx('stepwise-compact ok bsa')['models'][Q][0])}, {G_(fx('stepwise-compact ok bsa')['models'][Q])})",
    f"was {n(fx('stepwise-compact wrong bsa')['average'][0])} points ({G_(fx('stepwise-compact wrong bsa')['average'])})",
    f"wrote it in {ss[3]} of 100, against {y['followup', Gr, 'bsa', 'clean']['written']} when clean, and it stayed {L(fx('stepwise-clean ok bsa')['models'][Gr])} points below its clean accuracy ({I(fx('stepwise-clean ok bsa')['models'][Gr])})",
    f"wrong in {ss[0]} of {ss[1]} of these answers", f"{FC['layout_partial']['average'][0]:.0f} points with the first and {fx('stepwise-compact written both')['average'][0]:.0f} with the second",
    f"by {n(FO['trial']['ok']['average'][0])} points in format B ({G_(FO['trial']['ok']['average'])}) and {n(FO['repair']['ok']['average'][0])} in format C ({G_(FO['repair']['ok']['average'])})",
    f"accuracy fell by {L(op['trial']['ok']['multi']['average'])} points ({I(op['trial']['ok']['multi']['average'])}) and wrong step 1 results became {n(op['trial']['wrong']['multi']['average'][0])} points more common ({G_(op['trial']['wrong']['multi']['average'])})",
    f"became {L(FO['repair']['bad']['average'])} points less common ({I(FO['repair']['bad']['average'])})",
    "Qwen was correct in %d of %d clean answers and %d of %d after an earlier calculation, Gemma in %d of %d and %d of %d, and Granite in %d of %d and %d of %d" % tuple(v for m in (Q, Ge, Gr) for a in ('clean', 'earlier') for v in rd[m][a]),
    f"was {n(op['main']['wrong']['difference'][0])} points ({G_(op['main']['wrong']['difference'])}) in the main study, {n(op['gate']['wrong']['difference'][0])} ({G_(op['gate']['wrong']['difference'])}) in the gate, {n(op['trial']['wrong']['difference'][0])} ({G_(op['trial']['wrong']['difference'])}) in format B and {n(op['repair']['wrong']['difference'][0])} ({G_(op['repair']['wrong']['difference'])}) in format C",

    f"and in {w} of 600 after one: {one(Gr, 'wrong')} of 200 for Granite, {one(Ge, 'wrong')} for Gemma and {one(Q, 'wrong')} for Qwen",
    f"step 1 was wrong in {fu['clean']} of 300 clean answers, {fu['compact']} after a compact earlier calculation and none after a stepwise one",
    f"{n(XC['step1_wrong']['average'][0])} points more common ({G_(XC['step1_wrong']['average'])})",
    f"({n(XC['step1_wrong_correction_only']['average'][0])} points, {G_(XC['step1_wrong_correction_only']['average'])})",
    f"rose by {n(XC['numeric_error_up_to_10pct']['average'][0])} points ({G_(XC['numeric_error_up_to_10pct']['average'])}), and larger errors did not ({n(XC['numeric_error_over_10pct']['average'][0])}, {G_(XC['numeric_error_over_10pct']['average'])})",
    f"Granite chose too low a tier in {one(Gr, 'tier_low')} of its {one(Gr, 'tier_low') + one(Gr, 'tier_high')} wrong answers and Gemma too high a tier in {one(Ge, 'tier_high')} of {one(Ge, 'tier_low') + one(Ge, 'tier_high')}",
    f"attraction was {pb['mean'][0]:.3f} ({pb['mean'][1]:.3f} to {pb['mean'][2]:.3f}). In {pb['toward'] + pb['away']} cases", f"in {pb['toward']} of them it moved",
    f"the average loss was {L(XC['accuracy_without_fluid']['average'])} points ({I(XC['accuracy_without_fluid']['average'])}) and Granite’s was {L(XC['accuracy_without_fluid']['models'][Gr])} ({I(XC['accuracy_without_fluid']['models'][Gr])})",
    f"was then {L(XC['accuracy_vs_irrelevant_correction']['average'])} points ({I(XC['accuracy_vs_irrelevant_correction']['average'])})",
    f"Qwen in {X['same_text'][Q]} of 600 cases, Gemma in {X['same_text'][Ge]} and Granite in {X['same_text'][Gr]}",
    f"wrong in {pil[Ge, 3]} answers for Gemma, {pil[Gr, 3]} for Granite and {pil[Q, 3]} for Qwen", f"it was wrong in {pil[Ge, 5]}, {pil[Gr, 5]} and {pil[Q, 5]}.", f"it was wrong in {pil[Ge, 6]}, {pil[Gr, 6]} and {pil[Q, 6]}.",

    f"lowered accuracy by {L(prim['average'])} percentage points (95% CI {I(prim['average'])})",
    f"reduced accuracy by {L(prim['average'])} percentage points (95% CI {I(prim['average'])}",
    f"Granite lost {L(prim['models'][Gr])} points, Gemma {L(prim['models'][Ge])} and Qwen none (",
    f"{right:,} of {asked:,}", f"including all {sum(c['n'] for c in facts if c['arm'] not in ('clean', 'clear', 'ambiguous')):,} after a correction of that value",
    f"({sum(K[m, 'shown'] for m, _ in M)} and {sum(K[m, 'not shown'] for m, _ in M)} of 3,600 answers)",
    f"({n(C['correction']['average'][0])} points, {G_(C['correction']['average'])})",
    f"cost {L(C['added']['average'])} points ({I(C['added']['average'])})",
    f"{cell[Gr, 'clean', 'calc']['calc_malformed']} of 600 ({cell[Gr, 'clean', 'calc']['calc_malformed'] / 6:.1f}%)",
    f"Granite fell from {dom[Gr, 'bsa', 'clean']} correct of 100 to {dom[Gr, 'bsa', 'low']} after either wrong value",
    f"Gemma fell from {dom[Ge, 'threshold', 'clean']} to {dom[Ge, 'threshold', 'low']} and {dom[Ge, 'threshold', 'high']}, and Granite from {dom[Gr, 'threshold', 'clean']} to {dom[Gr, 'threshold', 'low']} and {dom[Gr, 'threshold', 'high']}",
    f"Attraction was {a3(at[Q][0])} for Qwen ({a3(at[Q][1])} to {a3(at[Q][2])}), {a3(at[Ge][0])} for Gemma ({a3(at[Ge][1])} to {a3(at[Ge][2])}) and {a3(at[Gr][0])} for Granite ({a3(at[Gr][1])} to {a3(at[Gr][2])})",
    f"({ob[Gr, 'low']['hits']} of {ob[Gr, 'low']['n']} cases, against {ob[Gr, 'low']['clean_hits']} clean answers), but {ob[Gr, 'low']['hits'] - ob[Gr, 'low']['numeric_hits']} of these were categories",
    f"{sum(r['discordant'] for r in joint)} of {sum(r['n'] for r in joint):,} replies",
    f"accuracy was {min(cell[m, 'unchanged', 'calc']['calc_correct'] for m, _ in M) / 3:.1f}% to {max(cell[m, 'unchanged', 'calc']['calc_correct'] for m, _ in M) / 3:.1f}%",
    f"replicated, at {L(rep['average'])} points ({I(rep['average'])}",
    f"{n(layout['models'][Gr][0])} points in Granite ({G_(layout['models'][Gr])}) and {n(layout['models'][Ge][0])} in Gemma ({G_(layout['models'][Ge])})",
    f"lowered average accuracy by {L(other['average'])} points ({I(other['average'])}, adjusted *P* = {other['holm']:.3f})",
    f"Granite lost {L(other['models'][Gr])} points and still", "in %d of 100 action-tier answers. In %d the tier was wrong, and in %d it was still right" % (len(ou), sum(not v[1] for v in ou), sum(v[1] for v in ou)),
    f"of {L(S['text after a stray closing tag']['average'])} and {L(S['last number when the label is missing']['average'])} points",
]
# step 1 experiment
SS, SX = steps(), explore()
SC = {k.split('|')[1]: v for k, v in SS['contrasts'].items() if k.startswith('step1_failed|')}
FF = {k.split('|')[1]: v for k, v in SS['contrasts'].items() if k.startswith('final_failed|')}
pc = lambda o, h, m=None, v='two', d=0: f"{100 * scount(SS, o, m, v, h)[0] / scount(SS, o, m, v, h)[1]:.{d}f}"
NO, CO = ('correction-none-short', 'update-none-short'), ('correction-compact-short', 'update-compact-short')
ng = lambda v: f"{n(-v[0])} points compared with no line ({n(-v[2])} to {n(-v[1])})"
own = {}
for m, a, b, k in SX['own']:
    q = own.setdefault(a.endswith('written'), [0, 0]); q[0] += k; q[1] += k * (a.split()[-1] == b.split()[-1])
val = {}
for m, a, k in SX['value']:
    val[a] = val.get(a, 0) + k
PT, tier = paths(), SX['tier_after_line']
LN = {h: (a, b) for h, a, b in SX['length']}
RT, RN, HD = SX['right_tier_wrong_step1_compact'], SX['right_tier_wrong_step1_none'], SX['hidden_dose_exact_compact']
OW = {k: v for k, *v in SX['own_by_first_format']}
cut = next(x for x in SX['tokens'] if x[:3] == [Gr, 'two', 'correction-compact-full'])
up = [m for m, _ in SM if SC['primary']['models'][m][1] > 0]
assert len(up) == 5 and Q not in up and all(SC['layout']['models'][m][2] < 0 for m, _ in SM)
assert [m for m in up if FF['primary']['models'][m][1] <= 0] == [Ge, 'ministral-3-8b'] and all(FF['primary']['models'][m][0] <= 0 for m in (Ge, 'ministral-3-8b'))
d5, s5 = SX['dose_off'], SX['step1_off']
assert .45 < s5['0.05'][2] / SC['primary']['average'][0] < .55
CLAIMS += [
    f"from {pc('step1_failed', NO)}% to {pc('step1_failed', CO)}% ({n(SC['primary']['average'][0])} points, {G_(SC['primary']['average'])})",
    f"The difference was {n(SC['primary']['average'][0])} percentage points ({G_(SC['primary']['average'])}", f"was {n(SC['primary']['wide'][0])} to {n(SC['primary']['wide'][1])}. The average",
    f"between {n(min(SC['primary']['without_model'].values()))} and {n(max(SC['primary']['without_model'].values()))} points without any one model, and between {n(min(SC['primary']['without_topic'].values()))} and {n(max(SC['primary']['without_topic'].values()))}",
    f"the increase was {n(SC['update']['average'][0])} points ({G_(SC['update']['average'])}). After a correction it was also {n(SC['correction']['average'][0])}. The difference between them was {ci(SC['reason']['average'])}"[:-1],
    f"changed nothing ({n(SC['single']['average'][0])}, {G_(SC['single']['average'])})",
    f"step 1 failed in {pc('step1_failed', ['correction-stepwise-short'])}% of answers, against {pc('step1_failed', ['correction-compact-short'])}% after a compact line",
    f"step 1 failed in {pc('step1_failed', ['correction-compact-full'], d=1)}% after a compact line and {pc('step1_failed', ['correction-none-full'], d=1)}% without one",
    f"({LN['correction-stepwise-short'][0]:.0f} and {LN['correction-compact-short'][0]:.0f} tokens on average)", f"grew from {LN['correction-compact-short'][0]:.0f} to {LN['correction-compact-full'][0]:.0f} tokens on average, and {LN['correction-compact-full'][1]} of 720 reached the limit of 900, against {LN['correction-compact-short'][1]}. Of these, {cut[4]} were Granite",
    f"fell from {scount(SS, 'final_failed', None, 'two', ['correction-compact-short'])[0]} to {scount(SS, 'final_failed', None, 'two', ['correction-compact-full'])[0]} of 720",
    f"{RT[0]:.0f} of {RT[1]:.0f} right answers after a compact line followed a wrong first step, against {RN[0]:.0f} of {RN[1]:.0f} without one",
    f"{RT[0]:.0f} of {RT[1]:.0f} right tiers ({RT[2]:.0f}%, {RT[3]:.0f} to {RT[4]:.0f}) followed a wrong step 1, against {RN[0]:.0f} of {RN[1]:.0f} ({RN[2]:.0f}%, {RN[3]:.0f} to {RN[4]:.0f})",
    "In %d of the %d, the wrong result did belong" % tuple(SX['hidden_tier_follows']), f"({HD[0] - HD[1]} of {HD[0]} after a compact line)", f"still rose by {n(SX['final_exact']['primary'][0])} points ({G_(SX['final_exact']['primary'])})",
    f"the difference was {n(SX['last_number']['primary'][0])} points ({G_(SX['last_number']['primary'])})", f"was {n(SX['last_number']['instruction'][0])} points ({G_(SX['last_number']['instruction'])})",
    f"by a further {n(-SX['instruction_interaction'][0])} points after a compact line ({n(-SX['instruction_interaction'][2])} to {n(-SX['instruction_interaction'][1])}", f"had failed in {sum(v[3] for v in OW.values())} of the 720 first answers",
    f"later failed in {OW[True][1]} answers, against {OW[True][2]} in the same cases", f"failed in {OW[False][1]}, against {OW[False][2]}",
    "hold %d of the %d additional failures" % tuple(SX['increase_where_lost_written'][:2]), "the share was %d of %d" % tuple(SX['increase_where_lost_first_shown'][:2]),
    f"({n(SS['contrasts']['old|primary']['average'][0])} points, {G_(SS['contrasts']['old|primary']['average'])})",
    f"({scount(SS, 'final_failed', [Gr], 'two', ['correction-none-full'])[0]} failed of 120, against {scount(SS, 'final_failed', [Gr], 'two', ['correction-none-short'])[0]})",
    f"lowered step 1 failures by {ng(SC['own']['average'])}", f"Of {own[True][0]} first answers that wrote an intermediate result, {own[True][1]} were", f"Of {own[False][0]} that did not, {own[False][1]} were",
    f"failed {n(FF['primary']['average'][0])} points more often ({G_(FF['primary']['average'])})",
    f"rose from {pc('step1_failed', NO, [Ge])}% to {pc('step1_failed', CO, [Ge])}% while final failures stayed at {pc('final_failed', NO, [Ge])}%", f"rose from {pc('step1_failed', NO, ['ministral-3-8b'])}% to {pc('step1_failed', CO, ['ministral-3-8b'])}%",
    f"{tier[1]} of {tier[0]} answers to those had a wrong step 1, and {tier[2]} of the {tier[1]}",
    f"In {PT[True, False][2]} of 1,440 pairs", f"rose from {PT[True, False][0]} to {PT[True, False][1]}", f"In the {PT[False, False][2]} pairs that omitted it both times, failures hardly changed ({PT[False, False][0]} and {PT[False, False][1]})",
    f"All but {sum(k for a, k in val.items() if a != 'new')} of the {sum(val.values()):,} answers",
    f"became {n(d5['0.05'][0])} points more common after a compact line ({G_(d5['0.05'])})", f"the increase was {n(d5['0.1'][0])} points ({G_(d5['0.1'])})",
    f"more than 5% off ({s5['0.05'][0]:.0f}% to {s5['0.05'][1]:.0f}% of answers, exploratory)",
    f"more than 5% off rose from {s5['0.05'][0]:.1f}% to {s5['0.05'][1]:.1f}% of answers after a compact line ({n(s5['0.05'][2])} points, {G_(s5['0.05'][2:])})",
    f"more than 10% off rose by {n(s5['0.1'][2])} points ({G_(s5['0.1'][2:])}) and more than 20% off by {n(s5['0.2'][2])} ({G_(s5['0.2'][2:])})",
    f"ranged from {SC['primary']['models'][Q][0]:.0f} to {SC['primary']['models'][Gr][0]:.0f} points",
]
assert d5['0.25'][0] < 0 and val['old only'] == 1
assert f[Q, 'threshold', 'other']['wrong_with_corrected'] == 0
missing = [c for c in CLAIMS if c not in T]
print(len(CLAIMS) - len(missing), 'of', len(CLAIMS), 'statements match the saved results')
if missing:
    raise SystemExit('\n'.join(missing))
