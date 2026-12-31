import json
from ccp.design3 import signature
from ccp.followup import ARMS, CASES, cases, history


def test_followup_cases_are_new_and_histories_differ_only_in_the_earlier_working():
    rows = [json.loads(l) for l in CASES.open()]
    assert rows == cases() and len(rows) == 200
    seen = {signature(json.loads(l)) for f in ("gate", "main") for l in open(f"data/{f}.jsonl")}
    assert not seen & set(map(signature, rows)) and len(set(map(signature, rows))) == 200
    for c in rows:
        h = {a: history(c, a) for a in ARMS}
        assert len({json.dumps(x) for x in h.values()}) == 4
        for a, b in (("compact", "stepwise"), ("clean", "other")):
            assert [i for i in range(6) if h[a][i] != h[b][i]] == [2]
        w = c[c["side"]]
        assert f"{w} " in h["other"][2]["content"] and h["clean"][1] == h["other"][1]
        for a in ("compact", "stepwise"):
            assert c[c["side"] + "1"] in h[a][2]["content"]
