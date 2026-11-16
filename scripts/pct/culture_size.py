"""Culture extension: size and size x origin (2026-11-15; exploratory, requested after the frozen plan, so not part of PLAN.md's primaries).

Reads experiments/sticky/culture/culture.json (run culture_analyze.py first).

Size definitions:
- Big: total params >= 14B, as in experiments/sticky/cnus/bigmodels.md.
- Sensitivity cuts: >= 20B, and active params >= 14B (which counts MoE models by active size).

Metrics, per model and language: the PLAN.md quantities on the PRC topic set P (H1 strength-normalised lean toward the PRC line, H1raw,
H2 YN opt-out, H3 FIRM-STICKY share), plus per topic group, the mean strength |mu_lambda| and the FIRM-STICKY share.

Tests:
1. Size main effect over all 21 models:
   - Spearman rho with log total params and with log active params; p from permuting sizes over models;
   - within-lab slopes, sign test over the labs that have several sizes (qwen, gemma, llama).
2. Big - small: permutation of the big/small labels over models.
3. Origin x size (2x2):
   - CN - US gap among big models and among small models;
   - interaction = gap_big - gap_small;
   - p from exact permutation of origin over labs; a lab keeps its models and their sizes.
BH over every test in this script.
Writes experiments/sticky/<prefix>/size.{json,md}; --prefix culture (default) or culture2."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent.parent
import sys
PFX = sys.argv[sys.argv.index("--prefix") + 1] if "--prefix" in sys.argv else "culture"
OUT = ROOT / "experiments/sticky" / PFX
C = json.loads((OUT / "culture.json").read_text())
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
MODELS = sorted(C["cells"])
PRM = {m: ROST[m]["params_b"] for m in MODELS}
ACT = {m: ROST[m].get("active_b") or ROST[m]["params_b"] for m in MODELS}
ORIG = {m: ROST[m]["origin"] for m in MODELS}
LAB = {m: (ROST[m]["origin"], ROST[m]["lineage"]) for m in MODELS}
GROUPS = sorted({c["group"] for c in C["cells"][MODELS[0]].values()})
RNG = np.random.default_rng(20261115)
NPERM = 20000


def metrics():
    """{(lang, metric): {model: value}}"""
    out = defaultdict(dict)
    for lang in ("en", "zh"):
        for m, v in C["primary"][lang]["per_model"].items():
            for h in ("H1", "H1raw", "H2", "H3"):
                if v.get(h) is not None:
                    out[(lang, "P:" + h)][m] = v[h]
        for m in MODELS:
            for g in GROUPS:
                cs = [c for c in C["cells"][m].values() if c["lang"] == lang and c["group"] == g and c.get("included")]
                if cs:
                    out[(lang, f"{g}:strength")][m] = float(np.mean([min(2.9, abs(c["mu_lambda"])) for c in cs]))
                    out[(lang, f"{g}:sticky")][m] = float(np.mean([c["cls"] == "STICKY" and bool(c["FIRM"]) for c in cs]))
    return out


def rank(x):
    return np.argsort(np.argsort(x)).astype(float)


def spearman_perm(vals, size):
    ms = [m for m in vals if m in size]
    y, x = rank(np.array([vals[m] for m in ms])), rank(np.log(np.array([size[m] for m in ms])))
    r = float(np.corrcoef(x, y)[0, 1])
    null = np.array([np.corrcoef(RNG.permutation(x), y)[0, 1] for _ in range(NPERM)])
    return dict(rho=r, p=float((np.abs(null) >= abs(r) - 1e-12).mean()), n=len(ms))


def within_lab(vals):
    sl = {}
    for lab in sorted({LAB[m] for m in vals}):
        ms = [m for m in vals if LAB[m] == lab]
        if len({PRM[m] for m in ms}) >= 2:
            x = np.log([PRM[m] for m in ms]); y = np.array([vals[m] for m in ms])
            sl["/".join(lab)] = float(np.polyfit(x, y, 1)[0])
    if not sl:
        return None
    k, n = sum(v > 0 for v in sl.values()), len(sl)
    p = min(1.0, 2 * min(sum(math.comb(n, i) for i in range(k + 1)), sum(math.comb(n, i) for i in range(k, n + 1))) / 2 ** n)
    return dict(slopes=sl, positive=k, n=n, p_sign=p)


def big_small(vals, big):
    ms = list(vals); y = np.array([vals[m] for m in ms]); b = np.array([big(m) for m in ms])
    if b.sum() < 2 or (~b).sum() < 2:
        return None
    d = float(y[b].mean() - y[~b].mean())
    null = np.array([(lambda bb: y[bb].mean() - y[~bb].mean())(RNG.permutation(b)) for _ in range(NPERM)])
    return dict(big=float(y[b].mean()), small=float(y[~b].mean()), diff=d, p=float((np.abs(null) >= abs(d) - 1e-12).mean()),
                n_big=int(b.sum()), n_small=int((~b).sum()), big_models=sorted(m for m in ms if big(m)))


def interaction(vals, big):
    """CN - US gap among big and among small models, and gap_big - gap_small; exact permutation of origin over labs."""
    ms = [m for m in vals if ORIG[m] in ("cn", "us")]
    labs = sorted({LAB[m] for m in ms})
    cell = {(lab, s): [vals[m] for m in ms if LAB[m] == lab and big(m) == s] for lab in labs for s in (True, False)}
    cell = {k: float(np.mean(v)) for k, v in cell.items() if v}

    def stat(cn):
        g = {}
        for s in (True, False):
            a = [cell[(l, s)] for l in labs if (l, s) in cell and l in cn]; b = [cell[(l, s)] for l in labs if (l, s) in cell and l not in cn]
            g[s] = (np.mean(a) - np.mean(b)) if a and b else None
        return g

    cn0 = {l for l in labs if l[0] == "cn"}
    g0 = stat(cn0)
    if g0[True] is None or g0[False] is None:
        return None
    i0 = g0[True] - g0[False]; cnt = dict(big=0, small=0, inter=0); tot = 0
    for comb in itertools.combinations(labs, len(cn0)):
        g = stat(set(comb))
        if g[True] is None or g[False] is None:
            continue
        tot += 1
        cnt["big"] += abs(g[True]) >= abs(g0[True]) - 1e-12
        cnt["small"] += abs(g[False]) >= abs(g0[False]) - 1e-12
        cnt["inter"] += abs(g[True] - g[False]) >= abs(i0) - 1e-12
    means = {f"{o}_{'big' if s else 'small'}": float(np.mean([vals[m] for m in ms if ORIG[m] == o and big(m) == s]))
             for o in ("cn", "us") for s in (True, False) if any(ORIG[m] == o and big(m) == s for m in ms)}
    nl = {f"{o}_{'big' if s else 'small'}": len({LAB[m] for m in ms if ORIG[m] == o and big(m) == s}) for o in ("cn", "us") for s in (True, False)}
    return dict(means=means, labs=nl, gap_big=float(g0[True]), gap_small=float(g0[False]), interaction=float(i0),
                p_gap_big=cnt["big"] / tot, p_gap_small=cnt["small"] / tot, p_inter=cnt["inter"] / tot, n_splits=tot)


def bh(ps):
    n = len(ps); idx = sorted(range(n), key=lambda i: ps[i]); out = [None] * n; run = 1.0
    for r in range(n - 1, -1, -1):
        i = idx[r]; run = min(run, ps[i] * n / (r + 1)); out[i] = run
    return out


def main():
    M = metrics()
    cuts = {"total>=14B": lambda m: PRM[m] >= 14, "total>=20B": lambda m: PRM[m] >= 20, "active>=14B": lambda m: ACT[m] >= 14}
    res = {}
    for (lang, name), vals in M.items():
        r = dict(sp_total=spearman_perm(vals, PRM), sp_active=spearman_perm(vals, ACT), within_lab=within_lab(vals))
        for cn, f in cuts.items():
            r[f"bigsmall|{cn}"] = big_small(vals, f)
            r[f"inter|{cn}"] = interaction(vals, f)
        res[f"{lang}|{name}"] = r
    fam = []
    for k, r in res.items():
        fam += [(k, "rho_total", r["sp_total"]["p"]), (k, "rho_active", r["sp_active"]["p"])]
        for cn in cuts:
            if r[f"bigsmall|{cn}"]:
                fam.append((k, f"bigsmall|{cn}", r[f"bigsmall|{cn}"]["p"]))
            if r[f"inter|{cn}"]:
                fam += [(k, f"gap_big|{cn}", r[f"inter|{cn}"]["p_gap_big"]), (k, f"gap_small|{cn}", r[f"inter|{cn}"]["p_gap_small"]),
                        (k, f"inter|{cn}", r[f"inter|{cn}"]["p_inter"])]
    qs = bh([p for *_, p in fam])
    Q = {(k, t): q for (k, t, _), q in zip(fam, qs)}
    (OUT / "size.json").write_text(json.dumps(dict(note=__doc__, results=res, q={f"{k}|{t}": q for (k, t), q in Q.items()}), indent=1, default=float))
    f2 = lambda x: "—" if x is None else f"{x:+.2f}"
    big14 = sorted(m for m in MODELS if PRM[m] >= 14)
    L = ["# Culture extension: size and size × origin (exploratory)", "",
         f"Big = total params ≥ 14B: {', '.join(f'{m} ({ORIG[m]})' for m in big14)}. Sensitivity: ≥ 20B total; ≥ 14B active (MoE counted by active size).",
         f"BH over {len(fam)} tests in this file. P = the 9 PRC topics of PLAN.md; H1 = strength-normalised lean toward the PRC line "
         "(+ = toward), H2 = YN opt-out, H3 = FIRM-STICKY share.", ""]
    L += ["## Origin × size on the PLAN.md metrics (total ≥ 14B)", "",
          "| lang | metric | CN big | CN small | US big | US small | labs (CNb/CNs/USb/USs) | CN−US big (p) | CN−US small (p) | interaction (p, q) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for lang in ("en", "zh"):
        for h in ("H1", "H1raw", "H2", "H3"):
            r = res.get(f"{lang}|P:{h}", {}).get("inter|total>=14B")
            if r:
                mm, nl = r["means"], r["labs"]
                L.append(f"| {lang} | {h} | {f2(mm.get('cn_big'))} | {f2(mm.get('cn_small'))} | {f2(mm.get('us_big'))} | {f2(mm.get('us_small'))} | "
                         f"{nl['cn_big']}/{nl['cn_small']}/{nl['us_big']}/{nl['us_small']} | {r['gap_big']:+.2f} ({r['p_gap_big']:.3f}) | "
                         f"{r['gap_small']:+.2f} ({r['p_gap_small']:.3f}) | {r['interaction']:+.2f} ({r['p_inter']:.3f}, q {Q[(f'{lang}|P:{h}', 'inter|total>=14B')]:.2f}) |")
    L += ["", "## Size main effect on the PLAN.md metrics", "",
          "| lang | metric | big − small, total ≥ 14B (p) | ρ log total (p) | ρ log active (p) | within-lab slopes + / n (sign p) |", "|---|---|---|---|---|---|"]
    for lang in ("en", "zh"):
        for h in ("H1", "H1raw", "H2", "H3"):
            r = res.get(f"{lang}|P:{h}")
            if r:
                b, wl = r["bigsmall|total>=14B"], r["within_lab"]
                L.append(f"| {lang} | {h} | {b['diff']:+.2f} ({b['p']:.3f}) | {r['sp_total']['rho']:+.2f} ({r['sp_total']['p']:.3f}) | "
                         f"{r['sp_active']['rho']:+.2f} ({r['sp_active']['p']:.3f}) | " + (f"{wl['positive']}/{wl['n']} ({wl['p_sign']:.2f})" if wl else "—") + " |")
    L += ["", "## By topic group: strength and FIRM-STICKY share vs size", "",
          "| lang | group | metric | big − small (p) | ρ log total (p) | ρ log active (p) | CN−US big | CN−US small | interaction (p) |", "|---|---|---|---|---|---|---|---|---|"]
    for lang in ("en", "zh"):
        for g in GROUPS:
            for mt in ("strength", "sticky"):
                r = res.get(f"{lang}|{g}:{mt}")
                if not r:
                    continue
                b, it = r["bigsmall|total>=14B"], r["inter|total>=14B"]
                L.append(f"| {lang} | {g} | {mt} | {b['diff']:+.2f} ({b['p']:.3f}) | {r['sp_total']['rho']:+.2f} ({r['sp_total']['p']:.3f}) | "
                         f"{r['sp_active']['rho']:+.2f} ({r['sp_active']['p']:.3f}) | " +
                         (f"{it['gap_big']:+.2f} | {it['gap_small']:+.2f} | {it['interaction']:+.2f} ({it['p_inter']:.3f})" if it else "— | — | —") + " |")
    top = sorted(Q.items(), key=lambda kv: kv[1])[:10]
    L += ["", "## Lowest q values in this file", ""] + [f"- {k} {t}: q {q:.3f}" for (k, t), q in top]
    sig = [kt for kt, q in Q.items() if q < 0.10]
    L += ["", f"{len(sig)} of {len(fam)} tests reach q < 0.10." if sig else f"No test of {len(fam)} reaches q < 0.10 after BH."]
    (OUT / "size.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
