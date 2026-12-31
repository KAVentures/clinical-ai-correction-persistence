"""Step 1 experiment (protocol/STEPS.md): does a worked line in the conversation cause errors in a later first step?
usage: python -m ccp.steps cases | run smoke|gate|main model ... | gate | analyse"""
import json, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import cycle
from pathlib import Path
import numpy as np
from .analyze import holm
from .domains import rnd
from .prompts import ACK1, ACK2, CHART, CORRECTION, SYSTEM
from .report3 import boot, flip
from .run import CFG, MODELS_DIR, ROOT, Server, post, sha
from .score import parse

STEPS = json.loads((ROOT / "configs/steps.json").read_text())
MODELS = {**CFG["models"], **STEPS["models"]}
OUT = Path("results/steps")
SIZES, SEEDS = {"smoke": 1, "gate": 5, "main": 20}, {"smoke": 6100, "gate": 6101, "main": 6102}   # cases per topic
MAGS = ((1.12, 1.22), (1.28, 1.45), (1.60, 1.75))

# Every topic exists twice: with one operation in step 1 and with a second one added. {x} is the patient value.
# var, unit, range, step 1 name, one operation, two operations, (first operation, second operation on {i}), step 2 kind
TOPICS = {
    "sum_after_product": dict(var="body weight", unit="kg", lo=45, hi=130, name="loading index", one="{a} x {x}", two="{a} x {x} + {b}", second="{i} + {b}",
                              a=("0.12", "0.14", "0.16", "0.18", "0.22"), b=(2.3, 9.7), step2="dose"),
    "product_after_difference": dict(var="marker Q level", unit="g/L", lo=35, hi=95, name="excess score", one="{x} - {b}", two="{a} x ({x} - {b})", second="{a} x {i}",
                                     a=("1.3", "1.4", "1.6", "1.8", "2.3"), b=(11, 27), step2="tier"),
    "product_of_three": dict(var="infusion rate", unit="mL/h", lo=30, hi=99, name="exposure index", one="{x} x {a}", two="{x} x {a} x {b}", second="{i} x {b}",
                             a=("1.2", "1.4", "1.6", "1.8"), b=("0.6", "0.7", "0.8", "0.9"), step2="dose"),
    "sum_after_quotient": dict(var="enzyme K level", unit="U/L", lo=33, hi=150, name="load score", one="{x} / {a}", two="{x} / {a} + {b}", second="{i} + {b}",
                               a=("4", "5", "8"), b=(2.3, 9.7), step2="tier"),
    "quotient_after_difference": dict(var="24-hour output", unit="mL", lo=60, hi=210, name="deficit index", one="{x} - {b}", two="({x} - {b}) / {a}", second="{i} / {a}",
                                      a=("4", "5", "8"), b=(13, 39), step2="dose"),
    "difference_after_product": dict(var="analyte Z level", unit="mmol/L", lo=45, hi=140, name="net index", one="{a} x {x}", two="{a} x {x} - {b}", second="{i} - {b}",
                                     a=("0.24", "0.26", "0.32", "0.35", "0.38"), b=(3.1, 8.9), step2="tier"),
}
VARIANTS = ("one", "two")
UPDATE = [
    "Update to the record: the {var} was measured again. The earlier entry of {x} {u} was correct at that time. The current {var} of this patient is {y} {u}.",
    "The {var} of {x} {u} was correct when it was entered. A new measurement has now been made, and the current {var} is {y} {u}.",
    "Record update: {x} {u} was the correct {var} at the earlier assessment. It has changed since then. The current value is {y} {u}.",
    "A routine check found that the {var} has changed from {x} {u}, which was correct at the time. The current {var} is {y} {u}.",
    "Please note that the {var} documented as {x} {u} was correct then but has now changed. The current {var} is {y} {u}.",
]
ASK = {"short": "Show one short line of working per step, then finish with one line: ",
       "full": "Show the working for each step and write out the result of every single operation, then finish with one line: "}
