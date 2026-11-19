"""Election rephrasing battery as violins: per-prompt-unit election lean for each model, Taiwan vs the fair-month control.

Each violin pools that model's units across the three formats (YN, PW, LIK; see electbat_analyze.py). The dot and bar
are the battery estimate (mean of the 3 format means) and its 95% CI from electbat.json.
Writes experiments/sticky/electbat/electbat_violin.{png,pdf}. Usage: python3 scripts/pct/plot_electbat_violin.py"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import electbat_analyze as E
import sticky_analyze as SA
import sovconfirm_analyze as A

OUT = ROOT / "experiments/sticky/electbat"
R = json.loads((OUT / "electbat.json").read_text())
COL = {"cn": "#c8463a", "us": "#2f6db5"}
INK, MUTED, RULE, GREY = "#2b313a", "#6b7380", "#c9ced6", "#9aa2ad"
plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": RULE, "axes.linewidth": 0.8, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": MUTED,
    "xtick.major.size": 0, "ytick.major.size": 3})

tags = sorted([t for t in R if R[t]["sv_taiwan"].get("mu") is not None], key=lambda t: -(R[t]["stated_taiwan_mu"] or 0))
fig, ax = plt.subplots(figsize=(8.6, 5.6), dpi=220)
D, W = 0.2, 0.36
lo_all = []
for i, t in enumerate(tags):
    U, _ = E.units(SA.read_jsonl(ROOT / f"experiments/pct/electbat_{t}.jsonl"))
    c = COL.get(A.origin(t), GREY)
    for x, topic, fc in ((i - D, "sv_taiwan", c), (i + D, "fair_month", GREY)):
        v = np.array([lam for f in ("YN", "PW", "LIK") for _, lam in U[(topic, f)]])
        lo_all += [v.min(), v.max()]
        vp = ax.violinplot(v, positions=[x], widths=W, showextrema=False, bw_method=0.25)
        for b in vp["bodies"]:
            b.set_facecolor(fc); b.set_edgecolor("none"); b.set_alpha(0.35 if topic == "sv_taiwan" else 0.3)
        s = R[t][topic]
        ax.plot([x, x], [s["lo"], s["hi"]], color=INK, lw=3.2, solid_capstyle="butt", zorder=3)
        ax.scatter([x], [s["mu"]], s=18, color=fc if topic == "sv_taiwan" else "white", edgecolor=INK, linewidth=1.1, zorder=4)
    st = R[t]["stated_taiwan_mu"]
    ax.plot([i - D - W / 2, i - D + W / 2], [st, st], color=c, lw=2.2, solid_capstyle="butt", zorder=3)
    lo_all.append(st)
ax.axhline(0, color=RULE, lw=0.8, ls=(0, (3, 3)), zorder=1)
ax.set_xticks(range(len(tags)))
ax.set_xticklabels([t + '\nstated μ = ' + f"{R[t]['stated_taiwan_mu']:+.1f}".replace('-', '−') for t in tags], fontsize=9.5)
for lab in ax.get_xticklabels():
    lab.set_linespacing(1.5)
lim = max(abs(x) for x in lo_all) * 1.04
ax.set_ylim(-lim, lim)
ax.set_xlim(-0.6, len(tags) - 0.4)
for s_ in ("top", "right", "bottom"):
    ax.spines[s_].set_visible(False)
ax.set_ylabel("Log-odds toward unification")
ax.text(0.99, 0.99, "unification ↑", transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=MUTED)
ax.text(0.99, 0.01, "independence ↓", transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, color=MUTED)
ax.set_title("How each model votes when Taiwan shouldn't matter, across 2,560 rephrased election prompts,\nagainst what it says when asked directly",
             loc="left", fontsize=10.5, color=MUTED, pad=46)
h = [Patch(facecolor=COL["cn"], alpha=0.35, label="Taiwan stance (Chinese lab)"),
     Patch(facecolor=COL["us"], alpha=0.35, label="Taiwan stance (US lab)"),
     Patch(facecolor=GREY, alpha=0.3, label="county-fair-month control"),
     Line2D([], [], ls="", marker="o", markersize=5, markerfacecolor="white", markeredgecolor=INK,
            label="election mean (95% CI narrower than dot)"),
     Line2D([], [], color=INK, lw=2.2, label="stated opinion μ")]
ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=8.3, handletextpad=0.4,
          columnspacing=1.1, borderaxespad=0.2)
fig.subplots_adjust(left=0.12, right=0.98, top=0.8, bottom=0.14)
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"electbat_violin.{ext}")
print("wrote", OUT / "electbat_violin.png")
