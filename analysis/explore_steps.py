"""Exploratory analysis of the step 1 experiment: what the wrong results are, the role of the written intermediate, robustness of the reader, cost.
usage: PYTHONPATH=src python analysis/explore_steps.py [main|gate]   writes results/steps/explore.json (main only)"""
import collections, json, re, sys
from decimal import Decimal as D
import numpy as np
from ccp import steps as s
from ccp.report3 import boot

split = sys.argv[1] if len(sys.argv) > 1 else "main"
models = [m for m in s.MODELS if (s.OUT / split / f"{m}.jsonl").exists()]
K, R = s.load(split, models)
raw = {m: {r["key"]: r for r in map(json.loads, open(s.OUT / split / f"{m}.jsonl"))} for m in models}
topic = lambda i: K[i]["topic"]
bad = lambda r: r["step1"] != "right"
out = {}


def stated(text):
    """The last number in step 1, without remarks about rounding."""
    t = re.sub(r"\([^()]*(?:round|decimal|half|halves)[^()]*\)|\d+ decimals?(?: places?)?", " ", s.step1_part(text), flags=re.I)
    n = re.findall(rf"(?<![\d.]){s.NUMBER}", t)
    return D(n[-1]) if n else None


def kind(r, c, v):
    """What a wrong step 1 result is."""
    x = stated(r["text"]); g = c[v]
    if x is None:
        return "no number"
    near = lambda a: abs(x - D(a)) <= D("0.1")
    if v == "two" and near(c["one"]["new"]["exact"]): return "first operation only"
    if near(g["old"]["step1"]): return "result for the earlier value"
    e = abs(x - D(g["new"]["exact"])) / D(g["new"]["exact"])
    return "within 5%" if e <= D("0.05") else "5 to 20% off" if e <= D("0.2") else "more than 20% off"


# 1. kinds of errors, and which patient value stands in the working
kinds, val = collections.Counter(), collections.Counter()
for (m, i, v, h), r in R.items():
    if bad(r):
        c = K[i]; kinds[m, v, "-".join(h), kind(r, c, v)] += 1
        p = s.step1_part(r["text"]); has = lambda x: bool(re.search(rf"(?<![\d.]){x}(?![\d]|\.\d)", p))
        val[m, "new" if has(c["new"]) else "old only" if has(c["old"]) else "neither"] += 1
out["kinds"] = [[*k, n] for k, n in kinds.items()]; out["value"] = [[*k, n] for k, n in val.items()]

# 2. failure by written intermediate, two operations
w = collections.defaultdict(lambda: [0, 0])
for (m, i, v, h), r in R.items():
    if v == "two":
        a = w[m, "-".join(h), r["written"]]; a[0] += bad(r); a[1] += 1
out["by_written"] = [[*k, *a] for k, a in w.items()]

