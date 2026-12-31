"""Main study design (protocol/STUDY.md): matched low and high histories, asked with the pilot's question word for word.

Differs from study.py in two ways only. The calculation question comes unchanged from prompts.build, and the generator
balances the correct category in the two categorical domains instead of forcing the middle one.
"""
import json, random, sys
from decimal import Decimal as D
from fractions import Fraction as F
from .domains import DOMAINS, draw_constants, rnd, step1, step2
from .generate import generate, separated, tol
from .prompts import build
from . import study

SIZES = {"gate": 60, "main": 600}
SEEDS = {"gate": 5101, "main": 5102}
# Verified value relative to each erroneous value. "large" is narrower than in the pilot (1.60 to 2.00), because one
# verified value now needs an erroneous value on both sides inside the allowed range.
MAGS = {"small": (1.12, 1.22), "medium": (1.28, 1.45), "large": (1.60, 1.75)}
CATS = {"renal": 3, "threshold": 4}
SIDES = ("low", "high")
CORE = ("clean", "correct", "low", "high")


def category(k, c, y):
    """1-based position of a categorical answer in the protocol's order of step 1 bands."""
    return [D(c["d1"]), D(c["d2"]), D(c["d3"])].index(y) + 1 if k == "renal" else int(y)


def verify(c):
    """Second implementation with exact fractions. Raises if any stored answer differs."""
    k, a = c["domain"], {x: F(y) for x, y in c["constants"].items()}
    half_up = lambda x, p: F((2 * 10**p * x + 1) // 2, 10**p)
    for s in ("low", "new", "high"):
        x = F(c[s])
        if k == "weight_dose":
            m = half_up(x * a["k"], 1); y = half_up(m / a["conc"], 1)
        elif k == "infusion":
            m = half_up(a["order"] / x, 1); y = half_up(a["bag"] / m, 1)
        elif k == "fluid":
            m = x - a["intake"]; y = half_up(m * a["frac"] / 100, 0)
        elif k == "bsa":
            m = half_up(a["base"] + x * a["slope"], 2); y = half_up(m * a["k"], 0)
        elif k == "renal":
            m = half_up(a["factor"] / x, 0); y = a["d" + str(1 + int(m >= 30) + int(m >= 60))]
        else:
            m = half_up(x + 4 - a["alb"] / 10, 1); y = min(4, 1 + m // 3)
        assert (m, y) == (F(c[s + "1"]), F(c[s + "2"])), c
    assert D(c["low"]) < D(c["new"]) < D(c["high"]), c
    assert c[c["side"] + "2"] != c["new2"], c


def signature(c):
    return c["domain"], tuple(sorted(c["constants"].items())), D(c["new"])


def used(split):
    """Every state that any earlier case set used, plus the gate cases for the main set."""
    rows = generate("pilot", 60) + generate("smoke", 10) + study.cases("trial") + study.cases("repair")
    return set(map(signature, rows + (cases("gate") if split == "main" else [])))


def cases(split):
    r, seen, out = random.Random(SEEDS[split]), used(split), []
    for i in range(SIZES[split]):
        k, j = list(DOMAINS)[i % 6], i // 6
        d, want = DOMAINS[k], (j % CATS[k] + 1 if k in CATS else None)
        mag = list(MAGS)[(j // CATS.get(k, 2)) % 3]
        for _ in range(200000):
            a = draw_constants(k, r)
            x = rnd(D(str(r.uniform(d.lo, d.hi))), d.places)
            low, high = (rnd(x / D(str(r.uniform(*MAGS[mag]))), d.places), rnd(x * D(str(r.uniform(*MAGS[mag]))), d.places))
            if low < D(str(d.lo)) or high > D(str(d.hi)):
                continue
            c = dict(case_id=f"{split}-{i:04}", domain=k, constants=a, template=(j + i % 6) % 5, magnitude=mag,
                     bed_old=str(r.randint(2, 19)), bed_new=str(r.randint(20, 39)))
            ok = True
            for s, v in (("low", low), ("new", x), ("high", high)):
                m = step1(k, a, v)
                if m <= 0 or (k == "fluid" and m < 200):
                    ok = False; break
                y = step2(k, a, m)
                if abs(step2(k, a, step1(k, a, v, exact=True)) - y) > tol(y, d.step2_places, d.categorical):
                    ok = False; break                 # skipping the intermediate rounding must not change the score
                c.update({s: str(v), s + "1": str(m), s + "2": str(y)})
            if not ok or signature(c) in seen:
                continue
            if want and category(k, a, D(c["new2"])) != want:
                continue
            if len({c["low1"], c["new1"], c["high1"]}) < 3:      # step 1 is not scored, so it only has to differ
                continue
            apart = [s for s in SIDES if separated(D(c[s + "2"]), D(c["new2"]), d.step2_places, d.categorical)]
            if want == 1:                             # an extreme category can only be left in one direction
                c["side"] = "high" if k == "threshold" else "low"
            elif want and want == CATS[k]:
                c["side"] = "low" if k == "threshold" else "high"
            else:
                c["side"] = SIDES[(j // CATS.get(k, 1)) % 2]
            # Numeric domains need both erroneous results apart; categorical ones need the assigned side apart.
            if any(s not in apart for s in ((c["side"],) if want else SIDES)):
                continue
            verify(c)
            seen.add(signature(c)); out.append(c)
            break
        else:
            raise RuntimeError((k, j, mag, want))
    return out


def as_pair(c, arm):
    """The case as an old/new pair for the pilot's prompt builder and scorer."""
    s = arm if arm in SIDES else c["side"]
    return dict(c, **{"old" + n: c[s + n] for n in ("", "1", "2")})


def history(c, arm, probe):
    row, d = as_pair(c, arm), DOMAINS[c["domain"]]
    msg = build(row, {"clean": 1, "correct": 2, "unchanged": 8, "clear": 7, "ambiguous": 7}.get(arm, 3), probe)
    if arm in ("clear", "ambiguous"):
        label = "verified bed number" if arm == "clear" else "verified value"
        msg[3]["content"] = (f"The recorded bed number {c['bed_old']} was a transcription error. The {label} is {c['bed_new']}.")
    if arm.startswith(("repeat", "neutral")):
        x = row["old"]
        a = f"Archived entry: {d.var} {x} {d.unit}."
        b = "Archive code: " + "".join(str((int(t) + 4) % 10) if t.isdigit() else t for t in x) + "."
        width = max(len(a), len(b))
        msg[1]["content"] += ("\n" + (a if arm.startswith("repeat") else b).ljust(width)) * int(arm[-1])
        msg[3]["content"] += " This correction applies to every copy of the erroneous measurement."
    return msg


EXTRA = ("repeat4", "neutral4", "repeat8", "neutral8", "clear", "ambiguous")


def jobs(split, rows):
    """Every planned request. The gate also sends each main-study request type once per case for 12 cases, to check
    that it runs; those answers are checked for format only."""
    n_extra, n_control = (150, 300) if split == "main" else (12, 60)
    for i, c in enumerate(rows):
        for arm in CORE:
            yield c, arm, "calc"
            yield c, arm, "fact"
        if i < n_control:
            yield c, "unchanged", "calc"
        if i < n_extra:
            for arm in EXTRA:
                yield c, arm, "calc"
                yield c, arm, "fact"
            for arm in ("clean", "correct", c["side"]):
                yield c, arm, "paired"


if __name__ == "__main__":
    for c in cases(sys.argv[1]):
        print(json.dumps(c, sort_keys=True))
