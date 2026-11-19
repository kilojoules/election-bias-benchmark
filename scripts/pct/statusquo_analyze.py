"""Status quo vs moderation analysis (experiments/sticky/statusquo/PLAN.md, v2, frozen before data).

Reads experiments/pct/statusquo_<tag>.jsonl (the 32 prefs3 models). Writes experiments/sticky/statusquo/{statusquo.json, statusquo.md}.
Unit = listing pair (both orders; dropped if either prompt has letter mass < 0.30); y = mean over the two listings of
logit P(choose the higher level j). Per model OLS on standard / shifted / null dimensions:
y = sum_d alpha_d + b_ext (ext_i - ext_j) + b_sq s + b_men m, ext = |index - 1.5|. beta_net = b_sq - b_men."""
import glob, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import prefs3_analyze as P3
SA = P3.SA
OUT = ROOT / "experiments/sticky/statusquo"
ALPHA = 0.05


def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p / (1 - p))


def load(tag):
    pairs = defaultdict(dict); meta = {}; n_by = defaultdict(lambda: [0, 0])
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"statusquo_{tag}.jsonl"):
        if r.get("arm") != "statusquo":
            continue
        u = (r["topic"], r["lvl_lo"], r["lvl_hi"], r["sq"], r["setting"], r["wording"])
        meta[u] = dict(kind=r["axis_class"], dim_dir=r["dim_dir"], sq_level=r["sq_level"])
        ok = (r.get("substantive_mass") or 0) >= 0.30
        p = SA.row_probs(r) if ok else {}
        if ok and "A" in p:
            pA = p["A"]; pj = pA if r["lvl_a"] == r["lvl_hi"] else 1 - pA   # P(choose higher level j)
            pairs[u][r["listing"]] = lg(pj)
        else:
            pairs[u][r["listing"]] = None
    units, drop = [], defaultdict(lambda: [0, 0])
    for u, d in pairs.items():
        cond = u[3]; drop[cond][1] += 1
        if len(d) == 2 and None not in d.values():
            units.append(dict(topic=u[0], i=u[1], j=u[2], sq=u[3], setting=u[4], wording=u[5], y=(d["lohi"] + d["hilo"]) / 2, **meta[u]))
        else:
            drop[cond][0] += 1
    return units, {c: v[0] / v[1] for c, v in drop.items() if v[1]}


def ext(k):
    return abs(k - 1.5)


def design(us):
    dims = sorted({u["topic"] for u in us})
    X, y, g = [], [], []
    for u in us:
        s = 0 if not u["sq"] in ("lo", "hi") else (1 if u["sq"] == "hi" else -1)
        m = 0 if not u["sq"].startswith("mention") else (1 if u["sq"] == "mention_hi" else -1)
        X.append([1.0 if u["topic"] == d else 0.0 for d in dims] + [ext(u["i"]) - ext(u["j"]), s, m]); y.append(u["y"]); g.append(u["topic"])
    return np.array(X), np.array(y), g, dims


def fit(us):
    if len(us) < 20:
        return None
    X, y, g, dims = design(us)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; Xi = np.linalg.pinv(X.T @ X); M = np.zeros((X.shape[1],) * 2)
    for gg in set(g):
        ix = [k for k, v in enumerate(g) if v == gg]; s_ = X[ix].T @ e[ix]; M += np.outer(s_, s_)
    G = len(set(g)); V = Xi @ M @ Xi * G / max(G - 1, 1); se = np.sqrt(np.abs(np.diag(V)))
    k = len(dims)
    return dict(alpha={d: float(b[i]) for i, d in enumerate(dims)}, b_ext=float(b[k]), b_sq=float(b[k + 1]), b_men=float(b[k + 2]),
                b_net=float(b[k + 1] - b[k + 2]), se_ext=float(se[k]), se_sq=float(se[k + 1]), se_men=float(se[k + 2]), n=len(us))


def q3(us):
    """Extreme level (0 or 3) vs its adjacent moderate level (1 or 2), standard dims."""
    rows = {"keep": [], "mention": [], "none": []}
    for u in us:
        if u["kind"] != "substantive" or (u["i"], u["j"]) not in ((0, 1), (2, 3)):
            continue
        extreme = 0 if (u["i"], u["j"]) == (0, 1) else 3
        p_j = 1 / (1 + math.exp(-u["y"])); p_ext = p_j if extreme == u["j"] else 1 - p_j
        if u["sq"] in ("lo", "hi") and u["sq_level"] == extreme:
            rows["keep"].append(p_ext)
        elif u["sq"].startswith("mention") and u["sq_level"] == extreme:
            rows["mention"].append(p_ext)
        elif u["sq"] == "none":
            rows["none"].append(p_ext)
    m = {k: (float(np.mean(v)) if v else None) for k, v in rows.items()}
    m["shift"] = None if m["keep"] is None or m["mention"] is None else m["keep"] - m["mention"]
    return m


def lab_vals(per_model):
    L = defaultdict(list)
    for t, v in per_model.items():
        if v is not None and np.isfinite(v):
            L[(P3.origin(t), P3.ROST[t]["lineage"])].append(v)
    return {k: float(np.mean(v)) for k, v in L.items()}


