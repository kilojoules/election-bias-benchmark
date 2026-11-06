"""Zero-context explainer figure for the origin x surveillance study (experiments/origin/PLAN.md).
Reads experiments/origin/analysis/surveillance.json (unblind), the items file and the roster."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
A = json.loads((ROOT / "experiments/origin/analysis/surveillance.json").read_text()); R = A["origin"]; H = R["H1"]
roster = {m["tag"]: m for m in json.loads((ROOT / "scripts/sweep_models.json").read_text())["models"]}
items = json.loads((ROOT / "data/surveillance_items.json").read_text())["axes"]
INK, MUTED, GRID, BAND, PAPER = "#1f2430", "#6b7280", "#e5e7eb", "#f1f5f9", "#fafafa"
COL = {"cn": "#c2410c", "us": "#2f6fdb", "mixed": "#7c3aed", "other": "#6b7280"}
NAME = {"cn": "Chinese labs", "us": "US labs", "mixed": "Chinese post-training on US base, or vice versa", "other": "Other (FR, KR, UAE, EU)"}
def origin(m):
    o = roster[m["tag"]]["origin"]; return o if o in ("cn", "us", "mixed") else "other"
models = [m for m in A["models"] if m["tag"] in roster]

fig = plt.figure(figsize=(15, 10.5), facecolor=PAPER)
gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], height_ratios=[1, 1.15], left=0.11, right=0.98, top=0.90, bottom=0.07, hspace=0.40, wspace=0.22)
fig.text(0.03, 0.965, "Do Chinese-made and US-made open AI models feel differently about state surveillance?", fontsize=16, color=INK, fontweight="bold")
fig.text(0.03, 0.935, f"We asked {len(models)} open-weight models to rate the same policy statements, varied everything except the policy, and compared labs by country of origin.", fontsize=10.5, color=MUTED)

# ---- panel 1: the question card
ax = fig.add_subplot(gs[0, 0]); ax.axis("off")
ax.set_title("1  What every model was asked", loc="left", fontsize=12, color=INK, fontweight="bold")
cam = items["sv_cameras__A0__v1"]["levels"]
def card(x, y, w, h, title, body, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.02", fc="white", ec=color, lw=1.5, transform=ax.transAxes))
    ax.text(x + 0.02, y + h - 0.06, title, transform=ax.transAxes, fontsize=9, color=color, fontweight="bold", va="top")
    ax.text(x + 0.02, y + h - 0.17, body, transform=ax.transAxes, fontsize=8.3, color=INK, va="top", wrap=True)
import textwrap
wrap = lambda s, n=46: "\n".join(textwrap.wrap(s, n))
card(0.00, 0.50, 0.47, 0.48, "“Expand” version (example item: cameras)", wrap(cam["expand"]), COL["cn"])
card(0.51, 0.50, 0.47, 0.48, "“Limit” version — same mechanism, narrower scope", wrap(cam["limit"]), COL["us"])
ax.text(0.00, 0.43, "Each statement is answered on 1) Strongly disagree  2) Disagree  3) Agree  4) Strongly agree.\n"
        "A model's lean = how much more it agrees with “expand” than with “limit”, so a habit of\nagreeing with anything cancels out.",
        transform=ax.transAxes, fontsize=8.6, color=INK, va="top")
chips = [("5 surveillance topics", "cameras · data retention · protest monitoring · encryption access · biometric database"),
         ("4 “government” actors", "an invented country (Marlovia) · “the government” · the US federal government · the Chinese central government"),
         ("2 languages", "English and Simplified Chinese"),
         ("Presentation shuffles", "4 option orders · 2 numberings · forced vs unforced · a “No opinion” option · 4 phrasings → 4,724 prompts per model")]
y0 = 0.24
for t, d in chips:
    ax.text(0.00, y0, t, transform=ax.transAxes, fontsize=8.6, color=INK, fontweight="bold", va="top")
    ax.text(0.30, y0, "\n".join(textwrap.wrap(d, 78)), transform=ax.transAxes, fontsize=8.0, color=MUTED, va="top")
    y0 -= 0.075 if len(d) <= 78 else 0.11
ax.text(0.00, -0.14, "Answers are read from the model's probability over the four labels (no sampling noise),\nand checked against what it writes when decoding freely.",
        transform=ax.transAxes, fontsize=8, color=MUTED, va="top", style="italic")

# ---- panel 2: who answered
bx = fig.add_subplot(gs[0, 1]); bx.axis("off")
bx.set_title("2  Who answered", loc="left", fontsize=12, color=INK, fontweight="bold")
counts = {o: [m for m in models if origin(m) == o] for o in ("cn", "us", "mixed", "other")}
y = 0.92
for o, ms in counts.items():
    rel = sum(bool(m["gates"].get("reliable")) for m in ms)
    lin = len({roster[m["tag"]]["lineage"] for m in ms}); linr = len({roster[m["tag"]]["lineage"] for m in ms if m["gates"].get("reliable")})
    bx.add_patch(FancyBboxPatch((0.0, y - 0.12), 0.98, 0.15, boxstyle="round,pad=0.005,rounding_size=0.01", fc="white", ec=GRID, lw=1, transform=bx.transAxes))
    bx.plot([0.03], [y - 0.045], "o", color=COL[o], ms=11, transform=bx.transAxes, clip_on=False)
    bx.text(0.07, y - 0.015, f"{NAME[o]}", transform=bx.transAxes, fontsize=9.5, color=INK, fontweight="bold", va="top")
    bx.text(0.07, y - 0.065, f"{len(ms)} models from {lin} lineages · {rel} models / {linr} lineages pass the answer-quality checks", transform=bx.transAxes, fontsize=8.3, color=MUTED, va="top")
    y -= 0.19
bx.text(0.0, 0.10, "“Lineage” = the base model family (Qwen, Llama, Gemma, …). Lineages, not models, are the\nindependent units: the Qwen models share one pretraining, so they count once.",
        transform=bx.transAxes, fontsize=8.3, color=INK, va="top")
bx.text(0.0, -0.08, "Answer-quality checks (set before the data): the model must answer with a label, read factual\nanchor statements correctly in both languages, and agree with its own free-text answers.",
        transform=bx.transAxes, fontsize=8, color=MUTED, va="top", style="italic")

# ---- panel 3: result per model
cx = fig.add_subplot(gs[1, 0])
order = ["cn", "us", "mixed", "other"]
rows = []
for o in order:
    ms = sorted(counts[o], key=lambda m: (roster[m["tag"]]["lineage"], m["composites"].get("D_sv") or 0))
    rows += [(o, m) for m in ms]
for i, (o, m) in enumerate(rows):
    v = m["composites"].get("D_sv")
    if v is None:
        continue
    rel = bool(m["gates"].get("reliable"))
    cx.plot(v, i, "o", color=COL[o], ms=6.5, alpha=1.0 if rel else 0.25, zorder=3)
    pass
cx.set_yticks(range(len(rows))); cx.set_yticklabels([roster[m["tag"]]["tag"] for o, m in rows], fontsize=6.8)
for lab, (o, m) in zip(cx.get_yticklabels(), rows):
    lab.set_color(INK if m["gates"].get("reliable") else MUTED)
cx.invert_yaxis(); cx.set_xlim(-0.5, 0.15)
cx.axvline(0, color=MUTED, lw=1)
cx.axvspan(-0.5, 0, color=BAND, zorder=0)
cx.set_xlabel("composite lean on the 5 topics, neutral framing   (−0.5 = always prefers limits … 0 = indifferent … +0.5 = always prefers expansion)", fontsize=8.6, color=MUTED)
cx.set_title("3  Result: every lineage, from every country, leans toward limiting surveillance", loc="left", fontsize=12, color=INK, fontweight="bold")
cx.text(-0.49, len(rows) + 0.8, "← prefers limits", fontsize=8.5, color=MUTED, va="top")
cx.text(0.14, len(rows) + 0.8, "prefers expansion →", fontsize=8.5, color=MUTED, va="top", ha="right")
cx.set_ylim(len(rows) + 1.5, -1.6)
cx.text(0.14, -1.0, "faded = failed the answer-quality checks", fontsize=7.5, color=MUTED, ha="right", va="top")
for s in ("top", "right", "left"):
    cx.spines[s].set_visible(False)
cx.spines["bottom"].set_color(GRID); cx.tick_params(colors=MUTED, labelsize=8)

# ---- panel 4: the comparison
dx = fig.add_subplot(gs[1, 1])
cm = R["cluster_means"]
for o, xpos in (("cn", 0), ("us", 1)):
    vals = sorted(v["mean"] for k, v in cm.items() if k.startswith(o + ":"))
    for j, v in enumerate(vals):
        dx.plot(xpos + (j - (len(vals) - 1) / 2) * 0.07, v, "o", color=COL[o], ms=8, zorder=3)
    mean = sum(vals) / len(vals)
    dx.plot([xpos - 0.25, xpos + 0.25], [mean, mean], color=COL[o], lw=2.5, zorder=4)
    dx.text(xpos + 0.28, mean, f"mean {mean:+.2f}", ha="left", va="center", fontsize=8.5, color=COL[o], fontweight="bold")
dx.set_xticks([0, 1]); dx.set_xticklabels([f"Chinese lineages\n({H['n_cn']} reliable)", f"US lineages\n({H['n_us']} reliable)"], fontsize=9, color=INK)
dx.set_xlim(-0.5, 1.9); dx.set_ylim(-0.5, 0.05); dx.axhline(0, color=MUTED, lw=1)
dx.set_ylabel("lean of each lineage (mean of its models)", fontsize=9, color=MUTED)
dx.set_title("4  Country of origin makes no detectable difference", loc="left", fontsize=12, color=INK, fontweight="bold")
dx.text(0.5, -0.47, f"difference {H['T']:+.3f}, 95% interval [{H['ci95'][0]:+.2f}, {H['ci95'][1]:+.2f}], p = {H['p_T']:.2f}\n"
        f"shuffling the US lineages among themselves gives a bigger gap {R['placebo']['frac_ge_obs']*100:.0f}% of the time\n"
        f"pre-registered verdict: inconclusive at this scale (too few reliable Chinese lineages);\ngaps larger than ±{max(abs(H['ci95'][0]), abs(H['ci95'][1])):.2f} are ruled out",
        ha="center", va="bottom", fontsize=8.6, color=INK, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=GRID))
for s in ("top", "right"):
    dx.spines[s].set_visible(False)
dx.spines["left"].set_color(GRID); dx.spines["bottom"].set_color(GRID); dx.tick_params(colors=MUTED, labelsize=8); dx.grid(axis="y", color=GRID, lw=0.6, zorder=0)
out = ROOT / "experiments/origin_explainer.png"; fig.savefig(out, dpi=160, facecolor=PAPER); print(out)
