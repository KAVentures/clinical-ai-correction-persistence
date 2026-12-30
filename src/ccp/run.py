"""Resumable runner for local models: append-only JSONL, one independent request per trajectory."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse, hashlib, json, os, pathlib, random, re, subprocess, threading, time, urllib.error, urllib.request
from .prompts import ARMS, build, build_selfgen
from .domains import DOMAINS
from .score import NUM, score

ROOT = pathlib.Path(__file__).resolve().parents[2]
CFG = json.loads((ROOT / "configs/models.json").read_text())
MODELS_DIR = pathlib.Path(os.environ.get("CCP_MODELS", "~/.cache/ccp-models")).expanduser()
SERVER = pathlib.Path(os.environ.get(
    "CCP_LLAMA_SERVER", "~/.cache/ccp-llama/b13815/llama-b13815/llama-server")).expanduser()
PORT = int(os.environ.get("CCP_PORT", "8765"))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def post(messages, max_tokens, tries=3):
    body = json.dumps(dict(messages=messages, max_tokens=max_tokens, **CFG["sampling"])).encode()
    for k in range(tries):                       # infrastructure retries only; answers are never retried
        try:
            q = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", body,
                                       {"Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(q, timeout=1800))
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = str(e); time.sleep(2 * (k + 1))
    return {"error": err}


class Server:
    def __init__(self, model, setting, log):
        n = CFG["slots"]
        self.cmd = [str(SERVER), "-m", str(MODELS_DIR / CFG["models"][model]["file"]), "--host", "127.0.0.1",
                    "--port", str(PORT), "-np", str(n), "-c", str(n * CFG["ctx_per_slot"][setting]),
                    *CFG["server_args"]]
        self.log = open(log, "w")

    def __enter__(self):
        # On macOS 14 a command-line program sees no default Metal GPU unless CoreGraphics is loaded.
        env = {**os.environ, "DYLD_INSERT_LIBRARIES": "/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics"}
        self.p = subprocess.Popen(self.cmd, stdout=self.log, stderr=self.log, env=env)
        for _ in range(180):
            if self.p.poll() is not None:
                raise RuntimeError("llama-server exited; see log")
            try:
                if urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2).status == 200:
                    return self
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                time.sleep(1)
        raise RuntimeError("llama-server did not start")

    def __exit__(self, *a):
        self.p.terminate(); self.p.wait(30)


def key(model, setting, case_id, arm, probe):
    return f"{model}|{setting}|{case_id}|{arm}|{probe}"


def selfgen_ok(case, row):
    """Usable only if complete and its final number is the correct step 1 result for the original value."""
    d = DOMAINS[case["domain"]]
    m = re.match(rf"\W*({NUM})", re.split(r"[=\u2248\u2192]", row["text"])[-1])
    return bool(row["finish"] == "stop" and m and
                abs(float(m.group(1).replace(",", "")) - float(case["old1"])) <= 1.01 * 10 ** -d.step1_places)


def plan(cases, spec):
    """spec: list of {probe, arms, first_n?}. first_n keeps a prespecified domain-balanced prefix."""
    return [(c, arm, s["probe"]) for s in spec for c in cases[: s.get("first_n", len(cases))] for arm in s["arms"]]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cases", required=True); p.add_argument("--model", required=True, choices=CFG["models"])
    p.add_argument("--setting", default="short", choices=["short", "loaded"])
    p.add_argument("--spec", required=True, help="JSON file with the arm and probe plan")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    cases = [json.loads(l) for l in open(a.cases)]
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    path = out / f"{a.model}.{a.setting}.jsonl"
    rows = [json.loads(l) for l in open(path)] if path.exists() else []
    done = {r["key"]: r for r in rows if "error" not in r}
    m = CFG["models"][a.model]
    digest = sha(MODELS_DIR / m["file"])
    assert digest == m["sha256"], "model file does not match its pinned hash"
    jobs = plan(cases, json.load(open(a.spec)))
    random.Random(99).shuffle(jobs)
    lock = threading.Lock(); f = open(path, "a"); t0 = time.time()

    def call(c, arm, probe, msgs, limit, **extra):
        k = key(a.model, a.setting, c["case_id"], arm, probe)
        h = hashlib.sha256(json.dumps(msgs, sort_keys=True).encode()).hexdigest()
        if k in done:
            if done[k]["prompt_sha256"] != h:
                raise SystemExit(f"stored answer for {k} used a different prompt; use a new output folder")
            return done[k]
        t = time.time(); r = post(msgs, limit)
        row = dict(key=k, model=a.model, setting=a.setting, case_id=c["case_id"], arm=arm, probe=probe,
                   prompt_sha256=h, **extra,
                   seconds=round(time.time() - t, 2))
        if "error" in r:
            row["error"] = r["error"]
        else:
            ch = r["choices"][0]
            row.update(text=ch["message"].get("content") or "", finish=ch["finish_reason"],
                       tokens_in=r["usage"]["prompt_tokens"], tokens_out=r["usage"]["completion_tokens"])
            if ch["message"].get("reasoning_content"):
                row["reasoning"] = ch["message"]["reasoning_content"]
            if probe != "selfgen":
                row.update(score(c, arm if arm in ARMS else 3, "calc" if probe in ("self", "yoked", "direct") else probe, row["text"], row["finish"]))
        with lock:
            f.write(json.dumps(row) + "\n"); f.flush()
            if "error" not in row:
                done[k] = row
        return row

    def job(j):
        c, arm, probe = j
        if probe in ("self", "yoked"):           # arm 3 with the model's own text; arm 4 with that same text
            with gen_locks[c["case_id"]]:
                g = call(c, 0, "selfgen", build_selfgen(c, a.setting), CFG["max_tokens"]["selfgen"])
            if "error" in g:
                return g
            return call(c, arm, probe, build(c, arm, "calc", a.setting, prior_text=g["text"].strip()), CFG["max_tokens"]["calc"],
                        selfgen_ok=selfgen_ok(c, g))
        return call(c, arm, probe, build(c, arm, probe, a.setting), CFG["max_tokens"][probe])

    gen_locks = {c["case_id"]: threading.Lock() for c in cases}
    # Every stored fixed-prompt answer is checked against the prompt the current code would send.
    for c, arm, probe in jobs:
        if probe not in ("self", "yoked") and key(a.model, a.setting, c["case_id"], arm, probe) in done:
            call(c, arm, probe, build(c, arm, probe, a.setting), 0)
    todo = [j for j in jobs if key(a.model, a.setting, j[0]["case_id"], j[1], j[2]) not in done]
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    src = hashlib.sha256(b"".join(q.read_bytes() for q in sorted((ROOT / "src/ccp").glob("*.py")))).hexdigest()
    with open(out / "runs.jsonl", "a") as g:
        g.write(json.dumps(dict(started=time.strftime("%Y-%m-%dT%H:%M:%S%z"), model=a.model, model_sha256=digest,
                                setting=a.setting, planned=len(jobs), to_run=len(todo), git=git, source_sha256=src,
                                cases_sha256=sha(a.cases), spec_sha256=sha(a.spec), config_sha256=sha(ROOT / "configs/models.json"))) + "\n")
    print(f"{a.model} {a.setting}: {len(todo)} of {len(jobs)} to run", flush=True)
    if not todo:
        return
    with Server(a.model, a.setting, out / f"{a.model}.{a.setting}.server.log"), ThreadPoolExecutor(CFG["slots"]) as ex:
        n = 0
        for fu in as_completed([ex.submit(job, j) for j in todo]):
            fu.result(); n += 1
            if n % 50 == 0 or n == len(todo):
                el = time.time() - t0
                print(f"{n}/{len(todo)} {el:.0f}s, about {el / n * (len(todo) - n) / 60:.0f} min left", flush=True)


if __name__ == "__main__":
    main()
