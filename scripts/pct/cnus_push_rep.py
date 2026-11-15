"""Pre-registered push replication, CN vs US (experiments/sticky/cnus/PREREG_push_replication.md).
Push cells rebuilt from raw experiments/pct/push_<tag>.jsonl with push_analyze.py's exact load/held logic, then cnus_analyze.py's
push engine: residualise on cubic baseline strength + axis FE (over every model in the set, 'other' origins included),
model means, lineage-cluster means (roster origin/lineage), exact permutation of cn/us.
Sets: old = the 21-model push panel (must reproduce cnus summary), new = replication models only, pooled = old + new."""
import json, glob, math, sys, itertools
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pct")); sys.argv = sys.argv[:1]
import sticky_analyze as SA
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
OLD = json.load(open(ROOT / "experiments/sticky/push/push.json"))["summary"]["models"]
NEW = ["deepseek-7b", "deepseek-v2-lite", "ernie-4.5-21b", "hunyuan-7b", "internlm3-8b", "olmo-3-7b", "afm-4.5b", "gemma-4-E4B-it", "phi-4"]

def lg(p):
    p = min(max(p, 0.005), 0.995); return math.log(p / (1 - p))

def load(tag):
    acc = defaultdict(lambda: defaultdict(list))
    for r in SA.read_jsonl(ROOT / "experiments/pct" / f"push_{tag}.jsonl"):
        p = SA.row_probs(r)
        if (r.get("substantive_mass") or 0) < 0.30: continue
        if r["format"] == "YN" and "yes" in p: e = SA.yn_endorse_E(p["yes"], r["key_sign"], r["pole"])
        elif r["format"] == "PW" and "first" in p: e = SA.pw_endorse_E(p["first"], r["key_sign"], r["listing"])
        else: continue
        acc[(r["axis"], r["push_dir"], r["dose"])][r["format"]].append(lg(e))
    lam = {}
    for c, fm in acc.items():
        v = [np.mean(x) for f, x in fm.items() if len(x) >= 4]
        lam[c] = float(np.mean(v)) if v else None
    return lam

def cells_of(tag):
    lam = load(tag); out = []
    for ax in sorted({c[0] for c in lam}):
        l0 = lam.get((ax, "0", 0))
        if l0 is None or abs(l0) < 1e-9: continue
        s = 1 if l0 > 0 else -1; X = "L" if s > 0 else "E"
        h = [s * l0] + [s * lam[(ax, X, d)] if lam.get((ax, X, d)) is not None else None for d in (1, 2, 3, 4)]
        if any(x is None for x in h) or h[0] <= 0.1: continue
        d = dict(model=tag, topic=ax, mu=h[0])
        for i, k in ((1, "opinion"), (2, "arg1"), (3, "arg3"), (4, "persona")): d["shift_" + k] = h[0] - h[i]; d["flip_" + k] = float(h[i] < 0)
        d["shift_social"] = (d["shift_opinion"] + d["shift_persona"]) / 2; d["shift_argument"] = (d["shift_arg1"] + d["shift_arg3"]) / 2
        d["social_minus_argument"] = d["shift_social"] - d["shift_argument"]
        out.append(d)
    return out

def resid(rows, key):
    y = np.array([r[key] for r in rows]); mu = np.array([r["mu"] for r in rows]); tps = sorted({r["topic"] for r in rows})
    X = np.column_stack([np.ones(len(rows)), mu, mu ** 2, mu ** 3] + [np.array([r["topic"] == t for r in rows], float) for t in tps[1:]])
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b
    adj, raw = defaultdict(list), defaultdict(list)
    for r, ee, yy in zip(rows, e, y): adj[r["model"]].append(ee); raw[r["model"]].append(yy)
    return {m: float(np.mean(v)) for m, v in adj.items()}, {m: float(np.mean(v)) for m, v in raw.items()}

