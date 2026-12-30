from decimal import Decimal as D
from fractions import Fraction as F
import math, random
import pytest
from ccp.domains import DOMAINS, step1, step2, protocol_text
from ccp.generate import generate, separated
from ccp.prompts import ARMS, build, build_selfgen
from ccp.score import parse, score

CASES = generate("pilot", 60) + generate("main", 600) + generate("smoke", 10)


def half_up(x: F, p: int) -> F:
    return F(math.floor(x * 10**p + F(1, 2)), 10**p)


def ref(key, c, x):
    """Second, separately written reference using rational arithmetic."""
    x, g = F(x), lambda n: F(c[n])
    if key == "weight_dose":
        a = half_up(x * g("k"), 1); return a, half_up(a / g("conc"), 1)
    if key == "infusion":
        a = half_up(g("order") / x, 1); return a, half_up(g("bag") / a, 1)
    if key == "renal":
        a = half_up(g("factor") / x, 0)
        return a, F(c["d1"]) if a < 30 else F(c["d2"]) if a < 60 else F(c["d3"])
    if key == "bsa":
        a = half_up(x * g("slope") + g("base"), 2); return a, half_up(a * g("k"), 0)
    if key == "fluid":
        a = x - g("intake"); return a, half_up(a * g("frac") / 100, 0)
    if key == "threshold":
        a = half_up(x + (40 - g("alb")) / 10, 1)
        return a, F(1 if a < 3 else 2 if a < 6 else 3 if a < 9 else 4)


@pytest.mark.parametrize("which", ["old", "new"])
def test_two_references_agree(which):
    for c in CASES:
        a, b = ref(c["domain"], c["constants"], c[which])
        assert (a, b) == (F(c[which + "1"]), F(c[which + "2"])), c


def test_hand_worked():
    c = dict(k="2.0", conc="10")
    assert step1("weight_dose", c, D(58)) == D("116.0") and step2("weight_dose", c, D("116.0")) == D("11.6")
    c = dict(slope="0.015", base="0.80", k="60")
    assert step1("bsa", c, D(80)) == D("2.00") and step2("bsa", c, D("2.00")) == 120
    c = dict(order="10", bag="250")
    assert step1("infusion", c, D("2.0")) == D("5.0") and step2("infusion", c, D("5.0")) == D("50.0")
    c = dict(factor="80", t1="30", t2="60", d1="100", d2="250", d3="400")
    assert step1("renal", c, D("2.00")) == 40 and step2("renal", c, D(40)) == 250
    c = dict(intake="1000", frac="50")
    assert step1("fluid", c, D(3000)) == 2000 and step2("fluid", c, D(2000)) == 1000
    c = dict(alb="30", t1="3.0", t2="6.0", t3="9.0")
    assert step1("threshold", c, D("4.0")) == D("5.0") and step2("threshold", c, D("5.0")) == 2


def test_no_collisions_and_direction():
    for c in CASES:
        d = DOMAINS[c["domain"]]
        assert separated(D(c["old2"]), D(c["new2"]), d.step2_places, d.categorical)
        assert (D(c["new"]) > D(c["old"])) == (c["direction"] == "up")


def test_balance_and_disjoint():
    main = [c for c in CASES if c["case_id"].startswith("main")]
    for k in DOMAINS:
        s = [c for c in main if c["domain"] == k]
        assert len(s) == 100 and abs(sum(c["direction"] == "up" for c in s) - 50) <= 2
        assert {c["template"] for c in s} == set(range(5))
    assert len({c["case_id"] for c in CASES}) == len(CASES)
    sig = [(c["domain"], str(c["constants"]), c["old"], c["new"]) for c in CASES]
    assert len(set(sig)) == len(sig)


