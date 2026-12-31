"""The step 1 reader used for the written working."""
import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from working import stated, step1_text, written, wrong

TIER = {"domain": "threshold", "new1": "2.6"}


def test_step1_reader():
    good = "Step 1: index = 2.2 + 0.1 x (40 - 36) = 2.2 + 0.4 = 2.6 (rounded to 1 decimal)\nStep 2: tier 1\nANSWER: 1"
    bad = "Step 1: index = 2.2 + 0.1 x (40 - 36) = 3.6 points (rounded to 1 decimal)\nStep 2: tier 2.6\nANSWER: 2"
    assert not wrong(good, TIER) and stated(good, TIER) == D("2.6")
    assert wrong(bad, TIER) and stated(bad, TIER) == D("3.6")


def test_rounding_and_missing_step():
    fluid = {"domain": "bsa", "new1": "1.63"}
    assert not wrong("Step 1: 0.012 x 76 + 0.72 = 1.632 m2\nStep 2: x", fluid)
    assert step1_text("ANSWER: 4") == "" and not wrong("ANSWER: 4", TIER)


def test_written_counts_wrong_intermediates():
    bsa = {"domain": "bsa", "new1": "1.63", "new": "76", "constants": {"slope": "0.012", "base": "0.72"}}
    assert written("Step 1: 0.012 x 76 + 0.72 = 0.912 + 0.72 = 1.632\nStep 2: x", bsa)
    assert written("Step 1: 0.012 x 76 + 0.72 = 1.152 + 0.72 = 1.872\nStep 2: x", bsa)
    assert not written("Step 1: 0.012 x 76 + 0.72 = 1.512\nStep 2: x", bsa)
    assert written("Step 1: x", {"domain": "renal"}) is None
    assert not written("Step 1: 0.012 x 70 + 0.42 = 0.84 m2\nStep 2: x", {**bsa, "new": "70", "new1": "1.26"})
