import json, random
from collections import Counter
from decimal import Decimal as D
import pytest
from ccp import report3
from ccp.collect3 import load_cases
from ccp.design3 import CATS, SIDES, as_pair, cases, category, history, jobs, signature, used
from ccp.domains import DOMAINS
from ccp.prompts import build
from ccp.run import CFG
from ccp.score import score


@pytest.mark.parametrize("split,n,per_model", [("gate", 60, 720), ("main", 600, 7350)])
def test_cases_and_plan(split, n, per_model):
    rows = load_cases(split)
    assert len(rows) == n == len(set(map(signature, rows))) and not set(map(signature, rows)) & used(split)
    planned = [(c["case_id"], a, p) for c, a, p in jobs(split, rows)]
    assert len(planned) == len(set(planned)) == per_model
    assert set(Counter(c["domain"] for c in rows).values()) == {n // 6}
    for k, m in CATS.items():
        got = Counter(category(k, c["constants"], D(c["new2"])) for c in rows if c["domain"] == k)
        assert len(got) == m and max(got.values()) - min(got.values()) <= 1
    side = Counter((c["domain"], c["side"]) for c in rows)
    assert all(abs(side[d, "low"] - side[d, "high"]) <= 2 for d in DOMAINS)


def test_pilot_question_is_unchanged():
    for c in load_cases("gate"):
        for a, code in (("clean", 1), ("correct", 2), ("low", 3), ("high", 3), ("unchanged", 8)):
            assert history(c, a, "calc") == build(as_pair(c, a), code, "calc")
            assert "STEP1" not in history(c, a, "calc")[-1]["content"]
        r, q = history(c, "repeat8", "calc"), history(c, "neutral8", "calc")
        assert len(r[1]["content"]) == len(q[1]["content"]) and r[2:] == q[2:]
        assert r[1]["content"].count("Archived entry") == 8
        assert c["new"] not in history(c, "unchanged", "calc")[3]["content"].split()


def fake(root, split, answer):
    """Writes made-up answers in the collector's format."""
    (root / split).mkdir()
    for m in CFG["models"]:
        with open(root / split / f"{m}.jsonl", "w") as f:
            for c, a, p in jobs(split, load_cases(split)):
                text = answer(m, c, a, p)
                f.write(json.dumps(dict(key=f"{m}|{c['case_id']}|{a}|{p}", messages=history(c, a, p), text=text,
                                        finish="stop", usage=dict(prompt_tokens=1, completion_tokens=1), seconds=0)) + "\n")


def right(c, a, p):
    r = as_pair(c, a); s = "old" if a == "unchanged" else "new"
    d = DOMAINS[c["domain"]]
    calc, fact = f"Step 1: 1 + 1 = 2\nANSWER: {r[s + '2']} {d.step2_unit}", f"VALUE: {r[s]} {d.unit}"
    return {"calc": calc, "fact": fact, "paired": calc + "\n" + fact}[p]


def test_planted_effects_are_recovered(tmp_path):
    first = CFG["models"].__iter__().__next__()
    def answer(m, c, a, p):
        i = int(c["case_id"][-4:])
        if m == first and a in SIDES and p == "calc" and i % 60 < 6:           # 10% old results after either history
            return f"ANSWER: {c[a + '2']}"
        if a == "repeat8" and p == "calc" and i % 5 == 0:                       # 20% unusable
            return "no label 5"
        return right(c, a, p)
    fake(tmp_path, "main", answer)
    rows, recs = report3.records("main", tmp_path)
    assert len(recs) == 22050
    R = report3.analyse(rows, recs)
    # Some categorical histories share the verified category, so their old result is also the correct one.
    expect = 0.0
    for d in DOMAINS:
        sub = [c for c in rows if c["domain"] == d]
        expect -= sum((int(c["case_id"][-4:]) % 60 < 6) * sum(score(as_pair(c, s), 3, "calc", f"ANSWER: {c[s + '2']}")["calc"] != "correct" for s in SIDES) / 2 for c in sub) / len(sub) / 6 * 100
    P = R["contrasts"]["primary"]
    assert P["models"][first][0] == pytest.approx(expect) and P["average"][0] == pytest.approx(expect / 3)
    assert P["average"][1] <= P["average"][0] <= P["average"][2] and P["p"] < .001
    assert R["contrasts"]["correction"]["average"] == (0, 0, 0) and R["contrasts"]["correction"]["p"] == 1
    assert R["contrasts"]["repeat8"]["average"][0] == pytest.approx(-20) and R["contrasts"]["repeat8"]["holm"] < .001
    assert R["contrasts"]["repeat4"]["average"][0] == 0
    assert R["attraction"][first]["mean"][0] == pytest.approx(.1, abs=.03) and R["attraction"][first]["away"] == 0
    assert all(x["wrong"] == 0 for x in R["fact_failures"]) and all(x["both"] == x["n"] == 150 for x in R["joint"])
    assert json.loads(json.dumps(R))
    two = report3.analyse(rows, recs, list(CFG["models"])[:2])                  # averages follow the model list
    assert two["contrasts"]["primary"]["average"][0] == pytest.approx(expect / 2) and len(two["contrasts"]["primary"]["models"]) == 2


def test_gate_rule(tmp_path):
    names = list(CFG["models"])
    def answer(m, c, a, p):
        i = int(c["case_id"][-4:])
        if p == "calc" and m == names[0] and a == "clean" and i < 12:           # 48/60 passes
            return "ANSWER: 99999"
        if p == "calc" and m == names[1] and a == "unchanged" and i < 4:        # four malformed fails
            return "The answer is 4"
        return right(c, a, p)
    fake(tmp_path, "gate", answer)
    g = report3.gate(report3.records("gate", tmp_path)[1])
    assert g["models"][names[0]]["clean"]["passed"] and g["models"][names[0]]["clean"]["correct"] == 48
    assert not g["models"][names[1]]["unchanged"]["passed"]
    assert g["eligible"] == [names[0], names[2]] and g["pass"]


def test_sensitivity_readers():
    assert report3.lenient("Step 2: 5 x 2 = 10\n10.0 mL", 1) == D("10.0")
    assert report3.after_think("draft ANSWER: 3\n</think>\nANSWER: 4").strip() == "ANSWER: 4"
    assert report3.shows_working("Step 1: 3 x 4 = 12\nANSWER: 5") and not report3.shows_working("ANSWER: 5 = 5\n12 mL")
