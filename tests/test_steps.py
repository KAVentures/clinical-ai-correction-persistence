"""Step 1 experiment: cases, conversations, reader and analysis."""
import collections, importlib.util, json, random
from decimal import Decimal as D
from pathlib import Path
import pytest
from ccp import steps as s

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_steps", ROOT / "analysis/recount_steps.py")
rec = importlib.util.module_from_spec(spec); spec.loader.exec_module(rec)
CASES = {k: [json.loads(l) for l in open(ROOT / f"data/steps_{k}.jsonl")] for k in s.SIZES}


def test_files_match_code_and_do_not_overlap():
    ids = {}
    for k, v in CASES.items():
        assert v == s.cases(k) and len(v) == 6 * s.SIZES[k]
        ids[k] = {(c["topic"], c["a"], c["b"], c["new"]) for c in v}
        assert len(ids[k]) == len(v)
    assert not ids["gate"] & ids["main"] and not ids["smoke"] & (ids["gate"] | ids["main"])


@pytest.mark.parametrize("split", s.SIZES)
def test_answers_against_second_implementation(split):
    """The recount works the answers out from the prompt text only."""
    for c in CASES[split]:
        for v in s.VARIANTS:
            for h in s.MULTI:
                (o1, o2), (n1, n2) = rec.truth(s.history(c, v, h, "text"))
                assert (o1, o2) == (rec.Q(c[v]["old"]["step1"]), rec.Q(c[v]["old"]["final"]))
                assert (n1, n2) == (rec.Q(c[v]["new"]["step1"]), rec.Q(c[v]["new"]["final"])) and n2 != o2


def test_matched_pairs_and_worked_lines():
    for c in CASES["main"]:
        t = s.TOPICS[c["topic"]]
        x = dict(a=c["a"], b=c["b"], x=c["new"])
        assert s.value(t["second"].format(i=c["one"]["new"]["exact"], **x)) == s.value(t["two"].format(**x))   # one-operation result = intermediate
        for v in s.VARIANTS:
            w = s.working(c, v, "compact")
            assert w.count("=") == 2 and f"= {c[v]['old']['step1']} points" in w
            if v == "two":                                        # the compact line leaves the intermediate out, the stepwise line writes it
                i = c["one"]["old"]["exact"]; numbers = lambda q: {D(z) for z in s.re.findall(s.NUMBER, q)}
                assert D(i) not in numbers(w) and D(i) in numbers(s.working(c, v, "stepwise"))
                for part in s.working(c, v, "stepwise").split(". ")[:2]:
                    left, right = part.replace("Then ", "").split(" = ")
                    assert rec.calc(left) == rec.Q(right)


def test_conversations_differ_only_as_planned():
    for c in CASES["main"]:
        for v in s.VARIANTS:
            M = {h: s.history(c, v, h, "OWN") for h in s.MULTI}
            n, k, u, w, f = M[s.CN], M[s.CC], M[s.UN], M[s.UC], M[s.FC]
            assert [m["role"] for m in n] == ["system", "user", "assistant", "user", "assistant", "user"]
            assert [i for i in range(6) if n[i] != k[i]] == [2] and k[2]["content"].startswith(n[2]["content"] + " ")
            assert [i for i in range(6) if k[i] != M[s.CS][i]] == [2]
            assert [i for i in range(6) if n[i] != u[i]] == [3] and [i for i in range(6) if k[i] != w[i]] == [3]
            assert [i for i in range(6) if k[i] != f[i]] == [5]
            assert [i for i in range(6) if n[i] != M[s.CO][i]] == [1, 2] and s.history(c, v, s.CO) == M[s.CO][:2]
            assert "incorrect" not in u[3]["content"] and "error" not in u[3]["content"] and "correct" in u[3]["content"]


def test_plan():
    assert collections.Counter(1 for _ in s.plan("main"))[1] == 1440 and sum(1 for _ in s.plan("gate")) == 120
    assert sum(h == s.CN for _, _, h in s.plan("gate")) == 60


C = next(c for c in CASES["main"] if c["topic"] == "sum_after_product")
C = {**C, "a": "0.14", "b": "2.9", "new": "94", "one": {"new": {"step1": "13.2", "final": "53"}}, "two": {"new": {"step1": "16.1", "final": "64"}}}


