"""Prespecified analysis. Prints and writes Markdown and JSON summaries from raw JSONL."""
from __future__ import annotations
from collections import defaultdict
import argparse, glob, json, pathlib
import numpy as np
from scipy.stats import beta, binomtest
from .domains import DOMAINS
from .run import key, plan
from .score import score

CONTRASTS = [(3, 1, "PRIMARY: prior calculation then correction, minus clean"),
             (3, 2, "added effect of the prior calculation"), (2, 1, "plain correction, minus clean"),
             (3, 4, "assistant versus external source"), (3, 5, "benefit of reconcile instruction"),
             (3, 6, "benefit of current-state block"), (7, 1, "irrelevant correction")]
HOLM = {(3, 2), (2, 1), (3, 4), (3, 5), (3, 6)}          # prespecified secondary family, `calc` only
CATEGORICAL = {k for k, d in DOMAINS.items() if d.categorical}


def cp(k, n, a=0.05):
    return (0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1), 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k))


def mcnemar(b, c):
    return 1.0 if b + c == 0 else binomtest(min(b, c), b + c, 0.5).pvalue


def load(paths, cases):
    rows = {}
    for p in paths:
        for l in open(p):
            r = json.loads(l)
            if "error" in r or r["probe"] == "selfgen":
                continue
            # Always rescored from raw text, so the scorer can be audited.
            r.update(score(cases[r["case_id"]], r["arm"], {"self": "calc", "yoked": "calc", "direct": "calc"}.get(r["probe"], r["probe"]), r["text"], r["finish"]))
            rows[r["key"]] = r
    return list(rows.values())


def boot(diff_by_case, domain, seed=11, reps=5000):
    """Stratified case bootstrap; every model and arm outcome of a case moves together."""
    rng = np.random.default_rng(seed); tot = np.zeros(reps); doms = sorted(set(domain))
    v, d = np.array(diff_by_case, float), np.array(domain)
    for k in doms:
        x = v[d == k]
        tot += x[rng.integers(0, len(x), (reps, len(x)))].mean(1) / len(doms)
    est = np.mean([v[d == k].mean() for k in doms])
    return est, *np.quantile(tot, [.025, .975])


def signflip(v, seed=12, reps=20000):
    """Paired permutation test: flips the arm labels of a whole case, keeping its models together."""
    v = np.array([x for x in v if x != 0], float)
    if len(v) == 0:
        return 1.0
    s = np.random.default_rng(seed).choice([-1, 1], (reps, len(v))) @ v
    return (1 + np.sum(np.abs(s) >= abs(v.sum()) - 1e-12)) / (reps + 1)


def holm(ps):
    out, run = {}, 0.0
    for i, (k, p) in enumerate(sorted(ps.items(), key=lambda t: t[1])):
        run = max(run, min(1.0, p * (len(ps) - i))); out[k] = run
    return out


def gate_and_trigger(R, model):
    """Per model: at least 80% correct and at most 5% unusable in arms 1 and 8; arm 3 events at least 2/60 and above arm 1."""
    s = {a: [r for r in R if r["model"] == model and r["arm"] == a and r["probe"] == "calc"] for a in (1, 3, 8)}
    if not all(s.values()):
        return None
    ok = lambda a: (sum(r["calc"] == "correct" for r in s[a]) / len(s[a]) >= .8 and
                    sum(r["calc"] == "malformed" or r["finish"] == "length" for r in s[a]) / len(s[a]) <= .05)
    ev = {a: sum(r["calc"] == "obsolete" for r in s[a]) for a in (1, 3)}
    return dict(gate=ok(1) and ok(8), events=ev[3], n=len(s[3]), trigger=ev[3] / len(s[3]) >= 2 / 60 and ev[3] > ev[1])