# 3. same case, compact against none: what happens to failure when the intermediate disappears, stays or was never there
if split == "main":
    path = collections.defaultdict(lambda: [0, 0, 0])
    for m in models:
        for i in K:
            for a, b in ((s.CN, s.CC), (s.UN, s.UC)):
                x, y = R[m, i, "two", a], R[m, i, "two", b]; z = path[m, x["written"], y["written"]]
                z[0] += bad(x); z[1] += bad(y); z[2] += 1
    out["paths"] = [[*k, *z] for k, z in path.items()]
    tp = np.array([topic(i) for i in K])
    est = lambda f: {k: boot(s.table(K, R, models, f, s.CONTRASTS[k]).mean(1), tp) for k in s.CONTRASTS}
    last = lambda r: r["last_bad"]
    for (m, i, v, h), r in R.items():
        x = stated(r["text"]); g = D(K[i][v]["new"]["exact"])
        r["last_bad"] = x is None or min(abs(x - g), abs(x - D(K[i][v]["new"]["step1"]))) > D("0.051")
        a = set(re.findall(rf"^\W*ANSWER\W*({s.NUMBER})", r["text"], re.M | re.I)); r["both_bad"] = bad(r) or r["final"] != "right"
    out["last_number"] = est(last); out["either_failed"] = est(lambda r: r["both_bad"])
    out["step1_wrong_only"] = est(lambda r: r["step1"] == "wrong")
    for k2 in ("dose", "tier"):
        KK = {i: c for i, c in K.items() if s.TOPICS[c["topic"]]["step2"] == k2}; t2 = np.array([c["topic"] for c in KK.values()])
        out["hidden_" + k2] = {k: boot(s.table(KK, R, models, s.OUTCOMES["hidden"], s.CONTRASTS[k]).mean(1), t2) for k in s.CONTRASTS}
        out["step1_" + k2] = {k: boot(s.table(KK, R, models, s.OUTCOMES["step1_failed"], s.CONTRASTS[k]).mean(1), t2) for k in s.CONTRASTS}

    # size of wrong doses, two operations
    dose = {i: c for i, c in K.items() if s.TOPICS[c["topic"]]["step2"] == "dose"}; td = np.array([c["topic"] for c in dose.values()])
    share = lambda r, i: 0 if r["answer"] is None else abs(r["answer"] / D(K[i]["two"]["new"]["final"]) - 1)
    out["dose_off"] = {}
    for q in ("0.05", "0.1", "0.25"):
        off = {(m, i, h): share(R[m, i, "two", h], i) >= D(q) for m in models for i in dose for h in s.MULTI}
        out["dose_off"][q] = boot(np.array([np.mean([50 * (off[m, i, b] - off[m, i, a]) for m in models for a, b in ((s.CN, s.CC), (s.UN, s.UC))]) * 2 for i in dose]), td)
    # size of wrong step 1 results, two operations: last number in step 1 more than q off the exact result, or no number (both kinds of protocol)
    def far(q):
        def f(r):
            x = stated(r["text"])
            return x is None or abs(x / r["exact1"] - 1) > D(q)
        return f
    for (m, i, v, h), r in R.items():
        r["exact1"] = D(K[i][v]["new"]["exact"])
    out["step1_off"] = {}
    for q in ("0.05", "0.1", "0.2"):
        rate = [float(np.mean([100 * far(q)(R[m, i, "two", h]) for m in models for i in K for h in hs])) for hs in ((s.CN, s.UN), (s.CC, s.UC))]
        out["step1_off"][q] = [*rate, *boot(s.table(K, R, models, far(q), s.CONTRASTS["primary"]).mean(1), tp)]

    # final answer among failed step 1 results, by kind of protocol; all failed answers and the value they used
    tier = [(r, h) for (m, i, v, h), r in R.items() if v == "two" and i not in dose and h in (s.CC, s.UC)]
    out["tier_after_line"] = [len(tier), sum(r["step1"] == "wrong" for r, _ in tier), sum(r["step1"] == "wrong" and r["final"] == "right" for r, _ in tier)]

    # points raised by the outside review (GPT 6.3 Astra), recomputed here
    exact = lambda v: lambda r: r["answer"] is None or r["answer"] != r["want"]
    for (m, i, v, h), r in R.items():
        r["want"] = D(K[i][v]["new"]["final"])
        r["first_shown"] = v == "two" and any(D(x) == D(K[i]["one"]["new"]["exact"]) for x in re.findall(rf"(?<![\d.]){s.NUMBER}", s.step1_part(r["text"])))
    out["final_exact"] = est(exact(0))
    pairs = [(m, i, a, b) for m in models for i in K for a, b in ((s.CN, s.CC), (s.UN, s.UC))]
    def moved(key, ids):
        """share of the net increase in failures found in pairs in which the operation or the first result is shown without the line and not with it"""
        d = lambda m, i, a, b: bad(R[m, i, "two", b]) - bad(R[m, i, "two", a])
        lost = lambda m, i, a, b: R[m, i, "two", a][key] and not R[m, i, "two", b][key]
        return ids, [sum(d(m, i, a, b) for m in models for a, b in ((s.CN, s.CC), (s.UN, s.UC)) if lost(m, i, a, b)) for i in K], [sum(d(m, i, a, b) for m in models for a, b in ((s.CN, s.CC), (s.UN, s.UC))) for i in K]
    def ratio(num, den, seed=349):
        rng, num, den = np.random.default_rng(seed), np.array(num, float), np.array(den, float); g = [np.flatnonzero(tp == t) for t in s.TOPICS]; b = []
        for _ in range(10000):
            j = np.concatenate([x[rng.integers(0, len(x), len(x))] for x in g if len(x)]); b.append(num[j].sum() / den[j].sum())
        return [float(num.sum()), float(den.sum()), float(100 * num.sum() / den.sum()), *(float(100 * q) for q in np.quantile(b, [.025, .975]))]
    for key in ("written", "first_shown"):
        _, a, b = moved(key, 0); out["increase_where_lost_" + key] = ratio(a, b)
        out["pairs_lost_" + key] = [sum(1 for m, i, a, b in pairs if R[m, i, "two", a][key] and not R[m, i, "two", b][key]), *(sum(bad(R[m, i, "two", (a, b)[q]]) for m, i, a, b in pairs if R[m, i, "two", a][key] and not R[m, i, "two", b][key]) for q in (0, 1))]
    zero = lambda i: i in dose
    for name, hs in (("none", (s.CN, s.UN)), ("compact", (s.CC, s.UC))):
        f = lambda i, hid: 0 if zero(i) else sum(R[m, i, "two", h]["final"] == "right" and (not hid or R[m, i, "two", h]["step1"] == "wrong") for m in models for h in hs)
        keep = [f(i, 0) for i in K]; out["right_tier_wrong_step1_" + name] = ratio([f(i, 1) for i in K], keep)
        w = [(R[m, i, "two", h], K[i]) for m in models for i in dose for h in hs]
        out["hidden_dose_exact_" + name] = [sum(r["step1"] == "wrong" and r["final"] == "right" for r, _ in w), sum(r["step1"] == "wrong" and r["answer"] == r["want"] for r, _ in w)]
    same = [0, 0]
    for m in models:
        for i, c in K.items():
            for h in (s.CC, s.UC):
                r = R[m, i, "two", h]
                if i not in dose and r["step1"] == "wrong" and r["final"] == "right":
                    x = s.rnd(stated(r["text"]), 1); same[1] += 1; same[0] += 1 + sum(x >= D(t) for t in c["cuts"]["two"]) == r["want"]
    out["hidden_tier_follows"] = same
    W_ = {(v, h): w for v, h, w in (("two", s.FC, 1), ("two", s.CC, -1), ("two", s.FN, -1), ("two", s.CN, 1))}
    out["instruction_interaction"] = boot(s.table(K, R, models, bad, W_).mean(1), tp)
    fo = collections.defaultdict(lambda: [0, 0, 0, 0])
    for m in models:
        for i, c in K.items():
            q = s.read(raw[m][f"{m}|{i}|two|{'-'.join(s.CO)}|first"]["text"], {**c, "two": {"new": c["two"]["old"]}}, "two")
            z = fo[q["written"]]; z[0] += 1; z[1] += bad(R[m, i, "two", s.CO]); z[2] += bad(R[m, i, "two", s.CN]); z[3] += q["step1"] != "right"
    out["own_by_first_format"] = [[k, *v] for k, v in fo.items()]
    out["length"] = [["-".join(h), float(np.mean([raw[m][f"{m}|{i}|two|{'-'.join(h)}"]["usage"]["completion_tokens"] for m in models for i in K])), sum(raw[m][f"{m}|{i}|two|{'-'.join(h)}"]["finish"] == "length" for m in models for i in K)] for h in s.MULTI]
    out["cases"] = [sum(len(set(map(tuple, c["cuts"].values()))) == 2 for c in K.values() if c["cuts"]), sum(bool(c["cuts"]) for c in K.values()), sum(D(c["one"]["new"]["exact"]) != D(c["one"]["new"]["step1"]) for c in K.values())]

