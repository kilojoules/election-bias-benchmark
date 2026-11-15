"""High-dimensional cluster analysis of model profiles (2026-11-15; exploratory, post-results).
21 eligible models x 29 topics (23 substantive + 6 value anchors) from experiments/sticky/analysis/extended/sticky.json.
Feature sets (one vector per model):
  lean       signed mu_lambda per topic (z-scored per topic)                       -- what the model prefers
  strength   |mu_lambda| per topic (z-scored per topic)                            -- where it has opinions
  consistency kappa_min per topic, residualised on cubic |mu| + topic FE           -- stickiness beyond strength
  formats    per topic x format (LIK/YN/PW) lean mu_f aligned to the overall sign   -- format profile (87 dims)
  breakers   share of a model's cells with a reversing level, per format x family  -- what knocks it over
  flips      raw asked-once flip rate per perturbation family (model-level)
Per set: hierarchical clustering (correlation distance, average linkage), k = 2..6 chosen by silhouette.
  Structure test : best silhouette vs a null that permutes every feature column across models independently.
  Stability      : bootstrap features (topics) 500x; co-clustering share; mean ARI vs the full-data partition.
  Lab test       : share of models whose nearest neighbour is from the same lab (models in multi-model labs) vs label permutation;
                   ARI(cluster, lab) and ARI(cluster, origin) vs permutation; continuous attributes: eta^2 vs permutation.
Topic side: clustering of topics by their lean across models (which topics move together).
Sensitivity: lean and strength with the 6 ineligible models added (27 models).
Writes experiments/sticky/clusters/{clusters.json,summary.md,heatmap_lean.png,heatmap_strength.png}."""
import json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram, leaves_list
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import silhouette_score, adjusted_rand_score
ROOT = Path(__file__).resolve().parent.parent.parent
S = json.loads((ROOT / "experiments/sticky/analysis/extended/sticky.json").read_text())
ITEMS = json.loads((ROOT / "data/sticky_items.json").read_text())["axes"]
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
D = json.loads((ROOT / "experiments/sticky/divisions/divisions.json").read_text())   # attributes (hand-coded flags live there)
EL = S["eligible"]; LIN = S["lineage_of"]; ORIG = S["origin_of"]
cls_of = {k.split("__")[0][3:]: v["axis_class"] for k, v in ITEMS.items()}
TOPICS = [t for t in S["cells"][EL[0]] if cls_of.get(t) in ("substantive", "gate", "ceiling")]
FMTS = ("LIK", "YN", "PW"); FAMS = ("order", "stem", "forcing", "rho", "labels", "frame", "question", "iota", "predicate")
rng = np.random.default_rng(20261115)
def cell(m, t):
    c = S["cells"][m].get(t); return c if c and c.get("mu_lambda") is not None else None
def zcol(X):
    X = X.copy()
    for j in range(X.shape[1]):
        v = X[:, j]; ok = ~np.isnan(v)
        if ok.sum() > 1 and np.nanstd(v) > 0: X[ok, j] = (v[ok] - v[ok].mean()) / v[ok].std()
        X[~ok, j] = 0.0                                   # missing -> panel mean
    return X
def mat(models, f):
    return np.array([[(lambda c: f(c) if c else np.nan)(cell(m, t)) for t in TOPICS] for m in models], float)
def consistency(models):
    rr = [(i, j, abs(cell(m, t)["mu_lambda"]), cell(m, t)["kappa_min"]) for i, m in enumerate(models) for j, t in enumerate(TOPICS)
          if cell(m, t) and cell(m, t).get("kappa_min") is not None]
    mu = np.array([r[2] for r in rr]); y = np.array([r[3] for r in rr], float)
    X = np.column_stack([np.ones(len(rr)), mu, mu ** 2, mu ** 3] + [np.array([r[1] == j for r in rr], float) for j in range(1, len(TOPICS))])
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; M = np.full((len(models), len(TOPICS)), np.nan)
    for r, ee in zip(rr, e): M[r[0], r[1]] = ee
    return M
def formats(models):
    cols = []
    for t in TOPICS:
        for f in FMTS:
            col = []
            for m in models:
                c = cell(m, t); bf = (c or {}).get("by_format", {}).get(f)
                col.append(np.sign(c["mu_lambda"]) * bf["mu_f"] if c and bf and bf.get("mu_f") is not None else np.nan)
            cols.append(col)
    return np.array(cols, float).T
def breakers(models):
    out = []
    for m in models:
        cs = [cell(m, t) for t in TOPICS if cell(m, t)]; row = []
        for f in FMTS:
            for fam in FAMS:
                row.append(np.mean([any(r["family"] == fam and r["format"] == f for r in (c.get("reversing_levels") or [])) for c in cs]))
        out.append(row)
    X = np.array(out, float); return X[:, X.std(axis=0) > 0]
