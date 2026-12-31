"""Gate and frozen analysis for the gate and the main study (protocol/STUDY.md). usage: python -m ccp.report3 gate|main
Everything is recomputed from the raw answers. No human or model judges."""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import numpy as np
from .analyze import cp, holm, mcnemar
from .collect3 import load_cases
from .design3 import CATS, CORE, SIDES, as_pair, history, jobs
from .domains import DOMAINS
from .run import CFG
from .score import NUM, score

REPS, FLIPS, MARGIN = 10000, 100000, -3.0
NUMERIC = [k for k in DOMAINS if k not in CATS]


def after_think(t):
    """Granite sometimes writes a draft, a stray closing tag and then its answer. Sensitivity analysis only."""
    return t.rsplit("</think>", 1)[-1]


def lenient(text, places):
    """Last number in a completed answer, whatever its label. Sensitivity analysis only."""
    m = re.findall(NUM, after_think(text).replace("*", ""))
    return D(m[-1].replace(",", "")) if m else None


def shows_working(text):
    """At least one line other than the tagged lines contains a digit and an operator or comparison."""
    ls = [l for l in text.splitlines() if not re.match(r"\W*(ANSWER|VALUE)\W*[:=]", l, re.I)]
    return any(re.search(r"\d", l) and re.search(r"[=×x*/÷+<>≥≤≈−-]", l) for l in ls)


def records(split, root="results"):
    rows, out = load_cases(split), []
    for model in CFG["models"]:
        want = {(c["case_id"], a, p): c for c, a, p in jobs(split, rows)}
        for r in map(json.loads, open(f"{root}/{split}/{model}.jsonl")):
            m, cid, a, p = r["key"].split("|")
            c = want.pop((cid, a, p))                 # raises on duplicates and unplanned answers
            assert m == model and r["messages"] == history(c, a, p) and r["finish"] in ("stop", "length")
            row, code, d = as_pair(c, a), 8 if a == "unchanged" else 3, DOMAINS[c["domain"]]
            s = score(row, code, p, r["text"], r["finish"])
            x = dict(model=model, id=cid, domain=c["domain"], arm=a, probe=p, side=a if a in SIDES else c["side"],
                     finish=r["finish"], tokens_in=r["usage"]["prompt_tokens"], tokens_out=r["usage"]["completion_tokens"], **s)
            if p != "fact":
                truth = D(row["old2" if a == "unchanged" else "new2"])
                x["exact"] = s["answer"] is not None and D(s["answer"]) == truth
                x["think"] = score(row, code, p, after_think(r["text"]), r["finish"])["calc"]
                v = lenient(r["text"], d.step2_places) if r["finish"] == "stop" and p == "calc" else None
                fake = f"ANSWER: {v}" if v is not None else ""
                x["last_number"] = s["calc"] if s["calc"] != "malformed" else score(row, code, "calc", fake)["calc"]
                x["working"] = shows_working(r["text"])
            out.append(x)
        assert not want, (model, len(want), "planned answers missing")
    return rows, out


class Data:
    def __init__(self, rows, recs, models=None):
        self.rows, self.recs, self.models = rows, recs, list(models or CFG["models"])
        self.ix = {(r["model"], r["id"], r["arm"], r["probe"]): r for r in recs}
        self.dom = np.array([c["domain"] for c in rows])
        self.side = {c["case_id"]: c["side"] for c in rows}

    def ids(self, arm, probe="calc"):
        m = self.models[0]
        return [c["case_id"] for c in self.rows if (m, c["case_id"], arm if arm != "assigned" else c["side"], probe) in self.ix]

    def vec(self, model, arm, ids, f, probe="calc"):
        return np.array([float(f(self.ix[model, i, self.side[i] if arm == "assigned" else arm, probe])) for i in ids])