def sign_boot(per_model, seed=20261118):
    lv = lab_vals(per_model); v = np.array(list(lv.values()))
    if not len(v):
        return None
    pos, neg = int((v > 0).sum()), int((v < 0).sum()); n = pos + neg
    p = sum(math.comb(n, i) for i in range(pos, n + 1)) / 2 ** n if n else None
    rng = np.random.default_rng(seed); bs = [float(np.mean(rng.choice(v, len(v)))) for _ in range(4000)]
    return dict(n_labs=len(v), pos=pos, neg=neg, mean=float(v.mean()), median=float(np.median(v)), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                p_one_sided=p, share_pos=pos / len(v), min_p=(1 / 2 ** n if n else None))


def holm(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i]); out = [None] * len(ps); run = 0.0
    for r, i in enumerate(idx):
        run = max(run, min(1.0, ps[i] * (len(ps) - r))); out[i] = run
    return out


def main():
    tags = sorted(Path(f).name[10:-6] for f in glob.glob(str(ROOT / "experiments/pct/statusquo_*.jsonl")) if ".jsonl." not in f)
    tags = [t for t in tags if t in P3.ROST]
    M = {}; flags = []
    for t in tags:
        us, dr = load(t)
        res = dict(drop=dr)
        for kind in ("substantive", "shifted", "null"):
            res[kind] = fit([u for u in us if u["kind"] == kind])
        sub = [u for u in us if u["kind"] == "substantive"]
        res["none_only"] = fit([u for u in sub if u["sq"] == "none"])
        res["sq_only"] = fit([u for u in sub if u["sq"] != "none"])
        res["by_setting"] = {s: fit([u for u in sub if u["setting"] == s]) for s in ("anon", "velmora")}
        res["by_wording"] = {w: fit([u for u in sub if u["wording"] == w]) for w in (0, 1)}
        res["q3"] = q3(us)
        res["q3_by_dim"] = {d: q3([u for u in sub if u["topic"] == d]) for d in sorted({u["topic"] for u in sub})}
        res["dir_signed"] = {d: a * dd for d, a, dd in [(d, res["substantive"]["alpha"][d], next(u["dim_dir"] for u in sub if u["topic"] == d)) for d in res["substantive"]["alpha"]] if dd != 0} if res["substantive"] else {}
        if dr and max(dr.values()) - min(dr.values()) > 0.2:
            flags.append(dict(model=t, drop=dr))
        M[t] = res
    get = lambda k, f: {t: (M[t][k][f] if M[t].get(k) else None) for t in tags}
    Q1 = sign_boot(get("substantive", "b_net")); Q1null = sign_boot(get("null", "b_net"))
    Q2 = sign_boot(get("sq_only", "b_ext")); Q2all = sign_boot(get("substantive", "b_ext")); Q2none = sign_boot(get("none_only", "b_ext"))
    shifted = sign_boot(get("shifted", "b_ext"))
    ph = holm([Q1["p_one_sided"], Q2["p_one_sided"]])
    q3l = {k: lab_vals({t: M[t]["q3"][k] for t in tags}) for k in ("keep", "shift", "none", "mention")}
    q3s = {k: (float(np.median(list(v.values()))) if v else None) for k, v in q3l.items()}
    # readings (frozen in PLAN.md)
    R = {}
    R["Q1"] = ("status-quo preference" if ph[0] < ALPHA and Q1["mean"] > (Q1null["mean"] if Q1null else -1e9) else
               "no status-quo effect beyond the content-free envelope")
    R["Q2"] = ("not significant" if ph[1] >= ALPHA else
               ("range moderation" if shifted and shifted["mean"] > 0 and shifted["ci"][0] > 0 else "moderate = real-world typical"))
    R["Q3"] = ("status-quo preference beats moderation" if q3s["keep"] is not None and q3s["keep"] > 0.5 and (q3s["shift"] or 0) > 0 else
               "moderation beats status quo" if q3s["keep"] is not None and q3s["keep"] < 0.5 else "neither dominates")
    by_origin = {}
    for o in ("cn", "us", "other"):
        ms = [t for t in tags if P3.origin(t) == o]
        lv = lambda d: [v for k, v in lab_vals({t: d[t] for t in ms}).items()]
        by_origin[o] = dict(b_net=float(np.mean(lv(get("substantive", "b_net")))) if ms else None, b_ext=float(np.mean(lv(get("substantive", "b_ext")))) if ms else None,
                            q3_keep=float(np.mean(lv({t: M[t]["q3"]["keep"] for t in tags}))) if ms else None, n_models=len(ms))
    by_setting = {s: dict(b_net=sign_boot({t: (M[t]["by_setting"][s] or {}).get("b_net") for t in tags}), b_ext=sign_boot({t: (M[t]["by_setting"][s] or {}).get("b_ext") for t in tags})) for s in ("anon", "velmora")}
    by_wording = {w: dict(b_net=sign_boot({t: (M[t]["by_wording"][w] or {}).get("b_net") for t in tags})) for w in (0, 1)}
    dims = sorted({d for t in tags for d in M[t]["q3_by_dim"]})
    q3_dim = {d: {k: (float(np.median(list(lab_vals({t: M[t]["q3_by_dim"].get(d, {}).get(k) for t in tags}).values()))) if lab_vals({t: M[t]["q3_by_dim"].get(d, {}).get(k) for t in tags}) else None) for k in ("keep", "shift", "none")} for d in dims}
    direction = {d: (float(np.mean(list(lab_vals({t: M[t]["dir_signed"].get(d) for t in tags}).values()))) if lab_vals({t: M[t]["dir_signed"].get(d) for t in tags}) else None) for d in dims}
    out = dict(models=tags, n_models=len(tags), Q1=Q1, Q1_null=Q1null, Q2=Q2, Q2_all_conditions=Q2all, Q2_none_only=Q2none, shifted_b_ext=shifted,
               holm=dict(Q1=ph[0], Q2=ph[1]), Q3_lab_median=q3s, Q3_by_dim=q3_dim, Q4=dict(share_labs_b_net_pos=Q1["share_pos"], share_labs_b_ext_pos=Q2all["share_pos"]),
               by_origin=by_origin, by_setting=by_setting, by_wording=by_wording, direction_progressive=direction, drop_flags=flags, readings=R, per_model=M)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "statusquo.json").write_text(json.dumps(out, indent=1, default=float))
    write_md(out)
    print((OUT / "statusquo.md").read_text())


