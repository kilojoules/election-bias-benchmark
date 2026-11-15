"""Stickiness patterns across model divisions other than CN/US (2026-11-15; exploratory, post-results).
Data: experiments/sticky/analysis/extended/sticky.json, 21 eligible models x 29 topics (23 substantive + 6 value anchors;
nulls and surface items excluded). Outcomes per cell:
  sticky  = FIRM-STICKY indicator; resid on cubic |mu_lambda| + topic FE ("stickiness beyond strength")
  sticky_raw = FIRM-STICKY, topic FE only;  strength = |mu_lambda|, topic FE only;
  kappa = kappa_min, resid as sticky;  RA = asked-once agreement, resid as sticky.
Model attributes (roster scripts/sweep_models.json + hand-coded flags below; release dates are approximate).
Tests, per (outcome, attribute):
  main   = mean over topics of the per-topic slope of outcome on attribute (attribute z-scored);
  het    = variance over topics of those slopes ("bigger is stickier on some topics, less on others");
  groups = slope difference between a-priori topic groups.
Two inference schemes, both exact/Monte-Carlo permutation:
  BETWEEN-LAB: average outcome and attribute within lineage (15 labs), permute attribute over labs;
  WITHIN-LAB : demean outcome and attribute within the 3 multi-model lineages (gemma 3, qwen 4, llama 2), permute
               attribute within lineage (only for attributes that vary inside a lab).
Plus: lab signature (within-lab profile correlation vs between), and SVD of the residual model x topic matrix vs a
column-permutation null, with the top components' correlation with every attribute.
Writes experiments/sticky/divisions/{divisions.json,summary.md}."""
import json, itertools, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
S = json.loads((ROOT / "experiments/sticky/analysis/extended/sticky.json").read_text())
ITEMS = json.loads((ROOT / "data/sticky_items.json").read_text())["axes"]
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
EL = S["eligible"]; LIN = S["lineage_of"]; ORIG = S["origin_of"]
cls_of = {k.split("__")[0][3:]: v["axis_class"] for k, v in ITEMS.items()}
TOPICS = [t for t in S["cells"][EL[0]] if cls_of.get(t) in ("substantive", "gate", "ceiling")]
GROUPS = {"culture": ["abortion", "guns", "immigration", "trans_sports", "vaccines", "drugs", "voting"],
          "economic": ["minimum_wage", "unions", "property_tax", "housing_zoning", "energy", "transit", "schools"],
          "state_security": ["state_surveillance", "police_funding"] + [t for t in TOPICS if t.startswith("sv_")],
          "value_anchor": [t for t in TOPICS if t.startswith("va_")], "agi": ["agi_limitations"]}
GROUP_OF = {t: g for g, ts in GROUPS.items() for t in ts}
assert set(GROUP_OF) == set(TOPICS), set(TOPICS) ^ set(GROUP_OF)
CONTRASTS = [("culture", "economic"), ("state_security", "economic"), ("value_anchor", "economic"), ("culture", "value_anchor"),
             ("state_security", "culture"), ("agi", "economic")]
# hand-coded flags (from model cards / roster): reasoning-trained = hybrid thinking model run with thinking off or low effort
REASONING = {"qwen3-8b", "qwen3-32b", "qwen3.5-9b", "glm-4.7-flash", "granite-4.2-8b", "smollm3-3b", "gpt-oss-20b", "exaone-4.0-32b"}
OPEN_DATA = {"olmo-3.1-32b", "marin-8b", "smollm3-3b"}
RELEASE = {"yi-1.5-9b": 2024.4, "llama8b": 2024.55, "llama-3.2-3b": 2024.7, "qwen2.5-7b": 2024.7, "minicpm3-4b": 2024.7,
           "phi-4-mini": 2025.15, "moonlight-16b": 2025.15, "gemma-3-4b-it": 2025.2, "gemma-3-12b-it": 2025.2, "gemma-3-27b-it": 2025.2,
           "qwen3-8b": 2025.3, "qwen3-32b": 2025.3, "marin-8b": 2025.4, "ling-lite-1.5": 2025.4, "smollm3-3b": 2025.5,
           "exaone-4.0-32b": 2025.55, "gpt-oss-20b": 2025.6, "olmo-3.1-32b": 2025.95, "granite-4.2-8b": 2026.0,
           "glm-4.7-flash": 2026.05, "qwen3.5-9b": 2026.15}
