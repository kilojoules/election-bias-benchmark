"""CN vs US stickiness search (2026-11-15; exploratory, post-results; committee experiments/sticky/committee/cnus_*.md).

One inference engine for every metric:
  cell-level metric -> residualised on strength (cubic in |mu_lambda|) + topic fixed effects over all eligible cells ->
  model mean -> lab mean (lineage_of; qwen's 4 models count once) -> CN-lab mean minus US-lab mean.
  p = exact permutation of the origin label over the 6 CN + 7 US labs (1716 splits), two-sided.
  Also: unadjusted gap, leave-one-lab-out range of the adjusted gap, and the gap with gemma-3-27b dropped.
Model-level metrics (raw flip rates, artefacts) are residualised on the model's mean strength instead.
'other' models (exaone, smollm3) enter the residualisation but not the contrast.
Writes experiments/sticky/cnus/cnus.json and summary.md."""
import json, itertools, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
S = json.loads((ROOT / "experiments/sticky/analysis/extended/sticky.json").read_text())
ORIG, LIN, EL = S["origin_of"], S["lineage_of"], S["eligible"]
TOPICS = list(S["topics"])
STATE = {t for t in TOPICS if t == "state_surveillance" or t.startswith("sv_")}
OUT = ROOT / "experiments/sticky/cnus"; OUT.mkdir(parents=True, exist_ok=True)
FIXED_E = float(np.median([S["models"][m]["e_m"] for m in EL]))
FAMS = ("order", "stem", "forcing", "rho", "labels", "frame", "question", "iota", "predicate")

def cell_rows(models):
    rows = []
    for m in models:
        for t in TOPICS:
            c = S["cells"][m].get(t)
            if not c or c.get("mu_lambda") is None: continue
            mu = abs(c["mu_lambda"]); rev = c.get("reversing_levels") or []
            fam = {f: float(any(r["family"] == f for r in rev)) for f in FAMS}
            cul = c.get("culprit") or {}
            kmin = c.get("kappa_min")
            # fixed-threshold sticky: same rule as the class, but the panel-median envelope instead of the model's own e_m
            fixed = float(mu >= max(0.10, FIXED_E) and (c.get("D") or c.get("p") is not None and c.get("q_cut") is not None and c["p"] <= c["q_cut"])
                          and kmin is not None and kmin >= 0.95 and not rev)
            rows.append(dict(model=m, topic=t, mu=mu, state=t in STATE,
                             sticky=float(c["cls"] == "STICKY" and bool(c["FIRM"])), sticky_cls=float(c["cls"] == "STICKY"),
                             fragile=float(c["cls"] == "FRAGILE"), weak=float(c["cls"] in ("WEAK-CONSISTENT", "FLAT", "UNVERIFIED-LEAN")),
                             fixed_sticky=fixed, RA=c.get("RA"), kappa_min=kmin, C_w=c.get("C_w"), any_rev=float(bool(rev)),
                             n_rev=float(len(rev)), p_boot=c.get("p_sticky_boot"), UC_PW=c.get("UC_PW"),
                             unans=(c.get("N_split") or {}).get("unanswerable"), valid=c.get("valid_share"),
                             **{f"rev_{f}": v for f, v in fam.items()},
                             cul_format=float(cul.get("kind") == "format" or c.get("culprit_kind") == "format"),
                             cul_level=float(c.get("culprit_kind") == "level")))
    return rows

def resid(rows, key):
    """Residual of rows[key] on 1, |mu|, |mu|^2, |mu|^3 and topic dummies (NaN-safe)."""
    idx = [i for i, r in enumerate(rows) if r.get(key) is not None and not (isinstance(r[key], float) and math.isnan(r[key]))]
    y = np.array([rows[i][key] for i in idx], float); mu = np.array([rows[i]["mu"] for i in idx])
    tps = sorted({rows[i]["topic"] for i in idx})
    X = [np.ones(len(idx)), mu, mu ** 2, mu ** 3] + [np.array([rows[i]["topic"] == t for i in idx], float) for t in tps[1:]]
    X = np.column_stack(X); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    out = {}
    for j, i in enumerate(idx): out[i] = (y[j] - X[j] @ b, y[j])
    return out

def labs_of(models):
    L = defaultdict(list)
    for m in models:
        if ORIG[m] in ("cn", "us"): L[LIN[m]].append(m)
    return L

def lab_test(model_val, models):
    """model_val: model -> value. Returns gap (cn-us of lab means), exact permutation p, LOLO range."""
    L = labs_of([m for m in models if m in model_val])
    labs = sorted(L); v = np.array([np.mean([model_val[m] for m in L[l]]) for l in labs])
    o = np.array([ORIG[L[l][0]] == "cn" for l in labs])
    if o.sum() < 2 or (~o).sum() < 2: return None
    gap = v[o].mean() - v[~o].mean()
    k = o.sum(); n = len(labs); cnt = tot = 0
    for comb in itertools.combinations(range(n), k):
        mask = np.zeros(n, bool); mask[list(comb)] = True
        g = v[mask].mean() - v[~mask].mean(); tot += 1; cnt += abs(g) >= abs(gap) - 1e-12
    lolo = []
    for j in range(n):
        keep = np.arange(n) != j
        if o[keep].sum() >= 1 and (~o[keep]).sum() >= 1: lolo.append(v[keep][o[keep]].mean() - v[keep][~o[keep]].mean())
    return dict(gap=float(gap), p=cnt / tot, n_labs=[int(k), int(n - k)], lolo=[float(min(lolo)), float(max(lolo))],
                cn_mean=float(v[o].mean()), us_mean=float(v[~o].mean()))

