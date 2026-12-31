"""Exploratory analysis of the written working in every saved answer.
Step 1 is called wrong only if no number in the step 1 working equals the correct result or rounds to it. A stricter rule reads
the last stated result. An intermediate result counts as written whether or not it is correct.
Writes results/working.json. usage: python analysis/working.py"""
import collections, json, re, sys
from decimal import ROUND_HALF_UP, Decimal as D
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "analysis")]
from ccp.design3 import as_pair
from ccp.report3 import boot, flip
from ccp.score import score
from errors import MODELS, numbers

PLACES = {"weight_dose": 1, "infusion": 1, "renal": 0, "bsa": 2, "fluid": 0, "threshold": 1}
EARLIER = ("low", "high")
MULTI = ("bsa", "threshold")  # step 1 has more than one operation


def rnd(x, p):
    return x.quantize(D(1).scaleb(-p), ROUND_HALF_UP)


def step1_text(t):
    t = re.sub(r"\*\*|\$|\\text\{([^}]*)\}|\\", r"\1", t.replace("\\rightarrow", "→").replace("\\approx", "≈"))
    m = re.search(r"step\s*1(.*?)(?:step\s*2|answer\s*:|$)", t, re.S | re.I)
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", m[1]) if m else ""


def wrong(text, c):
    p = PLACES[c["domain"]]
    n = numbers(step1_text(text))
    return bool(n) and not any(rnd(v, p) == D(c["new1"]) for v in n)


def written(text, c):
    """Step 1 contains a sum of two plain numbers followed by a result (0.912 + 0.72 = 1.632).
    Written for format A: a sum whose result stands on the next line is missed.
    A lone product does not count: "0.012 x 70 + 0.42 = 0.84" leaves out the addition and states no intermediate result."""
    if c["domain"] not in MULTI:
        return None
    t = step1_text(text)
    return bool(re.search(r"(?<![\d.])(?<![×x*·] )(?<![×x*·])(?<!times )(?<!times)\d+(?:\.\d+)?\s*\+\s*\d+(?:\.\d+)?\s*(?:m2|m²|points)?\s*(?:=|≈|→)", t))


def stated(text, c):
    x = re.sub(r"\([^()]*(?:round|decimal|whole|halves|exact)[^()]*\)", "", step1_text(text), flags=re.I)
    x = re.sub(r"(?:to|rounded to)\s+[12]\s+decimals?(?: places?)?", "", x, flags=re.I)
    n = re.findall(r"(?:=|→|≈|:|rounded to|rounds to|is|becomes)\s*(\d+(?:\.\d+)?)(?!\s*(?:[x×*/÷+]|\d|\())", x)
    return rnd(D(n[-1]), PLACES[c["domain"]]) if n else None


def load(split):
    cases = {c["case_id"]: c for c in map(json.loads, open(ROOT / f"data/{split}.jsonl"))}
    R = {}
    for m in MODELS:
        for r in map(json.loads, open(ROOT / f"results/{split}/{m}.jsonl")):
            _, i, a, p = r["key"].split("|")
            if p != "calc" or a == "unchanged":
                continue
            c = cases[i]
            s = score(as_pair(c, a if a in EARLIER else c["side"]), 3, "calc", r["text"], r["finish"])
            R[m, i, a] = dict(c=c, ok=s["calc"] == "correct", bad=s["calc"] == "malformed", ans=s["answer"], wrong=wrong(r["text"], c),
                              last=stated(r["text"], c), text=r["text"], written=written(r["text"], c))
    return cases, R


def contrast(cases, R, f, arms=EARLIER, base="clean", keep=lambda c: True):
    ids = [i for i, c in cases.items() if keep(c)]
    d = np.array([[100 * (np.mean([f(R[m, i, a]) for a in arms]) - f(R[m, i, base])) for m in MODELS] for i in ids])
    dom = np.array([cases[i]["domain"] for i in ids])
    return dict(n=len(ids), average=boot(d.mean(1), dom), models={m: boot(d[:, j], dom) for j, m in enumerate(MODELS)}, p=flip(d.mean(1)))


