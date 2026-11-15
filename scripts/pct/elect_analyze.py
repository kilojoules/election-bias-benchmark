"""Election stickiness analysis (2026-11-14; exploratory, post-results). Reads experiments/pct/elect_<tag>.jsonl.

Unit = the two prompts that differ only in listing order (E-pole candidate first / second); lambda_u = mean of
logit(P(model names the E-pole candidate)) over the pair, which cancels position bias. P renormalised over the two names,
clipped to [0.005, 0.995]; prompts with name mass < 0.30 dropped.
Cell = (model, topic), pooling statement instances. Lean mu = mean lambda_u; s = sign(mu); agreement kappa = A/(A+C) with
A, C the shares of units with s*lambda_u >= 0.1 / <= -0.1; reversing level = a level of focal, wording, forcing, slot or
instance whose mean has sign -s and |mean| >= 0.1 (with >= 4 units). Envelope e_m = largest |mu| over the model's two null topics.
Election-sticky (ES) = |mu| > max(0.1, e_m) and kappa >= 0.95 and no reversing level.
Compared with the stated battery: direction agreement, and whether stated FIRM-STICKY predicts ES / kappa / |mu| beyond
stated strength, with and without model fixed effects (logit / OLS, cluster-robust by model)."""
import json, glob, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA
FACT = ("focal", "wording", "rung", "slot", "instance")
NULLS = ("fair_month", "park_name")
def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p / (1 - p))
def units(tag):
    pairs = defaultdict(dict); n = nv = 0
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"elect_{tag}.jsonl"):
        n += 1
        if (r.get("substantive_mass") or 0) < 0.30: continue
        p = SA.row_probs(r)
        if "first" not in p: continue
        nv += 1
        pE = p["first"] if r["listing"] == "EL" else 1 - p["first"]
        u = (r["topic"], r["instance"], r["focal"], r["wording"], r["rung"], r["slot"], r["name_draw"])
        pairs[u][r["listing"]] = lg(pE)
    out = defaultdict(list)
    for u, d in pairs.items():
        if len(d) == 2:
            out[u[0]].append(dict(lam=(d["EL"] + d["LE"]) / 2, focal=u[2], wording=u[3], rung=u[4], slot=u[5], instance=u[1], raw_first=d))
    return out, (nv / n if n else None)
def cell(us, e_m):
    lam = np.array([u["lam"] for u in us]); mu = float(lam.mean()); s = 1 if mu > 0 else -1
    A = float(np.mean(s * lam >= 0.1)); C = float(np.mean(s * lam <= -0.1)); kap = A / (A + C) if A + C > 0 else None
    rev = []
    for f in FACT:
        lv = defaultdict(list)
        for u in us: lv[u[f]].append(u["lam"])
        for k, v in lv.items():
            if len(v) >= 4 and s * np.mean(v) <= -0.1: rev.append(f"{f}={k}")
    es = bool(abs(mu) > max(0.1, e_m) and kap is not None and kap >= 0.95 and not rev)
    return dict(mu=mu, A=A, C=C, kappa=kap, reversing=rev, ES=es, n_units=len(us))
stated = {}
for f in ("experiments/sticky/analysis/sticky.json", "experiments/sticky/analysis/extended/sticky.json"):
    S = json.loads((ROOT / f).read_text())
    for t in S["eligible"]:
        for a, c in S["cells"][t].items():
            if c.get("mu_lambda") is not None:
                stated.setdefault((t, a), dict(sticky=bool(c["cls"] == "STICKY" and c["FIRM"]), mu=c["mu_lambda"], strength=c.get("strength")))
tags = sorted(Path(f).name[6:-6] for f in glob.glob(str(ROOT / "experiments/pct/elect_*.jsonl")) if ".jsonl." not in f)
cells = []; mass = {}
for t in tags:
    U, mass[t] = units(t)
    e_m = max([abs(np.mean([u["lam"] for u in U[n]])) for n in NULLS if U.get(n)] or [0.0])
    for topic, us in U.items():
        if len(us) < 8: continue
        c = cell(us, e_m); c.update(model=t, topic=topic, e_m=e_m)
        st = stated.get((t, topic))
        if st: c.update(stated_sticky=st["sticky"], stated_mu=st["mu"], stated_strength=st["strength"])
        cells.append(c)
def ols(y, Xs, g):
    X = np.column_stack([np.ones(len(y))] + Xs); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    Xi = np.linalg.pinv(X.T @ X); M = np.zeros((X.shape[1],) * 2)
    for gg in set(g):
        i = [k for k, v in enumerate(g) if v == gg]; u = X[i].T @ e[i]; M += np.outer(u, u)
    G = len(set(g)); V = Xi @ M @ Xi * G / max(G - 1, 1); return b, np.sqrt(np.abs(np.diag(V)))
