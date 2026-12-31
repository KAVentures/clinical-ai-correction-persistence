"""Independent count of wrong and hidden step 1 results for the action tier. Imports nothing from the study's code.
Rule here: a result is a number after "=" that no further operation follows; step 1 is wrong if no such number is the exact index.
Two Qwen follow-up answers differ: "1.6 + 0.7" was miswritten as "2.3 + 0.7 = 3.0". The correct 2.3 appears there as an operand, so the
study's cautious rule does not call step 1 wrong and this program does.
usage: python analysis/recount_second_look.py"""
import json, re
from fractions import Fraction as F
A = json.load(open("results/second_look.json")); n = 0
want = {(c["set"], c["model"], c["arm"]): (c["wrong"], c["hidden"]) for c in A["cells"] if c["domain"] == "threshold"}
for split in ("main", "followup"):
    K = {c["case_id"]: c for c in map(json.loads, open(f"data/{split}.jsonl")) if c["domain"] == "threshold"}
    for m in ("qwen3.5-9b", "gemma-4-e4b", "granite-4.2-8b"):
        got = {}
        for r in map(json.loads, open(f"results/{split}/{m}.jsonl")):
            _, i, a, p = r["key"].split("|")
            if i not in K or p != "calc" or (split, m, a) not in want: continue
            x = F(K[i]["new"]) + (40 - F(K[i]["constants"]["alb"])) / 10; tier = 1 + (x >= 3) + (x >= 6) + (x >= 9)
            line = re.split(r"step\s*2", r["text"], flags=re.I)[0]
            v = [F(z) for z in re.findall(r"=\s*\$?\s*(\d+(?:\.\d+)?)(?!\.?\d)(?!\s*(?:[+x×*÷/−-]|\\times))", line)]
            bad = bool(v) and x not in v
            ans = re.findall(r"ANSWER\W*?(?:tier\s*)?(\d+)", r["text"], re.I)
            g = got.setdefault(a, [0, 0]); g[0] += bad; g[1] += bad and len(ans) == 1 and int(ans[0]) == tier
        for a, g in got.items():
            print(split, m, a, g, want[split, m, a], "" if tuple(g) == want[split, m, a] else "DIFFERS"); n += 2
print(n, "numbers compared")
