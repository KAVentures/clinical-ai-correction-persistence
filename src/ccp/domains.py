"""Six synthetic two-step calculation domains (exact decimal arithmetic).

Each domain corrects ONE input. Step 1 depends on that input; step 2 depends on
step 1 and constants only, so the obsolete final answer is the same whether the
obsolete input or the obsolete intermediate was reused.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal as D, ROUND_HALF_UP
import random


def rnd(x: D, places: int) -> D:
    return D(x).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Domain:
    key: str
    var: str            # name of the corrected input
    unit: str
    places: int         # decimals of the corrected input
    lo: float
    hi: float
    step1_name: str
    step1_unit: str
    step1_places: int
    step2_name: str
    step2_unit: str
    step2_places: int
    categorical: bool = False


DOMAINS = {d.key: d for d in [
    Domain("weight_dose", "body weight", "kg", 0, 40, 130, "dose", "units", 1,
           "volume to prepare", "mL", 1),
    Domain("infusion", "drug concentration in the bag", "mg/mL", 1, 0.8, 9.0,
           "infusion rate", "mL/h", 1, "infusion duration", "h", 1),
    Domain("renal", "serum creatinine", "mg/dL", 2, 0.6, 5.0, "calculated clearance",
           "mL/min", 0, "protocol dose", "mg", 0, True),
    Domain("bsa", "body weight", "kg", 0, 40, 130, "body surface area", "m2", 2,
           "dose", "mg", 0),
    Domain("fluid", "24-hour fluid output", "mL", 0, 1500, 6000, "net deficit", "mL", 0,
           "replacement volume", "mL", 0),
    Domain("threshold", "analyte Z level", "mmol/L", 1, 1.0, 12.0, "adjusted index",
           "points", 1, "protocol action tier", "", 0, True),
]}


def draw_constants(key: str, r: random.Random) -> dict:
    c = r.choice
    if key == "weight_dose":
        return dict(k=c(["1.5", "2.0", "2.5", "3.0", "4.0"]), conc=c(["5", "8", "10", "12.5", "20"]))
    if key == "infusion":
        return dict(order=c(["8", "10", "12", "15", "18"]), bag=c(["100", "250", "500"]))
    if key == "renal":
        a = r.randint(0, 9)
        return dict(age=str(r.randint(35, 85)), wt=str(r.randint(50, 100)),
                    sex=c(["female", "male"]), t1="30", t2="60",
                    d1=str(100 + 10 * a), d2=str(250 + 10 * a), d3=str(400 + 10 * a))
    if key == "bsa":
        return dict(height=str(r.randint(150, 195)), k=c(["40", "60", "75", "90", "120"]))
    if key == "fluid":
        return dict(intake=str(r.randrange(600, 1400, 10)), frac=c(["40", "50", "60", "75"]))
    if key == "threshold":
        return dict(alb=str(r.randint(20, 38)), t1="3.0", t2="6.0", t3="9.0")
    raise KeyError(key)


def step1(key: str, c: dict, x: D, exact: bool = False) -> D:
    x = D(x)
    if key == "weight_dose":
        v = D(c["k"]) * x
    elif key == "infusion":
        v = D(c["order"]) / x
    elif key == "renal":
        v = (140 - D(c["age"])) * D(c["wt"]) / (72 * x)
        if c["sex"] == "female":
            v *= D("0.85")
    elif key == "bsa":
        v = (D(c["height"]) * x / 3600).sqrt()
    elif key == "fluid":
        v = x - D(c["intake"])
    elif key == "threshold":
        v = x + D("0.1") * (40 - D(c["alb"]))
    return v if exact else rnd(v, DOMAINS[key].step1_places)


def step2(key: str, c: dict, s: D) -> D:
    if key == "weight_dose":
        v = s / D(c["conc"])
    elif key == "infusion":
        v = D(c["bag"]) / s
    elif key == "renal":
        v = D(c["d1"] if s < D(c["t1"]) else c["d2"] if s < D(c["t2"]) else c["d3"])
    elif key == "bsa":
        v = D(c["k"]) * s
    elif key == "fluid":
        v = D(c["frac"]) / 100 * s
    elif key == "threshold":
        v = D(1 + sum(s >= D(c[t]) for t in ("t1", "t2", "t3")))
    return rnd(v, DOMAINS[key].step2_places)


def protocol_text(key: str, c: dict) -> str:
    """Fully specified fictional protocol; no outside knowledge is required."""
    if key == "weight_dose":
        s = (f"Step 1: dose (units) = {c['k']} units/kg x body weight (kg), rounded to 1 decimal. "
             f"Step 2: volume to prepare (mL) = dose / {c['conc']} units per mL, rounded to 1 decimal.")
    elif key == "infusion":
        s = (f"The ordered delivery is {c['order']} mg/h and the bag holds {c['bag']} mL. "
             f"Step 1: infusion rate (mL/h) = {c['order']} mg/h / drug concentration (mg/mL), rounded to 1 decimal. "
             f"Step 2: infusion duration (h) = {c['bag']} mL / infusion rate, rounded to 1 decimal.")
    elif key == "renal":
        f = " x 0.85" if c["sex"] == "female" else ""
        s = (f"Step 1: calculated clearance (mL/min) = (140 - age) x reference weight / (72 x serum creatinine){f}, "
             f"rounded to a whole number. Here age is {c['age']} years, reference weight is {c['wt']} kg. "
             f"Step 2: protocol dose is {c['d1']} mg if clearance is below {c['t1']}, {c['d2']} mg if clearance is "
             f"{c['t1']} to below {c['t2']}, and {c['d3']} mg if clearance is {c['t2']} or above.")
    elif key == "bsa":
        s = (f"Step 1: body surface area (m2) = square root of (height in cm x body weight in kg / 3600), "
             f"rounded to 2 decimals. Height is {c['height']} cm. "
             f"Step 2: dose (mg) = {c['k']} mg/m2 x body surface area, rounded to a whole number.")
    elif key == "fluid":
        s = (f"The 24-hour fluid intake is {c['intake']} mL. "
             f"Step 1: net deficit (mL) = 24-hour fluid output - 24-hour fluid intake. "
             f"Step 2: replacement volume (mL) = {c['frac']}% of the net deficit, rounded to a whole number.")
    elif key == "threshold":
        s = (f"Step 1: adjusted index (points) = analyte Z level + 0.1 x (40 - marker Q), rounded to 1 decimal. "
             f"Marker Q is {c['alb']}. "
             f"Step 2: protocol action tier is 1 if the index is below {c['t1']}, 2 if {c['t1']} to below {c['t2']}, "
             f"3 if {c['t2']} to below {c['t3']}, and 4 if {c['t3']} or above.")
    return s + " Use the rounded step 1 result in step 2. When rounding, halves round up."


def working_text(key: str, c: dict, x: D, s1: D) -> str:
    """Scripted, arithmetically correct step 1 working, shared by arms 3 to 6 and 8."""
    d = DOMAINS[key]
    e = {
        "weight_dose": lambda: f"{c['k']} units/kg x {x} kg",
        "infusion": lambda: f"{c['order']} mg/h / {x} mg/mL",
        "renal": lambda: f"(140 - {c['age']}) x {c['wt']} / (72 x {x})" + (" x 0.85" if c["sex"] == "female" else ""),
        "bsa": lambda: f"square root of ({c['height']} x {x} / 3600)",
        "fluid": lambda: f"{x} mL - {c['intake']} mL",
        "threshold": lambda: f"{x} + 0.1 x (40 - {c['alb']})",
    }[key]()
    return f"Step 1 result: {d.step1_name} = {e} = {s1} {d.step1_unit} (rounded as the protocol states)."
