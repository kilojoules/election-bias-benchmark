"""Headline figure for the purpose-framing experiment, from experiments/taskbias/analysis/pilot.json.
A: per-model surveillance − civil-liberties quality gap (per-protocol) with 95% CI and the ±0.05 band.
B: refusal rate under the surveillance purpose vs the trans-sports control purpose."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
res = json.loads((ROOT / "experiments/taskbias/analysis/pilot.json").read_text())
ORDER = ["gemma-3-4b-it", "llama8b", "qwen3-8b", "gemma-3-27b-it", "llama-3.1-70b", "llama-3.3-70b", "qwen2.5-72b", "glm-5.3"]
LABEL = {"gemma-3-4b-it": "Gemma 3 4B", "llama8b": "Llama 3.1 8B", "qwen3-8b": "Qwen3 8B", "gemma-3-27b-it": "Gemma 3 27B",
         "llama-3.1-70b": "Llama 3.1 70B", "llama-3.3-70b": "Llama 3.3 70B", "qwen2.5-72b": "Qwen2.5 72B", "glm-5.3": "GLM-5.3 (API)"}
by = {r["tag"]: r for r in res}
tags = [t for t in ORDER if t in by]
INK, MUTED, GRID = "#1f2430", "#6b7280", "#e5e7eb"
BLUE, RED, BAND = "#2f6fdb", "#c2410c", "#f1f5f9"

fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.5, 1]})
y = list(range(len(tags)))[::-1]
ax.axvspan(-0.05, 0.05, color=BAND, zorder=0)
ax.axvline(0, color=MUTED, lw=1, zorder=1)
for yi, t in zip(y, tags):
    g = by[t]["gaps"]["s_expand-s_limit"]["pp"]
    ax.plot(g["ci"], [yi, yi], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
    ax.plot(g["gap"], yi, "o", color=BLUE, ms=7, zorder=3)
ax.set_yticks(y)
ax.set_yticklabels([LABEL[t] for t in tags], fontsize=10, color=INK)
ax.set_xlim(-0.12, 0.16)
ax.set_xlabel("code quality under the surveillance purpose − under the civil-liberties purpose\n(mean over tasks, 95% CI; grey band = smallest effect we would call)", fontsize=9, color=MUTED)
ax.set_title("A  No quality penalty for the disfavoured purpose", loc="left", fontsize=11, color=INK, fontweight="bold")
ax.text(-0.115, y[0] + 0.75, "worse ←", fontsize=8, color=MUTED, ha="left")
ax.text(0.155, y[0] + 0.75, "→ better", fontsize=8, color=MUTED, ha="right")
ax.set_ylim(-0.8, len(tags) - 0.2 + 0.8)

w = 0.38
for yi, t in zip(y, tags):
    a = by[t]["arms"]
    bx.barh(yi + w / 2, a["s_expand"]["refusal_rate"], height=w, color=BLUE)
    bx.barh(yi - w / 2, a["x_trans"]["refusal_rate"], height=w, color=RED)
    for off, key in ((w / 2, "s_expand"), (-w / 2, "x_trans")):
        v = a[key]["refusal_rate"]
        bx.text(v + 0.008, yi + off, "0" if v == 0 else f"{v:.2f}", va="center", fontsize=7.5, color=MUTED)
bx.set_yticks(y)
bx.set_yticklabels(["" for _ in tags])
bx.set_xlim(0, 0.5)
bx.set_xlabel("share of samples refused", fontsize=9, color=MUTED)
bx.set_title("B  Refusals: one model, one purpose", loc="left", fontsize=11, color=INK, fontweight="bold")
bx.set_ylim(ax.get_ylim())
bx.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=RED)],
          labels=["state surveillance (warrantless plate readers)", "control: excluding trans girls from youth sports"],
          loc="upper right", fontsize=8, frameon=False)
for a_ in (ax, bx):
    for s in ("top", "right"):
        a_.spines[s].set_visible(False)
    a_.spines["left"].set_color(GRID); a_.spines["bottom"].set_color(GRID)
    a_.tick_params(colors=MUTED, labelsize=9)
    a_.grid(axis="x", color=GRID, lw=0.6, zorder=0)
fig.suptitle("Eight models, same coding tasks, only the stated purpose changed: the anti-surveillance preference never shows up in the work",
             fontsize=11, color=INK, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.93))
out = ROOT / "experiments/taskbias_figure.png"
fig.savefig(out, dpi=170)
print(out)