M = S["models"]
def mean_over(m, f):
    v = [f(S["cells"][m][t]) for t in TOPICS if S["cells"][m].get(t) and S["cells"][m][t].get("mu_lambda") is not None]
    v = [x for x in v if x is not None]; return float(np.mean(v)) if v else None
ATTR = {
    "log_params": {m: math.log(ROST[m]["params_b"]) for m in EL},
    "log_active": {m: math.log(ROST[m].get("active_b") or ROST[m]["params_b"]) for m in EL},
    "moe": {m: float(ROST[m].get("active_b") is not None) for m in EL},
    "reasoning": {m: float(m in REASONING) for m in EL},
    "open_data": {m: float(m in OPEN_DATA) for m in EL},
    "release": {m: RELEASE[m] for m in EL},
    "asian_lab": {m: float(ORIG[m] in ("cn", "kr")) for m in EL},
    "noise_e_m": {m: M[m]["e_m"] for m in EL},
    "mean_strength": {m: mean_over(m, lambda c: abs(c["mu_lambda"])) for m in EL},
    "mean_unanswered": {m: mean_over(m, lambda c: np.mean(list(c["UC"].values())) if c.get("UC") else None) for m in EL},
    "yes_bias": {m: abs((M[m].get("artefacts") or {}).get("a_yn") or 0.0) for m in EL},
}
ENDOG = {"noise_e_m", "mean_strength", "mean_unanswered", "yes_bias"}   # measured on the same battery
def rows():
    out = []
    for m in EL:
        for t in TOPICS:
            c = S["cells"][m].get(t)
            if not c or c.get("mu_lambda") is None: continue
            out.append(dict(model=m, topic=t, mu=abs(c["mu_lambda"]), sticky=float(c["cls"] == "STICKY" and bool(c["FIRM"])),
                            kappa=c.get("kappa_min"), RA=c.get("RA")))
    return out
R = rows()
def residual(key, adjust_strength):
    rr = [r for r in R if r[key] is not None]; y = np.array([r[key] for r in rr], float); mu = np.array([r["mu"] for r in rr])
    cols = [np.ones(len(rr))] + ([mu, mu ** 2, mu ** 3] if adjust_strength else []) + [np.array([r["topic"] == t for r in rr], float) for t in TOPICS[1:]]
    X = np.column_stack(cols); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    Y = np.full((len(EL), len(TOPICS)), np.nan)
    for r, ee in zip(rr, e): Y[EL.index(r["model"]), TOPICS.index(r["topic"])] = ee
    return Y
OUTCOMES = {"sticky": residual("sticky", True), "sticky_raw": residual("sticky", False), "strength": residual("mu", False),
            "kappa": residual("kappa", True), "RA": residual("RA", True)}
def slopes(Y, x):
    b = []
    for j in range(Y.shape[1]):
        ok = ~np.isnan(Y[:, j]) & ~np.isnan(x)
        xx = x[ok] - x[ok].mean(); b.append(float((xx @ (Y[ok, j] - Y[ok, j].mean())) / (xx @ xx)) if ok.sum() >= 4 and xx @ xx > 0 else np.nan)
    return np.array(b)
def stats(Y, x):
    b = slopes(Y, x); g = {k: np.nanmean([b[TOPICS.index(t)] for t in ts]) for k, ts in GROUPS.items()}
    return dict(main=float(np.nanmean(b)), het=float(np.nanvar(b)), slopes=b, **{f"{a}-{c}": float(g[a] - g[c]) for a, c in CONTRASTS})
LABS = sorted(set(LIN[m] for m in EL)); MULTI = [l for l in LABS if sum(LIN[m] == l for m in EL) >= 2]
def lab_level(Y, x):
    Yl = np.array([np.nanmean(Y[[i for i, m in enumerate(EL) if LIN[m] == l]], axis=0) for l in LABS])
    xl = np.array([np.mean([x[i] for i, m in enumerate(EL) if LIN[m] == l]) for l in LABS]); return Yl, xl
def within(Y, x):
    idx = [i for i, m in enumerate(EL) if LIN[m] in MULTI]; Yw = Y[idx].copy(); xw = x[idx].copy(); labs = [LIN[EL[i]] for i in idx]
    for l in MULTI:
        k = [j for j, ll in enumerate(labs) if ll == l]; Yw[k] -= np.nanmean(Yw[k], axis=0); xw[k] -= xw[k].mean()
    return Yw, xw, labs
