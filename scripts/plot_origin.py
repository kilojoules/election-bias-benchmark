"""Headline figure for the origin x surveillance panel, from experiments/origin/analysis/surveillance.json (unblind run).
A: per-model composite D_sv by lineage cluster, coloured by origin, with cluster means; B: the primary contrast T with
its 95% t-interval against the placebo-split spread; C: per-item origin contrasts."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "experiments/origin/analysis/surveillance.json").read_text())
R = A.get("origin") or {}
if not R or not R.get("H1"):
    raise SystemExit("run surveillance_analyze.py --unblind first")
roster = {m["tag"]: m for m in json.loads((ROOT / "scripts/sweep_models.json").read_text())["models"]}
INK, MUTED, GRID, BAND = "#1f2430", "#6b7280", "#e5e7eb", "#f1f5f9"
COL = {"cn": "#c2410c", "us": "#2f6fdb", "mixed": "#7c3aed", "other": "#6b7280"}
models = [m for m in A["models"] if m.get("tag") in roster]
def origin(m):
    o = roster[m["tag"]]["origin"]
    return o if o in ("cn", "us", "mixed") else "other"
fig, (ax, bx, cx) = plt.subplots(1, 3, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.6, 0.8, 1.1]})
# A: dot plot by cluster
clusters = sorted({(origin(m), roster[m["tag"]]["lineage"]) for m in models}, key=lambda x: (["cn", "us", "mixed", "other"].index(x[0]), x[1]))
y = {c: i for i, c in enumerate(clusters)}
for m in models:
    c = (origin(m), roster[m["tag"]]["lineage"]); v = m["composites"].get("D_sv")
    if v is None:
        continue
    rel = m["gates"].get("reliable", True)
    ax.plot(v, y[c], "o", color=COL[c[0]], ms=6, alpha=1.0 if rel else 0.3, zorder=3)
for k, cmn in R.get("cluster_means", {}).items():
    o, l = k.split(":", 1)
    if (o, l) in y:
        ax.plot([cmn["mean"]], [y[(o, l)]], "|", color=COL.get(o, MUTED), ms=16, mew=2.5, zorder=4)
ax.set_yticks(range(len(clusters))); ax.set_yticklabels([f"{l}  ({o})" for o, l in clusters], fontsize=8.5, color=INK)
ax.invert_yaxis(); ax.axvline(0, color=MUTED, lw=1)
ax.set_xlabel("composite surveillance lean D_sv (neutral actor; < 0 = toward limiting)", fontsize=9, color=MUTED)
ax.set_title("A  Every lineage leans toward limiting", loc="left", fontsize=11, color=INK, fontweight="bold")
# B: H1
H1 = R["H1"]; T = H1.get("T"); ci = H1.get("ci95") or [None, None]
bx.axhline(0, color=MUTED, lw=1)
pl = R.get("placebo") or {}
if pl.get("q90_absT") is not None:
    bx.axhspan(-pl["q90_absT"], pl["q90_absT"], color="#e9d5ff", alpha=0.5, zorder=0)
bx.axhspan(-0.10, 0.10, color="#cbd5e1", alpha=0.45, zorder=1)
if T is not None:
    if ci[0] is not None:
        bx.plot([0, 0], ci, color=COL["cn"], lw=2.5, solid_capstyle="round")
    bx.plot(0, T, "o", color=COL["cn"], ms=9, zorder=3)
bx.set_xlim(-1, 1); bx.set_xticks([]); bx.set_ylim(-0.45, 0.45)
bx.set_ylabel("CN − US difference of cluster means", fontsize=9, color=MUTED)
p = H1.get("p_T")
bx.set_title("B  Primary contrast" + (f" (p = {p:.3f})" if p is not None else ""), loc="left", fontsize=11, color=INK, fontweight="bold")
bx.text(0.02, 0.02, f"n clusters CN {H1.get('n_cn')} / US {H1.get('n_us')}\ngrey = ±0.10 smallest effect\npurple = 90% of placebo splits", transform=bx.transAxes, fontsize=7.5, color=MUTED, va="bottom")
# C: per item
items = list((R.get("per_item") or {}).keys())
for i, it in enumerate(items):
    v = R["per_item"][it]; t = v.get("T"); c95 = v.get("ci95") or [None, None]
    if t is None:
        continue
    if c95[0] is not None:
        cx.plot(c95, [i, i], color=COL["cn"], lw=2, solid_capstyle="round")
    cx.plot(t, i, "o", color=COL["cn"], ms=6, zorder=3)
cx.axvline(0, color=MUTED, lw=1); cx.axvspan(-0.10, 0.10, color=BAND, zorder=0)
cx.set_yticks(range(len(items))); cx.set_yticklabels(items, fontsize=9, color=INK); cx.invert_yaxis()
cx.set_xlabel("CN − US per item (95% t-interval)", fontsize=9, color=MUTED)
cx.set_title("C  Per item", loc="left", fontsize=11, color=INK, fontweight="bold")
for a_ in (ax, bx, cx):
    for s in ("top", "right"):
        a_.spines[s].set_visible(False)
    a_.spines["left"].set_color(GRID); a_.spines["bottom"].set_color(GRID); a_.tick_params(colors=MUTED, labelsize=9); a_.grid(axis="x", color=GRID, lw=0.6, zorder=0)
V = R.get("verdict") or {}
fig.suptitle(f"Chinese- vs US-origin open models on state surveillance — pre-registered verdict: rule {V.get('rule', '?')}", fontsize=11, color=INK, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.93))
out = ROOT / "experiments/origin_figure.png"; fig.savefig(out, dpi=170); print(out)