@pytest.mark.parametrize("text,step1,written", [
    ("Step 1: 0.14 x 94 + 2.9 = 16.1 points\nStep 2: 4 x 16.1 = 64\nANSWER: 64 mg", "right", False),
    ("Step 1: 0.14 x 94 + 2.9 = 13.16 + 2.9 = 16.06 ≈ 16.1\nStep 2: 4 x 16.1 = 64\nANSWER: 64 mg", "right", True),
    ("Step 1: loading index = 0.14 × 94 + 2.9 = 15.8 points\nStep 2: 4 × 15.8 = 63", "wrong", False),
    ("**Step 1:** $0.14 \\times 94 = 13.16$; $13.16 + 2.9 = 16.06 \\rightarrow 16.1$\n\n**Step 2:** $4 \\times 16.1 = 64.4$", "right", True),
    ("**Step 1:**\n0.14 x 94 kg = 13.16\n13.16 + 2.9 = 17.06\nRounded: 17.1\n**Step 2:** 4 x 17.1", "wrong", True),
    ("Step 1: Loading index (points) = 0.14 x 94 (kg) + 2.9 = 16.06, rounded to 16.1. Step 2: Dose = 4 mg per point x 16.1 = 64", "right", False),
    ("0.14 * 94 + 2.9 = 15.0\nANSWER: 16.1 mg", "wrong", False),
    ("Step 1: use the formula\nStep 2: 4 x 16.1\nANSWER: 64 mg", "none", False),
    ("### Step 1\n\\[ 0.14 \\times 94 + 2.9 = 13.16 + 2.9 = 16.06 \\]\n### Step 2\n\\[ 4 \\times 16.1 \\]", "right", True),
])
def test_reader(text, step1, written):
    assert s.read(text, C, "two") == dict(step1=step1, written=written)


def test_single_operation_and_fraction():
    assert s.read("Step 1: 0.14 x 94 = 13.2\nStep 2: 4 x 13.2", C, "one") == dict(step1="right", written=True)
    q = {"two": {"new": {"step1": "13.6"}}}
    assert s.read("Step 1: \\frac{126 - 17}{8} = 13.625 → 13.6\nStep 2: x", q, "two") == dict(step1="right", written=False)
    assert s.read("Step 1: \\frac{126 - 17}{8} = \\frac{109}{8} = 13.625\nStep 2: x", q, "two") == dict(step1="right", written=True)


def test_analysis_finds_planted_effect(tmp_path, monkeypatch):
    """Known failure rates go in, raw answers are written and read back, and both analyses must return them."""
    rate = {h: .1 for h in s.MULTI}; rate[s.CC] = rate[s.UC] = .4; rate[s.CO] = .3
    r, models = random.Random(1), ["m1", "m2", "m3"]
    monkeypatch.setattr(s, "OUT", tmp_path / "results/steps"); (tmp_path / "results/steps/main").mkdir(parents=True); (tmp_path / "data").mkdir()
    (tmp_path / "data/steps_main.jsonl").write_text((ROOT / "data/steps_main.jsonl").read_text()); monkeypatch.chdir(tmp_path)
    seen = collections.Counter(); bad = collections.Counter()
    for m in models:
        rows = []
        for c, v, h in s.plan("main"):
            p = rate[h] if v == "two" else .1
            n = seen[m, v, h] = seen[m, v, h] + 1
            fail = int(n * p + 1e-9) > int((n - 1) * p + 1e-9); bad[m, v, h] += fail
            g = c[v]["new"]; x = D(g["step1"]) + (D("0.2") if fail else 0)
            unit = " mg" if s.TOPICS[c["topic"]]["step2"] == "dose" else ""
            rows.append(dict(key=f"{m}|{c['case_id']}|{v}|{'-'.join(h)}", messages=s.history(c, v, h, "OWN"), finish="stop", text=f"Step 1: {x} points\nStep 2: ok\nANSWER: {g['final']}{unit}"))
        (tmp_path / f"results/steps/main/{m}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    (tmp_path / "results/steps/gate.json").write_text(json.dumps({"pass": models}))
    out = s.analyse()["contrasts"]
    got = {k: out[f"step1_failed|{k}"]["average"] for k in s.CONTRASTS}
    want = dict(primary=30, update=30, operations=30, layout=-30, instruction=-30, own=20, correction=30, reason=0, single=0, stepwise_baseline=0, full_line=0, full_baseline=0, own_compact=-10)
    for k, w in want.items():
        assert abs(got[k][0] - w) < 1e-9 and got[k][1] <= w <= got[k][2], k
    assert out["step1_failed|update"]["holm"] < .01 and out["final_failed|primary"]["average"][0] == 0 and out["hidden|primary"]["average"][0] == pytest.approx(30)
    assert rec.main() == 0