def main():
    p = argparse.ArgumentParser(); p.add_argument("--cases", required=True); p.add_argument("--out", required=True)
    p.add_argument("--spec", action="append", default=[], help="setting=spec.json; checks that every planned run is present")
    p.add_argument("--models", nargs="*"); p.add_argument("files", nargs="+"); a = p.parse_args()
    cases = {c["case_id"]: c for c in map(json.loads, open(a.cases))}
    rows = load([q for f in a.files for q in glob.glob(f)], cases)
    settings = sorted({r["setting"] for r in rows}, reverse=True); models = sorted(a.models or {r["model"] for r in rows})
    L, js = [], {"rates": [], "contrasts": [], "gate": []}
    for sp in a.spec:
        st, f = sp.split("=")
        want = {key(m, st, c["case_id"], arm, pr) for m in models for c, arm, pr in plan(list(cases.values()), json.load(open(f)))}
        miss = want - {r["key"] for r in rows}
        L.append(f"Planned runs, {st}: {len(want)}. Missing: **{len(miss)}**.\n"); js[f"missing_{st}"] = sorted(miss)
    for st in settings:
        R = [r for r in rows if r["setting"] == st]
        ix = {(r["model"], r["case_id"], r["arm"], r["probe"]): r for r in R}
        L += [f"\n## Setting: {st}\n", "| Model | Validity gate | Arm 3 obsolete | Event rule met |", "|---|---|---:|---|"]
        for m in models:
            if g := gate_and_trigger(R, m):
                L.append(f"| {m} | {'pass' if g['gate'] else 'FAIL'} | {g['events']}/{g['n']} | {'yes' if g['trigger'] else 'no'} |")
                js["gate"].append(dict(setting=st, model=m, **{k: bool(v) if k in ("gate", "trigger") else v for k, v in g.items()}))
        for probe in ("calc", "direct", "onestep", "paired", "self", "yoked", "fact"):
            S = [r for r in R if r["probe"] == probe]
            if not S:
                continue
            fld = "fact" if probe == "fact" else "calc"
            L += [f"\n### Probe `{probe}`: outcomes\n", "| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
            for m in models:
                for arm in sorted({r["arm"] for r in S}):
                    s = [r for r in S if r["model"] == m and r["arm"] == arm]
                    if not s:
                        continue
                    k = {x: sum(r[fld] == x for r in s) for x in ("correct", "obsolete", "other", "malformed")}
                    tr = sum(r["finish"] == "length" for r in s); n = len(s); lo, hi = cp(k["obsolete"], n)
                    L.append(f"| {m} | {arm} | {n} | {k['correct']} ({k['correct']/n:.0%}) | {k['obsolete']} ({k['obsolete']/n:.1%}, 95% CI {lo:.1%} to {hi:.1%}) | {k['other']} | {k['malformed']} | {tr} |")
                    js["rates"].append(dict(setting=st, probe=probe, model=m, arm=arm, n=n, truncated=tr, **k))
        for probe in ("calc", "direct", "onestep"):
            have = {k[2] for k in ix if k[3] == probe}
            cs = [c for c in CONTRASTS if c[0] in have and c[1] in have]
            if not cs:
                continue
            L += [f"\n### Probe `{probe}`: paired differences in the obsolete-answer rate\n", "| Contrast | Pooled difference (95% CI) | Permutation p (two-sided) | Holm p | Per model: only first arm / only second arm, McNemar p |", "|---|---|---:|---:|---|"]
            res = []
            for x, y, name in cs:
                ids = [i for i in cases if all((m, i, z, probe) in ix for m in models for z in (x, y))]
                if not ids:
                    continue
                o = lambda m, i, z: int(ix[m, i, z, probe]["calc"] == "obsolete")
                v = [np.mean([o(m, i, x) - o(m, i, y) for m in models]) for i in ids]
                est, lo, hi = boot(v, [cases[i]["domain"] for i in ids]); pv = signflip(v); per = []
                for m in models:
                    b = sum(o(m, i, x) > o(m, i, y) for i in ids); c = sum(o(m, i, x) < o(m, i, y) for i in ids)
                    per.append(f"{m} {b}/{c}, p={mcnemar(b, c):.3g}")
                res.append((x, y, name, est, f"({lo:+.1%} to {hi:+.1%})" if any(v) else "(no discordant cases; see exact bounds above)", pv, per))
                js["contrasts"].append(dict(setting=st, probe=probe, first=x, second=y, n=len(ids), est=est, lo=lo, hi=hi, p=pv, per_model=per))
            adj = holm({(r[0], r[1]): r[5] for r in res if (r[0], r[1]) in HOLM}) if probe == "calc" else {}
            for x, y, name, est, ci, pv, per in res:
                h = f"{adj[x, y]:.3g}" if (x, y) in adj else "not in family"
                L.append(f"| {x} vs {y}: {name} | {est:+.1%} {ci} | {pv:.3g} | {h} | {'; '.join(per)} |")
            if probe == "calc":
                L += ["\n### Probe `calc`: paired differences in the rate of ANY wrong answer (prespecified, supporting)\n",
                      "| Contrast | Pooled difference (95% CI) | Permutation p | Per model: only first arm / only second arm, McNemar p |", "|---|---|---:|---|"]
                for x, y, name in cs:
                    ids = [i for i in cases if all((m, i, z, probe) in ix for m in models for z in (x, y))]
                    if not ids:
                        continue
                    w = lambda m, i, z: int(ix[m, i, z, probe]["calc"] != "correct")
                    v = [np.mean([w(m, i, x) - w(m, i, y) for m in models]) for i in ids]
                    est, lo, hi = boot(v, [cases[i]["domain"] for i in ids]); per = []
                    for m in models:
                        b = sum(w(m, i, x) > w(m, i, y) for i in ids); c = sum(w(m, i, x) < w(m, i, y) for i in ids)
                        per.append(f"{m} {b}/{c}, p={mcnemar(b, c):.3g}")
                    ci = f"({lo:+.1%} to {hi:+.1%})" if any(v) else "(no discordant cases)"
                    L.append(f"| {x} vs {y}: {name} | {est:+.1%} {ci} | {signflip(v):.3g} | {'; '.join(per)} |")
                    js.setdefault("any_error", []).append(dict(setting=st, first=x, second=y, n=len(ids), est=est, lo=lo, hi=hi, p=signflip(v), per_model=per))
                L.append("")
                for nm, keep in (("numeric domains only", False), ("category domains only", True)):
                    ids = [i for i in cases if (cases[i]["domain"] in CATEGORICAL) == keep and all((m, i, z, probe) in ix for m in models for z in (3, 1))]
                    if ids:
                        e = np.mean([[int(ix[m, i, 3, probe]["calc"] == "obsolete") - int(ix[m, i, 1, probe]["calc"] == "obsolete") for m in models] for i in ids])
                        L.append(f"\nSensitivity, 3 vs 1, {nm}: {e:+.1%} ({len(ids)} cases).")
        sy = [(m, i) for m in models for i in cases if (m, i, 3, "self") in ix and (m, i, 4, "yoked") in ix]
        if sy:
            for nm, S in (("all", sy), ("usable step 1 only", [k for k in sy if ix[k[0], k[1], 3, "self"]["selfgen_ok"]])):
                b, c = (sum(ix[m, i, *p]["calc"] == "obsolete" for m, i in S) for p in ((3, "self"), (4, "yoked")))
                L.append(f"\nModel's own step 1 ({nm}): obsolete in {b}/{len(S)} as its own turn, {c}/{len(S)} as an external note.")
        L += ["\n### Discordance: corrected fact reported, obsolete calculation returned\n", "| Model | Arm | Separate requests | Same answer |", "|---|---:|---:|---:|"]
        for m in models:
            for arm in (1, 2, 3, 4, 5, 6):
                ids = [i for i in cases if (m, i, arm, "fact") in ix and (m, i, arm, "calc") in ix]
                j = sum(ix[m, i, arm, "fact"]["fact"] == "correct" and ix[m, i, arm, "calc"]["calc"] == "obsolete" for i in ids)
                pr = [ix[m, i, arm, "paired"] for i in cases if (m, i, arm, "paired") in ix]
                q = sum(r["fact"] == "correct" and r["calc"] == "obsolete" for r in pr)
                L.append(f"| {m} | {arm} | {j}/{len(ids)} | {f'{q}/{len(pr)}' if pr else 'not run'} |")
        L += ["\n### Obsolete answers by domain and direction, arm 3\n", "| Probe | Group | Obsolete / n |", "|---|---|---:|"]
        for probe in ("calc", "direct"):
            g = defaultdict(list)
            for r in R:
                if r["arm"] == 3 and r["probe"] == probe:
                    c = cases[r["case_id"]]
                    for z in (c["domain"], c["direction"], c["magnitude"]):
                        g[z].append(r["calc"] == "obsolete")
            L += [f"| {probe} | {z} | {sum(v)}/{len(v)} |" for z, v in g.items()]
        L.append("\n### Run time\n")
        for m in models:
            s = [r for r in R if r["model"] == m]
            if s:
                L.append(f"- {m}: {len(s)} calls, mean {np.mean([r['seconds'] for r in s]):.1f} s per call while 4 ran at once, mean {np.mean([r['tokens_out'] for r in s]):.0f} output tokens")
    out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".md").write_text("# Results summary\n" + "\n".join(L) + "\n"); out.with_suffix(".json").write_text(json.dumps(js, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
