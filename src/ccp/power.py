"""Simulated power for the pooled primary test, with correlated models. Usage: python -m ccp.power"""
import argparse
import numpy as np
from scipy.stats import norm


def power(n, p3, p1, rho=0.3, models=3, reps=2000, seed=5):
    """Gaussian-copula events shared across models; z test on case means (close to the permutation test at these n)."""
    r = np.random.default_rng(seed); hit = 0
    for _ in range(reps):
        d = np.zeros(n)
        for p in ((p3, 1), (p1, -1)):
            z = np.sqrt(rho) * r.standard_normal((n, 1)) + np.sqrt(1 - rho) * r.standard_normal((n, models))
            d += p[1] * (z < norm.ppf(p[0])).mean(1)
        s = d.std(ddof=1)
        hit += s > 0 and d.mean() / (s / n ** .5) > norm.ppf(.975)
    return hit / reps


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--n", type=int, nargs="*", default=[300, 600, 900, 1200]); a = p.parse_args()
    pairs = [(.01, .001), (.02, .001), (.02, .005), (.03, .01), (.04, .02), (.05, .01)]
    print("| Arm 3 rate | Comparator rate | " + " | ".join(f"n={n}" for n in a.n) + " |"); print("|---:|---:|" + "---:|" * len(a.n))
    for x, y in pairs:
        print(f"| {x:.1%} | {y:.1%} | " + " | ".join(f"{power(n, x, y):.0%}" for n in a.n) + " |")
