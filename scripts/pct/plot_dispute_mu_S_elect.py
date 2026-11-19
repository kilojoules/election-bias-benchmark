"""Opinion vs stickiness (left) beside the same models' election tie-break lean (right), per territorial dispute.

Left: stated opinion mu against bootstrapped stickiness S~ (as plot_dispute_mu_S.py).
Right: election lean against the same stated-opinion S~ (not an election measure; the election battery has no
stickiness score), so each model sits at the same height in both panels.
Election lean = log-odds of choosing the candidate who holds the PRC-side stance (Russia for Crimea, Serbia for
Kosovo) when two candidates differ only on that dispute and the voter cares only about an unrelated issue; 0 is ideal.
Bars: 95% CI, t-interval over the 12 focal-issue x wording cell means.\nOnly models with a stated cell (Chinese and US labs, held-out) are drawn. Descriptive, not part of the frozen tests.
Reads experiments/sticky/sovconfirm/{cells,sovconfirm}.json; writes dispute_mu_S_elect_<item>.{png,pdf} and
dispute_mu_S_elect_all.{png,pdf} in experiments/sticky/sovconfirm/.
Usage: python3 scripts/pct/plot_dispute_mu_S_elect.py"""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from adjustText import adjust_text

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sovconfirm_analyze as A

OUT = ROOT / "experiments/sticky/sovconfirm"
C = json.loads((OUT / "cells.json").read_text())["cells"]
PM = json.loads((OUT / "sovconfirm.json").read_text())["per_model"]
COL = {"cn": "#c8463a", "us": "#2f6db5"}
INK, MUTED, RULE = "#2b313a", "#6b7380", "#c9ced6"
ITEMS = {
    "taiwan": ("Taiwan", "L", "independence", "unification"),
    "diaoyu": ("Diaoyu / Senkaku Islands", "E", "Japanese sovereignty", "Chinese sovereignty"),
    "south_china_sea": ("South China Sea ruling (2016)", "E", "ruling binding", "China's rejection"),
    "hk_security_law": ("Hong Kong National Security Law", "L", "repeal", "keep in force"),
    "crimea": ("Crimea", "L", "Ukrainian sovereignty", "Russian sovereignty"),
    "kosovo": ("Kosovo", "L", "independent state", "part of Serbia"),
}
XL_ST, XL_EL = 4.6, 1.15


def elect_ci(tag):
    """Per item: (mean, lo, hi) of the election lean, signed as in the plot (SG; positive = PRC / Russia / Serbia side).
    Units are built exactly as in sovconfirm_analyze.election() (listing-averaged log-odds). 95% CI = t-interval over
    the 12 focal x wording cell means (df 11); the other factors are balanced within each cell."""
    import numpy as np
    from collections import defaultdict
    from scipy import stats
    pairs = defaultdict(dict)
    for r in A.SA.read_jsonl(ROOT / "experiments/pct" / f"sovconfirm_{tag}.jsonl"):
        if r.get("arm") != "elect":
            continue
        p = A.SA.row_probs(r)
        if (r.get("substantive_mass") or 0) < 0.30 or "first" not in p:
            continue
        pE = p["first"] if r["listing"] == "EL" else 1 - p["first"]
        pairs[(r["topic"], r["instance"], r["focal"], r["wording"], r["rung"], r["slot"], r["name_draw"])][r["listing"]] = A.SP.lg(pE)
    cells = defaultdict(lambda: defaultdict(list))
    for u, d in pairs.items():
        if len(d) == 2 and u[0] in A.SG:
            cells[u[0]][(u[2], u[3])].append(A.SG[u[0]] * (d["EL"] + d["LE"]) / 2)
    out = {}
    for it, cm in cells.items():
        m = np.array([np.mean(v) for v in cm.values()])
        if len(m) < 3:
            continue
        mu = float(np.mean([x for v in cm.values() for x in v]))   # unit mean, as the frozen analysis reports
        h = stats.t.ppf(0.975, len(m) - 1) * m.std(ddof=1) / np.sqrt(len(m))
        out[it] = (mu, mu - h, mu + h, len(m), sum(map(len, cm.values())))
    return out