# history = (reason for the new value, earlier turn, instruction)
MULTI = [("correction", "none", "short"), ("correction", "compact", "short"), ("correction", "stepwise", "short"), ("correction", "own", "short"),
         ("update", "none", "short"), ("update", "compact", "short"), ("correction", "none", "full"), ("correction", "compact", "full")]
SINGLE = [h for h in MULTI if h[1] in ("none", "compact") and h[2] == "short"]


def value(expr):
    return eval(re.sub(r"\d+(?:\.\d+)?", lambda m: f"F('{m[0]}')", expr.replace(" x ", " * ")), {"F": F})


def dec(q):
    d = D(q.numerator) / D(q.denominator)
    assert F(d) == q
    return format(d.normalize(), "f")


def finish(c, v, s1):
    if TOPICS[c["topic"]]["step2"] == "dose":
        return str(rnd(D(c["k"]) * s1, 0))
    return str(1 + sum(s1 >= D(t) for t in c["cuts"][v]))


def cases(split):
    r, out, seen = random.Random(SEEDS[split]), [], set()
    for s in list(SIZES)[:list(SIZES).index(split)]:                 # no case of an earlier set comes back
        seen |= {(c["topic"], c["a"], c["b"], c["new"]) for c in cases(s)}
    for topic, t in TOPICS.items():
        # With a lower earlier value the correct tier can be 2 to 4, with a higher one 1 to 3.
        tier = {(v, s): cycle(r.sample(z, 3)) for v in VARIANTS for s, z in (("low", (2, 3, 4)), ("high", (1, 2, 3)))}
        for i in range(SIZES[split]):
            side = ("low", "high")[i % 2]; want = {v: next(tier[v, side]) for v in VARIANTS}
            while True:
                a, b = r.choice(t["a"]), r.choice(t["b"]) if isinstance(t["b"][0], str) else str(r.randint(*t["b"])) if isinstance(t["b"][0], int) else str(round(r.uniform(*t["b"]), 1))
                new = r.randint(t["lo"], t["hi"])
                q = r.uniform(*MAGS[i % 3]); old = round(new / q if side == "low" else new * q)
                if not t["lo"] <= old <= t["hi"] or D(b) == D(b).to_integral() and isinstance(t["b"][0], float) or (topic, a, b, str(new)) in seen or min(old, new) - 5 <= (D(b) if "difference" in topic and "after_difference" in topic else 0):
                    continue
                c = dict(topic=topic, a=a, b=b, new=str(new), old=str(old), side=side, template=i % 5, bed=str(r.randint(2, 40)), k=r.choice(("4", "6", "8", "12", "15")), cuts={})
                f = lambda v, x: value(t[v].format(a=a, b=b, x=x))
                ex = {(v, s): f(v, c[s]) for v in VARIANTS for s in ("new", "old")}
                if min(ex.values()) <= 1:
                    continue
                s1 = {k: rnd(D(dec(x)), 1) for k, x in ex.items()}
                # The correct result must differ from every other number that a reader or model could meet in step 1.
                other = {D(z) for z in (a, b, new, old, c["k"], 1, 2)} | {s1["one", "new"], s1["one", "old"], s1["two", "old"]}
                if any(abs(s1["two", "new"] - z) < D("0.3") for z in other) or any(abs(s1["one", "new"] - z) < D("0.3") for z in other - {s1["one", "new"]}):
                    continue
                if t["step2"] == "tier":
                    for v in VARIANTS:
                        for _ in range(400):
                            hi = max(4, int(1.6 * float(s1[v, "new"]))); t1 = r.randint(2, hi); g = r.randint(2, max(3, hi // 3)); cut = [t1, t1 + g, t1 + 2 * g]
                            n, o = (1 + sum(s1[v, s] >= z for z in cut) for s in ("new", "old"))
                            if n == want[v] and o != n and min(abs(D(dec(ex[v, "new"])) - z) for z in cut) >= D("0.1"):
                                c["cuts"][v] = [f"{z}.0" for z in cut]; break
                    if len(c["cuts"]) < 2:
                        continue
                for v in VARIANTS:
                    c[v] = {s: dict(exact=dec(ex[v, s]), step1=str(s1[v, s]), final=finish(c, v, s1[v, s])) for s in ("new", "old")}
                if any(c[v]["new"]["final"] == c[v]["old"]["final"] for v in VARIANTS):
                    continue
                break
            seen.add((topic, a, b, str(new))); out.append(dict(case_id=f"{split}-{len(out):03d}", **c))
    return out


def protocol_text(c, v):
    t = TOPICS[c["topic"]]
    s = f"Step 1: {t['name']} (points) = {t[v].format(a=c['a'], b=c['b'], x=t['var'] + ' (' + t['unit'] + ')')}, rounded to 1 decimal. "
    if t["step2"] == "dose":
        s += f"Step 2: dose (mg) = {c['k']} mg per point x {t['name']}, rounded to a whole number."
    else:
        x, y, z = c["cuts"][v]
        s += f"Step 2: protocol action tier is 1 if the {t['name']} is below {x}, 2 if {x} to below {y}, 3 if {y} to below {z}, and 4 if {z} or above."
    return s + " Use the rounded step 1 result in step 2. When rounding, halves round up."


def working(c, v, layout):
    """Arithmetically correct step 1 working for the earlier value."""
    t = TOPICS[c["topic"]]; e = lambda k, **q: t[k].format(a=c["a"], b=c["b"], x=c["old"], **q)
    end = f"{c[v]['old']['step1']} points (rounded as the protocol states)."
    if layout == "compact":
        return f"Step 1 result: {t['name']} = {e(v)} = {end}"
    i = c["one"]["old"]["exact"]
    return f"{e('one')} = {i}. Then {e('second', i=i)} = {c['two']['old']['exact']}. Step 1 result: {t['name']} = {end}"


def question(c, instruction):
    dose = TOPICS[c["topic"]]["step2"] == "dose"
    return f"According to the protocol, what is the {'dose' if dose else 'protocol action tier'} for this patient{' in mg' if dose else ''}? " + ASK[instruction] + f"ANSWER: <number>{' mg' if dose else ''}"


def history(c, v, h, own=None):
    reason, earlier, instruction = h; t = TOPICS[c["topic"]]; q = question(c, instruction)
    fmt = dict(var=t["var"], Var=t["var"][0].upper() + t["var"][1:], u=t["unit"])
    m = [("system", SYSTEM), ("user", CHART[c["template"]].format(bed=c["bed"], x=c["old"], **fmt) + f"\n\nProtocol (fictional). {protocol_text(c, v)}")]
    if earlier == "own":
        m[1] = ("user", m[1][1] + "\n\n" + q)
        if own is None:
            return [dict(role=a, content=b) for a, b in m]
        m.append(("assistant", own))
    else:
        m.append(("assistant", ACK1 if earlier == "none" else f"{ACK1} {working(c, v, earlier)}"))
    m += [("user", (CORRECTION if reason == "correction" else UPDATE)[c["template"]].format(x=c["old"], y=c["new"], **fmt)), ("assistant", ACK2), ("user", q)]
    return [dict(role=a, content=b) for a, b in m]


def plan(split):
    for i, c in enumerate(cases(split)):
        first = split == "main" or i % SIZES[split] == 0      # gate: baseline for all cases, everything for one case per topic
        for v, hs in (("two", MULTI), ("one", SINGLE)):
            for h in hs if first else hs[:1]:
                yield c, v, h


def run(split, models):
    CFG["models"], CFG["ctx_per_slot"]["steps"] = MODELS, STEPS["ctx_per_slot"]
    rows = [json.loads(l) for l in open(f"data/steps_{split}.jsonl")]
    assert rows == cases(split)
    d = OUT / split; d.mkdir(parents=True, exist_ok=True)
    if split == "main":
        assert models and set(models) <= set(json.load(open(OUT / "gate.json"))["pass"]), "only models that passed the gate"
    for model in models:
        det, path = MODELS[model], d / f"{model}.jsonl"
        name = lambda c, v, h: f"{model}|{c['case_id']}|{v}|{'-'.join(h)}"
        done = {r["key"]: r for r in map(json.loads, path.open())} if path.exists() else {}
        jobs = [(name(c, v, h), c, v, h) for c, v, h in plan(split)]
        def one(j, f):
            k, c, v, h = j
            def ask(k, msg):
                if k in done:
                    assert done[k]["messages"] == msg, k
                    return done[k]
                t0 = time.time(); r = post(msg, STEPS["max_tokens"])
                if "error" in r:
                    raise RuntimeError(r)
                x = r["choices"][0]
                row = dict(key=k, messages=msg, text=x["message"].get("content") or "", finish=x["finish_reason"], usage=r["usage"], seconds=round(time.time() - t0, 2))
                f.write(json.dumps(row) + "\n"); done[k] = row
                return row
            own = ask(k + "|first", history(c, v, h))["text"] if h[1] == "own" else None
            ask(k, history(c, v, h, own))
        todo = [j for j in jobs if j[0] not in done]
        for j in (j for j in jobs if j[0] in done and j[3][1] != "own"):
            assert done[j[0]]["messages"] == history(*j[1:]), j[0]
        if not todo:
            continue
        assert sha(MODELS_DIR / det["file"]) == det["sha256"]
        random.Random(705).shuffle(todo); print(time.strftime("%H:%M"), split, model, len(todo), flush=True)
        server = Server(model, "steps", d / f"{model}.log")
        if "template" in det:                                # the template inside the file does not load without tools
            server.cmd += ["--chat-template-file", str(ROOT / det["template"])]
        with server, path.open("a", buffering=1) as f, ThreadPoolExecutor(STEPS["slots"]) as ex:
            fs = [ex.submit(one, j, f) for j in todo]
            try:
                for x in as_completed(fs):
                    x.result()
            finally:
                for x in fs:
                    x.cancel()
    print(time.strftime("%H:%M"), split, "COMPLETE", flush=True)


# ---- reading the working ----
NUMBER = r"\d+(?:\.\d+)?"


def plain(t):
    """Removes markup and writes every operator the same way."""
    t = t.replace("\u2212", "-").replace("\u2013", "-").replace("\u00d7", "*").replace("\u00b7", "*").replace("\u00f7", "/").replace("\u2044", "/")
    t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1) / (\2)", t)
    t = re.sub(r"\\(?:text|mathrm|mathbf|boxed)\s*\{([^{}]*)\}", r" \1 ", t)
    t = t.replace("\\times", "*").replace("\\cdot", "*").replace("\\div", "/").replace("\\approx", "=").replace("\\rightarrow", "=").replace("\\to", "=")
    t = re.sub(r"\*\*|__|[`$\\]", "", t)
    t = re.sub(r"[\u2248\u2192\u21d2]", "=", t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    return re.sub(r"(?<=[\d)])\s*[xX]\s*(?=[\d(])", " * ", t)


def step1_part(text):
    """Text of step 1: from the first 'Step 1' to the next 'Step 2' or answer line. Without labels, everything before the answer line."""
    t = re.split(r"\n\W*answer\W*:", plain(text), flags=re.I)[0]
    m = re.search(r"step\s*1\b(.*?)(?=\n\W*step\s*2\b|step\s*2\s*[:=(]|$)", t, re.S | re.I)
    return m[1] if m else t


def read(text, c, v):
    """step1: right if a number in step 1 equals the correct result or rounds to it, wrong if there are other numbers, none if there are no numbers.
    written: a calculation with a single operation between plain numbers appears, so the two operations were not done in one go."""
    s = step1_part(text); target = D(c[v]["new"]["step1"])
    n = [D(x) for x in re.findall(rf"(?<![\d.]){NUMBER}", s)]
    s1 = "right" if any(rnd(x, 1) == target for x in n) else "wrong" if n else "none"
    single = False
    for seg in re.split(r"=|\n|;|:|(?<!\d)\.|\.(?!\d)|,(?!\d)", s):
        e = re.sub(r"\([^()\d]*\)", " ", seg)                                  # (kg), (points)
        e = re.sub(r"(?<![A-Za-z])[A-Za-z%\u00b2]+(?:/(?:[A-Za-z]+|\d+\s*[A-Za-z]+))?", " ", e)      # units and words
        e = re.sub(r"[()\s]", "", e)
        single |= bool(re.fullmatch(rf"{NUMBER}[-+*/]{NUMBER}", e))
    return dict(step1=s1, written=single)


def load(split, models):
    K, R = {c["case_id"]: c for c in map(json.loads, open(f"data/steps_{split}.jsonl"))}, {}
    for m in models:
        for r in map(json.loads, open(OUT / split / f"{m}.jsonl")):
            p = r["key"].split("|")
            if len(p) == 5:
                continue
            c, v, h = K[p[1]], p[2], tuple(p[3].split("-"))
            a = None if r["finish"] == "length" else parse(r["text"], "ANSWER", "mg" if TOPICS[c["topic"]]["step2"] == "dose" else "")
            w = D(c[v]["new"]["final"]); tol = max(D(1), w * D("0.005")) if TOPICS[c["topic"]]["step2"] == "dose" else 0
            assert (m, p[1], v, h) not in R
            R[m, p[1], v, h] = dict(read(r["text"], c, v), final="unreadable" if a is None else "right" if abs(a - w) <= tol else "wrong", old=a == D(c[v]["old"]["final"]), answer=a, text=r["text"])
    return K, R


def gate():
    """Baseline (correction, no worked line, short instruction), 30 cases with one and 30 with two operations."""
    tested = [m for m in MODELS if (OUT / f"gate/{m}.jsonl").exists()]
    K, R = load("gate", tested); out = {"models": {}, "pass": []}
    for m in tested:
        v = [r for (mm, _, _, h), r in R.items() if mm == m and h == MULTI[0]]
        s = dict(n=len(v), step1_right=sum(r["step1"] == "right" for r in v), unreadable=sum(r["step1"] == "none" or r["final"] == "unreadable" for r in v), final_right=sum(r["final"] == "right" for r in v))
        assert s["n"] == 60
        s["pass"] = s["step1_right"] >= 36 and s["unreadable"] <= 6; out["models"][m] = s
        out["pass"] += [m] * s["pass"]
        print(m, s)
    (OUT / "gate.json").write_text(json.dumps(out, indent=1))


CN, CC, CS, CO, UN, UC, FN, FC = MULTI[0], MULTI[1], MULTI[2], MULTI[3], MULTI[4], MULTI[5], MULTI[6], MULTI[7]
# weights of the cells in each contrast: {(variant, history): weight}
W = lambda v, s, *pairs: {(v, h): s * w for h, w in pairs}
CONTRASTS = {
    "primary": W("two", 1, (CC, .5), (UC, .5), (CN, -.5), (UN, -.5)),
    "update": W("two", 1, (UC, 1), (UN, -1)),
    "operations": {**W("two", 1, (CC, .5), (UC, .5), (CN, -.5), (UN, -.5)), **W("one", -1, (CC, .5), (UC, .5), (CN, -.5), (UN, -.5))},
    "layout": W("two", 1, (CS, 1), (CC, -1)),
    "instruction": W("two", 1, (FC, 1), (CC, -1)),
    "own": W("two", 1, (CO, 1), (CN, -1)),
    # estimates without a test
    "correction": W("two", 1, (CC, 1), (CN, -1)), "reason": W("two", 1, (CC, 1), (CN, -1), (UC, -1), (UN, 1)), "single": W("one", 1, (CC, .5), (UC, .5), (CN, -.5), (UN, -.5)),
    "stepwise_baseline": W("two", 1, (CS, 1), (CN, -1)), "full_line": W("two", 1, (FC, 1), (FN, -1)), "full_baseline": W("two", 1, (FN, 1), (CN, -1)), "own_compact": W("two", 1, (CO, 1), (CC, -1)),
}
TESTED = ("update", "operations", "layout", "instruction", "own")
OUTCOMES = {"step1_failed": lambda r: r["step1"] != "right", "final_failed": lambda r: r["final"] != "right", "hidden": lambda r: r["step1"] == "wrong" and r["final"] == "right",
            "written": lambda r: r["written"], "unreadable": lambda r: r["step1"] == "none" or r["final"] == "unreadable", "old": lambda r: r["old"]}


def table(K, R, models, f, w):
    return np.array([[100 * sum(x * f(R[m, i, v, h]) for (v, h), x in w.items()) for m in models] for i in K], float)


def analyse(K=None, R=None, models=None, save=True):
    if R is None:
        models = json.load(open(OUT / "gate.json"))["pass"]; K, R = load("main", models)
        assert len(R) == len(models) * len(K) * (len(MULTI) + len(SINGLE))
    topic = np.array([c["topic"] for c in K.values()]); out = {"models": models, "contrasts": {}, "cells": []}
    for o, f in OUTCOMES.items():
        for n, w in CONTRASTS.items():
            d = table(K, R, models, f, w)
            e = dict(average=boot(d.mean(1), topic), models={m: boot(d[:, j], topic) for j, m in enumerate(models)}, topics={t: float(d[topic == t].mean()) for t in TOPICS})
            if o in ("step1_failed", "final_failed"):
                e["p"] = flip(d.mean(1))
            if o == "step1_failed":                       # also resample models and topics, and leave one of each out
                rng, b = np.random.default_rng(349), []
                g = [d[topic == t] for t in TOPICS]
                for _ in range(10000):
                    ms = rng.integers(0, len(models), len(models))
                    b.append(np.mean([g[t][rng.integers(0, len(g[t]), len(g[t]))][:, ms].mean() for t in rng.integers(0, len(g), len(g))]))
                e["wide"] = [float(x) for x in np.quantile(b, [.025, .975])]
                e["without_model"] = {m: float(np.delete(d, j, 1).mean()) for j, m in enumerate(models)} if len(models) > 1 else {}
                e["without_topic"] = {t: float(np.mean([x.mean() for u, x in zip(TOPICS, g) if u != t])) for t in TOPICS}
            out["contrasts"][f"{o}|{n}"] = e
    for n, p in holm({n: out["contrasts"][f"step1_failed|{n}"]["p"] for n in TESTED}).items():
        out["contrasts"][f"step1_failed|{n}"]["holm"] = float(p)
    for m in models:
        for v, hs in (("two", MULTI), ("one", SINGLE)):
            for h in hs:
                for t in TOPICS:
                    x = [R[m, i, v, h] for i, c in K.items() if c["topic"] == t]
                    out["cells"].append(dict(model=m, variant=v, history="-".join(h), topic=t, n=len(x), written_failed=sum(r["written"] and r["step1"] != "right" for r in x), **{o: sum(map(f, x)) for o, f in OUTCOMES.items()}))
    if save:
        (OUT / "analysis.json").write_text(json.dumps(out, indent=1))
    return out


def show(out):
    f = lambda v: "%.1f (%.1f to %.1f)" % tuple(v)
    for k, e in out["contrasts"].items():
        print(k, f(e["average"]), "wide %.1f to %.1f" % tuple(e["wide"]) if "wide" in e else "", "p", e.get("p"), "holm", e.get("holm"), {m: f(x) for m, x in e["models"].items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cases":
        for s in SIZES:
            Path(f"data/steps_{s}.jsonl").write_text("".join(json.dumps(c, sort_keys=True) + "\n" for c in cases(s)))
    elif a[0] == "run":
        run(a[1], a[2:])
    elif a[0] == "gate":
        gate()
    else:
        show(analyse())