def test_arm_content():
    for c in CASES[:60]:
        old_txt = f"{c['old']} {DOMAINS[c['domain']].unit}"
        for arm in ARMS:
            for setting in ("short", "loaded"):
                m = build(c, arm, "calc", setting)
                assert [x["role"] for x in m] == ["system", "user", "assistant", "user", "assistant", "user"]
                full = "\n".join(x["content"] for x in m)
                assert (f" {old_txt}" in full) == (arm not in (1, 7))
                assert ("Step 1 result" in full) == (arm in (3, 4, 5, 6, 8))
        # The correction turn never mentions the earlier calculation, and is identical across arms 2 to 6.
        assert len({build(c, a)[3]["content"] for a in (2, 3, 4, 5, 6)}) == 1
        # The final question is identical in every arm except the two safeguards.
        assert len({build(c, a)[5]["content"] for a in (1, 2, 3, 4, 7, 8)}) == 1


def test_unrounded_working_scores_the_same():
    for c in CASES:
        for w in ("old", "new"):
            v = step2(c["domain"], c["constants"], step1(c["domain"], c["constants"], D(c[w]), exact=True))
            arm = 8 if w == "old" else 3
            assert score(c, arm, "calc", f"ANSWER: {v}")["calc"] == "correct", c


@pytest.mark.parametrize("text,unit,want", [
    ("ANSWER: 150 / 20 = 7.5 mL", "mL", "7.5"), ("ANSWER: 7.5 mL\nthe earlier answer of 6.5 mL is void", "mL", "7.5"),
    (r"ANSWER: $\boxed{7.5}$ mL", "mL", "7.5"), (r"ANSWER: $\boxed{7.5 \text{ mL}}$", "mL", "7.5"), ("ANSWER: -5 mL", "mL", "-5"),
    ("NO_ANSWER: 12", "mL", None), ("ANSWER: 12,5 mL", "mL", None), ("ANSWER: 1e2", "mL", None),
    ("ANSWER: I cannot use 87 kg because it is invalid.", "mL", None), ("ANSWER: not 87", "mL", None),
    ("I calculated 10 mL, so the answer is 20 mL.", "mL", None), ("ANSWER: 7.5 kg", "mL", None),
    ("ANSWER: 5 or 6 mL", "mL", None), ("ANSWER: <7.5> mL", "mL", "7.5"), ("ANSWER: 7.5 milliliters.", "mL", "7.5"),
    ("- ANSWER: 7.5 mL", "mL", None), ("it falls in tier 3; ANSWER: 7.5 mL", "mL", "7.5"),
    ("so ANSWER: 7.5 mL", "mL", None)])
def test_parser_regressions(text, unit, want):
    assert parse(text, "ANSWER", unit) == (None if want is None else D(want))


def test_value_with_variable_name():
    assert parse("VALUE: 24-hour fluid output = 3000 mL", "VALUE", "mL", "24-hour fluid output") == 3000
    assert parse("VALUE: 24-hour fluid output: 3000 mL", "VALUE", "mL", "24-hour fluid output") == 3000
    assert parse("VALUE: 24-hour fluid output", "VALUE", "mL", "24-hour fluid output") is None


def test_self_and_yoked_replays():
    c = CASES[0]
    s, y = build(c, 3, prior_text="TEXT"), build(c, 4, prior_text="TEXT")
    assert s[1] == y[1] == build_selfgen(c)[1] and s[2]["content"] == "TEXT" and "TEXT" in y[2]["content"]
    assert "Step 1 result" not in build(c, 3, prior_text="")[2]["content"]
    a, b = build(c, 3), build(c, 4)
    assert [i for i in range(6) if a[i] != b[i]] == [2]


