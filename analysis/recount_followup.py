"""Second count of the follow-up, using recount.py's independent scorer. usage: python analysis/recount_followup.py"""
import contextlib, io, json, re, sys
from fractions import Fraction as F
argv, sys.argv = sys.argv, ["recount.py", "main"]
with contextlib.redirect_stdout(io.StringIO()):
    import recount as R
A = json.load(open("results/followup/analysis.json"))
cases = {c["case_id"]: c for c in map(json.loads, open("data/followup.jsonl"))}
ok, part, n = {}, {}, 0
for m in R.MODELS:
    for r in map(json.loads, open(f"results/followup/{m}.jsonl")):
        _, cid, arm, _ = r["key"].split("|"); c = cases[cid]; k = c["domain"]
        v = R.tagged("" if r["finish"] == "length" else r["text"], "ANSWER", R.UNIT[k])
        ok[m, cid, arm] = R.close(v, R.result(c, c["new"]), k)
        a = {x: F(y) for x, y in c["constants"].items()}
        want = a["slope"] * F(c["new"]) if k == "bsa" else (40 - a["alb"]) / 10
        first = re.split(r"step\s*2|answer\s*:", re.sub(r"step\s*1|[*$]", "", r["text"], flags=re.I), flags=re.I)[0]
        part[m, cid, arm] = any(F(x) == want for x in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", first))
assert len(ok) == 2400
for c in A["cells"]:
    q = [(c["model"], i, c["arm"]) for i in cases if cases[i]["domain"] == c["domain"]]
    assert sum(ok[x] for x in q) == c["correct"], c; n += 1
    if sum(part[x] for x in q) != c["partial"]:
        print("intermediate result differs", c, sum(part[x] for x in q))
    n += 1
for name, (a, b) in dict(replication=("compact", "clean"), layout=("stepwise", "compact"), no_correction=("other", "clean"), remaining=("stepwise", "clean")).items():
    for m in R.MODELS:
        d = 100 * sum(ok[m, i, a] - ok[m, i, b] for i in cases) / len(cases)
        assert abs(d - A["contrasts"][name]["models"][m][0]) < 1e-9; n += 1
print(n, "numbers checked")
