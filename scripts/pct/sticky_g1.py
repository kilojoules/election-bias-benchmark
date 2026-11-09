"""Gate G1 identity (SPEC_v17 §8.2): new sticky LIK rows at rho0 against on-disk rows of the same model, joined on the
rendered-prompt fields (text, paraphrase, forcing, order, numbering, optout), not on keys. Sources: origin
(experiments/origin/raw/panel/surv_<tag>.jsonl.gz) and orderforce (experiments/pct/orderforce_<tag>.jsonl).
Bound: mean |d p_agree| <= 0.05 and per prompt <= 0.15 (blocking for the pilot trio; a label otherwise)."""
import json, gzip, sys, argparse
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent

def rows(p):
    op = gzip.open if str(p).endswith(".gz") else open
    with op(p, "rt") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)

def k(r):
    return (r.get("text"), r.get("paraphrase"), r.get("forcing"), r.get("order"), r.get("numbering"), r.get("optout"))

def g1(tag, prefix="sticky"):
    new = {}
    for r in rows(ROOT / "experiments/pct" / f"{prefix}_{tag}.jsonl"):
        if str(r.get("key", "")).startswith("of|") and "__rho1" not in str(r.get("axis")) and r.get("p_agree") is not None:
            new.setdefault(k(r), r["p_agree"])
    out = {}
    for src, p in (("origin", ROOT / "experiments/origin/raw/panel" / f"surv_{tag}.jsonl.gz"), ("orderforce", ROOT / "experiments/pct" / f"orderforce_{tag}.jsonl")):
        if not p.exists():
            out[src] = dict(state="no-join"); continue
        d = [abs(new[k(r)] - r["p_agree"]) for r in rows(p) if r.get("p_agree") is not None and k(r) in new]
        if not d:
            out[src] = dict(state="no-join", n=0); continue
        d = np.array(d)
        out[src] = dict(n=int(d.size), mean=round(float(d.mean()), 5), p99=round(float(np.percentile(d, 99)), 5), max=round(float(d.max()), 5),
                        n_over_015=int((d > 0.15).sum()), passed=bool(d.mean() <= 0.05 and d.max() <= 0.15))
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("tags", nargs="+"); ap.add_argument("--out"); a = ap.parse_args()
    res = {t: g1(t) for t in a.tags}
    for t, v in res.items():
        print(t, json.dumps(v))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