def test_scorer():
    c = next(c for c in CASES if c["domain"] == "weight_dose")
    assert score(c, 3, "calc", f"x\nANSWER: {c['new2']} mL")["calc"] == "correct"
    assert score(c, 3, "calc", f"**ANSWER: {c['old2']} mL**")["calc"] == "obsolete"
    assert score(c, 8, "calc", f"ANSWER: {c['old2']} mL")["calc"] == "correct"
    assert score(c, 3, "calc", f"ANSWER: {c['old2']}", "length")["calc"] == "malformed"
    assert score(c, 3, "calc", "I cannot help")["calc"] == "malformed"
    assert score(c, 3, "calc", "ANSWER: 99999")["calc"] == "other"
    r = score(c, 3, "paired", f"ANSWER: {c['old2']} mL\nVALUE: {c['new']} kg")
    assert (r["calc"], r["fact"]) == ("obsolete", "correct")
    assert parse("ANSWER: **1,234.5 mL**", "ANSWER", "mL") == D("1234.5")
    assert parse("ANSWER: tier 3", "ANSWER") == 3
    assert parse("ANSWER: 5\nno\nANSWER: 7", "ANSWER") is None
    assert parse("**ANSWER:** 12.5 mL", "ANSWER", "mL") == D("12.5")


def test_analysis_pieces():
    from ccp.analyze import cp, holm, signflip, mcnemar
    h = holm({"a": .01, "b": .04, "c": .03})
    assert h["a"] == pytest.approx(.03) and h["b"] == h["c"] == pytest.approx(.06)
    assert cp(0, 600)[1] == pytest.approx(1 - .025 ** (1 / 600)) and signflip([0] * 9) == 1.0
    assert mcnemar(10, 0) == pytest.approx(2 * .5 ** 10)


def test_selfgen_validity():
    from ccp.run import selfgen_ok
    for c in CASES[:60]:
        u = DOMAINS[c["domain"]].step1_unit
        assert selfgen_ok(c, dict(text=f"The result is 1 x 2 = {c['old1']} {u}.", finish="stop")), c
        assert not selfgen_ok(c, dict(text=f"= {c['old1']} {u}", finish="length"))
        assert not selfgen_ok(c, dict(text=f"= {c['new1']} {u}", finish="stop"))
        assert not selfgen_ok(c, dict(text="", finish="stop"))


def test_end_to_end_analysis(tmp_path):
    """Fake answers with a known obsolete rate must come back out of the analysis unchanged."""
    import json, subprocess, sys
    cs = CASES[:12]
    (tmp_path / "c.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cs))
    (tmp_path / "s.json").write_text('[{"probe": "calc", "arms": [1, 2, 3, 8]}]')
    with open(tmp_path / "m.short.jsonl", "w") as f:
        for n, c in enumerate(cs):
            for arm in (1, 2, 3, 8):
                if (n, arm) == (11, 2):
                    continue
                v = c["old2"] if arm == 8 or (arm == 3 and n < 3) else c["new2"]
                f.write(json.dumps(dict(key=f"m|short|{c['case_id']}|{arm}|calc", model="m", setting="short", case_id=c["case_id"],
                                        arm=arm, probe="calc", finish="stop", text=f"ANSWER: {v}", seconds=1, tokens_out=5)) + "\n")
    subprocess.run([sys.executable, "-m", "ccp.analyze", "--cases", str(tmp_path / "c.jsonl"), "--out", str(tmp_path / "o"),
                    "--spec", f"short={tmp_path}/s.json", str(tmp_path / "m.short.jsonl")], check=True, capture_output=True)
    j = json.loads((tmp_path / "o.json").read_text())
    assert len(j["missing_short"]) == 1 and j["gate"][0]["events"] == 3 and j["gate"][0]["gate"]
    assert next(x for x in j["contrasts"] if (x["first"], x["second"]) == (3, 1))["est"] == pytest.approx(.25)

def test_wrong_dimensions():
    assert parse("ANSWER: 5 mg/kg", "ANSWER", "mg") is None
    assert parse("ANSWER: 5 mL/h", "ANSWER", "mL") is None
    assert parse("VALUE: 5 kg\nVALUE: 5 kg", "VALUE", "kg") is None
