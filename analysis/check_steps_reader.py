"""Compares the two independent step 1 readers on every answer of a set and prints the answers to look at by hand.
usage: PYTHONPATH=src python analysis/check_steps_reader.py smoke|gate|main [all]"""
import collections, json, sys
from pathlib import Path
from ccp import steps as s
import recount_steps as rec

split, show = sys.argv[1], len(sys.argv) > 2
models = [m for m in s.MODELS if (s.OUT / split / f"{m}.jsonl").exists()]
for m in models:
    K, R = s.load(split, [m]); raw = {r["key"]: r for r in map(json.loads, open(s.OUT / split / f"{m}.jsonl"))}
    n = collections.Counter()
    for (mm, i, v, h), r in R.items():
        j = rec.judge(raw[f"{mm}|{i}|{v}|{'-'.join(h)}"])
        same = j == dict(step1_failed=r["step1"] != "right", final_failed=r["final"] != "right", hidden=r["step1"] == "wrong" and r["final"] == "right")
        n["answers"] += 1; n["readers agree"] += same; n["step 1 " + r["step1"]] += 1; n["final " + r["final"]] += 1
        n["cut off"] += raw[f"{mm}|{i}|{v}|{'-'.join(h)}"]["finish"] == "length"
        if show or not same or r["step1"] == "none" or r["final"] == "unreadable":
            print(f"--- {mm} {i} {v} {'-'.join(h)} want {K[i][v]['new']} read step 1 {r['step1']}, written {r['written']}, final {r['final']}, agree {same}\n{r['text'][:700]}")
    print(m, dict(n))