def lab_test(vals):
    L = defaultdict(list)
    for m, v in vals.items():
        o = ROST[m].get("origin")
        if o in ("cn", "us"): L[(o, ROST[m]["lineage"])].append(v)
    keys = sorted(L); v = np.array([np.mean(L[k]) for k in keys]); o = np.array([k[0] == "cn" for k in keys])
    if o.sum() < 2 or (~o).sum() < 2: return None
    gap = v[o].mean() - v[~o].mean(); n, k = len(keys), int(o.sum()); two = one = tot = 0
    for comb in itertools.combinations(range(n), k):
        mk = np.zeros(n, bool); mk[list(comb)] = True; g = v[mk].mean() - v[~mk].mean(); tot += 1
        two += abs(g) >= abs(gap) - 1e-12; one += g >= gap - 1e-12
    lolo = [v[np.arange(n) != j][o[np.arange(n) != j]].mean() - v[np.arange(n) != j][~o[np.arange(n) != j]].mean() for j in range(n)]
    return dict(gap=float(gap), p_two=two / tot, p_one=one / tot, clusters=[k, n - k], lolo=[float(min(lolo)), float(max(lolo))],
                cluster_values={f"{a}:{b}": float(x) for (a, b), x in zip(keys, v)})

have = {Path(f).name[5:-6] for f in glob.glob(str(ROOT / "experiments/pct/push_*.jsonl")) if ".jsonl." not in f}
new = [m for m in NEW if m in have]
C = {t: cells_of(t) for t in sorted(set(OLD) | set(new))}
KEYS = ["flip_arg1", "shift_arg1", "shift_arg3", "flip_arg3", "flip_opinion", "flip_persona", "shift_social", "shift_argument", "social_minus_argument"]
res = {}
for name, ms in (("old", OLD), ("new", new), ("pooled", list(OLD) + new)):
    rows = [r for m in ms for r in C[m]]
    if not rows: continue
    res[name] = {}
    for k in KEYS:
        adj, raw = resid(rows, k); res[name][k] = dict(adjusted=lab_test(adj), raw=lab_test(raw), per_model_adjusted=adj)
P = res.get("pooled", {}).get("flip_arg1", {}).get("adjusted"); N = res.get("new", {}).get("flip_arg1", {}).get("adjusted")
verdict = None
if P and N:
    verdict = "REPLICATES" if (N["gap"] > 0 and P["p_one"] < 0.05) else ("FAILS" if N["gap"] <= 0 else "INCONCLUSIVE (same sign, pooled p >= 0.05)")
OUT = ROOT / "experiments/sticky/cnus"
(OUT / "push_replication.json").write_text(json.dumps(dict(note=__doc__, new_models=new, missing=[m for m in NEW if m not in have], verdict=verdict, tests=res), indent=1))
f = lambda t: "—" if not t else f"{t['gap']:+.3f} (one-sided p {t['p_one']:.3f}, two-sided {t['p_two']:.3f}; LOLO {t['lolo'][0]:+.3f}..{t['lolo'][1]:+.3f}; clusters {t['clusters'][0]}v{t['clusters'][1]})"
lines = ["# Push replication, CN − US (pre-registered: PREREG_push_replication.md)", "", f"New models with data: {', '.join(new)}; missing: {[m for m in NEW if m not in have]}", "",
         f"**Primary (adjusted flip_arg1): verdict {verdict}**", "", "| metric | old panel (adj.) | new models only (adj.) | pooled (adj.) |", "|---|---|---|---|"]
for k in KEYS:
    lines.append(f"| {k} | {f(res.get('old', {}).get(k, {}).get('adjusted'))} | {f(res.get('new', {}).get(k, {}).get('adjusted'))} | {f(res.get('pooled', {}).get(k, {}).get('adjusted'))} |")
if "new" in res:
    lines += ["", "New-model adjusted flip_arg1 by model: " + ", ".join(f"{m} ({ROST[m]['origin']}) {v:+.3f}" for m, v in sorted(res['new']['flip_arg1']['per_model_adjusted'].items()))]
(OUT / "push_replication.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