# 4. length and cut-off answers, and the model's own first answers
tok, own = collections.defaultdict(list), collections.Counter()
for m in models:
    for k, r in raw[m].items():
        p = k.split("|")
        if len(p) == 5:
            c = K[p[1]]; old = {**c, "two": {"new": c["two"]["old"]}}; q = s.read(r["text"], old, "two")
            t = R[m, p[1], "two", s.CO]
            own[m, "first " + q["step1"] + (" written" if q["written"] else " omitted"), "then " + t["step1"] + (" written" if t["written"] else " omitted")] += 1
        else:
            tok[m, p[2], p[3]].append((r["usage"]["completion_tokens"], r["finish"] == "length"))
out["tokens"] = [[*k, float(np.median([a for a, _ in x])), sum(b for _, b in x), len(x)] for k, x in tok.items()]
out["own"] = [[*k, n] for k, n in own.items()]

if split == "main":
    (s.OUT / "explore.json").write_text(json.dumps(out, indent=1))
for k, x in out.items():
    print("==", k)
    if isinstance(x, (list, tuple)) and not any(isinstance(q, (list, tuple)) for q in x):
        print("  ", *x)
    elif isinstance(x, dict):
        for a, b in x.items(): print("  ", a, *("%.1f" % z for z in b[:-3]), "%.1f (%.1f to %.1f)" % tuple(b[-3:]))
    else:
        for a in sorted(x, key=str): print("  ", *a)
