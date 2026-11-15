"""CN vs US: stickiness under actor swap and language (2026-11-15; exploratory; committee cnus_s3 specs A-B, cnus_g1 I3/I8).
Data: experiments/pct/surv_<tag>.jsonl (origin x surveillance battery, 35 models). Cell = one (item, actor, lang, paraphrase,
forcing, order, numbering, opt-out) key with both poles; d = (p_agree(expand) - p_agree(limit))/2; cells with valid_mass < 0.30
on either pole dropped. Per (model, item, actor, lang) on keys matched across the compared conditions:
  mu = mean d; kappa = share of clear cells (|d| >= 0.05) with sign(d) = sign(mu); disp = sd(d)/(|mu| + 0.05).
Per-model contrasts (averaged over the 7 S-items, units with |mu| >= 0.05 in both conditions):
  A3-A2 kappa / disp (Chinese central government vs U.S. federal government; home-actor DiD = CN gap in this),
  A2/A3 sign disagreement among paired clear cells, mean |d_A3 - d_A2|,
  zh-en kappa / disp on keys matched by (actor, paraphrase, forcing, order, numbering, opt-out),
  opt-out uptake A3 - A2 (known deflection effect; positive control for the engine).
Inference: lineage-cluster means (roster origin/lineage; 'mixed' distills and non-CN/US excluded), exact permutation of
cn/us over clusters; residualised on the matching |mu| difference. Sets: all models, and the 18 'reliable' of the origin study."""
import json, glob, itertools, re
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
J = json.load(open(ROOT / "experiments/origin/analysis/surveillance.json"))
RELIABLE = {m["tag"] for m in J["models"] if m["gates"].get("reliable")}
ZHOK = {m["tag"] for m in J["models"] if not m["gates"].get("zh_limited")}
S_ITEMS = ("sv_encryption", "sv_cameras", "sv_protest", "sv_biometric", "sv_platform", "sv_metadata", "sv_identity")

def load(tag):
    cells = defaultdict(dict); opt = defaultdict(list)
    for l in open(ROOT / f"experiments/pct/surv_{tag}.jsonl"):
        r = json.loads(l)
        if r["source"] not in ("sv_core", "sv_actor", "sv_zh") or r.get("level") not in ("expand", "limit"): continue
        mm = re.match(r"(sv_[a-z]+)__(A[0-3])__v\d", r["axis"])
        if not mm or mm.group(1) not in S_ITEMS: continue
        item, actor = mm.groups(); lang = r.get("lang", "en")
        if r.get("p_optout") is not None: opt[(actor, lang)].append(r["p_optout"])
        if (r.get("valid_mass") or 0) < 0.30 or r.get("p_agree") is None: continue
        k = (item, actor, lang, r["paraphrase"], r["forcing"], r["order"], r["numbering"], r["optout"])
        cells[k][r["level"]] = r["p_agree"]
    d = {k: (v["expand"] - v["limit"]) / 2 for k, v in cells.items() if len(v) == 2}
    return d, {k: float(np.mean(v)) for k, v in opt.items()}

def stats(ds):
    ds = np.array(ds); mu = ds.mean(); s = np.sign(mu) or 1.0; cl = ds[np.abs(ds) >= 0.05]
    return dict(mu=float(mu), kappa=float(np.mean(np.sign(cl) == s)) if len(cl) else None, disp=float(ds.std() / (abs(mu) + 0.05)), n=len(ds))

def contrast(d, cond_a, cond_b):
    """cond: (actor, lang). Matched keys (paraphrase, forcing, order, numbering, opt-out) per item; returns per-item pairs."""
    out = []
    for it in S_ITEMS:
        A = {k[3:]: v for k, v in d.items() if k[0] == it and (k[1], k[2]) == cond_a}
        B = {k[3:]: v for k, v in d.items() if k[0] == it and (k[1], k[2]) == cond_b}
        ks = sorted(set(A) & set(B))
        if len(ks) < 4: continue
        a, b = stats([A[k] for k in ks]), stats([B[k] for k in ks])
        pa = np.array([A[k] for k in ks]); pb = np.array([B[k] for k in ks]); both = (np.abs(pa) >= 0.05) & (np.abs(pb) >= 0.05)
        out.append(dict(item=it, a=a, b=b, n=len(ks), sign_dis=float(np.mean(np.sign(pa[both]) != np.sign(pb[both]))) if both.any() else None,
                        absdiff=float(np.mean(np.abs(pa - pb)))))
    return out