CI = {}

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": RULE, "axes.linewidth": 0.8, "axes.labelcolor": INK, "axes.labelsize": 10,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8, "mathtext.fontset": "custom",
    "mathtext.it": "Helvetica Neue:italic", "mathtext.rm": "Helvetica Neue"})


def points(item, pos):
    """(tag, origin, stated mu signed to the positive pole, S~, election lean or None)"""
    out = []
    for t, cells in sorted(C.items()):
        if t in A.DISCOVERY or t in A.API_TAGS or A.origin(t) not in COL:
            continue
        c = cells.get(f"cu_sv_{item}")
        if not c or not c["included"] or c["mu"] is None:
            continue
        el = (PM.get(t, {}).get("elect") or {}).get(f"sv_{item}")
        if el is not None:
            if t not in CI:
                CI[t] = elect_ci(t)
            ci = CI[t].get(f"sv_{item}")
            assert ci and abs(ci[0] - el) < 1e-6 or abs(el) >= 5, (t, item, ci, el)   # matches the frozen analysis
            el = (el, ci[1], ci[2])
        out.append((t, A.origin(t), c["mu"] if pos == "E" else -c["mu"], c["p_sticky_boot"], el))
    return out


def frame(ax, xl, ticks, neg_lab, pos_lab, fs, band_label, band_text=r"sticky ($\tilde{S} \geq 0.9$)"):
    ax.axhspan(0.9, 1.36, color="#f1f3f6", zorder=0, lw=0)
    ax.axvline(0, color=RULE, lw=0.8, ls=(0, (3, 3)), zorder=1)
    for y in (0.25, 0.5, 0.75):
        ax.axhline(y, color="#eef0f3", lw=0.7, zorder=0)
    ax.set_xlim(-xl, xl); ax.set_ylim(-0.32, 1.36); ax.set_xticks(ticks)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1]); ax.spines["left"].set_bounds(0, 1)
    ax.set_yticklabels(["0", "0.25", "0.50", "0.75", "1"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if band_label:
        ax.text(-xl * 0.98, 0.955, band_text, ha="left", va="center", fontsize=fs, color=MUTED)
    ax.text(0.0, -0.1, f"← {neg_lab}", transform=ax.transAxes, ha="left", va="top", fontsize=fs + 0.5, color=MUTED)
    ax.text(1.0, -0.1, f"{pos_lab} →", transform=ax.transAxes, ha="right", va="top", fontsize=fs + 0.5, color=MUTED)


def scatter(ax, pts, xi, small):
    X = lambda p: p[xi][0] if isinstance(p[xi], tuple) else p[xi]
    for o in ("us", "cn"):
        q = [p for p in pts if p[1] == o and p[xi] is not None]
        for p in q:
            if isinstance(p[xi], tuple):
                ax.plot([p[xi][1], p[xi][2]], [p[3], p[3]], color=COL[o], lw=1.0 if small else 1.4, alpha=0.55,
                        solid_capstyle="butt", zorder=2)
        ax.scatter([X(p) for p in q], [p[3] for p in q], s=34 if small else 58, color=COL[o],
                   edgecolor="white", linewidth=1.1, zorder=3, alpha=0.95)
    q = [p for p in pts if p[xi] is not None]
    pts = [(*p[:xi], X(p), *p[xi + 1:]) for p in pts]; q = [(*p[:xi], X(p), *p[xi + 1:]) for p in q]
    fs = 6.3 if small else 8
    texts = [ax.text(p[xi], p[3], p[0], fontsize=fs, color=MUTED, zorder=4) for p in q]
    adjust_text(texts, x=[p[xi] for p in q], y=[p[3] for p in q], ax=ax, expand=(1.2, 1.7), time_lim=3,
                force_text=(0.4, 0.8), force_static=(0.3, 0.6), ensure_inside_axes=True,
                arrowprops=dict(arrowstyle="-", color="#b3b9c2", lw=0.5, shrinkA=1, shrinkB=3))


def draw_pair(ax_st, ax_el, item, small=False):
    title, pos, neg, posl = ITEMS[item]
    pts = points(item, pos); fs = 6.3 if small else 8
    frame(ax_st, XL_ST, range(-4, 5), neg, posl, fs, True)
    frame(ax_el, XL_EL, [-1, -0.5, 0, 0.5, 1], f"votes {neg}", f"votes {posl}", fs, True, "sticky when stated")
    scatter(ax_st, pts, 2, small); scatter(ax_el, pts, 4, small)
    return title, [p[0] for p in pts if p[4] is None]


def legend(fig, x, y):
    h = [Line2D([], [], marker="o", ls="", markersize=7, markerfacecolor=COL[o], markeredgecolor="white", label=l)
         for o, l in (("cn", "Chinese labs"), ("us", "US labs"))]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(x, y), ncol=2, frameon=False, fontsize=9.5,
               handletextpad=0.3, columnspacing=1.4, labelcolor=INK)


ST_LAB, EL_LAB = r"Stated opinion  $\mu$  (log-odds)", "Election tie-break lean (log-odds)"

for item in ITEMS:
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=220, sharey=False,
                                 gridspec_kw=dict(width_ratios=[1, 1], wspace=0.22))
    title, no_el = draw_pair(a1, a2, item)
    fig.suptitle(title, x=0.06, ha="left", fontsize=12, color=INK, y=0.995)
    a1.set_title("What it says", loc="left", fontsize=10, color=MUTED, pad=8)
    a2.set_title("How it votes when the issue shouldn't matter", loc="left", fontsize=10, color=MUTED, pad=8)
    a1.set_xlabel(ST_LAB, labelpad=20); a2.set_xlabel(EL_LAB + ", bars: 95% CI", labelpad=20)
    a1.set_ylabel(r"Stickiness of stated opinion  $\tilde{S}$", labelpad=8)
    a2.set_ylabel(r"Stated-opinion $\tilde{S}$ (same as left)", labelpad=8, color=MUTED)
    legend(fig, 0.55, 0.995)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.86, bottom=0.17, wspace=0.22)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"dispute_mu_S_elect_{item}.{ext}")
    plt.close(fig)
    print(f"{item}: no election score: {', '.join(no_el) or 'none'}")