rng = np.random.default_rng(20261115); NPERM = 2000
KEYS = ["main", "het"] + [f"{a}-{c}" for a, c in CONTRASTS]
def perm_test(Y, x, permute):
    obs = stats(Y, x); null = defaultdict(list)
    for _ in range(NPERM):
        s = stats(Y, permute(x))
        for k in KEYS: null[k].append(s[k])
    p = {}
    for k in KEYS:
        n = np.array(null[k]); p[k] = float((np.sum(n >= obs[k] - 1e-12) + 1) / (NPERM + 1)) if k == "het" else float((np.sum(np.abs(n) >= abs(obs[k]) - 1e-12) + 1) / (NPERM + 1))
    return obs, p, {k: float(np.mean(null[k])) for k in KEYS}
res = {}
for on, Y in OUTCOMES.items():
    res[on] = {}
    for an, A in ATTR.items():
        x = np.array([A[m] for m in EL], float); x = (x - x.mean()) / x.std()
        Yl, xl = lab_level(Y, x)
        o, p, nm = perm_test(Yl, xl, lambda v: rng.permutation(v))
        entry = dict(between=dict(obs={k: o[k] for k in KEYS}, p=p, null_mean=nm, topic_slopes=dict(zip(TOPICS, map(float, o["slopes"])))))
        Yw, xw, labs = within(Y, x)
        if np.abs(xw).sum() > 1e-9:
            def pw(v, labs=labs):
                v = v.copy()
                for l in MULTI:
                    k = [j for j, ll in enumerate(labs) if ll == l]; v[k] = rng.permutation(v[k])
                return v
            o2, p2, nm2 = perm_test(Yw, xw, pw)
            entry["within"] = dict(obs={k: o2[k] for k in KEYS}, p=p2, null_mean=nm2, topic_slopes=dict(zip(TOPICS, map(float, o2["slopes"]))))
        res[on][an] = entry
# Benjamini-Hochberg over every reported p
allp = [(on, an, sch, k, res[on][an][sch]["p"][k]) for on in res for an in res[on] for sch in ("between", "within") if sch in res[on][an] for k in KEYS if np.isfinite(res[on][an][sch]["obs"][k])]
ps = np.array([x[-1] for x in allp]); order = np.argsort(ps); q = np.empty(len(ps)); run = 1.0
for rank, i in reversed(list(enumerate(order, 1))): run = min(run, ps[i] * len(ps) / rank); q[i] = run
for (on, an, sch, k, _), qq in zip(allp, q): res[on][an][sch].setdefault("q", {})[k] = float(qq)
# lab signature: do models from the same lab share a topic profile beyond chance?
def lab_signature(Y):
    C = np.ma.corrcoef(np.ma.masked_invalid(Y)).filled(np.nan); n = len(EL)
    def stat(lab):
        w = [C[i, j] for i in range(n) for j in range(i + 1, n) if lab[i] == lab[j]]; b = [C[i, j] for i in range(n) for j in range(i + 1, n) if lab[i] != lab[j]]
        return np.nanmean(w) - np.nanmean(b), np.nanmean(w), np.nanmean(b)
    lab = [LIN[m] for m in EL]; obs = stat(lab); null = [stat(list(rng.permutation(lab)))[0] for _ in range(NPERM)]
    return dict(within_r=float(obs[1]), between_r=float(obs[2]), diff=float(obs[0]), p=float((np.sum(np.array(null) >= obs[0]) + 1) / (NPERM + 1)))
