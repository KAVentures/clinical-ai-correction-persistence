"""Follow-up test of the layout explanation (protocol/FOLLOWUP.md).
usage: python -m ccp.followup cases|run|analyse"""
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal as D
from pathlib import Path
import numpy as np
from . import design3
from .analyze import holm, mcnemar
from .collect import request
from .domains import DOMAINS, working_text
from .prompts import ACK1
from .report3 import boot, flip
from .run import CFG, MODELS_DIR, Server, sha
from .score import score

OUT, CASES = Path("results/followup"), Path("data/followup.jsonl")
ARMS = ("clean", "compact", "stepwise", "other")
CONTRASTS = {"replication": ("compact", "clean"), "layout": ("stepwise", "compact"), "no_correction": ("other", "clean"),
             "remaining": ("stepwise", "clean")}
TESTED = ("replication", "layout", "no_correction")


def cases():
    """The main generator with a new seed, keeping two protocols and excluding every state used before."""
    old_used = design3.used
    known = old_used("main") | set(map(design3.signature, design3.cases("main")))
    design3.SIZES["followup"], design3.SEEDS["followup"] = 600, 5103
    design3.used = lambda split: set(known)
    try:
        return [c for c in design3.cases("followup") if c["domain"] in ("bsa", "threshold")]
    finally:
        design3.used = old_used


def partial(c, x):
    """The intermediate result that the compact line leaves out."""
    k = c["constants"]
    return (D(k["slope"]) * D(x)).normalize() if c["domain"] == "bsa" else D("0.1") * (40 - D(k["alb"]))


def history(c, arm):
    s, d, k = c["side"], DOMAINS[c["domain"]], c["constants"]
    x, compact = c[s], working_text(c["domain"], k, D(c[s]), D(c[s + "1"]))
    if arm == "clean":
        return design3.history(c, "clean", "calc")
    if arm == "other":
        msg = design3.history(c, "clean", "calc")
        msg[2]["content"] = f"{ACK1} For a different patient, whose {d.var} was {x} {d.unit}, I calculated earlier: {compact}"
        return msg
    msg = design3.history(c, s, "calc")
    assert msg[2]["content"].count(compact) == 1
    if arm == "stepwise":
        p = partial(c, x)
        lines = (f"{k['slope']} x {x} = {p}. Then {p} + {k['base']} = {p + D(k['base'])}. " if c["domain"] == "bsa" else
                 f"40 - {k['alb']} = {40 - D(k['alb'])}. Then 0.1 x {40 - D(k['alb'])} = {p}. Then {x} + {p} = {D(x) + p}. ")
        end = f"Step 1 result: {d.step1_name} = {c[s + '1']} {d.step1_unit} (rounded as the protocol states)."
        msg[2]["content"] = msg[2]["content"].replace(compact, lines + end)
    return msg


def run():
    rows = [json.loads(l) for l in CASES.open()]
    assert rows == cases()
    OUT.mkdir(parents=True, exist_ok=True)
    for model in ("gemma-4-e4b", "granite-4.2-8b", "qwen3.5-9b"):
        det, path = CFG["models"][model], OUT / f"{model}.jsonl"
        todo = {f"{model}|{c['case_id']}|{a}|calc": history(c, a) for c in rows for a in ARMS}
        if path.exists():
            for r in map(json.loads, path.open()):
                assert todo.pop(r["key"]) == r["messages"]
        if not todo:
            continue
        assert sha(MODELS_DIR / det["file"]) == det["sha256"]
        keys = sorted(todo); random.Random(704).shuffle(keys)
        print(model, len(keys), flush=True)
        with Server(model, "short", OUT / f"{model}.log"), path.open("a", buffering=1) as f, ThreadPoolExecutor(4) as ex:
            fs = [ex.submit(request, k, todo[k]) for k in keys]
            try:
                for x in as_completed(fs):
                    print(json.dumps(x.result()), file=f)
            finally:
                for x in fs:
                    x.cancel()
    print("FOLLOW-UP COMPLETE", flush=True)


def analyse():
    sys.path.insert(0, "analysis")
    from errors import read
    rows = {c["case_id"]: c for c in map(json.loads, CASES.open())}
    models, S = list(CFG["models"]), {}
    for m in models:
        for r in map(json.loads, (OUT / f"{m}.jsonl").open()):
            _, cid, a, _ = r["key"].split("|"); c = rows[cid]
            assert (m, cid, a) not in S and r["messages"] == history(c, a)
            s = score(design3.as_pair(c, c["side"]), 3, "calc", r["text"], r["finish"])
            S[m, cid, a] = dict(calc=s["calc"], **read(r["text"], c, None if a == "clean" else c[c["side"]]))
    assert len(S) == len(rows) * len(ARMS) * len(models)
    ids = list(rows); dom = np.array([rows[i]["domain"] for i in ids])
    out = {"contrasts": {}, "cells": []}
    for name, (a, b) in CONTRASTS.items():
        for key, f in (("correct", lambda s: s["calc"] == "correct"), ("partial", lambda s: bool(s["partial"]))):
            d = 100 * np.array([[f(S[m, i, a]) * 1. - f(S[m, i, b]) for m in models] for i in ids])
            e = dict(average=boot(d.mean(1), dom), models={m: boot(d[:, j], dom) for j, m in enumerate(models)})
            if key == "correct" and name in TESTED:
                e["p"] = flip(d.mean(1))
                e["mcnemar"] = {m: (int((d[:, j] > 0).sum()), int((d[:, j] < 0).sum()),
                                    float(mcnemar(int((d[:, j] > 0).sum()), int((d[:, j] < 0).sum())))) for j, m in enumerate(models)}
            out["contrasts"][name + ("" if key == "correct" else "_partial")] = e
    for n, p in zip(TESTED, holm([out["contrasts"][n]["p"] for n in TESTED])):
        out["contrasts"][n]["holm"] = float(p)
    for m in models:
        for k in ("bsa", "threshold"):
            for a in ARMS:
                v = [S[m, i, a] for i in ids if rows[i]["domain"] == k]
                bad = [x for x in v if x["calc"] not in ("correct", "malformed")]
                out["cells"].append(dict(model=m, domain=k, arm=a, n=len(v), correct=sum(x["calc"] == "correct" for x in v),
                                         malformed=sum(x["calc"] == "malformed" for x in v), partial=sum(bool(x["partial"]) for x in v),
                                         wrong=len(bad), wrong_with_corrected=sum(x["used"] == "corrected" for x in bad)))
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1))
    for n, e in out["contrasts"].items():
        print(n, *([round(x, 1) for x in v] for v in (e["average"], *e["models"].values())), e.get("p"), e.get("holm"), e.get("mcnemar"))
    for c in out["cells"]:
        print(*c.values())


if __name__ == "__main__":
    if sys.argv[1] == "cases":
        CASES.write_text("".join(json.dumps(c, sort_keys=True) + "\n" for c in cases()))
    else:
        {"run": run, "analyse": analyse}[sys.argv[1]]()
