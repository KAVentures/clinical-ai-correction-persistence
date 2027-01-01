"""Independent recount of the step 1 experiment. Uses only the stored messages and answers and nothing from src/ccp.
The right results are worked out from the protocol text and the latest value that the model was shown.
usage: python analysis/recount_steps.py            (compares with results/steps/analysis.json)"""
import collections, json, math, re, sys
from fractions import Fraction as Q
from pathlib import Path


def half_up(q, places):
    k = 10 ** places
    return Q(math.floor(q * k + Q(1, 2)), k)


def calc(expr):
    """Small recursive reader for + - x / and brackets."""
    tok = re.findall(r"\d+(?:\.\d+)?|[-+x/()]", expr); pos = 0
    def atom():
        nonlocal pos
        t = tok[pos]; pos += 1
        if t == "(":
            v = add(); pos += 1
            return v
        return Q(t)
    def mul():
        nonlocal pos
        v = atom()
        while pos < len(tok) and tok[pos] in "x/":
            op = tok[pos]; pos += 1; w = atom(); v = v * w if op == "x" else v / w
        return v
    def add():
        nonlocal pos
        v = mul()
        while pos < len(tok) and tok[pos] in "+-":
            op = tok[pos]; pos += 1; w = mul(); v = v + w if op == "+" else v - w
        return v
    return add()


def truth(messages):
    """Right step 1 and final results for the first and the latest value in the conversation."""
    user = [m["content"] for m in messages if m["role"] == "user"]
    rule = user[0]; chart = rule.split("Protocol (fictional).")[0]
    name, unit, formula = None, None, re.search(r"Step 1: [^=]+= (.*), rounded to 1 decimal\. Step 2", rule)[1]
    name, unit = re.search(r"((?!x )[A-Za-z0-9-]*[A-Za-z](?: [A-Za-z]+)*) \((kg|g/L|mL/h|U/L|mL|mmol/L)\)", formula).groups()
    number = lambda t: re.findall(rf"(\d+) {re.escape(unit)}(?![/\w])", t)
    first, = set(number(chart)); later = number(user[1]); latest, = set(later) - {first}
    def results(x):
        s1 = half_up(calc(formula.replace(f"{name} ({unit})", x)), 1)
        if "action tier" in rule:
            cut = [Q(z) for z in re.search(r"below (\d+\.\d), 2 if .* below (\d+\.\d), 3 if .* below (\d+\.\d)", rule).groups()]
            return s1, Q(1 + sum(s1 >= z for z in cut))
        return s1, half_up(Q(re.search(r"= (\d+) mg per point", rule)[1]) * s1, 0)
    return results(first), results(latest)


def clean(text):
    for a, b in {"\\times": "*", "\\cdot": "*", "×": "*", "·": "*", "÷": "/", "−": "-", "–": "-", "\\approx": "=", "≈": "=", "**": "", "$": "", "`": "", "\\": ""}.items():
        text = text.replace(a, b)
    return re.sub(r"(\d),(\d\d\d)\b", r"\1\2", text)


def first_step(text):
    lines, keep, on = clean(text).split("\n"), [], False
    labelled = any(re.search(r"step\s*1\b", l, re.I) for l in lines)
    for l in lines:
        if re.match(r"\W*answer\W*:", l, re.I):
            break
        if on and re.match(r"\W*step\s*2\b", l, re.I):
            break
        if re.search(r"step\s*1\b", l, re.I) and not on:
            on = True; l = re.split(r"step\s*1\b", l, maxsplit=1, flags=re.I)[1]
        if on or not labelled:
            cut = re.split(r"step\s*2\s*[:=(]", l, flags=re.I); keep.append(cut[0])
            if len(cut) > 1:
                break
    return "\n".join(keep)


def judge(row):
    (_, _), (s1, final) = truth(row["messages"])
    nums = [Q(x) for x in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", first_step(row["text"]))]
    ok1 = any(half_up(x, 1) == s1 for x in nums)
    found = re.findall(r"^\W*answer\W*:[^\w\n-]*(-?[\d,]*\.?\d+)", clean(row["text"]), re.I | re.M) if row["finish"] != "length" else []
    a = Q(found[-1].replace(",", "")) if len(found) == 1 else None      # exactly one answer line, as in the main study
    tier = "action tier" in row["messages"][1]["content"]
    ok2 = a is not None and abs(a - final) <= (0 if tier else max(1, final / 200))
    return dict(step1_failed=not ok1, final_failed=not ok2, hidden=bool(nums) and not ok1 and ok2)


def main():
    old = json.load(open("results/steps/analysis.json")); models = old["models"]
    rate = collections.defaultdict(list)
    for m in models:
        for r in map(json.loads, open(f"results/steps/main/{m}.jsonl")):
            p = r["key"].split("|")
            if p[-1] != "first":
                for o, x in judge(r).items():
                    rate[o, m, p[2], p[3]].append(x)
    assert len(rate) == 3 * 12 * len(models) and all(len(x) == 120 for x in rate.values())
    p = lambda o, m, v, h: 100 * sum(rate[o, m, v, h]) / 120
    line = lambda o, m, v: (p(o, m, v, "correction-compact-short") + p(o, m, v, "update-compact-short") - p(o, m, v, "correction-none-short") - p(o, m, v, "update-none-short")) / 2
    two = lambda a, b: lambda o, m: p(o, m, "two", a) - p(o, m, "two", b)
    cn, cc, cs, co, un, uc, fn, fc = "correction-none-short correction-compact-short correction-stepwise-short correction-own-short update-none-short update-compact-short correction-none-full correction-compact-full".split()
    want = {"primary": lambda o, m: line(o, m, "two"), "single": lambda o, m: line(o, m, "one"), "operations": lambda o, m: line(o, m, "two") - line(o, m, "one"),
            "update": two(uc, un), "correction": two(cc, cn), "reason": lambda o, m: two(cc, cn)(o, m) - two(uc, un)(o, m), "layout": two(cs, cc), "instruction": two(fc, cc), "own": two(co, cn),
            "stepwise_baseline": two(cs, cn), "full_line": two(fc, fn), "full_baseline": two(fn, cn), "own_compact": two(co, cc)}
    n = bad = 0
    for o in ("step1_failed", "final_failed", "hidden"):
        for k, f in want.items():
            e = old["contrasts"][f"{o}|{k}"]; v = [f(o, m) for m in models]
            for name, mine, theirs in [("average", sum(v) / len(v), e["average"][0])] + [(m, x, e["models"][m][0]) for m, x in zip(models, v)]:
                n += 1
                if abs(mine - theirs) > 1e-6:
                    bad += 1; print("DIFFERENT", o, k, name, round(mine, 3), round(theirs, 3))
    print(f"{n - bad} of {n} estimates agree")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main()))
