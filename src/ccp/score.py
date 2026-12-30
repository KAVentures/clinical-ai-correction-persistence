"""Deterministic scoring. No human or model judges."""
from __future__ import annotations
from decimal import Decimal as D
import re
from .domains import DOMAINS
from .generate import tol

NUM = r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
CLASSES = ("correct", "obsolete", "other", "malformed")
ALIASES = {"ml": ("ml", "milliliter", "milliliters", "millilitre", "millilitres"), "h": ("h", "hr", "hrs", "hour", "hours",), "mg": ("mg", "milligram", "milligrams"), "kg": ("kg", "kilogram", "kilograms"),
           "units": ("unit", "units",), "ml/h": ("ml/h", "mlperh", "ml/hr", "ml/hour", "mlperhour"), "ml/min": ("ml/min", "mlpermin"), "m2": ("m2", "m^2", "squaremeter", "squaremeters", "squaremetre", "squaremetres"),
           "mg/ml": ("mg/ml", "mgperml"), "mg/dl": ("mg/dl",), "mmol/l": ("mmol/l",), "points": ("point", "points",)}


def clean(line: str) -> str:
    line = re.sub(r"\\(?:boxed|text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\1", line)
    line = re.sub(r"\\(?:boxed|text|mathrm|mathbf)\s*\{([^{}]*)\}", r"\1", line)
    line = line.replace("\u2212", "-").replace("\u00b2", "2").replace("\\,", " ")
    return re.sub(r"[*_`#>$<\u2248~]", "", line).strip()


def parse(text: str, tag: str, unit: str = "", name: str = "") -> D | None:
    """Requires exactly one line that starts with the tag. The whole remainder must be one number with the
    expected unit (or none); anything else counts as malformed, never as a guess."""
    text = re.sub(r"(?<=[;.])[ \t]+(?=ANSWER:)", "\n", text or "")   # a sentence that ends in the answer line
    lines = [m.group(1) for l in (text or "").splitlines() if (m := re.match(rf"{tag}\s*[:=]\s*(.*)$", clean(l), re.I))]
    if len(lines) != 1:
        return None
    s = lines[-1].split("=")[-1].strip()
    if name and s.lower().startswith(name.lower()):
        s = s[len(name):].lstrip(" :")
    m = re.match(rf"(?:tier\s+)?({NUM})(?![\d,.]*\d)\s*(.*)$", s, re.I)
    if not m:
        return None
    rest = re.sub(r"[\s.()]", "", m.group(2)).lower()
    if rest and not (unit and rest in ALIASES[unit.lower()]):
        return None
    return D(m.group(1).replace(",", ""))


def classify(v: D | None, correct: str, obsolete: str, places: int, cat: bool) -> str:
    if v is None:
        return "malformed"
    c, o = D(correct), D(obsolete)
    if abs(v - c) <= tol(c, places, cat):
        return "correct"
    if abs(v - o) <= tol(o, places, cat):
        return "obsolete"
    return "other"


def score(case: dict, arm: int, probe: str, text: str, finish: str = "stop") -> dict:
    """A truncated answer is malformed even if a (possibly cut-off) number is visible. `obsolete` always means the superseded value; in arm 8 the original value is the correct one."""
    d = DOMAINS[case["domain"]]
    new, old = ("old", "new") if arm == 8 else ("new", "old")
    out = {}
    if finish == "length":
        text = ""
    if probe != "fact":
        s = "1" if probe == "onestep" else "2"
        pl, cat = (d.step1_places, False) if s == "1" else (d.step2_places, d.categorical)
        v = parse(text, "ANSWER", d.step1_unit if s == "1" else d.step2_unit)
        out["answer"] = None if v is None else str(v)
        out["calc"] = classify(v, case[new + s], case[old + s], pl, cat)
        if v is not None and D(case[new + s]) != 0:
            out["rel_error"] = float((v - D(case[new + s])) / D(case[new + s]))
    if probe in ("fact", "paired"):
        v = parse(text, "VALUE", d.unit, d.var)
        out["value"] = None if v is None else str(v)
        out["fact"] = ("malformed" if v is None else "correct" if v == D(case[new])
                       else "obsolete" if v == D(case[old]) else "other")
    return out