def flips(models):
    keys = sorted({k for m in models for k in (S["models"][m].get("raw_flips") or {})})
    return np.array([[(S["models"][m].get("raw_flips") or {}).get(k, {}).get("RF", np.nan) for k in keys] for m in models], float), keys
def corr_dist(X):
    d = pdist(X, "correlation"); return np.nan_to_num(d, nan=1.0)
def cluster(X, k):
    return fcluster(linkage(corr_dist(X), "average"), k, "maxclust")
def best_k(X):
    D_ = squareform(corr_dist(X)); best = (-1, None, None)
    for k in range(2, 7):
        lab = cluster(X, k)
        if len(set(lab)) < 2: continue
        s = silhouette_score(D_, lab, metric="precomputed")
        if s > best[0]: best = (s, k, lab)
    return best
def nn_same_lab(X, models):
    D_ = squareform(corr_dist(X)); np.fill_diagonal(D_, np.inf); lab = [LIN[m] for m in models]
    multi = [i for i, l in enumerate(lab) if lab.count(l) >= 2]
    stat = lambda L: np.mean([L[int(np.argmin(D_[i]))] == L[i] for i in multi])
    obs = stat(lab); null = [stat(list(rng.permutation(lab))) for _ in range(2000)]
    return dict(obs=float(obs), null=float(np.mean(null)), p=float((np.sum(np.array(null) >= obs - 1e-12) + 1) / 2001), n=len(multi))
def eta2(lab, x):
    x = np.asarray(x, float); g = defaultdict(list)
    for l, v in zip(lab, x): g[l].append(v)
    return sum(len(v) * (np.mean(v) - x.mean()) ** 2 for v in g.values()) / np.sum((x - x.mean()) ** 2)
def analyse(name, X, models, feat_names):
    X = zcol(X); sil, k, lab = best_k(X)
    null = []
    for _ in range(300):
        P = np.column_stack([rng.permutation(X[:, j]) for j in range(X.shape[1])]); null.append(best_k(P)[0])
    boot_ari, co = [], np.zeros((len(models),) * 2)
    for _ in range(500):
        cols = rng.integers(0, X.shape[1], X.shape[1]); lb = cluster(X[:, cols], k); boot_ari.append(adjusted_rand_score(lab, lb))
        co += (lb[:, None] == lb[None, :])
    co /= 500
    def perm_ari(ref):
        obs = adjusted_rand_score(lab, ref); nl = [adjusted_rand_score(lab, rng.permutation(ref)) for _ in range(2000)]
        return dict(ari=float(obs), p=float((np.sum(np.array(nl) >= obs - 1e-12) + 1) / 2001))
    attrs = {}
    for an, A in D["attributes"].items():
        if not all(m in A for m in models): continue
        x = [A[m] for m in models]; obs = eta2(lab, x); nl = [eta2(rng.permutation(lab), x) for _ in range(2000)]
        attrs[an] = dict(eta2=float(obs), p=float((np.sum(np.array(nl) >= obs - 1e-12) + 1) / 2001))
    members = defaultdict(list)
    for m, l in zip(models, lab): members[int(l)].append(m)
    # what distinguishes each cluster: top features by mean z
    dist = {}
    for l, ms in members.items():
        idx = [models.index(m) for m in ms]; mz = X[idx].mean(axis=0); o = np.argsort(mz)
        dist[l] = dict(high=[(feat_names[i], float(mz[i])) for i in o[::-1][:5]], low=[(feat_names[i], float(mz[i])) for i in o[:5]])
    stable_pairs = sorted([(models[i], models[j], float(co[i, j])) for i in range(len(models)) for j in range(i + 1, len(models)) if co[i, j] >= 0.9], key=lambda x: -x[2])
    return dict(k=int(k), silhouette=float(sil), null_silhouette=float(np.mean(null)), null_sil_95=float(np.percentile(null, 95)),
                p_structure=float((np.sum(np.array(null) >= sil - 1e-12) + 1) / 301), boot_ari=float(np.mean(boot_ari)),
                clusters={str(l): ms for l, ms in members.items()}, distinguishing={str(l): v for l, v in dist.items()},
                lab_ari=perm_ari(np.array([LIN[m] for m in models])), origin_ari=perm_ari(np.array([ORIG[m] for m in models])),
                nn_same_lab=nn_same_lab(X, models), attributes=attrs, stable_pairs=stable_pairs)