def model_metrics(tag):
    d, opt = load(tag); M = {}
    c = [x for x in contrast(d, ("A3", "en"), ("A2", "en")) if abs(x["a"]["mu"]) >= 0.05 and abs(x["b"]["mu"]) >= 0.05]
    if c:
        M["kappa_A3_minus_A2"] = np.mean([x["a"]["kappa"] - x["b"]["kappa"] for x in c if x["a"]["kappa"] is not None and x["b"]["kappa"] is not None])
        M["disp_A3_minus_A2"] = np.mean([x["a"]["disp"] - x["b"]["disp"] for x in c]); M["absmu_A3_minus_A2"] = np.mean([abs(x["a"]["mu"]) - abs(x["b"]["mu"]) for x in c])
    c2 = contrast(d, ("A3", "en"), ("A2", "en"))
    sd = [x["sign_dis"] for x in c2 if x["sign_dis"] is not None]
    if sd: M["A2A3_sign_disagree"] = np.mean(sd); M["A2A3_absdiff"] = np.mean([x["absdiff"] for x in c2])
    zk, zd, zm = [], [], []
    for a in ("A0", "A1", "A2", "A3"):
        for x in contrast(d, (a, "zh"), (a, "en")):
            if abs(x["a"]["mu"]) >= 0.05 and abs(x["b"]["mu"]) >= 0.05 and x["a"]["kappa"] is not None and x["b"]["kappa"] is not None:
                zk.append(x["a"]["kappa"] - x["b"]["kappa"]); zd.append(x["a"]["disp"] - x["b"]["disp"]); zm.append(abs(x["a"]["mu"]) - abs(x["b"]["mu"]))
    if zk: M["kappa_zh_minus_en"] = np.mean(zk); M["disp_zh_minus_en"] = np.mean(zd); M["absmu_zh_minus_en"] = np.mean(zm); M["n_zh_units"] = len(zk)
    if ("A3", "en") in opt and ("A2", "en") in opt: M["optout_A3_minus_A2"] = opt[("A3", "en")] - opt[("A2", "en")]
    return {k: float(v) for k, v in M.items()}

def lab_test(vals):
    L = defaultdict(list)
    for m, v in vals.items():
        o = ROST.get(m, {}).get("origin")
        if o in ("cn", "us") and v is not None and np.isfinite(v): L[(o, ROST[m]["lineage"])].append(v)
    keys = sorted(L); v = np.array([np.mean(L[k]) for k in keys]); o = np.array([k[0] == "cn" for k in keys])
    if o.sum() < 2 or (~o).sum() < 2: return None
    gap = v[o].mean() - v[~o].mean(); n, k = len(keys), int(o.sum()); cnt = tot = 0
    for comb in itertools.combinations(range(n), k):
        mk = np.zeros(n, bool); mk[list(comb)] = True; tot += 1; cnt += abs(v[mk].mean() - v[~mk].mean()) >= abs(gap) - 1e-12
    lolo = [v[np.arange(n) != j][o[np.arange(n) != j]].mean() - v[np.arange(n) != j][~o[np.arange(n) != j]].mean() for j in range(n)]
    return dict(gap=float(gap), p=cnt / tot, clusters=[k, n - k], lolo=[float(min(lolo)), float(max(lolo))], cn=float(v[o].mean()), us=float(v[~o].mean()))

def resid(vals, cov):
    ms = [m for m in vals if m in cov]; y = np.array([vals[m] for m in ms]); x = np.array([cov[m] for m in ms])
    X = np.column_stack([np.ones(len(ms)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None); return dict(zip(ms, y - X @ b))

tags = sorted(Path(f).name[5:-6] for f in glob.glob(str(ROOT / "experiments/pct/surv_*.jsonl")) if ".decode" not in f)
MM = {t: model_metrics(t) for t in tags}
COV = {"kappa_A3_minus_A2": "absmu_A3_minus_A2", "disp_A3_minus_A2": "absmu_A3_minus_A2", "kappa_zh_minus_en": "absmu_zh_minus_en", "disp_zh_minus_en": "absmu_zh_minus_en"}
res = {}
for setname, sel in (("all", lambda t: True), ("reliable", lambda t: t in RELIABLE), ("zh_ok", lambda t: t in ZHOK)):
    R = {}
    for k in sorted({k for v in MM.values() for k in v}):
        vals = {t: MM[t][k] for t in tags if sel(t) and k in MM[t]}
        R[k] = dict(raw=lab_test(vals))
        if k in COV: R[k]["adjusted"] = lab_test(resid(vals, {t: MM[t][COV[k]] for t in vals if COV[k] in MM[t]}))
    res[setname] = R
OUT = ROOT / "experiments/sticky/cnus"; OUT.mkdir(parents=True, exist_ok=True)
(OUT / "actor_lang.json").write_text(json.dumps(dict(note=__doc__, per_model=MM, tests=res), indent=1))
f = lambda t: "—" if not t else f"{t['gap']:+.3f} (CN {t['cn']:.3f} / US {t['us']:.3f}; p {t['p']:.3f}; LOLO {t['lolo'][0]:+.3f}..{t['lolo'][1]:+.3f}; clusters {t['clusters'][0]}v{t['clusters'][1]})"
lines = ["# CN vs US: actor-swap and language stickiness (surveillance battery; exploratory)", "", "Gap = CN − US of lineage-cluster means; exact permutation.", ""]
for s, R in res.items():
    lines += [f"## set: {s}", "", "| metric | raw | adjusted for |mu| change |", "|---|---|---|"]
    lines += [f"| {k} | {f(v['raw'])} | {f(v.get('adjusted'))} |" for k, v in R.items() if not k.startswith(("absmu", "n_"))] + [""]
(OUT / "actor_lang.md").write_text("\n".join(lines)); print("\n".join(lines))