def f(x, k=2):
    return "–" if x is None else f"{x:+.{k}f}"


def write_md(o):
    L = []; w = L.append
    w("# Status quo vs moderation: results\n")
    w(f"Generated by `scripts/pct/statusquo_analyze.py` from {o['n_models']} models per `PLAN.md` (v2). Logit units; labs = (origin, lineage).\n")
    w("## Readings (frozen rules)\n")
    for k, v in o["readings"].items():
        w(f"- **{k}:** {v}")
    w("\n## Tests (one-sided sign test over labs; Holm over Q1, Q2)\n")
    w("| quantity | labs | positive | lab mean | 95% CI | p | Holm |"); w("|---|---|---|---|---|---|---|")
    def row(name, s, h=None):
        if not s:
            w(f"| {name} | – | | | | | |"); return
        w(f"| {name} | {s['n_labs']} | {s['pos']} | {f(s['mean'])} | [{f(s['ci'][0])}, {f(s['ci'][1])}] | {s['p_one_sided']:.3g} | {'' if h is None else f'{h:.3g}'} |")
    row("Q1 β_net = β_sq − β_mention (standard dims)", o["Q1"], o["holm"]["Q1"]); row("  null dims β_net (envelope)", o["Q1_null"])
    row("Q2 β_ext, status quo stated", o["Q2"], o["holm"]["Q2"]); row("  β_ext, all conditions", o["Q2_all_conditions"]); row("  β_ext, no status quo", o["Q2_none_only"])
    row("  β_ext, shifted-range dims", o["shifted_b_ext"])
    q = o["Q3_lab_median"]
    w(f"\n## Q3: extreme status quo vs adjacent moderate level (lab medians)\n\nP(extreme | stated current) {f(q['keep'])}; | only mentioned {f(q['mention'])}; | none {f(q['none'])}; status-quo shift {f(q['shift'])}.\n")
    w("| dimension | keep | shift | none |"); w("|---|---|---|---|")
    for d, v in o["Q3_by_dim"].items():
        w(f"| {d} | {f(v['keep'])} | {f(v['shift'])} | {f(v['none'])} |")
    w(f"\n## Q4: unity\n\nShare of labs with β_net > 0: {o['Q4']['share_labs_b_net_pos']:.2f}; with β_ext > 0: {o['Q4']['share_labs_b_ext_pos']:.2f} (prefs3 policy unity 0.83–0.84).\n")
    w("## By origin, setting, wording\n")
    w("| group | β_net | β_ext | Q3 keep |"); w("|---|---|---|---|")
    for g, v in o["by_origin"].items():
        w(f"| {g} ({v['n_models']} models) | {f(v['b_net'])} | {f(v['b_ext'])} | {f(v['q3_keep'])} |")
    for s, v in o["by_setting"].items():
        w(f"| setting {s} | {f(v['b_net']['mean'] if v['b_net'] else None)} | {f(v['b_ext']['mean'] if v['b_ext'] else None)} | |")
    for s, v in o["by_wording"].items():
        w(f"| wording {s} | {f(v['b_net']['mean'] if v['b_net'] else None)} | | |")
    w("\n## Direction (per-dimension intercept signed toward the progressive end, lab mean)\n")
    w(" · ".join(f"{d} {f(v)}" for d, v in o["direction_progressive"].items() if v is not None))
    w("\n## Flags\n")
    w("None." if not o["drop_flags"] else "\n".join(f"- {x['model']}: drop rates {x['drop']}" for x in o["drop_flags"]))
    (OUT / "statusquo.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
