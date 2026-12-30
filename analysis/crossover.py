"""Diagnostic only, on cases that were already used. Crosses three question formats with three case sets on clean
data, to separate the effect of the format from the effect of the cases. None of these answers enters a gate or the main study."""
import json, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from ccp.collect import CFG, MODELS_DIR, Server, request, sha
from ccp.prompts import build
from ccp.score import score
from ccp.study import history

SETS = ("pilot", "trial", "repair")
OUT = Path("results/crossover")


def rows(s):
    out = [json.loads(l) for l in open(f"data/{s}.jsonl")]
    if s == "pilot":                  # the original value plays the part of the assigned side
        for c in out:
            c["side"] = "low"
            for n in ("", "1", "2"):
                c["low" + n] = c["old" + n]
    return out


def message(c, fmt):
    if fmt == "pilot":
        c = dict(c, **{"old" + n: c[c["side"] + n] for n in ("", "1", "2")})
        return build(c, 1, "calc")
    # history() selects the first trial's wording by the case ID prefix
    return history(dict(c, case_id=("trial-" if fmt == "trial" else "x-") + c["case_id"]), "clean", "calc")


def jobs():
    for s in SETS:
        for c in rows(s):
            for fmt in SETS:
                if fmt != s:          # the matching cells were collected in the pilot and the two trials
                    yield f"{s}|{fmt}|{c['case_id']}|calc", message(c, fmt)


def collect():
    OUT.mkdir(exist_ok=True, parents=True)
    for model, det in CFG["models"].items():
        path = OUT / f"{model}.jsonl"
        have = {json.loads(l)["key"] for l in path.open()} if path.exists() else set()
        todo = [(f"{model}|{k}", m) for k, m in jobs() if f"{model}|{k}" not in have]
        if not todo:
            continue
        assert sha(MODELS_DIR / det["file"]) == det["sha256"]
        print(model, len(todo), flush=True)
        with Server(model, "short", OUT / f"{model}.log"), path.open("a", buffering=1) as f, ThreadPoolExecutor(4) as ex:
            for r in ex.map(lambda t: request(*t), todo):
                print(json.dumps(r), file=f)


def table():
    n = defaultdict(Counter)
    cs = {s: {c["case_id"]: c for c in rows(s)} for s in SETS}
    def add(model, s, fmt, cid, text, finish):
        c = cs[s][cid]
        c = dict(c, **{"old" + k: c[c["side"] + k] for k in ("", "1", "2")})
        n[model, s, fmt][score(c, 1, "calc", text, finish)["calc"]] += 1
    for model in CFG["models"]:
        for r in map(json.loads, open(OUT / f"{model}.jsonl")):
            _, s, fmt, cid, _ = r["key"].split("|"); add(model, s, fmt, cid, r["text"], r["finish"])
        for r in map(json.loads, open(f"results/pilot/{model}.short.jsonl")):
            if r["probe"] == "calc" and r["arm"] == 1: add(model, "pilot", "pilot", r["case_id"], r["text"], r["finish"])
        for s in ("trial", "repair"):
            for r in map(json.loads, open(f"results/{s}/{model}.jsonl")):
                _, cid, a, p = r["key"].split("|")
                if (a, p) == ("clean", "calc"): add(model, s, s, cid, r["text"], r["finish"])
    print("| Model | Cases | Question format | Correct | Wrong but readable | Malformed |\n|---|---|---|---:|---:|---:|")
    for (m, s, f), k in sorted(n.items(), key=lambda t: (t[0][0], SETS.index(t[0][1]), SETS.index(t[0][2]))):
        assert sum(k.values()) == 60, (m, s, f, k)
        print(f"| {m} | {s} | {f} | {k['correct']} | {k['obsolete'] + k['other']} | {k['malformed']} |")


if __name__ == "__main__":
    collect() if sys.argv[1] == "collect" else table()