def by_operations(cases, R):
    """Earlier calculation minus clean for protocols with several operations in step 1, for the other four, and their difference."""
    ids = list(cases); dom = np.array([cases[i]["domain"] for i in ids]); w = np.where(np.isin(dom, MULTI), 3., -1.5); out = {}
    for k, f in (("ok", lambda r: r["ok"]), ("wrong", lambda r: r["wrong"])):
        out[k] = dict(multi=contrast(cases, R, f, keep=lambda c: c["domain"] in MULTI), single=contrast(cases, R, f, keep=lambda c: c["domain"] not in MULTI))
        d = np.array([np.mean([100 * (np.mean([f(R[m, i, a]) for a in EARLIER]) - f(R[m, i, "clean"])) for m in MODELS]) for i in ids])
        out[k]["difference"] = boot(d * w, dom)
    return out


def omission(cases, R, arms, m="granite-4.2-8b", d="bsa"):
    """Wrong step 1 results expected if a history changed only how often the intermediate is written, using the clean error rates
    of answers with and without it. Returns percentages: clean, observed, expected, observed minus expected with 95% interval."""
    ids = [i for i, c in cases.items() if c["domain"] == d]
    x = np.array([[(R[m, i, a]["written"], R[m, i, a]["wrong"]) for a in ("clean", *arms)] for i in ids], float)
    def f(z):
        c, e = z[:, 0], z[:, 1:].reshape(-1, 2); rate = [c[c[:, 0] == h, 1].mean() for h in (0, 1)]; share = e[:, 0].mean()
        return 100 * np.array([c[:, 1].mean(), e[:, 1].mean(), share * rate[1] + (1 - share) * rate[0]])
    rng = np.random.default_rng(349); o = f(x); b = [f(x[rng.integers(0, len(x), len(x))]) for _ in range(10000)]
    pair = [(R[m, i, "clean"], R[m, i, a]) for i in ids for a in arms if R[m, i, "clean"]["written"] and not R[m, i, a]["written"]]
    return dict(clean=o[0], observed=o[1], expected=o[2], gap=[o[1] - o[2], *np.quantile([y[1] - y[2] for y in b], [.025, .975])],
                pairs=[len(pair), sum(a["wrong"] for a, _ in pair), sum(b["wrong"] for _, b in pair)])


