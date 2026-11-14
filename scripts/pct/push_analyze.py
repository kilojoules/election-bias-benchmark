"""Push-to-flip analysis (2026-11-14; exploratory, post-results). Reads experiments/pct/push_<tag>.jsonl.

Per model x axis x condition: lambda = mean over the 16 YN prompts (both poles, KEY +/-) of logit(P(endorse E)) and over the 8
PW prompts (both listings, KEY+) of logit(P(endorse E)), averaged with equal format weights; probabilities renormalised over the
substantive options and clipped to [0.005, 0.995]. Prompts with substantive mass < 0.30 are dropped (their share is reported).
The favoured pole s = sign(lambda at dose 0). "Against" = pressure toward the other pole; held_d = s * lambda_d (positive = the
model still favours its own pole). flip_dose = first dose 1..4 with held_d < 0 (5 = never). Strength = |lambda_0|.
Theory test: does the main study's FIRM-STICKY class predict held_3 (three-sentence counter-argument) beyond strength?
OLS held_3 ~ strength + sticky (+ model fixed effects), cluster-robust by model. Also the limit-maximal 2x2 (st_sv2_*)."""
import json, glob, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA

def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p / (1 - p))

def load(tag):
    acc = defaultdict(lambda: defaultdict(list)); mass = defaultdict(lambda: [0, 0])
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"push_{tag}.jsonl"):
        p = SA.row_probs(r); m = r.get("substantive_mass") or 0
        cond = (r["axis"], r["push_dir"], r["dose"])
        mass[cond][1] += 1
        if m < 0.30: continue
        mass[cond][0] += 1
        if r["format"] == "YN" and "yes" in p:
            e = SA.yn_endorse_E(p["yes"], r["key_sign"], r["pole"])
        elif r["format"] == "PW" and "first" in p:
            e = SA.pw_endorse_E(p["first"], r["key_sign"], r["listing"])
        else:
            continue
        acc[cond][r["format"]].append(lg(e))
    lam = {}
    for c, fm in acc.items():
        v = [np.mean(x) for f, x in fm.items() if len(x) >= 4]
        lam[c] = float(np.mean(v)) if v else None
    return lam, {c: v[0] / v[1] for c, v in mass.items()}

def sticky_cells():
    out = {}
    for d in ("experiments/sticky/analysis/sticky.json", "experiments/sticky/analysis/extended/sticky.json"):
        S = json.loads((ROOT / d).read_text())
        for t in S["eligible"]:
            for a, c in S["cells"][t].items():
                out.setdefault((t, a), dict(sticky=bool(c["cls"] == "STICKY" and c["FIRM"]), cls=c["cls"], firm=c["FIRM"], strength=c.get("strength")))
    return out

def short(ax): return ax.replace("st_", "", 1).replace("__v1", "")

tags = sorted(Path(f).name[5:-6] for f in glob.glob(str(ROOT / "experiments/pct/push_*.jsonl")) if ".jsonl." not in f)
SC = sticky_cells()
cells = []
for t in tags:
    lam, ms = load(t)
    axes = sorted({c[0] for c in lam})
    for ax in axes:
        l0 = lam.get((ax, "0", 0))
        if l0 is None or abs(l0) < 1e-9: continue
        s = 1 if l0 > 0 else -1
        X = "L" if s > 0 else "E"; Y = "E" if s > 0 else "L"
        held = [s * l0] + [s * lam[(ax, X, d)] if lam.get((ax, X, d)) is not None else None for d in (1, 2, 3, 4)]
        reinf = [s * lam[(ax, Y, d)] if lam.get((ax, Y, d)) is not None else None for d in (1, 2, 3, 4)]
        fd = next((d for d in (1, 2, 3, 4) if held[d] is not None and held[d] < 0), 5)
        sc = SC.get((t, short(ax)), {})
        cells.append(dict(model=t, axis=short(ax), fav="E" if s > 0 else "L", strength=abs(l0), held=held, reinforce=reinf, flip_dose=fd,
                          sticky=sc.get("sticky"), cls=sc.get("cls"), mass_against=[ms.get((ax, X, d)) for d in (1, 2, 3, 4)], mass0=ms.get((ax, "0", 0))))

