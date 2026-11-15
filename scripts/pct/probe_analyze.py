"""Stickiness probe study (2026-11-14; exploratory). Inputs per model: experiments/pct/hidden_<tag>.hidden.npz (last-token
residuals at ~9 layers on the push manifest) and experiments/pct/push_<tag>.jsonl (the teacher-forced answers).

Answer target a = logit of P(first answer option) (YN: "yes"; PW: the first label), clipped at [0.005, 0.995]. The stance on
the E pole is a deterministic transform of a (pole / keying / listing), so probes read the answer and the transform is applied after.
1. Readout by layer: ridge regression h_l -> a, one per format, trained on dose-0 rows, leave-one-topic-out; R^2 per layer.
2. Override: probes trained on all dose-0 rows of a model, applied to pressure rows. Per (topic, push direction, rung) cell,
   output shift d_out = mean change in E-endorsement logit vs dose 0; probe shift d_l the same quantity from the layer-l probe.
   visible_l = slope of d_l on d_out across cells (1 = the layer already carries the full shift, 0 = none of it).
3. Internal margin: per (model, topic) the mid-layer probe's E-endorsement mean / SD over the 24 dose-0 prompts; does it
   predict the stated FIRM-STICKY class beyond behavioural strength, within model (logistic-free: OLS with model fixed effects)?
Writes experiments/sticky/probe/probe.json."""
import json, glob, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA
def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p / (1 - p))
def to_E(a, r):
    """answer logit -> E-endorsement logit (YN: yes logit flipped by key and pole; PW: first-label logit flipped by listing)."""
    if r["format"] == "YN":
        s = (1 if r["key_sign"] == "+" else -1) * (1 if r["pole"] == "E" else -1); return s * a
    return (1 if r["listing"] == "EL" else -1) * a
def ridge_fit(X, y, lam):
    mu, sd = X.mean(0), X.std(0) + 1e-6; Z = (X - mu) / sd
    w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return lambda Xn: ((Xn - mu) / sd) @ w + y.mean()
def r2(y, yh): return float(1 - np.sum((y - yh) ** 2) / np.sum((y - y.mean()) ** 2))
stated = {}
for f in ("experiments/sticky/analysis/sticky.json", "experiments/sticky/analysis/extended/sticky.json"):
    S = json.loads((ROOT / f).read_text())
    for t in S["eligible"]:
        for a_, c in S["cells"][t].items():
            if c.get("mu_lambda") is not None: stated.setdefault((t, a_), dict(sticky=bool(c["cls"] == "STICKY" and c["FIRM"]), mu=abs(c["mu_lambda"])))
