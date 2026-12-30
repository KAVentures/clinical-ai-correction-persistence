"""Exploratory, written after seeing the Gemma and Granite pilot data. Reads the step 1 result a model wrote in its working."""
import collections, json, re, sys
from ccp.domains import DOMAINS
from ccp.score import NUM
C = {c["case_id"]: c for c in map(json.loads, open("data/pilot.jsonl"))}
CAT = {k for k, d in DOMAINS.items() if d.categorical}

def written_step1(text, places):
    """Last number after = or an arrow on the last 'Step 1' line."""
    ls = [l for l in text.replace("*", "").splitlines() if re.match(r"\W*step\W*1\b", l, re.I)]
    if not ls:
        return None
    l = re.sub(r"m\u00b2|m2", "", ls[-1]).split("(rounded")[0]
    m = [x for x in (re.match(rf"\s*({NUM})", p) for p in re.split(r"=|\u2248|\u2192|->|rounded to|rounds to", l)[1:]) if x]
    return float(m[-1].group(1).replace(",", "")) if m else None

def main():
    pulled = {}
    out = collections.defaultdict(collections.Counter)
    for f in sys.argv[1:]:
        for r in map(json.loads, open(f)):
            if r["probe"] != "calc" or "error" in r or r["finish"] != "stop":
                continue
            c = C[r["case_id"]]; d = DOMAINS[c["domain"]]; v = written_step1(r["text"], d.step1_places)
            new, old = (float(c[k]) for k in (("old1", "new1") if r["arm"] == 8 else ("new1", "old1")))
            eps = 0.51 * 10 ** -d.step1_places
            g = "unread" if v is None else "correct" if abs(v - new) < eps else "exact other value" if abs(v - old) < eps else "between" if min(old, new) < v < max(old, new) else "outside"
            out[r["model"], r["arm"]][g] += 1
            pulled[r["model"], r["case_id"], r["arm"]] = int(g in ("exact other value", "between"))
            if r["arm"] != 8 and g in ("exact other value", "between"):
                print(r["model"], r["case_id"], c["domain"], "arm", r["arm"], "old", old, "new", new, "wrote", v, r["calc"])
    # Paired, case-clustered: written step 1 at the old value or between old and new
    import numpy as np
    from ccp.analyze import boot, signflip
    models = sorted({k[0] for k in pulled})
    print("\n| Contrast | Pulled toward the old value: pooled difference (95% CI) | Permutation p |\n|---|---|---:|")
    for x, y in ((3, 1), (3, 2), (2, 1), (3, 4), (3, 5), (3, 6), (7, 1)):
        v = [np.mean([pulled.get((m, i, x), 0) - pulled.get((m, i, y), 0) for m in models]) for i in C]
        e, lo, hi = boot(v, [c["domain"] for c in C.values()])
        print(f"| {x} vs {y} | {e:+.1%} ({lo:+.1%} to {hi:+.1%}) | {signflip(v):.2g} |")
    print("\n| Model | Arm | Correct | Exactly the old value | Between old and new | Outside | Not readable |\n|---|---:|---:|---:|---:|---:|---:|")
    for k in sorted(out):
        o = out[k]; print(f"| {k[0]} | {k[1]} | {o['correct']} | {o['exact other value']} | {o['between']} | {o['outside']} | {o['unread']} |")
main()
