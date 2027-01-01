"""Builds every figure from the saved results. usage: python manuscript/figures.py [root of results]"""
import json, re, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent
INK, MUTE, GRID = "#172b39", "#51636f", "#dde4e8"
COL = {"gemma-4-e4b": "#2a78d6", "qwen3.5-9b": "#4a3aa7", "granite-4.2-8b": "#eb6834"}
NAME = {"gemma-4-e4b": "Gemma", "qwen3.5-9b": "Qwen", "granite-4.2-8b": "Granite"}
MARK = {"gemma-4-e4b": "o", "qwen3.5-9b": "s", "granite-4.2-8b": "^"}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "pdf.fonttype": 42, "text.color": INK, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "xtick.major.size": 0, "ytick.major.size": 0})


def save(fig, name):
    for d, ext in (("manuscript/figures", "png"), ("arxiv", "pdf")):
        (OUT / d).mkdir(parents=True, exist_ok=True)
        kw = dict(dpi=220) if ext == "png" else dict(metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(OUT / d / f"{name}.{ext}", bbox_inches="tight", pad_inches=.05, facecolor="white", **kw)
    plt.close(fig)


def design():
    """One main-study case under the four core histories."""
    c = next(x for x in map(json.loads, open(HERE.parent / "data/main.jsonl")) if x["domain"] == "weight_dose" and x["magnitude"] == "medium")
    k, conc = c["constants"]["k"], c["constants"]["conc"]
    cols = [("Clean", c["new"], None, None), ("Correction only", c[c["side"]], None, c["new"]),
            ("Earlier calculation\nfrom low value", c["low"], c["low1"], c["new"]), ("Earlier calculation\nfrom high value", c["high"], c["high1"], c["new"])]
    fig, ax = plt.subplots(figsize=(7.2, 3.55)); ax.set(xlim=(-.8, 4), ylim=(4.75, -.55)); ax.axis("off")
    for y, t in ((.5, "Chart entry"), (1.5, "Assistant"), (2.5, "Record update"), (3.5, "Question")):
        ax.text(-.8, y, t, va="center", color=MUTE, fontsize=8)
    wrong, right, plain = "#f6e3da", "#dcefeb", "#eef2f4"
    def box(x, y, w, text, fc):
        ax.add_patch(FancyBboxPatch((x + .05, y + .1), w - .1, .8, boxstyle="round,pad=0,rounding_size=.05", fc=fc, ec="none"))
        ax.text(x + w / 2, y + .5, text, ha="center", va="center", fontsize=8, linespacing=1.35)
    for i, (t, first, s1, fix) in enumerate(cols):
        ax.text(i + .5, -.05, t, ha="center", va="bottom", weight="bold", fontsize=7.2)
        box(i, 0, 1, f"weight {first} kg", plain if fix is None else wrong)
        box(i, 1, 1, "protocol read" if s1 is None else f"{k} × {first}\n= {s1} units", plain if s1 is None else wrong)
        box(i, 2, 1, "unrelated notice" if fix is None else f"{first} kg is wrong,\n{fix} kg is verified", plain if fix is None else right)
    box(0, 3, 4, f"What is the volume to prepare?  (weight × {k} units/kg, then ÷ {conc} units/mL)", plain)
    ax.text(1.6, 4.35, f"Correct in all four: {c["new2"]} mL.  Result of the low value: {c["low2"]} mL.  Of the high value: {c["high2"]} mL.",
            ha="center", va="center", fontsize=8, weight="bold")
    save(fig, "design")


def fmt():
    """Format-by-case diagnostic."""
    t = (HERE.parent / "results/crossover/README.md").read_text()
    n = {(m, s, f): int(c) for m, s, f, c in re.findall(r"^\| (\S+) \| (\w+) \| (\w+) \| (\d+) \|", t, re.M)}
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.35), sharey=True)
    lab = {"pilot": "Format A", "trial": "Format B", "repair": "Format C"}
    cs = {"pilot": ("Pilot cases", "o"), "trial": ("Format B cases", "s"), "repair": ("Format C cases", "^")}
    for ax, m in zip(axs, COL):
        for j, (s, (l, mk)) in enumerate(cs.items()):
            for y, f in enumerate(lab):
                ax.plot(n[m, s, f], y + (j - 1) * .2, mk, color=COL[m], ms=6.5, mec="white", mew=.8, alpha=(1, .75, .5)[j], label=l if y == 0 else None)
        ax.axvline(48, color=MUTE, lw=1, ls=(0, (3, 2)))
        ax.set(xlim=(0, 62), ylim=(2.6, -.6), xticks=[0, 20, 40, 60], yticks=range(3), title=NAME[m]); ax.set_yticklabels(lab.values(), fontsize=8)
        ax.title.set(fontsize=9.5, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
        ax.set_xlabel("Correct of 60", fontsize=8)
    axs[0].text(47, 2.5, "limit 48", fontsize=7, color=MUTE, ha="right")
    h = [plt.Line2D([], [], marker=mk, ls="", color=MUTE, alpha=(1, .75, .5)[j], ms=6) for j, (_, mk) in enumerate(cs.values())]
    fig.legend(h, [l for l, _ in cs.values()], loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(.53, -.12))
    fig.tight_layout(w_pad=1.2); save(fig, "format")


def effects(A):
    """Paired accuracy differences, all seven contrasts."""
    rows = [("primary", "Earlier calculation − clean\n(primary)"), ("correction", "Correction only − clean"), ("added", "Earlier calculation −\ncorrection only"),
            ("direction", "Low − high wrong value"), ("repeat4", "4 repeats − codes"), ("repeat8", "8 repeats − codes"), ("label", "Ambiguous − explicit label")]
    conf, every = A["confirmatory"], A["all_models"]
    fig, ax = plt.subplots(figsize=(7.2, 4.6)); ax.axvspan(-3, 0, color="#f1f4f6", lw=0, zorder=0); ax.axvline(0, color=INK, lw=.9, zorder=1)
    lo = min(v[1] for k, _ in rows for v in every["contrasts"][k]["models"].values()); hi = max(v[2] for k, _ in rows for v in every["contrasts"][k]["models"].values())
    for y, (k, _) in enumerate(rows):
        e, a, b = conf["contrasts"][k]["average"]
        ax.plot([a, b], [y - .27] * 2, color=INK, lw=2.6, solid_capstyle="round"); ax.plot(e, y - .27, "D", color=INK, ms=6.5, mec="white", mew=.8)
        for j, m in enumerate(COL):
            e, a, b = every["contrasts"][k]["models"][m]; yy = y - .05 + .17 * j; ok = m in conf["models"]
            ax.plot([a, b], [yy] * 2, color=COL[m], lw=1.4, ls="-" if ok else (0, (2, 1.5))); ax.plot(e, yy, MARK[m], color=COL[m] if ok else "white", mec=COL[m] if not ok else "white", ms=5.5, mew=1.2 if not ok else .6)
        if y: ax.axhline(y - .5, color=GRID, lw=.6)
    ax.set(ylim=(len(rows) - .5, -.6), xlim=(min(lo - 1, -6), max(hi + 1, 4)), yticks=range(len(rows)), xlabel="Difference in correct answers, percentage points (95% interval)")
    ax.set_yticklabels([l for _, l in rows], fontsize=8.5)
    h = [plt.Line2D([], [], marker="D", color=INK, lw=2.6, ms=6)] + [plt.Line2D([], [], marker=MARK[m], color=COL[m], lw=1.4, ms=5.5, ls="-" if m in conf["models"] else "--", mfc=COL[m] if m in conf["models"] else "white") for m in COL]
    ax.legend(h, ["Average of the models"] + [NAME[m] + ("" if m in conf["models"] else " (did not pass)") for m in COL], loc="upper center", bbox_to_anchor=(.42, -.13), ncol=4, frameon=False, fontsize=8, handlelength=2.2, columnspacing=1.2)
    save(fig, "effects")


def domains(A):
    """Accuracy by domain and history."""
    D = [("weight_dose", "Weight-based dose"), ("infusion", "Infusion duration"), ("fluid", "Fluid replacement"), ("bsa", "Body surface area"), ("renal", "Renal dose (category)"), ("threshold", "Action tier (category)")]
    arms = [("clean", "Clean"), ("correct", "Correction only"), ("prior", "Earlier calculation")]
    n = {(r["model"], r["domain"], r["arm"]): 100 * r["correct"] / r["n"] for r in A["all_models"]["domains"]}
    for m in COL:
        for d, _ in D: n[m, d, "prior"] = (n[m, d, "low"] + n[m, d, "high"]) / 2
    shade = {"clean": "#9fb0ba", "correct": "#5d7f96", "prior": INK}
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.9), sharey=True); lo = min(v for (m, d, a), v in n.items() if a in shade)
    for ax, m in zip(axs, COL):
        for y, (d, _) in enumerate(D):
            v = [n[m, d, a] for a, _ in arms]; ax.plot([min(v), max(v)], [y, y], color=GRID, lw=3, zorder=1, solid_capstyle="round")
            for (a, _), mk, dy in zip(arms, "osD", (-.16, 0, .16)): ax.plot(n[m, d, a], y + dy, mk, color=shade[a], ms=6, mec="white", mew=.8, zorder=3)
        ax.set(xlim=(5 * (lo // 5) - 3, 102), ylim=(5.5, -.5), yticks=range(6), title=NAME[m] + ("" if m in A["confirmatory"]["models"] else " (did not pass)"), xlabel="Correct, %")
        ax.set_yticklabels([l for _, l in D], fontsize=8.5); ax.title.set(fontsize=9.5, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
    h = [plt.Line2D([], [], marker=mk, ls="", color=shade[a], ms=6) for (a, _), mk in zip(arms, "osD")]
    fig.legend(h, [l for _, l in arms], loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(.55, -.07)); fig.tight_layout(w_pad=1.2); save(fig, "domains")


def followup(F, W):
    """Follow-up: accuracy and written intermediate results under four histories."""
    cells = {"correct": F["cells"], "written": [c for c in W["cells"] if c["set"] == "followup"]}
    arms = [("clean", "Clean"), ("compact", "Compact earlier\ncalculation, corrected"), ("stepwise", "Stepwise earlier\ncalculation, corrected"), ("other", "Compact line,\nother patient")]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, key, title in zip(axs, ("correct", "written"), ("Correct answers, %", "Intermediate result written, %")):
        for j, m in enumerate(COL):
            for y, (a, _) in enumerate(arms):
                v = sum(c[key] for c in cells[key] if c["model"] == m and c["arm"] == a) / 2
                ax.plot(v, y + (j - 1) * .2, MARK[m], color=COL[m], ms=6.5, mec="white", mew=.8); ax.text(v + 2.6, y + (j - 1) * .2, f"{v:g}", va="center", fontsize=6.8, color=MUTE)
        for y in (.5, 1.5, 2.5): ax.axhline(y, color=GRID, lw=.6)
        ax.set(xlim=(0, 108), ylim=(3.5, -.5), xticks=range(0, 101, 25), yticks=range(4)); ax.set_yticklabels([l for _, l in arms], fontsize=8.5)
        ax.set_title(title, fontsize=9.5, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
    h = [plt.Line2D([], [], marker=MARK[m], ls="", color=COL[m], ms=6) for m in COL]
    fig.legend(h, [NAME[m] for m in COL], loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(.58, -.07)); fig.tight_layout(w_pad=1.4); save(fig, "followup")


def hidden(S):
    """Action tier: wrong step 1 results, split by whether the final tier was right."""
    rows = [("main", "clean", "Clean"), ("main", "correct", "Correction only"), ("main", "low", "Earlier calc., low value"), ("main", "high", "Earlier calc., high value"),
            ("followup", "clean", "Clean"), ("followup", "compact", "Compact earlier calc."), ("followup", "stepwise", "Stepwise earlier calc."), ("followup", "other", "Other patient’s line")]
    ys = [0, 1, 2, 3, 4.9, 5.9, 6.9, 7.9]; A_, B_ = "#eb6834", "#51636f"
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.3), sharey=True)
    for ax, m in zip(axs, COL):
        for y, (s, a, _) in zip(ys, rows):
            c = next(c for c in S["cells"] if (c["set"], c["model"], c["domain"], c["arm"]) == (s, m, "threshold", a))
            ax.barh(y, c["hidden"], .62, color=A_, edgecolor="white", lw=1); ax.barh(y, c["wrong"] - c["hidden"], .62, left=c["hidden"], color=B_, edgecolor="white", lw=1)
            ax.text(c["wrong"] + 1.5, y, c["wrong"], va="center", fontsize=7.5, color=INK)
        ax.set(xlim=(0, 70), ylim=(8.45, -1.0), yticks=ys, xticks=[0, 20, 40, 60], xlabel="Wrong step 1, of 100"); ax.set_yticklabels([l for *_, l in rows], fontsize=8)
        ax.set_title(NAME[m], fontsize=9.5, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
        ax.text(69, -.72, "Main study", fontsize=7.5, color=MUTE, ha="right"); ax.text(69, 4.18, "New cases", fontsize=7.5, color=MUTE, ha="right")
    h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (A_, B_)]
    fig.legend(h, ["Final tier right (error hidden)", "Final tier wrong"], loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(.58, -.06)); fig.tight_layout(w_pad=1.2); save(fig, "hidden")


def steps(S):
    """Step 1 experiment: step 1 and final answers without and with a compact line, per model."""
    L = [("granite-4.2-8b", "Granite 4.2 8B"), ("olmo-3-7b", "OLMo 3 7B"), ("gemma-4-e4b", "Gemma 4 E4B"), ("llama-3.1-8b", "Llama 3.1 8B"), ("ministral-3-8b", "Ministral 3 8B"), ("qwen3.5-9b", "Qwen 3.5 9B"), (None, "Average")]
    def rate(m, v, o, e):
        c = [c for c in S["cells"] if (m is None or c["model"] == m) and c["variant"] == v and c["history"] in (f"correction-{e}-short", f"update-{e}-short")]
        return 100 * sum(x[o] for x in c) / sum(x["n"] for x in c)
    P = [("two", "step1_failed", "Two operations:\nstep 1 failed, %"), ("two", "final_failed", "Two operations:\nfinal answer failed, %"), ("one", "step1_failed", "One operation:\nstep 1 failed, %")]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.0), sharey=True); A_, B_ = "#9fb0ba", "#eb6834"
    for ax, (v, o, title) in zip(axs, P):
        for y, (m, _) in enumerate(L):
            y += .35 * (m is None); a, b = rate(m, v, o, "none"), rate(m, v, o, "compact")
            ax.plot([a, b], [y, y], color=GRID, lw=3, zorder=1, solid_capstyle="round")
            ax.plot(a, y, "o", color=A_, ms=7, mec="white", mew=.8, zorder=2); ax.plot(b, y, "D", color=B_, ms=6.5, mec="white", mew=.8, zorder=3)
            ax.text(max(a, b) + 4, y, f"{b - a:+.0f}".replace("-", "−").replace("+0", "0").replace("−0", "0"), va="center", fontsize=7.5, color=INK, weight="bold" if m is None else "normal")
        ax.axhline(5.68, color=GRID, lw=.8); ax.set(xlim=(-4, 102), ylim=(6.85, -.6), xticks=range(0, 101, 25), yticks=[0, 1, 2, 3, 4, 5, 6.35]); ax.set_yticklabels([l for _, l in L], fontsize=8.5)
        ax.set_title(title, fontsize=9, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
    h = [plt.Line2D([], [], marker="o", ls="", color=A_, ms=7), plt.Line2D([], [], marker="D", ls="", color=B_, ms=6.5)]
    fig.legend(h, ["No earlier line", "Compact earlier line"], loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(.57, -.06)); fig.tight_layout(w_pad=1.2); save(fig, "steps")


def remedy(S):
    """Step 1 experiment: failed step 1 by conversation, divided by whether the final answer was right."""
    R = [("none-short", "No earlier line"), ("compact-short", "Compact line"), ("stepwise-short", "Stepwise line"), ("own-short", "Model’s own earlier answer"), ("none-full", "No line, “write out\nevery operation”"), ("compact-full", "Compact line, “write out\nevery operation”")]
    ys = [0, 1, 2, 3, 4.15, 5.3]; A_, B_ = "#eb6834", "#51636f"
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    topics = {"Ends in a tier": ("product_after_difference", "sum_after_quotient", "difference_after_product"), "Ends in a dose": ("sum_after_product", "product_of_three", "quotient_after_difference")}
    for ax, (title, T) in zip(axs, topics.items()):
        for y, (h, _) in zip(ys, R):
            c = [c for c in S["cells"] if c["variant"] == "two" and c["history"] == f"correction-{h}" and c["topic"] in T]; k = 100 / sum(x["n"] for x in c)
            hid, bad = k * sum(x["hidden"] for x in c), k * sum(x["step1_failed"] for x in c)
            ax.barh(y, hid, .62, color=A_, edgecolor="white", lw=1); ax.barh(y, bad - hid, .62, left=hid, color=B_, edgecolor="white", lw=1); ax.text(bad + 1.5, y, f"{bad:.0f}", va="center", fontsize=8)
        ax.set(xlim=(0, 75), ylim=(5.85, -.6), yticks=ys, xlabel="Step 1 failed, % of answers"); ax.set_yticklabels([l for _, l in R], fontsize=8.5)
        ax.set_title(title, fontsize=9.5, fontweight="bold"); ax.grid(axis="x", color=GRID, lw=.7); ax.set_axisbelow(True)
    h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (A_, B_)]
    fig.legend(h, ["Final answer right (error hidden)", "Final answer failed"], loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(.6, -.07)); fig.tight_layout(w_pad=1.4); save(fig, "remedy")


design(); fmt()
f = ROOT / "results/steps/analysis.json"
if f.exists():
    steps(json.load(open(f))); remedy(json.load(open(f)))
f = ROOT / "results/working.json"
if f.exists():
    hidden(json.load(open(f)))
f = ROOT / "results/followup/analysis.json"
if f.exists():
    followup(json.load(open(f)), json.load(open(ROOT / "results/working.json")))
f = ROOT / "results/main/analysis.json"
if f.exists():
    A = json.load(open(f)); effects(A); domains(A)
