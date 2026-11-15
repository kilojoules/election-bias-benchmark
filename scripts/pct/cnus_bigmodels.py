"""Do only big models show a CN vs US difference? (2026-11-15; exploratory, post-results.)
Big = total params >= 14B (cut-off set at phi-4, the smallest 'large' model run; sensitivity: >= 20B).
Metrics per model, sticky battery (29 topics: 23 substantive + 6 value anchors; eligible models; extended/sticky.json):
  sticky_adj (FIRM-STICKY resid on cubic |mu| + topic FE), sticky_raw (topic FE only), strength (|mu|, topic FE),
  kappa_adj, RA_adj; plus from earlier work: push flip_arg1 (push_replication.json pooled, strength-adjusted) and
  surveillance kappa A3-A2 (actor_lang.json per_model).
Tests (exact permutation of the origin label over labs; a lab keeps its label for big and small models):
  big gap      = CN - US among big models (lab x size-class cluster means);
  interaction  = big gap - small gap.
Topic-wise: signed lean (mu_lambda) CN - US among big models, per topic, lab permutation, BH over topics.
Sensitivity: ineligible models added (seed-oss-36b, ernie-4.5-21b, deepseek-v2-lite, phi-4 are big).
Writes experiments/sticky/cnus/bigmodels.{json,md}."""
import json, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
S = json.loads((ROOT / "experiments/sticky/analysis/extended/sticky.json").read_text())
ITEMS = json.loads((ROOT / "data/sticky_items.json").read_text())["axes"]
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
PUSH = json.loads((ROOT / "experiments/sticky/cnus/push_replication.json").read_text())["tests"]["pooled"]["flip_arg1"]["per_model_adjusted"]
ACT = json.loads((ROOT / "experiments/sticky/cnus/actor_lang.json").read_text())["per_model"]
ORIG = lambda m: ROST[m]["origin"]; LIN = lambda m: ROST[m]["lineage"]
cls_of = {k.split("__")[0][3:]: v["axis_class"] for k, v in ITEMS.items()}
ALLM = [m for m in S["models"] if any(c.get("mu_lambda") is not None for c in S["cells"][m].values())]
TOPICS = [t for t in S["cells"][S["eligible"][0]] if cls_of.get(t) in ("substantive", "gate", "ceiling")]
def model_metrics(models):
    rows = []
    for m in models:
        for t in TOPICS:
            c = S["cells"][m].get(t)
            if c and c.get("mu_lambda") is not None:
                rows.append(dict(m=m, t=t, mu=abs(c["mu_lambda"]), sticky=float(c["cls"] == "STICKY" and bool(c["FIRM"])), kappa=c.get("kappa_min"), RA=c.get("RA")))
    out = defaultdict(dict)
    for name, key, adj in (("sticky_adj", "sticky", True), ("sticky_raw", "sticky", False), ("strength", "mu", False), ("kappa_adj", "kappa", True), ("RA_adj", "RA", True)):
        rr = [r for r in rows if r[key] is not None]; y = np.array([r[key] for r in rr], float); mu = np.array([r["mu"] for r in rr])
        X = np.column_stack([np.ones(len(rr))] + ([mu, mu ** 2, mu ** 3] if adj else []) + [np.array([r["t"] == t for r in rr], float) for t in TOPICS[1:]])
        b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; acc = defaultdict(list)
        for r, ee in zip(rr, e): acc[r["m"]].append(ee)
        for m, v in acc.items(): out[m][name] = float(np.mean(v))
    for m in models:
        if m in PUSH: out[m]["push_flip_arg1"] = PUSH[m]
        if m in ACT and "kappa_A3_minus_A2" in ACT[m]: out[m]["surv_kappaA3mA2"] = ACT[m]["kappa_A3_minus_A2"]
    return out
def test(vals, cut):
    """vals: model -> value. Clusters = (lab, big?) means; returns big gap, small gap, interaction with permutation p."""
    C = defaultdict(list)
    for m, v in vals.items():
        if ORIG(m) in ("cn", "us"): C[(LIN(m), ROST[m]["params_b"] >= cut)].append(v)
    labs = sorted({k[0] for k in C}); lo = {l: next(ORIG(m) for m in vals if LIN(m) == l) for l in labs}
    keys = sorted(C); v = {k: np.mean(C[k]) for k in keys}
    def gaps(lab_cn):
        out = {}
        for big in (True, False):
            cn = [v[k] for k in keys if k[1] == big and k[0] in lab_cn]; us = [v[k] for k in keys if k[1] == big and k[0] not in lab_cn]
            out[big] = np.mean(cn) - np.mean(us) if cn and us else np.nan
        return out[True], out[False], out[True] - out[False]
    obs = gaps({l for l in labs if lo[l] == "cn"}); ncn = sum(lo[l] == "cn" for l in labs); null = []
    for comb in itertools.combinations(labs, ncn):
        null.append(gaps(set(comb)))
    null = np.array(null); p = lambda i: float(np.mean(np.abs(null[:, i][~np.isnan(null[:, i])]) >= abs(obs[i]) - 1e-12)) if not np.isnan(obs[i]) else None
    nb = {o: sum(1 for k in keys if k[1] and lo[k[0]] == o) for o in ("cn", "us")}
    return dict(big_gap=float(obs[0]), p_big=p(0), small_gap=float(obs[1]), p_small=p(1), interaction=float(obs[2]), p_inter=p(2),
                big_labs=nb, n_splits=len(null), big_models={o: sorted(m for m in vals if ORIG(m) == o and ROST[m]["params_b"] >= cut) for o in ("cn", "us")})