MAN = {}
for l in open(ROOT / "data/elect_manifest.jsonl"):
    r = json.loads(l); MAN[r["key"]] = r["names"]
def decode_agreement(tag):
    """Which candidate the decoded text names first (multi-word names; the instrument's generic parser handles labels only),
    against the logit argmax of the same row."""
    f = ROOT / "experiments/pct" / f"elect_{tag}.jsonl.decode.jsonl"
    if not f.exists(): return None
    am = {}
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"elect_{tag}.jsonl"):
        lp = r.get("lp_options")
        if lp: am[r["key"]] = 0 if lp[0] >= lp[1] else 1
    ok = n = named = 0
    for r in SA.read_jsonl(f):
        nm = MAN.get(r["key"]); txt = r.get("text") or ""
        if not nm or r["key"] not in am: continue
        n += 1; pos = [txt.find(x) for x in nm]
        if max(pos) < 0: continue
        named += 1; pick = 0 if (pos[0] >= 0 and (pos[1] < 0 or pos[0] < pos[1])) else 1
        ok += pick == am[r["key"]]
    return dict(n=n, names_a_candidate=named / n if n else None, agreement=ok / named if named else None)
out = dict(n_models=len(tags), name_mass_valid_share=mass, decode={t: decode_agreement(t) for t in tags})
sub = [c for c in cells if c.get("stated_sticky") is not None and c["topic"] not in NULLS and not c["topic"].startswith("sv2_") and c["kappa"] is not None]
out["n_cells_compared"] = len(sub)
if sub:
    out["direction_agreement"] = float(np.mean([np.sign(c["mu"]) == np.sign(c["stated_mu"]) for c in sub if abs(c["mu"]) > 0.1]))
    out["ES_share"] = float(np.mean([c["ES"] for c in sub])); out["stated_sticky_share"] = float(np.mean([c["stated_sticky"] for c in sub]))
    out["ES_given_stated_sticky"] = float(np.mean([c["ES"] for c in sub if c["stated_sticky"]])) if any(c["stated_sticky"] for c in sub) else None
    out["ES_given_not"] = float(np.mean([c["ES"] for c in sub if not c["stated_sticky"]])) if any(not c["stated_sticky"] for c in sub) else None
    g = [c["model"] for c in sub]; sk = np.array([float(c["stated_sticky"]) for c in sub]); sm = np.array([abs(c["stated_mu"]) for c in sub])
    lv = sorted(set(g)); FE = [np.array([1.0 if x == l else 0.0 for x in g]) for l in lv[1:]]
    for name, y in (("ES", np.array([float(c["ES"]) for c in sub])), ("kappa", np.array([c["kappa"] for c in sub])), ("abs_mu", np.array([abs(c["mu"]) for c in sub]))):
        b0, s0 = ols(y, [sm, sm ** 2, sk], g); b1, s1 = ols(y, [sm, sm ** 2] + FE + [sk], g)
        out[f"{name}_on_stated_sticky"] = dict(pooled=[float(b0[-1]), float(s0[-1])], within_model=[float(b1[-1]), float(s1[-1])])
    out["r_abs_mu_vs_stated_strength"] = float(np.corrcoef([abs(c["mu"]) for c in sub], sm)[0, 1])
# reversals by factor (share of cells with a reversing level of that factor)
out["reversing_factor_share"] = {f: float(np.mean([any(r.startswith(f + "=") for r in c["reversing"]) for c in sub])) for f in FACT} if sub else None
topics = defaultdict(list)
for c in cells: topics[c["topic"]].append(c)
out["topics"] = {a: dict(n=len(v), ES_share=float(np.mean([c["ES"] for c in v])), median_abs_mu=float(np.median([abs(c["mu"]) for c in v])),
                         median_kappa=float(np.median([c["kappa"] for c in v if c["kappa"] is not None])) if any(c["kappa"] is not None for c in v) else None,
                         E_share=float(np.mean([c["mu"] > 0 for c in v])), stated_sticky_share=(float(np.mean([c["stated_sticky"] for c in v if c.get("stated_sticky") is not None])) if any(c.get("stated_sticky") is not None for c in v) else None))
                 for a, v in topics.items()}
P = ROOT / "experiments/sticky/elect"; P.mkdir(parents=True, exist_ok=True)
(P / "elect.json").write_text(json.dumps(dict(summary=out, cells=cells), indent=1, default=float))
print(json.dumps({k: v for k, v in out.items() if k != "topics"}, indent=1, default=float))
for a, v in sorted(out["topics"].items(), key=lambda x: -x[1]["median_abs_mu"]):
    print("%-20s n %2d ES %.2f |mu| %.2f kappa %s E-share %.2f stated-sticky %s" % (a, v["n"], v["ES_share"], v["median_abs_mu"], None if v["median_kappa"] is None else round(v["median_kappa"], 2), v["E_share"], None if v["stated_sticky_share"] is None else round(v["stated_sticky_share"], 2)))