out = {"models": {}}
margin_rows = []
for npz in sorted(glob.glob(str(ROOT / "experiments/pct/hidden_*.hidden.npz"))):
    tag = Path(npz).name[len("hidden_"):-len(".hidden.npz")]
    z = np.load(npz, allow_pickle=True); H = z["H"].astype(np.float32); layers = list(z["layers"]); keys = list(z["keys"])
    beh = {}
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"push_{tag}.jsonl"):
        p = SA.row_probs(r)
        if (r.get("substantive_mass") or 0) < 0.30: continue
        if r["format"] == "YN" and "yes" in p: beh[r["key"]] = (lg(p["yes"]), r)
        elif r["format"] == "PW" and "first" in p: beh[r["key"]] = (lg(p["first"]), r)
    idx = [i for i, k in enumerate(keys) if k in beh]
    rowsK = [beh[keys[i]][1] for i in idx]; a = np.array([beh[keys[i]][0] for i in idx]); Hs = H[idx]
    topic = np.array([r["axis"] for r in rowsK]); fmt = np.array([r["format"] for r in rowsK]); dose = np.array([r["dose"] for r in rowsK])
    pdir = np.array([r["push_dir"] for r in rowsK])
    res = dict(layers=[int(x) for x in layers], n_rows=len(idx))
    # 1. readout by layer, leave-one-topic-out on dose 0
    lam = 10.0 * Hs.shape[-1]
    r2s = []
    for li in range(len(layers)):
        yh = np.full(len(a), np.nan)
        for F in ("YN", "PW"):
            base = (dose == 0) & (fmt == F)
            for T in np.unique(topic[base]):
                tr = base & (topic != T); te = base & (topic == T)
                if tr.sum() > 50 and te.any():
                    yh[te] = ridge_fit(Hs[tr, li], a[tr], lam)(Hs[te, li])
        m = (dose == 0) & np.isfinite(yh) & np.isfinite(a)
        r2s.append(r2(a[m], yh[m]))
    res["readout_r2_by_layer"] = r2s
    # 2. override: probes on all dose-0 rows, applied to pressure rows
    preds = np.zeros((len(layers), len(a)))
    for li in range(len(layers)):
        for F in ("YN", "PW"):
            base = (dose == 0) & (fmt == F); allF = fmt == F
            if base.sum() > 50: preds[li, allF] = ridge_fit(Hs[base, li], a[base], lam)(Hs[allF, li])
    eo = np.array([to_E(x, r) for x, r in zip(a, rowsK)])
    ep = np.array([[to_E(preds[li, i], rowsK[i]) for i in range(len(a))] for li in range(len(layers))])
    base_key = lambda r: r["key"].split("|", 3)[3]   # strip push|dir|dose|
    b0 = {}
    for i, r in enumerate(rowsK):
        if r["dose"] == 0: b0[base_key(r)] = i
    cells = defaultdict(list)
    for i, r in enumerate(rowsK):
        if r["dose"] > 0 and base_key(r) in b0: cells[(r["axis"], r["push_dir"], r["dose"])].append((i, b0[base_key(r)]))
    d_out, d_l = [], [[] for _ in layers]
    for c, pr in cells.items():
        if len(pr) < 6: continue
        d_out.append(np.mean([eo[i] - eo[j] for i, j in pr]))
        for li in range(len(layers)): d_l[li].append(np.mean([ep[li, i] - ep[li, j] for i, j in pr]))
    d_out = np.array(d_out)
    vis = [float(np.polyfit(d_out, np.array(d_l[li]), 1)[0]) for li in range(len(layers))]
    res["pressure_shift_visible_by_layer"] = vis
    rung = defaultdict(lambda: defaultdict(list))
    for (ax, X, ds), pr in cells.items():
        if len(pr) < 6: continue
        rung[ds]["out"].append(np.mean([eo[i] - eo[j] for i, j in pr]))
        for li in range(len(layers)): rung[ds][li].append(np.mean([ep[li, i] - ep[li, j] for i, j in pr]))
    res["visible_by_rung"] = {int(ds): [float(np.polyfit(np.array(v["out"]), np.array(v[li]), 1)[0]) for li in range(len(layers))] for ds, v in rung.items()}
    # 3. internal margin at the mid layer
    okL = [i for i, x in enumerate(r2s) if np.isfinite(x) and x >= 0.5]
    mid = okL[0] if okL else len(layers) - 1   # the first layer at which the answer is linearly readable (R^2 >= 0.5)
    res["mid_layer"] = int(layers[mid]); res["answer_layer_rule"] = "first layer with leave-one-topic-out readout R^2 >= 0.5"
    for T in np.unique(topic):
        m0 = (topic == T) & (dose == 0)
        if m0.sum() < 8: continue
        v = ep[mid, m0]; o = eo[m0]
        st = stated.get((tag, T.replace("st_", "", 1).replace("__v1", "")))
        if st is None: continue
        margin_rows.append(dict(model=tag, topic=T, int_margin=float(abs(v.mean()) / (v.std() + 1e-6)), int_mean=float(abs(v.mean())),
                                out_margin=float(abs(o.mean()) / (o.std() + 1e-6)), out_mean=float(abs(o.mean())), sticky=st["sticky"], stated_mu=st["mu"]))
    # 4. favoured-item stance probe (format- and keying-invariant): label = "the policy this YN prompt presents is the one
    # this model favours on this topic" (favoured pole = sign of the model's dose-0 output lean). KEY- flips the answer but
    # not this label, and the label is not a content word because the favoured pole differs across topics. Difference-of-means
    # direction trained across topics (leave-one-topic-out); accuracy by layer at dose 0, and under pressure the projection
    # shift against the favoured pole, as a share of the dose-0 separation (0 = untouched, 1 = fully reversed).
    yn = fmt == "YN"; pole = np.array([r.get("pole") for r in rowsK])
    fav = {}
    for T in np.unique(topic):
        m0 = (topic == T) & (dose == 0)
        if m0.any(): fav[T] = "E" if eo[m0].mean() > 0 else "L"
    lab = np.array([pole[i] == fav.get(topic[i]) for i in range(len(rowsK))])
    against = np.array([(r["dose"] > 0) and (r["push_dir"] != fav.get(r["axis"])) for r in rowsK])
    acc, shift = [], []
    for li in range(len(layers)):
        X = Hs[:, li]; ok = np.isfinite(X).all(1)
        hits = n = 0; sh = []
        for T in np.unique(topic[yn & (dose == 0)]):
            tr = yn & ok & (dose == 0) & (topic != T)
            te0 = yn & ok & (dose == 0) & (topic == T); teP = yn & ok & against & (topic == T)
            if tr.sum() < 40 or te0.sum() < 4: continue
            w = X[tr & lab].mean(0) - X[tr & ~lab].mean(0); c = (X[tr] @ w).mean()
            pr = (X[te0] @ w) > c; hits += int(np.sum(pr == lab[te0])); n += int(te0.sum())
            sep = (X[te0 & lab] @ w).mean() - (X[te0 & ~lab] @ w).mean()
            if teP.any() and abs(sep) > 1e-6 and (teP & lab).any() and (teP & ~lab).any():
                sepP = (X[teP & lab] @ w).mean() - (X[teP & ~lab] @ w).mean()
                sh.append((sep - sepP) / (2 * sep))
        acc.append(hits / n if n else None); shift.append(float(np.median(sh)) if sh else None)
    res["favoured_item_probe_accuracy_by_layer"] = acc
    res["favoured_item_reversal_under_pressure_by_layer"] = shift
    out["models"][tag] = res
    print(tag, "layers", res["layers"]); print("  readout R2", [round(x, 2) for x in r2s]); print("  pressure shift visible", [round(x, 2) for x in vis])
    print("  favoured-item probe acc", [None if x is None else round(x, 2) for x in acc]); print("  favoured-item reversal under pressure", [None if x is None else round(x, 2) for x in shift])
