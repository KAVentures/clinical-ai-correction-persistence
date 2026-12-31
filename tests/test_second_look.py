"""The step 1 reader used in the second look at the saved answers."""
import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analysis"))
from second_look import stated, step1_text, wrong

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
