"""Runs the step 1 experiment unattended: technical set and gate for every model whose file is ready, then the main run for models that passed.
usage: python -m ccp.steps_queue   (safe to restart; finished answers are kept)"""
import json, time
from . import steps as s


def main():
    order = ["granite-4.2-8b", "qwen3.5-9b", "gemma-4-e4b", "llama-3.1-8b", "ministral-3-8b", "olmo-3-7b"]
    # gemma-4-12b is left out: it does not fit in the memory of this computer (protocol/STEPS.md, changes)
    assert set(s.MODELS) - set(order) == {"gemma-4-12b"}
    checked, finished = set(), set()
    while len(finished) < len(order):
        ready = [m for m in order if (s.MODELS_DIR / s.MODELS[m]["file"]).exists()]
        new = [m for m in ready if m not in checked]
        if new:                                             # gates come first
            s.run("smoke", new[:1]); s.run("gate", new[:1]); s.gate(); checked.add(new[0])
            if new[0] not in json.load(open(s.OUT / "gate.json"))["pass"]:
                finished.add(new[0])
            continue
        todo = [m for m in ready if m not in finished]
        if todo:
            s.run("main", todo[:1]); finished.add(todo[0])
        else:
            time.sleep(60)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
