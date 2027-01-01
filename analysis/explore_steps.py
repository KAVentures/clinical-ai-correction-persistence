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
    """Result that step 1 ends with: the last number after an equals sign, arrow or 'to', unless a later one exists in the same step."""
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
    if isinstance(x, dict):
        for a, b in x.items(): print("  ", a, "%.1f (%.1f to %.1f)" % tuple(b))
    else:
        for a in sorted(x, key=str): print("  ", *a)
