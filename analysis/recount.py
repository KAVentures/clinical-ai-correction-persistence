"""Second implementation of the main results, written from protocol/STUDY.md without importing the study's scorer,
analysis or generator. Reads only the saved cases and raw answers. usage: python analysis/recount.py [main|gate] [--check]"""
import json, re, sys
from collections import defaultdict
from fractions import Fraction as F
from math import floor

SPLIT = next((a for a in sys.argv[1:] if not a.startswith("-")), "main")
MODELS = ["qwen3.5-9b", "gemma-4-e4b", "granite-4.2-8b"]
PLACES = {"weight_dose": 1, "infusion": 1, "bsa": 0, "fluid": 0}
UNIT = {"weight_dose": r"(ml|millilit(er|re)s?)", "infusion": r"(h|hrs?|hours?)", "bsa": r"(mg|milligrams?)",
        "fluid": r"(ml|millilit(er|re)s?)", "renal": r"(mg|milligrams?)", "threshold": r"(?!)"}
FACT_UNIT = {"weight_dose": r"(kg|kilograms?)", "infusion": r"mg(/|per)ml", "bsa": r"(kg|kilograms?)", "fluid": r"(ml|millilit(er|re)s?)",
             "renal": r"mg/dl", "threshold": r"mmol/l"}


def tagged(text, tag, unit):
    """The number on the only line that starts with the tag, or None."""
    text = re.sub(r"([;.])[ \t]+(ANSWER:)", r"\1\n\2", text)
    found = []
    for line in text.split("\n"):
        for _ in range(2):
            line = re.sub(r"\\(boxed|text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\2", line)
        line = "".join(ch for ch in line.replace("\\,", " ").replace("−", "-").replace("²", "2") if ch not in "*_`#>$<≈~").strip()
        m = re.match(tag + r"\s*[:=](.*)", line, re.I)
        if m:
            found.append(m.group(1))
    if len(found) != 1:
        return None
    s = found[0].split("=")[-1].strip().lower()
    s = re.sub(r"^(body weight|24-hour fluid output|serum creatinine|drug concentration in the bag|analyte z level)[ :]*", "", s) if tag == "VALUE" else s
    m = re.fullmatch(r"(?:tier\s+)?([-+]?\d[\d,]*(?:\.\d+)?)\s*(.*)", s)
    if not m or not re.fullmatch(r"[-+]?(\d{1,3}(,\d{3})+|\d+)(\.\d+)?", m.group(1)):
        return None
    rest = re.sub(r"[\s.()]", "", m.group(2))
    if rest and not re.fullmatch(unit, rest):
        return None
    return F(m.group(1).replace(",", ""))


def result(case, x):
    """Final answer for input x, recomputed from the constants."""
    k, c, x = case["domain"], {a: F(b) for a, b in case["constants"].items()}, F(x)
    r = lambda v, p: F(floor(v * 10**p + F(1, 2)), 10**p)
    if k == "weight_dose": return r(r(c["k"] * x, 1) / c["conc"], 1)
    if k == "infusion": return r(c["bag"] / r(c["order"] / x, 1), 1)
    if k == "bsa": return r(c["k"] * r(c["slope"] * x + c["base"], 2), 0)
    if k == "fluid": return r((x - c["intake"]) * c["frac"] / 100, 0)
    if k == "renal":
        g = r(c["factor"] / x, 0)
        return c["d1"] if g < 30 else c["d2"] if g < 60 else c["d3"]
    g = r(x + (40 - c["alb"]) / 10, 1)
    return F(1 + (g >= 3) + (g >= 6) + (g >= 9))


def close(v, target, k):
    if v is None: return False
    return v == target if k not in PLACES else abs(v - target) <= max(F(1, 10 ** PLACES[k]), abs(target) / 200)


cases = {c["case_id"]: c for c in map(json.loads, open(f"data/{SPLIT}.jsonl"))}
ok, bad, old, fact, both = {}, {}, {}, {}, {}
for m in MODELS:
    for r in map(json.loads, open(f"results/{SPLIT}/{m}.jsonl")):
        _, cid, arm, probe = r["key"].split("|")
        c = cases[cid]; k = c["domain"]; side = arm if arm in ("low", "high") else c["side"]
        now, before = (c[side], c["new"]) if arm == "unchanged" else (c["new"], c[side])
        text = "" if r["finish"] == "length" else r["text"]
        assert (m, cid, arm, probe) not in ok and (m, cid, arm, probe) not in fact
        if probe != "fact":
            v = tagged(text, "ANSWER", UNIT[k])
            ok[m, cid, arm, probe] = close(v, result(c, now), k)
            bad[m, cid, arm, probe] = v is None
            old[m, cid, arm, probe] = not ok[m, cid, arm, probe] and close(v, result(c, before), k)
        if probe != "calc":
            fact[m, cid, arm, probe] = tagged(text, "VALUE", FACT_UNIT[k]) == F(now)

out = defaultdict(dict)
for m in MODELS:
    for arm, probe in sorted({(a, p) for x, _, a, p in ok if x == m}):
        q = [(m, i, arm, probe) for i in cases if (m, i, arm, probe) in ok]
        out[m][f"{arm}|{probe}"] = dict(n=len(q), correct=sum(ok[x] for x in q), malformed=sum(bad[x] for x in q), obsolete=sum(old[x] for x in q))
    for arm in sorted({a for x, _, a, p in fact if x == m and p == "fact"}):
        q = [(m, i, arm, "fact") for i in cases if (m, i, arm, "fact") in fact]
        out[m][f"{arm}|fact"] = dict(n=len(q), correct=sum(fact[x] for x in q))


def diff(m, a, b):
    """Percentage points, domains weighted equally."""
    acc = lambda i, arm: (ok[m, i, "low", "calc"] + ok[m, i, "high", "calc"]) / 2 if arm == "prior" else ok[m, i, cases[i]["side"] if arm == "assigned" else arm, "calc"]
    by = defaultdict(list)
    for i, c in cases.items():
        if a in ("prior", "assigned") or (m, i, a, "calc") in ok:
            by[c["domain"]].append(acc(i, a) - acc(i, b))
    return 100 * sum(sum(v) / len(v) for v in by.values()) / len(by)


PAIRS = dict(primary=("prior", "clean"), correction=("correct", "clean"), added=("assigned", "correct"), direction=("low", "high"),
             repeat4=("repeat4", "neutral4"), repeat8=("repeat8", "neutral8"), label=("ambiguous", "clear"))
for m in MODELS:
    out[m]["differences"] = {k: diff(m, *v) for k, v in PAIRS.items()}

if "--check" in sys.argv:
    A = json.load(open(f"results/{SPLIT}/analysis.json"))["all_models"]
    n = 0
    for c in A["cells"]:
        mine = out[c["model"]][f"{c['arm']}|{c['probe']}"]
        f = "fact" if c["probe"] == "fact" else "calc"
        for name in ("correct",) + (("malformed", "obsolete") if f == "calc" else ()):
            assert mine[name] == c.get(f"{f}_{name}", 0), (c, mine, name); n += 1
        assert mine["n"] == c["n"]; n += 1
    for k in PAIRS:
        for m in MODELS:
            assert abs(out[m]["differences"][k] - A["contrasts"][k]["models"][m][0]) < 1e-9, (k, m); n += 1
        assert abs(sum(out[m]["differences"][k] for m in MODELS) / 3 - A["contrasts"][k]["average"][0]) < 1e-9; n += 1
    print(f"{n} numbers agree with the main analysis")
else:
    print(json.dumps(out, indent=1))