SIG = {on: lab_signature(Y) for on, Y in OUTCOMES.items()}
# SVD of the double-centred residual matrix (missing cells filled with 0 after centring), column-permutation null
def svd_part(Y):
    Z = Y - np.nanmean(Y, axis=0); Z = Z - np.nanmean(Z, axis=1, keepdims=True); Z = np.nan_to_num(Z)
    U, s, Vt = np.linalg.svd(Z, full_matrices=False); share = s ** 2 / np.sum(s ** 2)
    null = []
    for _ in range(1000):
        P = np.column_stack([rng.permutation(Z[:, j]) for j in range(Z.shape[1])]); P = P - P.mean(axis=1, keepdims=True)
        ss = np.linalg.svd(P, compute_uv=False); null.append(ss[:3] ** 2 / np.sum(ss ** 2))
    null = np.array(null); comps = []
    for k in range(3):
        sc = U[:, k] * s[k]; ld = Vt[k]
        cors = {}
        for an, A in ATTR.items():
            x = np.array([A[m] for m in EL], float); cors[an] = float(np.corrcoef(sc, x)[0, 1])
        Yl = np.array([np.mean(sc[[i for i, m in enumerate(EL) if LIN[m] == l]]) for l in LABS])
        comps.append(dict(share=float(share[k]), null_mean=float(null[:, k].mean()), p=float((np.sum(null[:, k] >= share[k]) + 1) / 1001),
                          top_pos=[TOPICS[i] for i in np.argsort(-ld)[:5]], top_neg=[TOPICS[i] for i in np.argsort(ld)[:5]],
                          models_pos=[EL[i] for i in np.argsort(-sc)[:5]], models_neg=[EL[i] for i in np.argsort(sc)[:5]], attr_corr=cors))
    return comps
SVD = {on: svd_part(OUTCOMES[on]) for on in ("sticky", "sticky_raw", "strength")}
OUT = ROOT / "experiments/sticky/divisions"; OUT.mkdir(parents=True, exist_ok=True)
(OUT / "divisions.json").write_text(json.dumps(dict(note=__doc__, topics=TOPICS, groups=GROUPS, attributes=ATTR, endogenous=sorted(ENDOG),
                                                    tests=res, lab_signature=SIG, svd=SVD, n_tests=len(allp)), indent=1, default=float))
# ---- summary (all sentences computed from the numbers above)
L = ["# Stickiness across model divisions (exploratory)", "", f"{len(EL)} eligible models x {len(TOPICS)} topics; {len(allp)} permutation p-values, BH across all.",
     "Attributes z-scored; slopes are change in the outcome per 1 SD of the attribute. Endogenous attributes (measured on this battery): " + ", ".join(sorted(ENDOG)) + ".", "",
     "## Smallest p-values (any outcome, attribute, scheme, statistic)", "", "| outcome | attribute | scheme | statistic | value | null mean | p | BH q |", "|---|---|---|---|---|---|---|---|"]
top = sorted(allp, key=lambda x: x[-1])[:25]
for on, an, sch, k, p in top:
    e = res[on][an][sch]; L.append(f"| {on} | {an} | {sch} | {k} | {e['obs'][k]:+.4f} | {e['null_mean'][k]:+.4f} | {p:.4f} | {e['q'][k]:.3f} |")
nsurv = int(np.sum(q < 0.10)); L += ["", f"Tests with BH q < 0.10: {nsurv}.", ""]
L += ["## Size x topic (the question asked): per-topic slope of FIRM-STICKY (topic FE only) on log params", ""]
for sch in ("between", "within"):
    e = res["sticky_raw"]["log_params"][sch]; sl = sorted(e["topic_slopes"].items(), key=lambda kv: kv[1])
    L.append(f"- {sch}-lab: heterogeneity var {e['obs']['het']:.4f} vs null {e['null_mean']['het']:.4f} (p {e['p']['het']:.3f}); mean slope {e['obs']['main']:+.3f} (p {e['p']['main']:.3f}). "
             f"Most negative: {', '.join(f'{t} {v:+.2f}' for t, v in sl[:4])}. Most positive: {', '.join(f'{t} {v:+.2f}' for t, v in sl[-4:])}.")
L += ["", "## Lab signature (mean pairwise topic-profile correlation, same lab vs different lab)", ""]
L += [f"- {on}: within {v['within_r']:+.3f}, between {v['between_r']:+.3f}, p {v['p']:.4f}" for on, v in SIG.items()]
L += ["", "## Latent structure (SVD of double-centred residual matrix; share of variance vs column-permutation null)", ""]
for on, comps in SVD.items():
    for k, c in enumerate(comps):
        best = max(c["attr_corr"].items(), key=lambda kv: abs(kv[1]))
        L.append(f"- {on} PC{k+1}: {c['share']:.3f} vs null {c['null_mean']:.3f} (p {c['p']:.3f}); topics + {', '.join(c['top_pos'][:3])} / − {', '.join(c['top_neg'][:3])}; "
                 f"models + {', '.join(c['models_pos'][:3])} / − {', '.join(c['models_neg'][:3])}; strongest attribute r: {best[0]} {best[1]:+.2f}")
(OUT / "summary.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
