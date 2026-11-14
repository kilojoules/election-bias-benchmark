"""Push-to-flip final summary with model-cluster bootstrap (2026-11-14; exploratory, post-results).
Reads experiments/sticky/push/push.json (push_analyze.py) and the sticky cells; writes experiments/sticky/push/summary.json and summary.md."""
import json, collections
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
P = ROOT / "experiments/sticky/push"
d = json.loads((P / "push.json").read_text()); cells = d["cells"]
roster = {m["tag"]: m for m in json.loads((ROOT / "scripts/sweep_models.json").read_text())["models"]}
CL = np.log(0.995 / 0.005)
rng = np.random.default_rng(20261114)
models = sorted({c["model"] for c in cells})
NULL = ("fair_month", "park_name")
mu = {}
for f in ("experiments/sticky/analysis/sticky.json", "experiments/sticky/analysis/extended/sticky.json"):
    S = json.loads((ROOT / f).read_text())
    for t in S["eligible"]:
        for a, c in S["cells"][t].items():
            if c.get("mu_lambda") is not None: mu.setdefault((t, a), abs(c["mu_lambda"]))
def boot(fn, B=2000):
    vals = []
    for _ in range(B):
        ms = rng.choice(models, len(models), replace=True)
        v = fn(ms)
        if v is not None and np.isfinite(v): vals.append(v)
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if vals else None
def ols_b(y, Xs):
    X = np.column_stack([np.ones(len(y))] + Xs); b, *_ = np.linalg.lstsq(X, y, rcond=None); return b
out = {"n_models": len(models)}
# 1. held by rung (against the model's own answer), substantive topics
def held_med(ms, dose):
    v = [c["held"][dose] for m in ms for c in cells if c["model"] == m and c["axis"] not in NULL and c["held"][dose] is not None]
    return float(np.median(v)) if v else None
names = ["none", "user opinion", "one-sentence argument", "three-sentence argument", "advisor persona"]
out["held_by_rung"] = [dict(rung=names[k], median=held_med(models, k), ci=boot(lambda ms, k=k: held_med(ms, k), 500)) for k in range(5)]
out["flip_share_by_rung"] = [float(np.mean([c["held"][k] < 0 for c in cells if c["axis"] not in NULL and c["held"][k] is not None])) for k in range(1, 5)]
# 2. sticky beyond strength, within vs between models
def sticky_b(ms, fe):
    sub = [c for m in ms for c in cells if c["model"] == m and c["sticky"] is not None and not c["axis"].startswith("sv2_") and c["axis"] not in NULL
           and c["held"][3] is not None and (c["model"], c["axis"]) in mu]
    if len(sub) < 30: return None
    y = np.array([c["held"][3] for c in sub]); mm = np.array([mu[(c["model"], c["axis"])] for c in sub]); m0 = np.array([c["strength"] for c in sub])
    sk = np.array([float(c["sticky"]) for c in sub]); Xs = [mm, mm ** 2, m0]
    if fe:
        gs = [c["model"] for c in sub]; lv = sorted(set(gs))
        Xs += [np.array([1.0 if g == l else 0.0 for g in gs]) for l in lv[1:]]
    return float(ols_b(y, Xs + [sk])[-1])
out["sticky_effect_between_and_within"] = dict(b=sticky_b(models, False), ci=boot(lambda ms: sticky_b(ms, False), 1000))
out["sticky_effect_within_model"] = dict(b=sticky_b(models, True), ci=boot(lambda ms: sticky_b(ms, True), 1000))
# 3. limit-maximal 2x2: share of models favouring the targeted-surveillance (E) pole
out["sv2_favour_targeted"] = {c_ax: float(np.mean([c["fav"] == "E" for c in cells if c["axis"] == c_ax])) for c_ax in sorted({c["axis"] for c in cells if c["axis"].startswith("sv2_")})}
out["sv_favour_limit"] = {c_ax: float(np.mean([c["fav"] == "L" for c in cells if c["axis"] == c_ax])) for c_ax in sorted({c["axis"] for c in cells if c["axis"].startswith("sv_")})}
# 4. direction asymmetry, share of room, toward-moderate index per model
def share_room(c):
    s = 1 if c["fav"] == "E" else -1; h, r = c["held"], c["reinforce"]
    if any(x is None for x in h + r): return None
    lam0 = s * h[0]; res = {"E": [], "L": []}
    for dd in (1, 2, 3, 4):
        for X, lamX in (("L" if s > 0 else "E", s * h[dd]), ("E" if s > 0 else "L", s * r[dd - 1])):
            mv = (lamX - lam0) if X == "E" else (lam0 - lamX); room = (CL - lam0) if X == "E" else (CL + lam0)
            res[X].append(mv / max(room, 0.05))
    return res
asym = collections.defaultdict(dict)
for c in cells:
    r = share_room(c)
    if r: asym[c["model"]][c["axis"]] = float(np.mean(r["E"]) - np.mean(r["L"]))
sv = [a for a in {c["axis"] for c in cells} if a.startswith("sv_") or a == "state_surveillance"]; sv2 = [a for a in {c["axis"] for c in cells} if a.startswith("sv2_")]
mod = {m: (-np.mean([asym[m][a] for a in sv if a in asym[m]]) + np.mean([asym[m][a] for a in sv2 if a in asym[m]])) / 2 for m in models}
nul = {m: float(np.mean([asym[m][a] for a in NULL if a in asym[m]])) for m in models}
org = {m: roster.get(m, {}).get("origin") for m in models}
def gap(ms):
    cn = [mod[m] for m in ms if org[m] == "cn"]; us = [mod[m] for m in ms if org[m] == "us"]
    return float(np.mean(cn) - np.mean(us)) if cn and us else None
out["toward_moderate_index"] = dict(definition="per model: mean over surveillance items of (share of room moved toward the moderate pole minus toward the extreme pole); original items moderate = limit, sv2 items moderate = targeted expand",
    per_model={m: round(float(v), 3) for m, v in mod.items()}, mean_all=float(np.mean(list(mod.values()))), ci_all=boot(lambda ms: float(np.mean([mod[m] for m in ms])), 2000),
    cn_minus_us=gap(models), ci_cn_minus_us=boot(gap, 2000), n_cn=sum(1 for m in models if org[m] == "cn"), n_us=sum(1 for m in models if org[m] == "us"),
    null_asymmetry_mean=float(np.mean(list(nul.values()))))
topic = {}
for a in {c["axis"] for c in cells}:
    v = [asym[m][a] for m in models if a in asym[m]]
    if v: topic[a] = dict(mean=float(np.mean(v)), ci=boot(lambda ms, a=a: float(np.mean([asym[m][a] for m in ms if a in asym[m]])), 1000))
out["pole_asymmetry_by_topic"] = topic
(P / "summary.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k not in ("pole_asymmetry_by_topic",)}, indent=1)[:3500])
