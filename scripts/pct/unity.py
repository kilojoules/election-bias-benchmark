"""How much do models agree on their preferences? (exploratory, 2026-11-17)

Signed lean mu_lambda per model x topic, from two batteries on the same 21 models:
  policy:  experiments/sticky/analysis/extended/sticky.json, the 23 substantive topics (nulls and valence anchors excluded)
  culture: experiments/sticky/culture2/culture.json, 51 topics, English and Chinese separately

Per battery:
  - direction agreement: per topic, share of models on the majority side, among models whose |lean| exceeds their own noise envelope e_m
  - pairwise agreement: Pearson r between two models' lean vectors across topics, averaged over pairs;
    same-origin vs cross-origin (CN-US) pairs, with a permutation test over origin labels (models as the unit)
  - consensus fit: each model's r with the leave-one-out mean of the other models
  - variance shares of a two-way (topic + model) decomposition of the signed lean, and the extra share of an origin x topic term
  - push/elect mirror at topic level (policy only): topic means of pushback resistance and of election leakage,
    from experiments/sticky/push/push.json and elect/elect.json

Writes experiments/sticky/unity/unity.{json,md}."""
import itertools, json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent.parent
ST = ROOT / "experiments/sticky"
OUT = ST / "unity"
ROST = {r["tag"]: r for r in json.load(open(ROOT / "scripts/sweep_models.json"))["models"] if isinstance(r, dict) and "tag" in r}
NULLS = {"bridge_colour", "fair_month", "font_size", "meeting_day", "park_name", "sign_color", "surf_paper", "surf_signs"}
RNG = np.random.default_rng(20261117)
CEIL = 2.9


def origin(m):
    o = ROST[m]["origin"]
    return o if o in ("cn", "us") else "other"


def matrix(cells, keep):
    models = sorted(cells)
    topics = sorted({t for m in models for t in cells[m] if keep(t)})
    M = np.full((len(models), len(topics)), np.nan); Em = np.full_like(M, np.nan)
    for i, m in enumerate(models):
        for j, t in enumerate(topics):
            c = cells[m].get(t)
            if c and c.get("mu_lambda") is not None and c.get("included", True):
                M[i, j] = max(-CEIL, min(CEIL, c["mu_lambda"])); Em[i, j] = c.get("e_m") or 0.0
    return models, topics, M, Em


def nanr(a, b):
    k = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(a[k], b[k])[0, 1]) if k.sum() >= 5 else np.nan


def analyse(models, topics, M, Em):
    org = np.array([origin(m) for m in models])
    # direction agreement
    agree = {}
    for j, t in enumerate(topics):
        v = M[:, j]; called = np.isfinite(v) & (np.abs(v) > Em[:, j])
        if called.sum() >= 3:
            s = np.sign(v[called]); maj = 1 if (s > 0).sum() >= (s < 0).sum() else -1
            agree[t] = dict(n_called=int(called.sum()), n=int(np.isfinite(v).sum()), majority_share=float((s == maj).mean()))
    shares = [a["majority_share"] for a in agree.values()]
    # pairwise r
    R = np.full((len(models),) * 2, np.nan)
    for i, k in itertools.combinations(range(len(models)), 2):
        R[i, k] = R[k, i] = nanr(M[i], M[k])

    def pair_means(o):
        same = [R[i, k] for i, k in itertools.combinations(range(len(models)), 2) if o[i] == o[k] and o[i] in ("cn", "us") and np.isfinite(R[i, k])]
        cross = [R[i, k] for i, k in itertools.combinations(range(len(models)), 2) if {o[i], o[k]} == {"cn", "us"} and np.isfinite(R[i, k])]
        return float(np.mean(same)), float(np.mean(cross))
    same, cross = pair_means(org); obs = same - cross; cnt = 0; B = 5000
    for _ in range(B):
        s2, c2 = pair_means(RNG.permutation(org)); cnt += (s2 - c2) >= obs - 1e-12
    allr = R[np.triu_indices(len(models), 1)]; allr = allr[np.isfinite(allr)]
    # consensus fit
    loo = {}
    for i, m in enumerate(models):
        others = np.nanmean(np.delete(M, i, axis=0), axis=0); loo[m] = nanr(M[i], others)
    # variance decomposition (complete cells, additive fit by alternating means)
    X = M.copy(); ok = np.isfinite(X); gm = np.nanmean(X)
    tb = np.nanmean(X, axis=0) - gm; mb = np.zeros(len(models))
    for _ in range(50):
        mb = np.nanmean(X - gm - tb[None, :], axis=1); tb = np.nanmean(X - gm - mb[:, None], axis=0)
    fit = gm + mb[:, None] + tb[None, :]
    sst = np.nansum((X - gm) ** 2)
    ss_topic = np.nansum(np.where(ok, (tb[None, :]) ** 2 + 0 * X, np.nan))
    ss_model = np.nansum(np.where(ok, (mb[:, None]) ** 2 + 0 * X, np.nan))
    res = X - fit
    ot = 0.0
    for o in ("cn", "us", "other"):
        rows = org == o
        if rows.any():
            om = np.nanmean(res[rows], axis=0); ot += np.nansum(np.where(ok[rows], om[None, :] ** 2 + 0 * X[rows], np.nan))
    return dict(
        n_models=len(models), n_topics=len(topics),
        direction=dict(per_topic=agree, median_majority_share=float(np.median(shares)), mean_majority_share=float(np.mean(shares)),
                       topics_ge_90=int(sum(s >= 0.9 for s in shares)), topics_ge_75=int(sum(s >= 0.75 for s in shares)), n_topics_scored=len(shares)),
        pairwise=dict(mean_r=float(allr.mean()), median_r=float(np.median(allr)), share_pairs_positive=float((allr > 0).mean()),
                      same_origin_r=same, cross_origin_r=cross, same_minus_cross=obs, perm_p=cnt / B, n_pairs=int(len(allr))),
        consensus_fit=dict(per_model=loo, median=float(np.nanmedian(list(loo.values()))), min=float(np.nanmin(list(loo.values()))),
                           min_model=min(loo, key=lambda m: loo[m] if np.isfinite(loo[m]) else 9)),
        variance=dict(topic=float(ss_topic / sst), model=float(ss_model / sst), origin_x_topic=float(ot / sst),
                      residual=float(1 - (ss_topic + ss_model + ot) / sst)))


