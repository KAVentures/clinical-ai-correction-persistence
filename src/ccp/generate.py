"""Seeded generator of balanced base cases. Pilot, smoke and main use disjoint seeds and IDs."""
from __future__ import annotations
from decimal import Decimal as D
import argparse, json, random
from .domains import DOMAINS, draw_constants, step1, step2, rnd

SEEDS = {"smoke": 1001, "pilot": 2002, "main": 3003}
SIZES = {"smoke": 10, "pilot": 60}
MAGS = {"small": (0.12, 0.22), "medium": (0.28, 0.45), "large": (0.60, 1.00)}
N_TEMPLATES = 5


def tol(value: D, places: int, categorical: bool) -> D:
    """Scoring tolerance: one unit in the last place or 0.5%, whichever is larger; exact for categories."""
    if categorical:
        return D(0)
    return max(D(1).scaleb(-places), abs(value) * D("0.005"))


def separated(a: D, b: D, places: int, cat: bool) -> bool:
    return a != b if cat else abs(a - b) > 3 * (tol(a, places, cat) + tol(b, places, cat))


def make_case(cid: str, key: str, direction: str, mag: str, template: int, r: random.Random) -> dict:
    d = DOMAINS[key]
    for _ in range(20000):
        c = draw_constants(key, r)
        ratio = 1 + r.uniform(*MAGS[mag])          # larger value / smaller value
        small = rnd(D(str(r.uniform(d.lo, d.hi / ratio))), d.places)
        big = rnd(small * D(str(ratio)), d.places)
        old, new = (small, big) if direction == "up" else (big, small)
        o1, n1 = step1(key, c, old), step1(key, c, new)
        if min(o1, n1) <= 0 or (key == "fluid" and min(o1, n1) < 200):
            continue
        o2, n2 = step2(key, c, o1), step2(key, c, n1)
        # Skipping the intermediate rounding must not change the score, for either value.
        if any(abs(step2(key, c, step1(key, c, x, exact=True)) - y) > tol(y, d.step2_places, d.categorical)
               for x, y in ((old, o2), (new, n2))):
            continue
        if (separated(o1, n1, d.step1_places, False) and
                separated(o2, n2, d.step2_places, d.categorical)):
            return dict(case_id=cid, domain=key, direction=direction, magnitude=mag, template=template,
                        constants=c, old=str(old), new=str(new), old1=str(o1), new1=str(n1),
                        old2=str(o2), new2=str(n2), bed_old=str(r.randint(2, 19)), bed_new=str(r.randint(20, 39)),
                        filler_seed=r.randrange(10**9))
    raise RuntimeError(f"no valid case for {key} {direction} {mag}")


def generate(split: str, n: int) -> list[dict]:
    r = random.Random(SEEDS[split])
    keys, cells = list(DOMAINS), [(dr, m) for m in MAGS for dr in ("up", "down")]
    # No patient may repeat within a split, or appear in both the pilot and the main study.
    sig = lambda c: (c["domain"], str(c["constants"]), c["old"], c["new"])
    seen = {sig(c) for s in ("smoke", "pilot") if s != split and split == "main" for c in generate(s, SIZES[s])}
    out = []
    for i in range(n):
        k, j = keys[i % len(keys)], i // len(keys)
        dr, m = cells[(j + i % len(keys)) % len(cells)]
        c = make_case(f"{split}-{i:04d}", k, dr, m, j % N_TEMPLATES, r)
        while sig(c) in seen:
            c = make_case(f"{split}-{i:04d}", k, dr, m, j % N_TEMPLATES, r)
        seen.add(sig(c))
        out.append(c)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("split", choices=SEEDS); p.add_argument("n", type=int); p.add_argument("out")
    a = p.parse_args()
    with open(a.out, "w") as f:
        for c in generate(a.split, a.n):
            f.write(json.dumps(c, sort_keys=True) + "\n")