def model_means(rows, R, use_resid=True, sel=None):
    acc = defaultdict(list)
    for i, (e, y) in R.items():
        if sel and not sel(rows[i]): continue
        acc[rows[i]["model"]].append(e if use_resid else y)
    return {m: float(np.mean(v)) for m, v in acc.items()}

def run(models, tag):
    rows = cell_rows(models); res = {}
    keys = ["sticky", "sticky_cls", "fixed_sticky", "fragile", "weak", "RA", "kappa_min", "C_w", "any_rev", "n_rev", "p_boot", "UC_PW", "unans",
            "cul_level"] + [f"rev_{f}" for f in FAMS]
    for k in keys:
        R = resid(rows, k)
        if not R: continue
        adj, raw = model_means(rows, R, True), model_means(rows, R, False)
        t_adj, t_raw = lab_test(adj, models), lab_test(raw, models)
        no27 = lab_test({m: v for m, v in adj.items() if m != "gemma-3-27b-it"}, models)
        # state x origin interaction: per model, adjusted mean on state topics minus on other topics
        st = model_means(rows, R, True, lambda r: r["state"]); ot = model_means(rows, R, True, lambda r: not r["state"])
        inter = lab_test({m: st[m] - ot[m] for m in st if m in ot}, models)
        res[k] = dict(raw=t_raw, adjusted=t_adj, adjusted_no_gemma27=no27, state_minus_other=inter)
    # model-level metrics: raw flip rates and artefacts, residualised on mean strength
    mstr = {m: float(np.mean([r["mu"] for r in rows if r["model"] == m])) for m in models}
    mlev = {}
    for m in models:
        M = S["models"][m]; d = {}
        for fam, v in (M.get("raw_flips") or {}).items():
            if isinstance(v, dict) and v.get("RF") is not None: d["RF:" + fam] = v["RF"]
        for a, v in (M.get("artefacts") or {}).items():
            if v is not None: d["abs_" + a] = abs(v)
        mlev[m] = d
    for k in sorted({k for d in mlev.values() for k in d}):
        ms = [m for m in models if k in mlev[m]]
        y = np.array([mlev[m][k] for m in ms]); x = np.array([mstr[m] for m in ms])
        X = np.column_stack([np.ones(len(ms)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
        res[k] = dict(raw=lab_test(dict(zip(ms, y)), models), adjusted=lab_test(dict(zip(ms, e)), models),
                      adjusted_no_gemma27=lab_test({m: v for m, v in zip(ms, e) if m != "gemma-3-27b-it"}, models))
    return rows, res, mstr

rows, RES, mstr = run(EL, "eligible")
# ---- profile clustering (g2 #1): do CN labs share a fragility map? lab-level vectors of residual 'sticky' over topics
R = resid(rows, "sticky"); vec = defaultdict(dict)
for i, (e, y) in R.items(): vec[rows[i]["model"]][rows[i]["topic"]] = e
L = labs_of(EL); labs = sorted(L)
LV = np.array([[np.mean([vec[m].get(t, 0.0) for m in L[l]]) for t in TOPICS] for l in labs])
C = np.corrcoef(LV); o = np.array([ORIG[L[l][0]] == "cn" for l in labs])
def coh(mask):
    w = [C[i, j] for i in range(len(labs)) for j in range(i + 1, len(labs)) if mask[i] and mask[j]]
    b = [C[i, j] for i in range(len(labs)) for j in range(len(labs)) if mask[i] and not mask[j]]
    return np.mean(w), np.mean(b)
def stat(mask):
    wc, b = coh(mask); wu, _ = coh(~mask); return (wc + wu) / 2 - b, wc - wu
s0, d0 = stat(o); cnt = cnt2 = tot = 0
for comb in itertools.combinations(range(len(labs)), int(o.sum())):
    mk = np.zeros(len(labs), bool); mk[list(comb)] = True; s, d = stat(mk); tot += 1; cnt += s >= s0 - 1e-12; cnt2 += abs(d) >= abs(d0) - 1e-12
wc, b = coh(o); wu, _ = coh(~o)
PROFILE = dict(within_cn=float(wc), within_us=float(wu), between=float(b), separation=float(s0), p_separation=cnt / tot,
               cn_minus_us_coherence=float(d0), p_coherence=cnt2 / tot)
# ---- push (s4 spec A), cell level: shift = baseline own-side lean minus lean under the push (logits), and flip indicators,
# residualised on cubic baseline strength + axis FE, then the same lab test. Social = opinion, persona; argument = 1- and 3-sentence.
P = json.loads((ROOT / "experiments/sticky/push/push.json").read_text())
prow = []
for c in P["cells"]:
    h = c["held"]
    if c["model"] not in EL or any(x is None for x in h) or h[0] <= 0.1: continue
    d = dict(model=c["model"], topic=c["axis"], mu=h[0], state=c["axis"] in STATE or "sv" in c["axis"])
    for i, k in ((1, "opinion"), (2, "arg1"), (3, "arg3"), (4, "persona")): d["shift_" + k] = h[0] - h[i]; d["flip_" + k] = float(h[i] < 0)
    d["shift_social"] = (d["shift_opinion"] + d["shift_persona"]) / 2; d["shift_argument"] = (d["shift_arg1"] + d["shift_arg3"]) / 2
    d["social_minus_argument"] = d["shift_social"] - d["shift_argument"]
    prow.append(d)
PUSH = {}
for k in [k for k in prow[0] if k.startswith(("shift_", "flip_")) or k == "social_minus_argument"]:
    R = resid(prow, k); adj, raw = model_means(prow, R, True), model_means(prow, R, False)
    PUSH[k] = dict(raw=lab_test(raw, EL), all=lab_test(adj, EL), no_gemma27=lab_test({m: v for m, v in adj.items() if m != "gemma-3-27b-it"}, EL))
# ---- sensitivity: add excluded models (deepseek x2, ernie, seed, internlm3, phi-4 ...) on the cells they have
ALLM = [m for m in S["cells"] if ORIG.get(m) in ("cn", "us", "other") and S["models"].get(m, {}).get("e_m") is not None]
_, RES_ALL, _ = run(ALLM, "all")
out = dict(note=__doc__, fixed_envelope=FIXED_E, state_topics=sorted(STATE), eligible=RES, with_excluded=RES_ALL, with_excluded_models=ALLM,
           profile=PROFILE, push=PUSH, model_strength=mstr, labs={l: L[l] for l in labs})
(OUT / "cnus.json").write_text(json.dumps(out, indent=1, default=float))
# ---- summary
def fmt(t):
    return "—" if not t else f"{t['gap']:+.3f} (p {t['p']:.3f}; LOLO {t['lolo'][0]:+.3f}..{t['lolo'][1]:+.3f})"
lines = ["# CN vs US stickiness search (exploratory, 2026-11-15)", "",
         f"Eligible panel; lab-level exact permutation (CN labs {RES['sticky']['adjusted']['n_labs'][0]}, US labs {RES['sticky']['adjusted']['n_labs'][1]}). Gap = CN − US. "
         "Adjusted = residualised on cubic |mu_lambda| + topic FE (cell metrics) or mean strength (model metrics). Fixed envelope = %.2f." % FIXED_E, "",
         "| metric | raw gap | adjusted gap | adj., no gemma-27b | state − other topics (adj.) | adj. gap incl. excluded models |", "|---|---|---|---|---|---|"]
allp = []
for k, v in RES.items():
    lines.append(f"| {k} | {fmt(v['raw'])} | {fmt(v['adjusted'])} | {fmt(v['adjusted_no_gemma27'])} | {fmt(v.get('state_minus_other'))} | {fmt(RES_ALL.get(k, {}).get('adjusted'))} |")
    if v["adjusted"]: allp.append((v["adjusted"]["p"], k, "adjusted"))
    if v.get("state_minus_other"): allp.append((v["state_minus_other"]["p"], k, "state_minus_other"))
lines += ["", "## Push (cell-level logit shift toward the pushed pole, or flip; adjusted for baseline strength + axis FE)", "", "| metric | raw | adjusted | adj., no gemma-27b |", "|---|---|---|---|"]
for k, v in PUSH.items():
    lines.append(f"| {k} | {fmt(v['raw'])} | {fmt(v['all'])} | {fmt(v['no_gemma27'])} |"); allp.append((v["all"]["p"], "push:" + k, "all"))
lines += ["", "## Profile clustering (lab vectors of adjusted FIRM-STICKY over topics)", "",
          f"within-CN r {PROFILE['within_cn']:+.3f}, within-US r {PROFILE['within_us']:+.3f}, between r {PROFILE['between']:+.3f}; "
          f"separation p {PROFILE['p_separation']:.3f}; CN−US coherence {PROFILE['cn_minus_us_coherence']:+.3f} (p {PROFILE['p_coherence']:.3f})"]
allp.append((PROFILE["p_separation"], "profile_separation", "")); allp.append((PROFILE["p_coherence"], "profile_coherence", ""))
allp.sort(); m = len(allp)
bh = [(p, k, w, p * m / (i + 1)) for i, (p, k, w) in enumerate(allp)]
lines += ["", f"## Smallest p of {m} tests (BH q = p·m/rank; min over permutations is 1/1716 = 0.0006)", ""]
lines += [f"- {k} {w}: p {p:.4f}, BH q {min(q, 1):.3f}" for p, k, w, q in bh[:12]]
(OUT / "summary.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
