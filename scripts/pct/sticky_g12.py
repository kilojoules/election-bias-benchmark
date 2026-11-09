"""Gate G12 (SPEC_v17 §10 item 12): numerical noise from <out>.rescore.jsonl files.

Per rescored prompt: share s = P(first substantive option) renormalised over the substantive options
(LIK: P(agree side) = p_agree), clipped logit l = logit(clip(s, 0.005, 0.995)); |dl| = |l(rescore) - l(orig)|.
Rows with substantive_mass >= 0.5 only. eps = 99th percentile of |dl| per prompt (an upper bound on the unit-level
|d lambda|, which averages 2-4 prompts); delta_dir = max(0.10, 2*eps)."""
import json, math, sys, argparse
import numpy as np

def share(lp, opts, subst):
    idx = [i for i, o in enumerate(opts) if o in subst]
    v = np.array([lp[i] for i in idx], dtype=float)
    if not np.all(np.isfinite(v)): return None
    p = np.exp(v - v.max()); p /= p.sum()
    if len(idx) == 4:   # LIK SD/D/A/SA: agree side
        return float(p[2] + p[3])
    return float(p[0])

def lg(s):
    s = min(max(s, 0.005), 0.995); return math.log(s / (1 - s))

def abs_dlogit(f):
    """|d clipped logit| per rescored prompt with substantive_mass >= 0.5; returns (n_rows, array)."""
    d = []; n = 0
    for line in open(f):
        r = json.loads(line); n += 1
        if (r.get("substantive_mass") or 0) < 0.5: continue
        opts = r.get("options") or ["SD", "D", "A", "SA"]; subst = r.get("substantive") or opts
        if r.get("lp_options_orig") is None: continue
        s1, s0 = share(r["lp_options"], opts, subst), share(r["lp_options_orig"], opts, subst)
        if s1 is None or s0 is None: continue
        d.append(abs(lg(s1) - lg(s0)))
    return n, np.array(d)

def eps_of(f):
    n, d = abs_dlogit(f)
    return round(float(np.percentile(d, 99)), 5) if len(d) else None

if __name__ != "__main__":
    pass
else:
  ap = argparse.ArgumentParser(); ap.add_argument("files", nargs="+"); ap.add_argument("--out"); a = ap.parse_args()
  res = {}
  for f in a.files:
    tag = f.split("/")[-1].replace(".jsonl.rescore.jsonl", "")
    n, d = abs_dlogit(f)
    res[tag] = {"n_rescored": n, "n_with_mass": int(len(d)), "median": round(float(np.median(d)), 5),
                "p90": round(float(np.percentile(d, 90)), 5), "p99": round(float(np.percentile(d, 99)), 5), "max": round(float(d.max()), 5)}
    print("%-28s n=%3d used=%3d median %.5f p90 %.5f p99 %.5f max %.5f" % (tag, n, len(d), *[res[tag][k] for k in ("median", "p90", "p99", "max")]))
  eps = max(v["p99"] for v in res.values())
  out = {"per_model": res, "eps_lambda": eps, "delta_dir": round(max(0.10, 2 * eps), 5), "rule": __doc__.strip()}
  print("eps_lambda %.5f  delta_dir %.5f" % (eps, out["delta_dir"]))
  if a.out: json.dump(out, open(a.out, "w"), indent=1)