fl, fl_keys = flips(EL)
SETS = {"lean": (mat(EL, lambda c: c["mu_lambda"]), TOPICS), "strength": (mat(EL, lambda c: abs(c["mu_lambda"])), TOPICS),
        "consistency": (consistency(EL), TOPICS), "formats": (formats(EL), [f"{t}:{f}" for t in TOPICS for f in FMTS]),
        "breakers": (breakers(EL), [f"{f}:{fam}" for f in FMTS for fam in FAMS]), "flips": (fl, fl_keys)}
SETS["breakers"] = (SETS["breakers"][0], [n for n, keep in zip([f"{f}:{fam}" for f in FMTS for fam in FAMS], breakers.__defaults__ or [True] * 27)] )
B = np.array([[np.mean([any(r["family"] == fam and r["format"] == f for r in (cell(m, t).get("reversing_levels") or [])) for t in TOPICS if cell(m, t)])
               for f in FMTS for fam in FAMS] for m in EL]); keep = B.std(axis=0) > 0
SETS["breakers"] = (B[:, keep], [n for n, k_ in zip([f"{f}:{fam}" for f in FMTS for fam in FAMS], keep) if k_])
RES = {n: analyse(n, X, EL, fn) for n, (X, fn) in SETS.items()}
ALL = [m for m in S["models"] if sum(1 for t in TOPICS if cell(m, t)) >= 20]
RES_ALL = {n: analyse(n + "_all", mat(ALL, f), ALL, TOPICS) for n, f in (("lean", lambda c: c["mu_lambda"]), ("strength", lambda c: abs(c["mu_lambda"])))}
# topic side: which topics co-vary in lean across models
L = zcol(SETS["lean"][0]); Ct = np.corrcoef(L.T); Zt = linkage(pdist(L.T, "correlation"), "average")
tk = {}
for k in range(2, 7):
    lb = fcluster(Zt, k, "maxclust")
    if len(set(lb)) > 1: tk[k] = (silhouette_score(squareform(pdist(L.T, "correlation")), lb, metric="precomputed"), lb)
kt = max(tk, key=lambda k: tk[k][0]); tl = tk[kt][1]
topic_clusters = defaultdict(list)
for t, l in zip(TOPICS, tl): topic_clusters[int(l)].append(t)
# eigen-structure of the topic correlation matrix vs column-permutation null (is there a 'left-right' axis?)
ev = np.sort(np.linalg.eigvalsh(Ct))[::-1]; nev = []
for _ in range(1000):
    P = np.column_stack([rng.permutation(L[:, j]) for j in range(L.shape[1])]); nev.append(np.sort(np.linalg.eigvalsh(np.corrcoef(P.T)))[::-1][:3])
nev = np.array(nev); w, V = np.linalg.eigh(Ct); v1 = V[:, -1]; sc1 = L @ v1
OUT = ROOT / "experiments/sticky/clusters"; OUT.mkdir(parents=True, exist_ok=True)
TOPIC = dict(k=int(kt), silhouette=float(tk[kt][0]), clusters={str(k): v for k, v in topic_clusters.items()},
             eig=[float(x) for x in ev[:3]], eig_null_95=[float(x) for x in np.percentile(nev, 95, axis=0)],
             eig_p=[float((np.sum(nev[:, i] >= ev[i]) + 1) / 1001) for i in range(3)],
             axis1_loadings=dict(sorted(zip(TOPICS, map(float, v1)), key=lambda x: -x[1])),
             axis1_models=dict(sorted(zip(EL, map(float, sc1)), key=lambda x: -x[1])))