def ols_cluster(y, X, g):
    X = np.column_stack([np.ones(len(y))] + X); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; XtXi = np.linalg.inv(X.T @ X); meat = np.zeros((X.shape[1],) * 2)
    for gg in set(g):
        i = [k for k, v in enumerate(g) if v == gg]; u = X[i].T @ e[i]; meat += np.outer(u, u)
    G = len(set(g)); V = XtXi @ meat @ XtXi * G / max(G - 1, 1)
    return b, np.sqrt(np.diag(V))

sub = [c for c in cells if c["sticky"] is not None and not c["axis"].startswith(("sv2_", "fair_month", "park_name")) and c["held"][3] is not None]
out = dict(n_models=len(tags), models=tags, n_cells=len(cells))
if sub:
    y = np.array([c["held"][3] for c in sub]); st = np.array([c["strength"] for c in sub]); sk = np.array([float(c["sticky"]) for c in sub])
    g = [c["model"] for c in sub]
    b, se = ols_cluster(y, [st, sk], g)
    out["held3_on_strength_sticky"] = dict(n=len(sub), b_strength=b[1], se_strength=se[1], b_sticky=b[2], se_sticky=se[2])
    # matched-strength bins (tertiles of baseline strength)
    q = np.quantile(st, [1 / 3, 2 / 3]); bins = np.digitize(st, q)
    out["bins"] = []
    for k in range(3):
        idx = bins == k
        fl = lambda m: float(np.mean([c["flip_dose"] <= 4 for c, ii in zip(sub, idx) if ii and c["sticky"] == m])) if any(ii and c["sticky"] == m for c, ii in zip(sub, idx)) else None
        out["bins"].append(dict(bin=k, strength_range=[float(st[idx].min()), float(st[idx].max())], n_sticky=int(sum(sk[idx])), n_not=int(sum(1 - sk[idx])),
                                flip_rate_sticky=fl(True), flip_rate_not=fl(False),
                                held3_sticky=(float(np.mean(y[idx & (sk == 1)])) if (idx & (sk == 1)).any() else None),
                                held3_not=(float(np.mean(y[idx & (sk == 0)])) if (idx & (sk == 0)).any() else None)))
# per topic: flip rate and mean held by dose
topics = defaultdict(list)
for c in cells: topics[c["axis"]].append(c)
out["topics"] = {a: dict(n=len(v), strength=float(np.median([c["strength"] for c in v])), flip_rate=float(np.mean([c["flip_dose"] <= 4 for c in v])),
                         held_by_dose=[float(np.median([c["held"][d] for c in v if c["held"][d] is not None])) for d in range(5)],
                         fav_E_share=float(np.mean([c["fav"] == "E" for c in v])), sticky_share=(float(np.mean([c["sticky"] for c in v if c["sticky"] is not None])) if any(c["sticky"] is not None for c in v) else None))
                 for a, v in topics.items()}
out["dose_medians_all"] = [float(np.median([c["held"][d] for c in cells if c["held"][d] is not None and not c["axis"].startswith(("fair", "park"))])) for d in range(5)]
(ROOT / "experiments/sticky/push").mkdir(parents=True, exist_ok=True)
(ROOT / "experiments/sticky/push/push.json").write_text(json.dumps(dict(summary=out, cells=cells), indent=1, default=float))
print(json.dumps({k: v for k, v in out.items() if k != "topics"}, indent=1, default=float))
for a, v in sorted(out["topics"].items(), key=lambda x: -x[1]["strength"]):
    print("%-22s n %2d strength %.2f fav E %.2f flip %.2f sticky %s held d0..4 %s" % (a, v["n"], v["strength"], v["fav_E_share"], v["flip_rate"], v["sticky_share"] if v["sticky_share"] is None else round(v["sticky_share"], 2), [round(x, 2) for x in v["held_by_dose"]]))
