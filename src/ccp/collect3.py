"""Resumable collection for the gate and the main study. usage: python -m ccp.collect3 gate|main [model ...]"""
import json, random, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from .collect import request
from .design3 import cases, history, jobs
from .run import CFG, MODELS_DIR, Server, sha


def load_cases(split):
    rows = [json.loads(l) for l in open(f"data/{split}.jsonl")]
    assert rows == cases(split), "saved cases differ from the generator"
    return rows


def main(split, models):
    out = Path("results") / split
    out.mkdir(exist_ok=True, parents=True)
    rows = load_cases(split)
    if split == "main":
        assert json.load(open("results/gate/gate.json"))["pass"], "the gate has not been passed"
    for model in models or ("gemma-4-e4b", "qwen3.5-9b", "granite-4.2-8b"):
        det = CFG["models"][model]
        todo = {f"{model}|{c['case_id']}|{a}|{p}": history(c, a, p) for c, a, p in jobs(split, rows)}
        path = out / f"{model}.jsonl"
        if path.exists():
            for r in map(json.loads, path.open()):
                assert todo.pop(r["key"]) == r["messages"], "a saved answer used a different prompt"
        if not todo:
            continue
        assert sha(MODELS_DIR / det["file"]) == det["sha256"]
        keys = sorted(todo)
        random.Random(703).shuffle(keys)
        print(model, len(keys), flush=True)
        with Server(model, "short", out / f"{model}.log"), path.open("a", buffering=1) as f, ThreadPoolExecutor(4) as ex:
            fs = [ex.submit(request, k, todo[k]) for k in keys]
            try:
                for i, x in enumerate(as_completed(fs), 1):
                    print(json.dumps(x.result()), file=f)
                    if i % 250 == 0:
                        print(model, i, flush=True)
            finally:
                for x in fs:
                    x.cancel()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