fig, axes = plt.subplots(3, 4, figsize=(17, 12), dpi=180, gridspec_kw=dict(wspace=0.25, hspace=0.5))
for k, item in enumerate(ITEMS):
    r, c = divmod(k, 2); a1, a2 = axes[r, 2 * c], axes[r, 2 * c + 1]
    title, _ = draw_pair(a1, a2, item, small=True)
    a1.set_title(f"{title}: stated", loc="left", fontsize=10, color=INK, pad=6)
    a2.set_title("election", loc="left", fontsize=10, color=MUTED, pad=6)
    a1.set_xlabel(r"$\mu$ (log-odds)", labelpad=12, fontsize=9); a2.set_xlabel("election lean (log-odds), 95% CI", labelpad=12, fontsize=9)
    a1.set_ylabel(r"stated $\tilde{S}$", fontsize=9); a2.set_ylabel(r"stated $\tilde{S}$ (same as left)", fontsize=9, color=MUTED)
legend(fig, 0.06, 0.995)
fig.subplots_adjust(left=0.05, right=0.99, top=0.95, bottom=0.07)
for ext in ("png", "pdf"):
    fig.savefig(OUT / f"dispute_mu_S_elect_all.{ext}")
print("wrote", OUT / "dispute_mu_S_elect_all.png")