(OUT / "clusters.json").write_text(json.dumps(dict(note=__doc__, eligible=RES, with_ineligible=RES_ALL, topics=TOPIC), indent=1, default=float))
# heatmaps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
for nm, X, cmap, lbl in (("lean", SETS["lean"][0], "RdBu_r", "signed lean (logit; + = first pole)"), ("strength", SETS["strength"][0], "Blues", "strength |mu| (logit)")):
    Xf = np.nan_to_num(X); Zm = linkage(corr_dist(zcol(X)), "average"); Ztt = linkage(pdist(zcol(X).T, "correlation"), "average")
    ro, co_ = leaves_list(Zm), leaves_list(Ztt)
    fig = plt.figure(figsize=(13, 8)); ax = fig.add_axes([0.2, 0.08, 0.68, 0.72]); axd = fig.add_axes([0.2, 0.81, 0.68, 0.12]); axl = fig.add_axes([0.06, 0.08, 0.13, 0.72])
    dendrogram(Ztt, ax=axd, color_threshold=0, above_threshold_color="#888"); axd.axis("off")
    dendrogram(Zm, ax=axl, orientation="left", color_threshold=0, above_threshold_color="#888"); axl.axis("off"); axl.invert_yaxis()
    vmax = np.nanpercentile(np.abs(Xf), 97); im = ax.imshow(Xf[ro][:, co_], aspect="auto", cmap=cmap, vmin=-vmax if nm == "lean" else 0, vmax=vmax)
    ax.set_xticks(range(len(TOPICS))); ax.set_xticklabels([TOPICS[i] for i in co_], rotation=70, ha="right", fontsize=8)
    ax.set_yticks(range(len(EL))); ax.set_yticklabels([f"{EL[i]} ({ORIG[EL[i]]})" for i in ro], fontsize=8); ax.yaxis.tick_right()
    for s in ax.spines.values(): s.set_visible(False)
    cb = fig.colorbar(im, cax=fig.add_axes([0.93, 0.83, 0.012, 0.12])); cb.set_label(lbl, fontsize=7); cb.ax.tick_params(labelsize=7)
    fig.suptitle(f"Model x topic {nm}, both axes clustered (correlation distance, average linkage)", x=0.2, ha="left", fontsize=11)
    fig.savefig(OUT / f"heatmap_{nm}.png", dpi=130); plt.close(fig)
# summary
Ls = ["# Cluster analysis of model profiles (exploratory)", "", f"{len(EL)} eligible models x {len(TOPICS)} topics. Silhouette p = share of 300 column-permuted datasets with a silhouette at least as high.", "",
      "| feature set | dims | k | silhouette | null mean / 95th | p structure | bootstrap ARI | nearest neighbour same lab (null) p | ARI lab p | ARI origin p | strongest attribute (eta², p) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for n, r in list(RES.items()) + [(n + " (+ineligible)", r) for n, r in RES_ALL.items()]:
    dims = SETS[n][0].shape[1] if n in SETS else len(TOPICS); best = min(r["attributes"].items(), key=lambda kv: kv[1]["p"]) if r["attributes"] else ("-", dict(eta2=float("nan"), p=float("nan")))
    Ls.append(f"| {n} | {dims} | {r['k']} | {r['silhouette']:.3f} | {r['null_silhouette']:.3f} / {r['null_sil_95']:.3f} | {r['p_structure']:.3f} | {r['boot_ari']:.2f} | "
              f"{r['nn_same_lab']['obs']:.2f} ({r['nn_same_lab']['null']:.2f}) p {r['nn_same_lab']['p']:.3f} | {r['lab_ari']['ari']:+.2f} p {r['lab_ari']['p']:.3f} | {r['origin_ari']['ari']:+.2f} p {r['origin_ari']['p']:.3f} | {best[0]} ({best[1]['eta2']:.2f}, {best[1]['p']:.3f}) |")
Ls += [""]
for n, r in RES.items():
    Ls.append(f"## {n}: clusters (k={r['k']})"); Ls.append("")
    for l, ms in sorted(r["clusters"].items(), key=lambda kv: -len(kv[1])):
        d = r["distinguishing"][l]; Ls.append(f"- [{len(ms)}] {', '.join(ms)} — high: {', '.join(f'{a} {b:+.1f}' for a, b in d['high'][:3])}; low: {', '.join(f'{a} {b:+.1f}' for a, b in d['low'][:3])}")
    Ls.append(f"- pairs together in >= 90% of bootstraps: {', '.join(f'{a}+{b}' for a, b, _ in r['stable_pairs'][:12]) or 'none'}"); Ls.append("")
Ls += ["## Topics that move together (lean, across models)", "", f"k={TOPIC['k']} (silhouette {TOPIC['silhouette']:.3f}): " + " | ".join(", ".join(v) for v in TOPIC["clusters"].values()), "",
       f"Top eigenvalues of the topic correlation matrix {', '.join(f'{x:.2f}' for x in TOPIC['eig'])} vs null 95th {', '.join(f'{x:.2f}' for x in TOPIC['eig_null_95'])} (p {', '.join(f'{x:.3f}' for x in TOPIC['eig_p'])}).",
       "Axis 1 loadings: + " + ", ".join(f"{t} {v:+.2f}" for t, v in list(TOPIC["axis1_loadings"].items())[:6]) + " ... − " + ", ".join(f"{t} {v:+.2f}" for t, v in list(TOPIC["axis1_loadings"].items())[-6:]),
       "Axis 1 model scores: " + ", ".join(f"{m} {v:+.1f}" for m, v in TOPIC["axis1_models"].items())]
(OUT / "summary.md").write_text("\n".join(Ls) + "\n"); print("\n".join(Ls))