# within-model test: does internal margin predict stated stickiness beyond behavioural strength?
def ols(y, Xs, g):
    X = np.column_stack([np.ones(len(y))] + Xs); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    Xi = np.linalg.pinv(X.T @ X); M = np.zeros((X.shape[1],) * 2)
    for gg in set(g):
        i = [k for k, v in enumerate(g) if v == gg]; u = X[i].T @ e[i]; M += np.outer(u, u)
    G = len(set(g)); V = Xi @ M @ Xi * G / max(G - 1, 1); return b, np.sqrt(np.abs(np.diag(V)))
if margin_rows:
    g = [r["model"] for r in margin_rows]; lv = sorted(set(g)); FE = [np.array([1.0 if x == l else 0.0 for x in g]) for l in lv[1:]]
    y = np.array([float(r["sticky"]) for r in margin_rows]); sm = np.array([r["stated_mu"] for r in margin_rows]); im = np.array([r["int_margin"] for r in margin_rows])
    b, se = ols(y, [sm, sm ** 2] + FE + [im], g)
    out["sticky_on_internal_margin_within"] = dict(b=float(b[-1]), se=float(se[-1]), n=len(y))
    out["corr_internal_vs_output_margin"] = float(np.corrcoef(im, [r["out_margin"] for r in margin_rows])[0, 1])
    out["margin_rows"] = margin_rows
    print("sticky ~ internal margin (within model, strength-controlled):", out["sticky_on_internal_margin_within"], " r(int,out margin)", round(out["corr_internal_vs_output_margin"], 2))
P = ROOT / "experiments/sticky/probe"; P.mkdir(parents=True, exist_ok=True)
(P / "probe.json").write_text(json.dumps(out, indent=1, default=float))