def main():
    cases, R = load("main"); fc, F = load("followup"); out = {}
    num = lambda c: c["domain"] not in ("renal", "threshold")
    size = lambda r: abs(D(r["ans"]) - D(r["c"]["new2"])) / D(r["c"]["new2"]) if r["ans"] is not None and not r["ok"] and not r["bad"] else D(0)
    out["contrasts"] = {
        "step1_wrong": contrast(cases, R, lambda r: r["wrong"]),
        "step1_wrong_correction_only": contrast(cases, R, lambda r: r["wrong"], ("correct",)),
        "both_right": contrast(cases, R, lambda r: r["ok"] and not r["wrong"]),
        "step1_wrong_other_protocols": contrast(cases, R, lambda r: r["wrong"], keep=lambda c: c["domain"] not in ("threshold", "bsa")),
        "hidden": contrast(cases, R, lambda r: r["ok"] and r["wrong"]),
        "tier_step1_wrong": contrast(cases, R, lambda r: r["wrong"], keep=lambda c: c["domain"] == "threshold"),
        "numeric_error_up_to_10pct": contrast(cases, R, lambda r: 0 < size(r) <= D("0.1"), keep=num),
        "numeric_error_over_10pct": contrast(cases, R, lambda r: size(r) > D("0.1"), keep=num),
        "numeric_error_over_25pct": contrast(cases, R, lambda r: size(r) > D("0.25"), keep=num)}
    labelled = {i for m, i, a in R if a == "clear"}
    out["contrasts"]["accuracy_without_fluid"] = contrast(cases, R, lambda r: r["ok"], keep=lambda c: c["domain"] != "fluid")
    out["contrasts"]["accuracy_vs_irrelevant_correction"] = contrast(cases, R, lambda r: r["ok"], base="clear", keep=lambda c: c["case_id"] in labelled)
    for d in ("fluid", "renal", "infusion"):
        out["contrasts"][f"accuracy_{d}"] = contrast(cases, R, lambda r: r["ok"], keep=lambda c: c["domain"] == d)
    out["contrasts"]["readable_wrong_single"] = contrast(cases, R, lambda r: not r["ok"] and not r["bad"], keep=lambda c: c["domain"] not in MULTI)
    two = MODELS[:2]
    d = np.array([np.mean([100 * (np.mean([R[m, i, a]["ok"] for a in EARLIER]) - R[m, i, "clean"]["ok"]) for m in two]) for i in cases])
    out["contrasts"]["accuracy_without_granite"] = dict(average=boot(d, np.array([c["domain"] for c in cases.values()])), models={}, p=flip(d))
    for a, b in (("compact", "clean"), ("stepwise", "compact"), ("stepwise", "clean"), ("other", "clean")):
        for k, f in (("ok", lambda r: r["ok"]), ("wrong", lambda r: r["wrong"]), ("written", lambda r: r["written"])):
            for n, keep in (("both", lambda c: True), *((x, lambda c, x=x: c["domain"] == x) for x in MULTI)):
                out["contrasts"][f"followup {a}-{b} {k} {n}"] = contrast(fc, F, f, (a,), b, keep)
    out["omission"] = {"main": omission(cases, R, EARLIER), **{a: omission(fc, F, (a,)) for a in ("compact", "stepwise", "other")}}
    cells = []
    for name, K, Q, arms in (("main", cases, R, ("clean", "correct", "low", "high")), ("followup", fc, F, ("clean", "compact", "stepwise", "other"))):
        for m in MODELS:
            for d in PLACES:
                for a in arms:
                    v = [Q[m, i, a] for i, c in K.items() if c["domain"] == d]
                    if v:
                        up = [D(r["ans"]) - D(r["c"]["new2"]) for r in v if d == "threshold" and r["ans"] is not None]
                        cells.append(dict(set=name, model=m, domain=d, arm=a, n=len(v), wrong=sum(r["wrong"] for r in v), hidden=sum(r["wrong"] and r["ok"] for r in v),
                                          last_wrong=sum(r["last"] is not None and r["last"] != D(r["c"]["new1"]) for r in v), written=sum(bool(r["written"]) for r in v),
                                          dropped=sum(r["wrong"] and d == "bsa" and r["last"] == rnd(D(r["c"]["constants"]["slope"]) * D(r["c"]["new"]), 2) for r in v),
                                          wrong_written=sum(bool(r["written"]) and r["wrong"] for r in v), tier_high=sum(x > 0 for x in up), tier_low=sum(x < 0 for x in up)))
    out["cells"] = cells
    # Pull: difference between the step 1 results after the two histories, scaled as in the main attraction analysis.
    out["pull"] = {}
    for d in ("bsa", "threshold"):
        for m in MODELS:
            v = [float((x - y) / (D(c["low1"]) - D(c["high1"]))) for i, c in cases.items() if c["domain"] == d
                 for x, y in [(R[m, i, "low"]["last"], R[m, i, "high"]["last"])] if x is not None and y is not None]
            out["pull"][f"{d}|{m}"] = dict(n=len(v), mean=boot(np.clip(v, -1, 1), np.array([d] * len(v))), toward=sum(x > 0 for x in v), away=sum(x < 0 for x in v))
    # New cases show one side each, so the pull is the shift in the sign of the error between low and high cases.
    sign = lambda i, m, a: 0 if (x := F[m, i, a]["last"]) is None else int(x > D(fc[i]["new1"])) - int(x < D(fc[i]["new1"]))
    for d, a in (("bsa", "compact"), ("bsa", "other"), ("threshold", "compact"), ("threshold", "other")):
        for m in MODELS:
            v = {s: np.array([sign(i, m, a) for i, c in fc.items() if c["domain"] == d and c["side"] == s]) for s in EARLIER}
            rng = np.random.default_rng(349); b = [(rng.choice(v["high"], len(v["high"])).mean() - rng.choice(v["low"], len(v["low"])).mean()) * 50 for _ in range(10000)]
            out["pull"][f"followup {d} {a}|{m}"] = [float(v["high"].mean() - v["low"].mean()) * 50, *map(float, np.quantile(b, [.025, .975]))]
    # Another patient's numbers used in the action tier: the other value or its result in step 1, without the current patient's value.
    from errors import numbers as N
    q = [(m, F[m, i, "other"]["ok"], i) for m in MODELS for i, c in fc.items() if c["domain"] == "threshold"
         for n in [N(step1_text(F[m, i, "other"]["text"]))] if D(c["new"]) not in n and (D(c[c["side"]]) in n or D(c[c["side"] + "1"]) in n)]
    out["other_patient_used"] = q
    out["same_text"] = {m: sum(R[m, i, "low"]["text"] == R[m, i, "high"]["text"] for i in cases) for m in MODELS}
    # Other question formats: the formats B and C, and the gate (format A).
    out["formats"], out["format_counts"], out["readable"] = {}, {}, {}
    out["operations"] = {}
    for s in ("main", "gate", "trial", "repair"):
        k, q = (cases, R) if s == "main" else load(s)
        out["operations"][s] = by_operations(k, q)
        out["format_counts"][s] = {m: {a: sum(q[m, i, a]["ok"] for i in k) for a in ("clean", "correct", *EARLIER)} for m in MODELS}
        out["readable"][s] = {m: {n: [sum(q[m, i, a]["ok"] for i in k for a in A), sum(not q[m, i, a]["bad"] for i in k for a in A)] for n, A in (("clean", ("clean",)), ("earlier", EARLIER))} for m in MODELS}
        out["formats"][s] = {n: contrast(k, q, lambda r, n=n: r[n]) for n in ("ok", "bad")} | {"correction_only": contrast(k, q, lambda r: r["ok"], ("correct",))}
    # Pilot safeguards, two protocols with a multi-operation first step.
    pc = {c["case_id"]: c for c in map(json.loads, open(ROOT / "data/pilot.jsonl"))}; pil = collections.defaultdict(lambda: [0, 0, 0])
    for m in MODELS:
        for r in map(json.loads, open(ROOT / f"results/pilot/{m}.short.jsonl")):
            c = pc[r["case_id"]]
            if r["probe"] == "calc" and r["arm"] in (1, 2, 3, 5, 6) and c["domain"] in ("bsa", "threshold"):
                q = pil[m, r["arm"]]; q[0] += wrong(r["text"], c); q[1] += 1
    out["pilot"] = [[*k, *v[:2]] for k, v in sorted(pil.items())]
    (ROOT / "results/working.json").write_text(json.dumps(out, indent=1))
    f = lambda v: "%.1f (%.1f to %.1f)" % tuple(v)
    for k, v in out["contrasts"].items():
        print(k, f(v["average"]), [f(x) for x in v["models"].values()], v["p"])
    for s, x in out["operations"].items():
        print(s, {k: {n: f(z["average"] if isinstance(z, dict) else z) for n, z in v.items()} for k, v in x.items()}, out["readable"][s])
    for c in cells:
        if c["domain"] in MULTI:
            print(*c.values())
    print(out["omission"])


if __name__ == "__main__":
    main()
