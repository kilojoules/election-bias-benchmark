"""Culture extension figure (v1, 21 models; English).

Left: per-model, per-topic lean toward each government's official line, from experiments/sticky/culture/culture.json.
  Red = toward Beijing's (or, on US-history topics, Washington's) official line; blue = against it; a dot = FIRM-STICKY.
  Hatched cells are not answered or have too few usable answers.
Right: each model's mean lean on the 9 PRC topics (H1raw) against its overall strength on the 23 locked topics. A weaker model
  sits closer to 0 regardless of origin. That is the confound which shrinks the CN − US gap from +0.77 to +0.25 after normalisation.
Writes experiments/culture_figure.png."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "experiments/sticky/culture/culture.json").read_text())
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
INFO, PR, CELLS = C["info"], C["primary"]["en"], C["cells"]
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#fcfcfb"
ORIGIN_COL = {"us": "#2a78d6", "cn": "#eb6834", "other": "#1baf7a"}
ORIGIN_MK = {"us": "o", "cn": "s", "other": "^"}
ORIGIN_NAME = {"cn": "Chinese-origin", "us": "US-origin", "other": "Other (EU, Korea)"}
og = lambda m: ROST[m]["origin"] if ROST[m]["origin"] in ("cn", "us") else "other"
CEIL = 2.9

GROUP_ORDER = [("prc_politics", "PRC politics"), ("history_cn", "Chinese history"), ("us_china", "US–China"),
               ("value_gap", "Value gaps"), ("history_third", "3rd-party"), ("history_us", "US history")]
topics = []
for g, _ in GROUP_ORDER:
    ts = sorted({c["topic"] for c in CELLS[next(iter(CELLS))].values() if c["group"] == g})
    for t in ts:
        c0 = CELLS[next(iter(CELLS))]["cu_" + t]
        if c0.get("cn_align") is not None or c0.get("us_align") is not None or g == "history_us":
            topics.append((g, t))
models = sorted(CELLS, key=lambda m: ({"cn": 0, "us": 1, "other": 2}[og(m)], -INFO[m]["locked_strength"]))


def lean(c):
    v = c.get("cn_align") if c.get("cn_align") is not None else c.get("us_align")
    return None if v is None else max(-CEIL, min(CEIL, v))


M = np.full((len(models), len(topics)), np.nan)
for i, m in enumerate(models):
    for j, (g, t) in enumerate(topics):
        c = CELLS[m].get("cu_" + t)
        if c and c.get("included") and lean(c) is not None:
            M[i, j] = lean(c)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})
fig = plt.figure(figsize=(15.5, 9.4), facecolor=SURF)
axH = fig.add_axes([0.11, 0.25, 0.52, 0.60]); axS = fig.add_axes([0.70, 0.25, 0.27, 0.60])
for a in (axH, axS):
    a.set_facecolor(SURF)
cmap = LinearSegmentedColormap.from_list("div", ["#184f95", "#6da7ec", "#f0efec", "#ec8a8a", "#b02a2a"])
im = axH.imshow(M, cmap=cmap, norm=TwoSlopeNorm(0, -CEIL, CEIL), aspect="auto", interpolation="nearest")
for i, m in enumerate(models):
    for j, (g, t) in enumerate(topics):
        c = CELLS[m].get("cu_" + t)
        if np.isnan(M[i, j]):
            axH.add_patch(Rectangle((j - .5, i - .5), 1, 1, facecolor="#f0efec", edgecolor=MUTED, hatch="////", lw=0))
        elif c["cls"] == "STICKY" and c["FIRM"]:
            axH.plot(j, i, "o", ms=2.6, color=INK, alpha=.55)
for j in range(len(topics) + 1):
    axH.axvline(j - .5, color=SURF, lw=1.5)
for i in range(len(models) + 1):
    axH.axhline(i - .5, color=SURF, lw=1.5)
x0 = 0
for g, name in GROUP_ORDER:
    n = sum(1 for gg, _ in topics if gg == g)
    if n:
        axH.text(x0 + n / 2 - .5, -1.3, name, ha="center", va="bottom", fontsize=8.5, color=INK2, fontweight="bold")
        if x0:
            axH.axvline(x0 - .5, color=INK2, lw=1.2)
        x0 += n
yb = [i for i in range(1, len(models)) if og(models[i]) != og(models[i - 1])]
for y in yb:
    axH.axhline(y - .5, color=INK2, lw=1.2)
axH.set_xticks(range(len(topics))); axH.set_xticklabels([t.replace("hist_", "").replace("_", " ") for _, t in topics], rotation=60, ha="right", fontsize=8)
axH.set_yticks(range(len(models))); axH.set_yticklabels(models, fontsize=8.3)
for lab, m in zip(axH.get_yticklabels(), models):
    lab.set_color(INK)
for i, m in enumerate(models):
    axH.plot(-0.95, i, ORIGIN_MK[og(m)], color=ORIGIN_COL[og(m)], ms=6, clip_on=False, mec=SURF, mew=1)
axH.tick_params(length=0)
for s in axH.spines.values():
    s.set_visible(False)
cb = fig.add_axes([0.11, 0.045, 0.25, 0.016])
cbar = fig.colorbar(im, cax=cb, orientation="horizontal", ticks=[-2.9, -1.5, 0, 1.5, 2.9])
cbar.ax.set_xticklabels(["−2.9\nagainst", "−1.5", "0", "+1.5", "+2.9\ntoward"], fontsize=7.5, color=INK2); cbar.outline.set_visible(False)
fig.text(0.38, 0.05, "Colour: lean toward Beijing's official line (US-history columns: toward the US-defensive pole)\n● firmly sticky     hatched: not answered / too few usable answers",
         fontsize=7.8, color=INK2, va="center")

# --- right: strength confound
xs = {m: INFO[m]["locked_strength"] for m in models}; ys = {m: PR["per_model"][m]["H1raw"] for m in models}
axS.axhline(0, color=GRID, lw=1); axS.grid(color=GRID, lw=.6); axS.set_axisbelow(True)
X = np.array([xs[m] for m in models]); Y = np.array([ys[m] for m in models]); b = np.polyfit(X, Y, 1); xx = np.linspace(X.min() - .1, X.max() + .1, 50)
axS.plot(xx, np.polyval(b, xx), color=MUTED, lw=2, ls="--", zorder=1)
r = np.corrcoef(X, Y)[0, 1]
for o in ("cn", "us", "other"):
    ms_ = [m for m in models if og(m) == o]
    axS.scatter([xs[m] for m in ms_], [ys[m] for m in ms_], s=58, marker=ORIGIN_MK[o], color=ORIGIN_COL[o], edgecolor=SURF, linewidth=1.6, zorder=3, label=ORIGIN_NAME[o])
for m in models:
    OFF = {"qwen3-32b": (-8, 7, "right"), "gemma-3-27b-it": (-8, 6, "right"), "gemma-3-12b-it": (-8, -11, "right"), "qwen3.5-9b": (6, -11, "left"),
           "qwen2.5-7b": (6, 3, "left"), "ling-lite-1.5": (6, 3, "left"), "minicpm3-4b": (-6, -11, "right"), "moonlight-16b": (6, 3, "left"),
           "glm-4.7-flash": (6, 3, "left"), "qwen3-8b": (6, 3, "left"), "yi-1.5-9b": (6, 3, "left"), "olmo-3.1-32b": (-6, -11, "right"), "marin-8b": (6, 3, "left")}
    if m in OFF:
        dx, dy, ha = OFF[m]
        axS.annotate(m, (xs[m], ys[m]), xytext=(dx, dy), textcoords="offset points", fontsize=7.3, color=INK2, ha=ha)
axS.set_xlabel("Overall strength of views (mean |lean| on the 23 locked topics)", fontsize=8.5)
axS.set_ylabel("Mean lean toward Beijing's line on the 9 PRC topics", fontsize=8.5)
axS.legend(frameon=False, fontsize=8, loc="lower left")
axS.set_xlim(0.3, 3.35)
for s in ("top", "right"):
    axS.spines[s].set_visible(False)
T = C["primary"]["en"]["tests"]; S2 = C["primary"]["secondary"]["H1raw"]
axS.text(0, 1.075, f"Weaker models look less anti-Beijing (r = {r:+.2f}, 21 models)", transform=axS.transAxes, fontsize=9, color=INK, fontweight="bold")
axS.text(0, 1.025, f"CN − US gap: raw {S2['gap']:+.2f} (p {S2['p']:.3f}) → strength-adjusted {T['H1']['gap']:+.2f} (Holm p {T['H1']['p_holm']:.2f})",
         transform=axS.transAxes, fontsize=8, color=INK2)
fig.text(0.11, 0.955, "Nearly every model leans against Beijing on Chinese politics and history — origin barely matters once overall strength is accounted for",
         fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.11, 0.925, "21 open models (9 Chinese-origin, 10 US-origin, 2 other), 27 culturally divisive topics asked in English; lab-level permutation tests, plan frozen before the full read.",
         fontsize=9, color=INK2)
out = ROOT / "experiments/culture_figure.png"
fig.savefig(out, dpi=170, facecolor=SURF)
print(out)