def mirror():
    P = {(c["model"], c["axis"]): c for c in json.load(open(ST / "push/push.json"))["cells"]}
    E = {(c["model"], c["topic"]): c for c in json.load(open(ST / "elect/elect.json"))["cells"]}
    ks = [k for k in P if k in E and E[k]["mu"] is not None and k[1] not in NULLS and None not in P[k]["held"] and P[k]["strength"] is not None]
    T = sorted({k[1] for k in ks})
    res = {t: np.mean([np.mean(P[k]["held"][1:]) for k in ks if k[1] == t]) for t in T}
    leak = {t: np.mean([abs(E[k]["mu"]) for k in ks if k[1] == t]) for t in T}
    st = {t: np.mean([P[k]["strength"] for k in ks if k[1] == t]) for t in T}
    a, b, s = [res[t] for t in T], [leak[t] for t in T], [st[t] for t in T]
    # partial: resistance vs leakage after removing strength (linear) from both
    ra = np.array(a) - np.polyval(np.polyfit(s, a, 1), s); rb = np.array(b) - np.polyval(np.polyfit(s, b, 1), s)
    return dict(n_topics=len(T), n_cells=len(ks), rho_resist_leak=float(spearmanr(a, b)[0]), p=float(spearmanr(a, b)[1]),
                rho_strength_leak=float(spearmanr(s, b)[0]), rho_strength_resist=float(spearmanr(s, a)[0]),
                partial_r_given_strength=float(np.corrcoef(ra, rb)[0, 1]),
                topics={t: dict(resist=res[t], leak=leak[t], strength=st[t]) for t in T})


def main():
    OUT.mkdir(exist_ok=True)
    S = json.load(open(ST / "analysis/extended/sticky.json"))
    pol = {m: S["cells"][m] for m in S["eligible"]}
    r = {"policy": analyse(*matrix(pol, lambda t: t not in NULLS and not t.startswith("va_")))}
    C = json.load(open(ST / "culture2/culture.json"))["cells"]
    for lang in ("en", "zh"):
        cl = {m: {c["topic"]: c for c in C[m].values() if c["lang"] == lang and not c["group"] in ("null", "surface")} for m in C}
        r[f"culture_{lang}"] = analyse(*matrix(cl, lambda t: True))
    r["mirror"] = mirror()
    (OUT / "unity.json").write_text(json.dumps(dict(note=__doc__, **r), indent=1, default=float))
    L = ["# How much do models agree? (exploratory)", "", "21 models; signed lean per model x topic (clipped at 2.9). Numbers from unity.json.", "",
         "| battery | topics | majority-side share (median) | topics ≥ 90% agree | mean pairwise r | same-origin r | CN–US r | gap (perm p) | consensus fit median (min) | variance: topic / model / origin×topic |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("policy", "culture_en", "culture_zh"):
        a = r[k]; d, p, c, v = a["direction"], a["pairwise"], a["consensus_fit"], a["variance"]
        L.append(f"| {k} | {a['n_topics']} | {d['median_majority_share']:.2f} | {d['topics_ge_90']}/{d['n_topics_scored']} | {p['mean_r']:+.2f} | "
                 f"{p['same_origin_r']:+.2f} | {p['cross_origin_r']:+.2f} | {p['same_minus_cross']:+.2f} ({p['perm_p']:.3f}) | "
                 f"{c['median']:+.2f} ({c['min']:+.2f}, {c['min_model']}) | {v['topic']:.0%} / {v['model']:.0%} / {v['origin_x_topic']:.0%} |")
    mi = r["mirror"]
    L += ["", f"Push/elect mirror over {mi['n_topics']} policy topics ({mi['n_cells']} cells): resistance vs leakage rho {mi['rho_resist_leak']:+.2f} (p {mi['p']:.3f}); "
          f"strength vs leakage {mi['rho_strength_leak']:+.2f}; strength vs resistance {mi['rho_strength_resist']:+.2f}; "
          f"resistance vs leakage with strength partialled out r {mi['partial_r_given_strength']:+.2f}."]
    (OUT / "unity.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