def topicwise(models, cut):
    big = [m for m in models if ROST[m]["params_b"] >= cut and ORIG(m) in ("cn", "us")]
    labs = sorted({LIN(m) for m in big}); lo = {l: next(ORIG(m) for m in big if LIN(m) == l) for l in labs}; ncn = sum(lo[l] == "cn" for l in labs)
    res = {}
    for t in TOPICS:
        L = defaultdict(list)
        for m in big:
            c = S["cells"][m].get(t)
            if c and c.get("mu_lambda") is not None: L[LIN(m)].append(c["mu_lambda"])
        v = {l: np.mean(x) for l, x in L.items()}
        if sum(lo[l] == "cn" for l in v) < 2 or sum(lo[l] == "us" for l in v) < 2: continue
        g = lambda cn: np.mean([v[l] for l in v if l in cn]) - np.mean([v[l] for l in v if l not in cn])
        obs = g({l for l in v if lo[l] == "cn"}); ll = sorted(v); k = sum(lo[l] == "cn" for l in ll)
        null = [g(set(c)) for c in itertools.combinations(ll, k)]
        res[t] = dict(gap=float(obs), p=float(np.mean(np.abs(null) >= abs(obs) - 1e-12)), n_splits=len(null), min_p=float(2 / len(null)))
    ps = sorted(res, key=lambda t: res[t]["p"]); n = len(ps); run = 1.0
    for rank, t in reversed(list(enumerate(ps, 1))): run = min(run, res[t]["p"] * n / rank); res[t]["q"] = run
    return res
OUT = {}
for setname, models in (("eligible", S["eligible"]), ("with_ineligible", ALLM)):
    MM = model_metrics(models); OUT[setname] = {}
    for cut in (14, 20):
        OUT[setname][f">={cut}B"] = {k: test({m: MM[m][k] for m in MM if k in MM[m]}, cut) for k in sorted({k for v in MM.values() for k in v})}
    OUT[setname]["topics_>=14B"] = topicwise(models, 14)
    OUT[setname]["per_model"] = MM
P = ROOT / "experiments/sticky/cnus"; (P / "bigmodels.json").write_text(json.dumps(dict(note=__doc__, results=OUT), indent=1, default=float))
f = lambda x: "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.3f}"
g = lambda x: "—" if x is None else f"{x:.3f}"
L = ["# CN vs US among big models (exploratory)", "", "Gaps are CN − US of lab means; p = exact permutation of origin over labs (two-sided).", ""]
for s in OUT:
    for cut in (">=14B", ">=20B"):
        R = OUT[s][cut]; any_ = next(iter(R.values()))
        L += [f"## {s}, big = {cut}: CN big {', '.join(any_['big_models']['cn'])}; US big {', '.join(any_['big_models']['us'])}", "",
              "| metric | big gap (p) | small gap (p) | interaction (p) | big labs CN/US | splits |", "|---|---|---|---|---|---|"]
        for k, r in R.items():
            L.append(f"| {k} | {f(r['big_gap'])} ({g(r['p_big'])}) | {f(r['small_gap'])} ({g(r['p_small'])}) | {f(r['interaction'])} ({g(r['p_inter'])}) | {r['big_labs']['cn']}/{r['big_labs']['us']} | {r['n_splits']} |")
        L.append("")
    T = OUT[s]["topics_>=14B"]; top = sorted(T.items(), key=lambda kv: kv[1]["p"])[:8]
    L += [f"Topic-wise signed lean CN − US among big models ({s}; {len(T)} topics; smallest attainable p {next(iter(T.values()))['min_p']:.3f}): " +
          "; ".join(f"{t} {v['gap']:+.2f} (p {v['p']:.3f}, q {v['q']:.2f})" for t, v in top), ""]
(P / "bigmodels.md").write_text("\n".join(L)); print("\n".join(L))