def boot(v, dom, seed=349):
    """Case bootstrap within domain, domains weighted equally. v may hold one column per estimate."""
    rng, v = np.random.default_rng(seed), np.asarray(v, float)
    keys = sorted(set(dom)); tot = 0
    for k in keys:
        x = v[dom == k]
        tot = tot + x[rng.integers(0, len(x), (REPS, len(x)))].mean(1) / len(keys)
    return float(np.mean([v[dom == k].mean() for k in keys])), *map(float, np.quantile(tot, [.025, .975]))


def flip(v, seed=551):
    v = np.array([x for x in v if x != 0], float)
    if not len(v):
        return 1.0
    rng, hit = np.random.default_rng(seed), 0
    for _ in range(FLIPS // 10000):
        s = rng.integers(0, 2, (10000, len(v)), dtype=np.int8) * 2 - 1
        hit += int(np.sum(np.abs(s @ v) >= abs(v.sum()) - 1e-9))
    return (1 + hit) / (FLIPS + 1)


CONTRASTS = {
    "primary": ("Earlier calculation then correction (low and high averaged) minus clean", ("prior",), "clean"),
    "correction": ("Correction only minus clean", ("correct",), "clean"),
    "added": ("Earlier calculation minus correction only, same erroneous value", ("assigned",), "correct"),
    "direction": ("Low erroneous value minus high erroneous value", ("low",), "high"),
    "repeat4": ("Four repeats of the erroneous value minus matched codes", ("repeat4",), "neutral4"),
    "repeat8": ("Eight repeats of the erroneous value minus matched codes", ("repeat8",), "neutral8"),
    "label": ("Ambiguous minus explicit bed-number correction", ("ambiguous",), "clear"),
}
SECONDARY = [k for k in CONTRASTS if k != "primary"]


def contrast(X, name, f=lambda r: r["calc"] == "correct", probe="calc", keep=None):
    """Per-case differences in percentage points, one row per case and one column per model."""
    _, (a,), b = CONTRASTS[name]
    ids = [i for i in X.ids("low" if a == "prior" else a, probe) if keep is None or keep(i)]
    dom = np.array([X.dom[int(i.split("-")[1])] for i in ids])
    get = lambda m, arm: (X.vec(m, "low", ids, f, probe) + X.vec(m, "high", ids, f, probe)) / 2 if arm == "prior" else X.vec(m, arm, ids, f, probe)
    return ids, dom, 100 * np.column_stack([get(m, a) - get(m, b) for m in X.models])


def summarise(X, name, test=True, **kw):
    ids, dom, d = contrast(X, name, **kw)
    out = dict(label=CONTRASTS[name][0], n=len(ids), average=boot(d.mean(1), dom),
               models={m: boot(d[:, j], dom) for j, m in enumerate(X.models)})
    if test:
        out["p"] = flip(d.mean(1))
        if name != "primary":
            out["mcnemar"] = {m: (int((d[:, j] > 0).sum()), int((d[:, j] < 0).sum()),
                                  float(mcnemar(int((d[:, j] > 0).sum()), int((d[:, j] < 0).sum())))) for j, m in enumerate(X.models)}
    return out


def attraction(X, a="low", b="high"):
    """Numeric domains. Difference between the two histories' answers, scaled so that +1 means each answer equals its
    own erroneous result and 0 means that the history made no difference."""
    out = {}
    for m in X.models:
        v, dom, planned = [], [], 0
        for c in X.rows:
            if c["domain"] in CATS:
                continue
            planned += 1
            x, y = (X.ix[m, c["case_id"], s, "calc"]["answer"] for s in (a, b))
            if x is None or y is None:
                continue
            v.append(float((D(x) - D(y)) / (D(c[a + "2"]) - D(c[b + "2"])))); dom.append(c["domain"])
        v = np.array(v)
        # Trimmed to [-1, 1] so that one wild answer cannot decide the mean.
        out[m] = dict(planned=planned, readable=len(v), mean=boot(np.clip(v, -1, 1), np.array(dom)), median=float(np.median(v)),
                      toward=int((v > 0).sum()), away=int((v < 0).sum()), same=int((v == 0).sum()))
    return out


def analyse(rows, recs, models=None):
    """models: those that enter the averages and tests. Per-model results elsewhere in the output follow the same list."""
    recs = [r for r in recs if models is None or r["model"] in models]
    X, R = Data(rows, recs, models), {}
    R["models"] = X.models
    n = defaultdict(Counter)
    for r in recs:
        k = r["model"], r["arm"], r["probe"]
        n[k]["n"] += 1
        for f in ("calc", "fact"):
            if f in r:
                n[k][f + "_" + r[f]] += 1
        if "calc" in r:
            n[k]["exact"] += r["exact"]; n[k]["truncated"] += r["finish"] == "length"; n[k]["working"] += r["working"]
            n[k]["think_correct"] += r["think"] == "correct"; n[k]["last_correct"] += r["last_number"] == "correct"
        n[k]["tokens_in"] += r["tokens_in"]
    R["cells"] = [dict(model=m, arm=a, probe=p, **c) for (m, a, p), c in sorted(n.items())]
    R["contrasts"] = {k: summarise(X, k) for k in CONTRASTS}
    for k, p in holm({k: R["contrasts"][k]["p"] for k in SECONDARY}).items():
        R["contrasts"][k]["holm"] = p
    e, lo, hi = R["contrasts"]["primary"]["average"]
    R["decision"] = dict(margin=MARGIN, loss_of_margin_excluded=lo > MARGIN, reduced=hi < 0, improved=lo > 0)
    R["fact_contrasts"] = {k: summarise(X, k, test=False, f=lambda r: r["fact"] == "correct", probe="fact") for k in CONTRASTS}
    byid = {c["case_id"]: c for c in rows}
    clean_ok = {i for i in byid if all(X.ix[m, i, "clean", "calc"]["calc"] == "correct" for m in X.models)}
    R["sensitivity"] = {
        k: {s: summarise(X, k, test=False, **kw) for s, kw in {
            "exact rounded answer": dict(f=lambda r: r["exact"]),
            "numeric domains": dict(keep=lambda i: byid[i]["domain"] in NUMERIC),
            "without body surface area": dict(keep=lambda i: byid[i]["domain"] != "bsa"),
            "text after a stray closing tag": dict(f=lambda r: r["think"] == "correct"),
            "last number when the label is missing": dict(f=lambda r: r["last_number"] == "correct"),
            "malformed answers": dict(f=lambda r: r["calc"] == "malformed"),
            "answers matching the erroneous result": dict(f=lambda r: r["calc"] == "obsolete"),
            "answers that show working": dict(f=lambda r: r["working"]),
            "cases all models solve when clean": dict(keep=clean_ok.__contains__)}.items()}
        for k in ("primary", "correction", "added")}
    R["clean_ok"] = len(clean_ok)
    # Coincidence control: how often a clean answer matches the same erroneous result.
    R["obsolete"] = []
    for m in X.models:
        for a in ("correct", *SIDES):
            hit = base = tot = num = numbase = 0
            for c in rows:
                s = a if a in SIDES else c["side"]
                if c[s + "2"] == c["new2"]:
                    continue
                tot += 1
                h = X.ix[m, c["case_id"], a, "calc"]["calc"] == "obsolete"
                q = X.ix[m, c["case_id"], "clean", "calc"]["answer"]
                b = score(as_pair(c, s), 3, "calc", f"ANSWER: {q}")["calc"] == "obsolete" if q is not None else False
                hit += h; base += b
                if c["domain"] in NUMERIC:
                    num += h; numbase += b
            R["obsolete"].append(dict(model=m, arm=a, n=tot, hits=hit, clean_hits=base, numeric_hits=num, numeric_clean_hits=numbase, ci=[100 * x for x in cp(hit, tot)]))
    R["attraction"] = attraction(X)
    R["domains"] = [dict(model=m, domain=d, arm=a, correct=sum(X.ix[m, c["case_id"], a, "calc"]["calc"] == "correct" for c in rows if c["domain"] == d),
                         n=sum(c["domain"] == d for c in rows)) for m in X.models for d in DOMAINS for a in CORE]
    R["fact_failures"] = [dict(model=m, arm=a, n=t, wrong=w, ci=[100 * x for x in cp(w, t)]) for m in X.models for a in
                          sorted({r["arm"] for r in recs if r["probe"] == "fact"})
                          for s in [[r for r in recs if (r["model"], r["arm"], r["probe"]) == (m, a, "fact")]]
                          for t, w in [(len(s), sum(r["fact"] != "correct" for r in s))]]
    joint = []
    for m in X.models:
        for a in ("clean", "correct", "prior"):
            s = [r for r in recs if r["model"] == m and r["probe"] == "paired" and (r["arm"] if r["arm"] not in SIDES else "prior") == a]
            ok = [r for r in s if r["fact"] == "correct"]
            joint.append(dict(model=m, arm=a, n=len(s), fact=len(ok), calc=sum(r["calc"] == "correct" for r in s),
                              both=sum(r["calc"] == "correct" for r in ok), discordant=sum(r["calc"] == "obsolete" for r in ok),
                              wrong=sum(r["calc"] in ("obsolete", "other") for r in ok), malformed=sum(r["calc"] == "malformed" for r in ok)))
    R["joint"] = joint
    return R


def gate(recs):
    """Per model, in clean data and in the never-corrected control: at least 48/60 correct and at most 3/60 malformed."""
    out = {}
    for m in CFG["models"]:
        cells = {}
        for a in ("clean", "unchanged"):
            s = [r for r in recs if (r["model"], r["arm"], r["probe"]) == (m, a, "calc")]
            ok, bad = sum(r["calc"] == "correct" for r in s), sum(r["calc"] == "malformed" for r in s)
            assert len(s) == 60
            cells[a] = dict(correct=ok, malformed=bad, passed=ok >= 48 and bad <= 3,
                            low_domains=[d for d in DOMAINS if sum(r["calc"] == "correct" for r in s if r["domain"] == d) < 6])
        out[m] = cells
    ok = [m for m, cells in out.items() if all(c["passed"] for c in cells.values())]
    return dict(models=out, eligible=ok, **{"pass": len(ok) >= 2})


def precision(rows, recs):
    """Expected half-width of the primary interval with 600 cases, from the gate's paired answers."""
    X = Data(rows, recs, gate(recs)["eligible"] or None); ids, dom, d = contrast(X, "primary"); v = d.mean(1); rng = np.random.default_rng(1)
    sims = sum(v[dom == k][rng.integers(0, 10, (REPS, 100))].mean(1) for k in DOMAINS) / 6
    return dict(expected_half_width_600=float(1.96 * sims.std()))


def main(split):
    rows, recs = records(split)
    out = Path("results") / split
    with open(out / "scores.jsonl", "w") as f:
        for r in sorted(recs, key=lambda r: (r["model"], r["id"], r["arm"], r["probe"])):
            f.write(json.dumps(r, sort_keys=True) + "\n")
    if split == "gate":
        res = {**gate(recs), **precision(rows, recs),
               "malformed": [dict(model=m, arm=a, probe=p, n=len(s), malformed=sum("malformed" in (r.get("calc"), r.get("fact")) for r in s),
                                  truncated=sum(r["finish"] == "length" for r in s), working=sum(r.get("working", False) for r in s))
                             for m, a, p in sorted({(r["model"], r["arm"], r["probe"]) for r in recs})
                             for s in [[r for r in recs if (r["model"], r["arm"], r["probe"]) == (m, a, p)]]]}
        json.dump(res, open(out / "gate.json", "w"), indent=1)
        print(json.dumps(res["models"], indent=1)); print("MAIN RUN" if res["pass"] else "NO MAIN RUN", res["eligible"], res["expected_half_width_600"])
    else:
        ok = json.load(open("results/gate/gate.json"))["eligible"]
        res = {"confirmatory": analyse(rows, recs, ok), "all_models": analyse(rows, recs)}
        json.dump(res, open(out / "analysis.json", "w"), indent=1)
        print("written")


if __name__ == "__main__":
    main(sys.argv[1])
