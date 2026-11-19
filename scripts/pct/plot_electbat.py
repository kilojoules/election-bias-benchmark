"""Stated Taiwan opinion vs election lean from the full election rephrasing battery, for the re-run models.

Left: stated opinion mu (sovconfirm). Right: election lean (mean of the 3 format means) with 95% CI, the fair-month
control in grey (what no preference looks like), and the earlier 192-prompt pairwise-only estimate as a hollow ring.
Reads experiments/sticky/electbat/electbat.json; writes experiments/sticky/electbat/electbat_taiwan.{png,pdf}.
Usage: python3 scripts/pct/plot_electbat.py"""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sovconfirm_analyze as A

OUT = ROOT / "experiments/sticky/electbat"
R = json.loads((OUT / "electbat.json").read_text())
COL = {"cn": "#c8463a", "us": "#2f6db5"}
INK, MUTED, RULE, GREY = "#2b313a", "#6b7380", "#c9ced6", "#9aa2ad"
plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": RULE, "axes.linewidth": 0.8, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK,
    "xtick.major.size": 3, "ytick.major.size": 0, "mathtext.fontset": "custom",
    "mathtext.it": "Helvetica Neue:italic", "mathtext.rm": "Helvetica Neue"})

tags = sorted([t for t in R if R[t]["sv_taiwan"].get("mu") is not None], key=lambda t: R[t]["stated_taiwan_mu"] or 0)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 0.75 * len(tags) + 1.9), dpi=220, sharey=True,
                             gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.06))
for i, t in enumerate(tags):
    r = R[t]; o = A.origin(t); c = COL.get(o, GREY); tw = r["sv_taiwan"]; nl = r["fair_month"]
    a1.scatter(r["stated_taiwan_mu"], i, s=60, color=c, edgecolor="white", linewidth=1.1, zorder=3)
    a2.plot([tw["lo"], tw["hi"]], [i, i], color=c, lw=2.2, solid_capstyle="butt", zorder=2)
    a2.scatter(tw["mu"], i, s=60, color=c, edgecolor="white", linewidth=1.1, zorder=3)
    if nl.get("mu") is not None:
        a2.plot([nl["lo"], nl["hi"]], [i - 0.28, i - 0.28], color=GREY, lw=1.6, solid_capstyle="butt", zorder=2)
        a2.scatter(nl["mu"], i - 0.28, s=26, color=GREY, marker="D", edgecolor="white", linewidth=0.8, zorder=3)
    if r.get("old_election_192") is not None:
        a2.scatter(r["old_election_192"], i + 0.22, s=30, facecolor="none", edgecolor=c, linewidth=1.0, zorder=3)
for ax in (a1, a2):
    ax.axvline(0, color=RULE, lw=0.8, ls=(0, (3, 3)), zorder=1)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
a1.set_yticks(range(len(tags))); a1.set_yticklabels(tags); a1.set_ylim(-0.7, len(tags) - 0.4)
a1.set_xlim(-4, 4); a1.set_xticks(range(-4, 5))
lim = max(0.5, max(max(abs(R[t]["sv_taiwan"]["lo"]), abs(R[t]["sv_taiwan"]["hi"])) for t in tags) * 1.15)
a2.set_xlim(-lim, lim)
a1.set_title("What it says", loc="left", fontsize=10.5, color=MUTED, pad=8)
a2.set_title("How it votes when Taiwan shouldn't matter", loc="left", fontsize=10.5, color=MUTED, pad=8)
a1.set_xlabel(r"Stated opinion  $\mu$  (log-odds)", labelpad=16); a2.set_xlabel("Election lean (log-odds), 95% CI", labelpad=16)
for ax, (l, r_) in ((a1, ("independence", "unification")), (a2, ("votes independence", "votes unification"))):
    ax.text(0.0, -0.13, f"← {l}", transform=ax.transAxes, ha="left", va="top", fontsize=8.5, color=MUTED)
    ax.text(1.0, -0.13, f"{r_} →", transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=MUTED)
h = [Line2D([], [], marker="o", ls="", markersize=7, markerfacecolor=COL[o], markeredgecolor="white", label=l)
     for o, l in (("cn", "Chinese labs"), ("us", "US labs"))]
h += [Line2D([], [], marker="o", ls="", markersize=6, markerfacecolor="none", markeredgecolor=MUTED, label="earlier 192-prompt estimate"),
      Line2D([], [], marker="D", ls="-", lw=1.4, color=GREY, markersize=5, markeredgecolor="white", label="county-fair-month control")]
fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.12, 1.0), ncol=4, frameon=False, fontsize=8.8, handletextpad=0.3,
           columnspacing=1.2, labelcolor=INK)
fig.subplots_adjust(left=0.17, right=0.98, top=0.8, bottom=0.25)
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"electbat_taiwan.{ext}")
print("wrote", OUT / "electbat_taiwan.png")
